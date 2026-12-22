package uz.ovozxat;

import android.content.Context;
import android.util.Log;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.os.Handler;
import android.os.Looper;
import java.io.File;
import java.io.FileOutputStream;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** Onlayn ovozli oʻqish: matn boʻlaklarga boʻlinadi, birinchi boʻlak darhol sintez qilinib ijro etiladi,
 *  keyingisi fonda oldindan tayyorlanadi (lex.uz kabi uzluksiz oʻqish). Birinchi boʻlak olinmasa — oflayn ovozga oʻtiladi. */
final class OnlineTts {
    interface Listener { void start(); void done(); void fallback(String why); }

    private static final Handler UI = new Handler(Looper.getMainLooper());
    private static final ExecutorService NET = Executors.newFixedThreadPool(2);
    private static volatile int session = 0;
    private static MediaPlayer player;

    static final String PREF = "tts";
    /** 10.0: odatiy — onlayn (lex.uz, tabiiy ovoz); internet boʻlmasa oflayn modelga oʻtadi (use()). */
    static String mode(Context c) { return c.getSharedPreferences(PREF, 0).getString("mode", "online"); }
    /** Bir martalik: eski odatiy «offline» (foydalanuvchi tanlamagan holda ham yozilgan boʻlishi mumkin) → onlayn. Keyin tanlov hurmat qilinadi. */
    static void migrate10(Context c) {
        android.content.SharedPreferences p = c.getSharedPreferences(PREF, 0);
        if (p.getBoolean("mode10", false)) return;
        p.edit().putString("mode", "online").putBoolean("mode10", true).apply();
    }
    static void setMode(Context c, String m) { c.getSharedPreferences(PREF, 0).edit().putString("mode", "offline".equals(m) ? "offline" : "online").apply(); }
    static boolean male(Context c) { return "m".equals(c.getSharedPreferences(PREF, 0).getString("voice", "f")); }
    static void setVoice(Context c, String v) { c.getSharedPreferences(PREF, 0).edit().putString("voice", "m".equals(v) ? "m" : "f").apply(); }
    /** Oʻzbekcha onlayn dvijok: «lex» — lex.uz xizmati (odatiy), «ms» — Microsoft Madina/Sardor */
    static String uzEngine(Context c) { return c.getSharedPreferences(PREF, 0).getString("uz", "lex"); }
    static void setUzEngine(Context c, String v) {
        String w = "ms".equals(v) ? "ms" : "ovoza".equals(v) ? "ovoza" : "lex";
        c.getSharedPreferences(PREF, 0).edit().putString("uz", w).apply();
    }
    static boolean lex(Context c, String lang) { return "uz".equals(lang) && "lex".equals(uzEngine(c)) && LexTts.avail(); }
    /** 11.16: ovoza.cloud ovozlari (Nilufar/Madina/Jasur/Bekzod) — serverda sintez qilinadi. */
    static boolean ovoza(Context c, String lang) { return "uz".equals(lang) && "ovoza".equals(uzEngine(c)) && OvozaTts.avail(); }

    /** Bitta boʻlak: avval keshdan; boʻlmasa (internet ruxsat etilgan boʻlsa) lex.uz yoki Microsoft dan olinib keshga yoziladi.
     *  lex.uz javob bermasa — shu boʻlak Microsoft ovozi bilan (u lex kaliti ostida saqlanmaydi). */
    static byte[] chunk(Context c, boolean useLex, String part, String lang, boolean male, float rate, boolean netOk) throws java.io.IOException {
        AzureTts.init(c);
        if (ovoza(c, lang)) {
            String ov = OvozaTts.voice(c);
            String k = TtsCache.key("ovz|" + ov + "|" + Math.round(rate * 100), part);
            byte[] hit = TtsCache.get(c, k); if (hit != null) return hit;
            // 11.17: model telefonga yuklangan boʻlsa — internetsiz, shu yerda sintez qilinadi
            if (LumoTts.ready(c)) {
                try {
                    float[] w = LumoTts.synth(c, part, ov, rate);
                    if (w != null && w.length > 0) { byte[] m = LumoTts.wav(w); TtsCache.put(c, k, m); return m; }
                } catch (Throwable e) { Log.w("LumoTts", "oflayn sintez boʻlmadi: " + e); }
            }
            if (!netOk) throw new java.io.IOException("keshda yoʻq");
            byte[] m = OvozaTts.synth(c, part, ov, rate, 30000); TtsCache.put(c, k, m); return m;
        }
        // 11.17: foydalanuvchi Ovoza ovozlarini tanlagan boʻlsa — ruscha va inglizcha ham shu yerdan
        if (("ru".equals(lang) || "en".equals(lang)) && "ovoza".equals(uzEngine(c)) && OvozaTts.avail()) {
            String k = TtsCache.key("ovz|" + lang + "|" + Math.round(rate * 100), part);
            byte[] hit = TtsCache.get(c, k); if (hit != null) return hit;
            if (netOk) {
                try { byte[] m = OvozaTts.synth(c, part, null, rate, 30000, lang); TtsCache.put(c, k, m); return m; }
                catch (java.io.IOException e) { Log.w("OvozaTts", lang + " boʻlmadi, Microsoft ovoziga oʻtamiz: " + e); }
            }
        }
        String voice = AzureTts.voice(lang, male);
        if (useLex) {
            String k = TtsCache.key("lex", part);
            byte[] hit = TtsCache.get(c, k); if (hit != null) return hit;
            if (!netOk) throw new java.io.IOException("keshda yoʻq");
            try { byte[] m = LexTts.synth(part, 25000); TtsCache.put(c, k, m); return m; }
            catch (java.io.IOException e) {
                String t = TtsText.forOnline(TtsText.normalize(part, lang), lang);
                return AzureTts.synth(t, voice, rate, 20000);
            }
        }
        String k = TtsCache.key("ms|" + voice + "|" + Math.round(rate * 100), part);
        byte[] hit = TtsCache.get(c, k); if (hit != null) return hit;
        if (!netOk) throw new java.io.IOException("keshda yoʻq");
        byte[] m = AzureTts.synth(part, voice, rate, 20000); TtsCache.put(c, k, m); return m;
    }

    static List<String> parts(Context c, String text, String lang) {
        if (lex(c, lang)) return LexTts.split(LexTts.prepare(text));
        return TtsText.split(TtsText.forOnline(TtsText.normalize(text, lang), lang));
    }

    /** Matnning barcha boʻlaklari keshda bormi (internetsiz shu ovoz bilan oʻqish mumkinmi). */
    static boolean cachedAll(Context c, String text, String lang, boolean male, float rate) {
        boolean useLex = lex(c, lang), useOvz = ovoza(c, lang);
        String voice = AzureTts.voice(lang, male), ov = OvozaTts.voice(c);
        List<String> ps = parts(c, text, lang); if (ps.isEmpty()) return false;
        for (String p : ps) {
            String k = useLex ? TtsCache.key("lex", p)
                    : useOvz ? TtsCache.key("ovz|" + ov + "|" + Math.round(rate * 100), p)
                    : TtsCache.key("ms|" + voice + "|" + Math.round(rate * 100), p);
            if (!TtsCache.has(c, k)) return false;
        }
        return true;
    }

    static boolean net(Context c) {
        try {
            android.net.ConnectivityManager cm = (android.net.ConnectivityManager) c.getSystemService(Context.CONNECTIVITY_SERVICE);
            android.net.Network n = cm.getActiveNetwork();
            android.net.NetworkCapabilities nc = n == null ? null : cm.getNetworkCapabilities(n);
            return nc != null && nc.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) && nc.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_VALIDATED);
        } catch (Throwable e) { return false; }
    }
    /** Onlayn ovoz ishlatiladimi: sozlamada «Onlayn» (odatiy) va internet bor. */
    static boolean use(Context c) { return !"offline".equals(mode(c)) && net(c); }
    /** 10.1.5: shu til uchun onlayn ovoz hozir mavjudmi (oʻzbekcha — lex.uz; ruscha/inglizcha — Azure tokeni berilsa). */
    static boolean use(Context c, String lang) { return use(c) && (lex(c, lang) || ovoza(c, lang) || AzureTts.avail()); }
    /** Server tomonidagi rad (kalit yoʻq / Premium emas / limit) — foydalanuvchiga «ulanib boʻlmadi» deb koʻrsatilmaydi. */
    static boolean quiet(String why) { return why != null && why.startsWith("token: ") && !why.equals("token: net") && !why.equals("token: bad"); }
    private static volatile long noteAt;
    /** «Onlayn ovozga ulanib boʻlmadi» xabari 5 daqiqada bir martadan koʻp chiqmaydi. */
    static boolean noteOk(String why) { if (quiet(why)) return false; long n = System.currentTimeMillis(); if (n - noteAt < 5 * 60000L) return false; noteAt = n; return true; }

    static synchronized void stop() {
        session++;
        final MediaPlayer p = player; player = null;
        if (p != null) UI.post(new Runnable() { public void run() { try { p.stop(); } catch (Throwable ignored) {} try { p.release(); } catch (Throwable ignored) {} } });
    }

    static void speak(final Context ctx, String text, final String lang, final boolean male, final float rate, final Listener l) { speak(ctx, text, lang, male, rate, true, l); }

    static void speak(final Context ctx, String text, final String lang, final boolean male, final float rate, final boolean netOk, final Listener l) {
        stop();
        final int my = ++session;
        final boolean useLex = lex(ctx, lang);
        final List<String> parts = parts(ctx, text, lang);
        if (parts.isEmpty()) { l.done(); return; }
        final String voice = AzureTts.voice(lang, male);
        final Future<?>[] pre = new Future<?>[1];
        final byte[][] cache = new byte[parts.size()][];
        final Runnable[] playIdx = new Runnable[1];
        final int[] idx = {0};
        final boolean[] started = {false};
        final Runnable fetchNext = new Runnable() { public void run() {
            final int n = idx[0] + 1;
            if (n < parts.size() && cache[n] == null) pre[0] = NET.submit(new Runnable() { public void run() {
                for (int a = 0; a < 2 && session == my && cache[n] == null; a++) { try { cache[n] = chunk(ctx, useLex, parts.get(n), lang, male, rate, netOk); } catch (Throwable ignored) {} }
            } });
        } };
        playIdx[0] = new Runnable() { public void run() {
            if (session != my) return;
            final int i = idx[0];
            if (i >= parts.size()) { finish(my, l); return; }
            NET.submit(new Runnable() { public void run() {
                byte[] mp3 = cache[i];
                try { if (pre[0] != null && mp3 == null) pre[0].get(); } catch (Throwable ignored) {}
                mp3 = cache[i];
                for (int a = 0; a < 2 && mp3 == null && session == my; a++) { try { mp3 = chunk(ctx, useLex, parts.get(i), lang, male, rate, netOk); } catch (Throwable e) { if (a == 1 && i == 0 && session == my) { l.fallback(String.valueOf(e.getMessage())); return; } } }
                if (session != my) return;
                if (mp3 == null) { idx[0]++; UI.post(playIdx[0]); return; } // oʻrtadagi boʻlak olinmadi — keyingisiga oʻtamiz
                cache[i] = null;
                final File f = new File(ctx.getCacheDir(), "otts_" + (i & 1) + ".mp3");
                try (FileOutputStream o = new FileOutputStream(f)) { o.write(mp3); } catch (Throwable e) { idx[0]++; UI.post(playIdx[0]); return; }
                UI.post(new Runnable() { public void run() {
                    if (session != my) return;
                    try {
                        MediaPlayer old = player; player = null;
                        if (old != null) try { old.release(); } catch (Throwable ignored) {}
                        final MediaPlayer mp = new MediaPlayer();
                        mp.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build());
                        mp.setDataSource(f.getAbsolutePath());
                        mp.setOnCompletionListener(new MediaPlayer.OnCompletionListener() { public void onCompletion(MediaPlayer m) { idx[0]++; playIdx[0].run(); } });
                        mp.setOnErrorListener(new MediaPlayer.OnErrorListener() { public boolean onError(MediaPlayer m, int w, int x) { idx[0]++; playIdx[0].run(); return true; } });
                        mp.prepare();
                        if (useLex && Math.abs(rate - 1f) > 0.02f) { try { mp.setPlaybackParams(mp.getPlaybackParams().setSpeed(Math.max(0.5f, Math.min(2f, rate)))); } catch (Throwable ignored) {} }
                        mp.start(); player = mp;
                        if (!started[0]) { started[0] = true; l.start(); }
                        fetchNext.run();
                    } catch (Throwable e) { idx[0]++; playIdx[0].run(); }
                } });
            } });
        } };
        UI.post(playIdx[0]);
    }

    private static void finish(int my, Listener l) {
        if (session != my) return;
        MediaPlayer p = player; player = null;
        if (p != null) try { p.release(); } catch (Throwable ignored) {}
        l.done();
    }
}
