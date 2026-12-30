package uz.ovozxat;

import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.provider.OpenableColumns;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.*;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Documents -> text (DOCX, DOC, TXT, MD; PDF bytes go to pdf.js in the WebView) and text -> MP3 via the device TTS,
 *  stored in the audio library with sentence-level timings for the synced transcript. */
final class DocAudio {
    interface Cb { void progress(int i, int n); void done(String id); void error(String msg); }

    static String name(Context c, Uri u) {
        try (Cursor q = c.getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (q != null && q.moveToFirst()) { String n = q.getString(0); if (n != null) return n; }
        } catch (Throwable ignored) {}
        String p = u.getLastPathSegment(); return p == null ? "hujjat" : p;
    }
    static byte[] read(Context c, Uri u, int max) throws IOException {
        try (InputStream in = c.getContentResolver().openInputStream(u)) {
            if (in == null) throw new IOException("open");
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n;
            while ((n = in.read(buf)) > 0) { b.write(buf, 0, n); if (b.size() > max) throw new IOException("Fayl juda katta"); }
            return b.toByteArray();
        }
    }
    static boolean isPdf(String name, byte[] d) { return d.length > 4 && d[0] == '%' && d[1] == 'P' && d[2] == 'D' && d[3] == 'F' || name.toLowerCase(Locale.ROOT).endsWith(".pdf"); }

    /** Plain text from DOCX / DOC / TXT / MD bytes. */
    static String text(String name, byte[] d) throws IOException {
        String n = name.toLowerCase(Locale.ROOT);
        if (d.length > 2 && d[0] == 'P' && d[1] == 'K') return docx(d);
        if (n.endsWith(".doc") || (d.length > 4 && (d[0] & 0xff) == 0xD0 && (d[1] & 0xff) == 0xCF)) return doc(d);
        String s = new String(d, StandardCharsets.UTF_8);
        if (s.length() > 0 && s.charAt(0) == '\uFEFF') s = s.substring(1);
        int bad = 0; for (int i = 0; i < Math.min(s.length(), 4000); i++) if (s.charAt(i) == '\uFFFD') bad++;
        if (bad > 20) s = new String(d, Charset.forName("windows-1251"));
        return s;
    }
    static String docx(byte[] d) throws IOException {
        try (ZipInputStream z = new ZipInputStream(new ByteArrayInputStream(d))) {
            ZipEntry e;
            while ((e = z.getNextEntry()) != null) {
                if (!"word/document.xml".equals(e.getName())) continue;
                ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n;
                while ((n = z.read(buf)) > 0) b.write(buf, 0, n);
                String x = new String(b.toByteArray(), StandardCharsets.UTF_8);
                x = x.replaceAll("<w:tab/>", "\t").replaceAll("<w:br[^>]*/>", "\n").replaceAll("</w:p>", "\n");
                x = x.replaceAll("<[^>]+>", "");
                x = x.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", "\"").replace("&apos;", "'").replace("&amp;", "&");
                return x.replaceAll("[ \t]+\n", "\n").replaceAll("\n{3,}", "\n\n").trim();
            }
        }
        throw new IOException("DOCX ichida matn topilmadi");
    }
    /** Legacy .doc: best-effort extraction of readable text runs (UTF-16LE or single-byte). */
    static String doc(byte[] d) {
        String a = runs(new String(d, StandardCharsets.UTF_16LE)), b = runs(new String(d, Charset.forName("windows-1251")));
        return letters(a) >= letters(b) ? a : b;
    }
    private static String runs(String s) {
        StringBuilder out = new StringBuilder(), cur = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            boolean ok = Character.isLetterOrDigit(c) || " .,;:!?-–—()«»\"'’ʻʼ%/\t".indexOf(c) >= 0;
            if (ok) cur.append(c);
            else { if (c == '\r' || c == '\n') cur.append('\n'); if (cur.length() >= 24 && letters(cur) * 2 > cur.length()) out.append(cur.toString().trim()).append('\n'); if (!(c == '\r' || c == '\n')) cur.setLength(0); }
        }
        if (cur.length() >= 24) out.append(cur);
        return out.toString().trim();
    }
    private static int letters(CharSequence s) { int k = 0; for (int i = 0; i < s.length(); i++) if (Character.isLetter(s.charAt(i))) k++; return k; }

    /* ---------------- TTS -> MP3 ---------------- */
    private static volatile boolean cancel, keep;
    static void cancel() { keep = false; cancel = true; }
    /** Toʻxtatib, shu paytgacha tayyor boʻlgan qismni saqlash */
    static void stopKeep() { keep = true; cancel = true; }
    private static String ttl(String t) { return cancel && keep ? t + " (qisman)" : t; }

    static void synth(final Context ctx, final String title, final String lang, final JSONArray parts, final float rate, final Cb cb) {
        cancel = false; keep = false;
        new Thread(new Runnable() { public void run() {
            final CountDownLatch init = new CountDownLatch(1);
            final int[] st = {TextToSpeech.ERROR};
            final TextToSpeech[] h = new TextToSpeech[1];
            final boolean useUz = "uz".equals(lang) && UzTts.ready(ctx);
            if (!useUz) new android.os.Handler(android.os.Looper.getMainLooper()).post(new Runnable() { public void run() {
                try { h[0] = new TextToSpeech(ctx.getApplicationContext(), new TextToSpeech.OnInitListener() { public void onInit(int s) { st[0] = s; init.countDown(); } }); }
                catch (Throwable e) { init.countDown(); }
            } });
            TextToSpeech t = null;
            File tmp = new File(ctx.getCacheDir(), "syn.wav");
            String id = AudioLib.newId("doc");
            File part = new File(AudioLib.dir(ctx), id + ".mp3.part");
            Mp3Enc enc = null; OutputStream out = null;
            try {
                if (OnlineTts.use(ctx, lang)) {
                    try { synthOnline(ctx, title, lang, id, part, parts, rate, cb); return; }
                    catch (OnlineFail f) { part.delete(); /* internet uzildi — oflayn ovoz bilan qaytadan */ }
                }
                if (useUz) { synthUz(ctx, title, id, part, parts, rate, cb); return; }
                if (!init.await(20, TimeUnit.SECONDS) || st[0] != TextToSpeech.SUCCESS || h[0] == null) throw new IOException("Telefonning ovoz sintezatori ishga tushmadi (Sozlamalar → Matnni nutqqa aylantirish)");
                t = h[0];
                Locale loc = "ru".equals(lang) ? new Locale("ru", "RU") : "uz".equals(lang) ? new Locale("uz", "UZ") : Locale.US;
                int lr = t.setLanguage(loc);
                if (lr == TextToSpeech.LANG_MISSING_DATA || lr == TextToSpeech.LANG_NOT_SUPPORTED)
                    throw new IOException("uz".equals(lang) ? "Telefonda oʻzbekcha ovoz yoʻq. Sozlamalar → «Oʻzbekcha ovoz (oflayn)» modelini yuklab oling (114 MB, bir marta)." : ("uz".equals(lang) ? "Oʻzbek" : "ru".equals(lang) ? "Rus" : "Ingliz") + " tili ovozi telefonda oʻrnatilmagan (Sozlamalar → «Преобразование текста в речь»)");
                t.setSpeechRate(rate);
                final CountDownLatch[] done = new CountDownLatch[1];
                final boolean[] ok = new boolean[1];
                t.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                    public void onStart(String u) {}
                    public void onDone(String u) { ok[0] = true; done[0].countDown(); }
                    public void onError(String u) { ok[0] = false; done[0].countDown(); }
                    public void onError(String u, int code) { ok[0] = false; done[0].countDown(); }
                });
                JSONArray segs = new JSONArray(); StringBuilder all = new StringBuilder();
                long ms = 0; int encRate = 0; int n = parts.length(); int fails = 0;
                out = new BufferedOutputStream(new FileOutputStream(part));
                for (int i = 0; i < n && !cancel; i++) {
                    String s = parts.optString(i, "").trim(); if (s.isEmpty()) continue;
                    done[0] = new CountDownLatch(1); ok[0] = false;
                    Bundle p = new Bundle();
                    if (t.synthesizeToFile(TtsText.normalize(s, lang), p, tmp, "u" + i) != TextToSpeech.SUCCESS) { fails++; continue; }
                    if (!done[0].await(Math.max(30, s.length() / 4), TimeUnit.SECONDS) || !ok[0]) { fails++; continue; }
                    Wav w = Wav.read(tmp); if (w == null || w.pcm.length == 0) continue;
                    if (enc == null) { encRate = w.rate; enc = new Mp3Enc(out, encRate, 64); }
                    byte[] pcm = w.rate == encRate ? w.pcm : Wav.resample(w.pcm, w.rate, encRate);
                    enc.write(pcm, 0, pcm.length);
                    long len = pcm.length * 1000L / (2L * encRate);
                    segs.put(new JSONObject().put("t0", ms).put("t1", ms + len).put("text", s));
                    ms += len;
                    int gms = UzNorm.pause(300); byte[] gap = new byte[(encRate * 2 * gms / 1000) & ~1]; enc.write(gap, 0, gap.length); ms += gms;
                    if (all.length() > 0) all.append(' '); all.append(s);
                    cb.progress(i + 1, n);
                }
                if (cancel && !keep) throw new IOException("Bekor qilindi");
                if (enc == null) throw new IOException(cancel ? "Bekor qilindi" : "Audio hosil boʻlmadi" + (fails > 0 ? " (sintezator " + fails + " ta gapni rad etdi)" : ""));
                enc.close(); enc = null; out = null;
                if (!part.renameTo(AudioLib.mp3(ctx, id))) throw new IOException("Faylni saqlab boʻlmadi");
                JSONObject o = new JSONObject().put("id", id).put("title", ttl(title)).put("src", "doc").put("lang", lang)
                    .put("created", System.currentTimeMillis()).put("dur", ms).put("text", all.toString()).put("segments", segs);
                AudioLib.writeText(AudioLib.meta(ctx, id), o.toString());
                cb.done(id);
            } catch (Throwable e) {
                try { if (enc != null) enc.close(); else if (out != null) out.close(); } catch (Throwable ignored) {}
                part.delete();
                cb.error(e.getMessage() == null ? e.toString() : e.getMessage());
            } finally {
                tmp.delete();
                try { if (t != null) t.shutdown(); else if (h[0] != null) h[0].shutdown(); } catch (Throwable ignored) {}
            }
        } }, "docaudio").start();
    }

    static final class OnlineFail extends Exception { OnlineFail(String m) { super(m); } }

    /** Hujjat → MP3 onlayn neyron ovoz bilan (MP3 boʻlaklari bevosita ulanadi, qayta kodlashsiz). */
    private static void synthOnline(Context ctx, String title, String lang, String id, File part, JSONArray parts, float rate, Cb cb) throws Exception {
        boolean useLex = OnlineTts.lex(ctx, lang);
        AzureTts.init(ctx);
        String voice = useLex ? "lex.uz" : AzureTts.voice(lang, OnlineTts.male(ctx));
        try (OutputStream out = new BufferedOutputStream(new FileOutputStream(part))) {
            JSONArray segs = new JSONArray(); StringBuilder all = new StringBuilder(); long ms = 0; int n = parts.length(); int done = 0;
            for (int i = 0; i < n && !cancel; i++) {
                String s = parts.optString(i, "").trim(); if (s.isEmpty()) continue;
                long t0 = ms;
                List<String> chunks = useLex ? LexTts.split(LexTts.prepare(s)) : TtsText.split(TtsText.forOnline(TtsText.normalize(s, lang), lang), 3);
                for (String c : chunks) {
                    if (cancel) break;
                    byte[] mp3 = null; Exception last = null;
                    for (int a = 0; a < 3 && mp3 == null; a++) { try { mp3 = useLex ? LexTts.clean(LexTts.synth(c, 30000)) : AzureTts.synth(c, voice, rate, 25000); } catch (Exception e) { last = e; Thread.sleep(600L * (a + 1)); } }
                    if (mp3 == null) { if (done == 0) throw new OnlineFail(String.valueOf(last)); throw new IOException("Internet uzildi — hujjatning " + (i + 1) + "-qismida toʻxtadi. Qayta urinib koʻring yoki sozlamada «Oflayn» ovozni tanlang."); }
                    out.write(mp3); ms += AzureTts.mp3Ms(mp3); done++;
                }
                segs.put(new JSONObject().put("t0", t0).put("t1", ms).put("text", s));
                if (all.length() > 0) all.append(' '); all.append(s);
                cb.progress(i + 1, n);
            }
            if (cancel && (!keep || done == 0)) throw new IOException("Bekor qilindi");
            out.close();
            if (!part.renameTo(AudioLib.mp3(ctx, id))) throw new IOException("Faylni saqlab boʻlmadi");
            AudioLib.writeText(AudioLib.meta(ctx, id), new JSONObject().put("id", id).put("title", ttl(title)).put("src", "doc").put("lang", lang)
                .put("created", System.currentTimeMillis()).put("dur", ms).put("text", all.toString()).put("segments", segs).put("voice", voice).toString());
            cb.done(id);
        }
    }

    /** Uzbek document → MP3 with the offline MMS voice (no phone voice needed). */
    private static void synthUz(Context ctx, String title, String id, File part, JSONArray parts, float rate, Cb cb) throws Exception {
        Mp3Enc enc = null; OutputStream out = null;
        try {
            out = new BufferedOutputStream(new FileOutputStream(part));
            final int sr = UzTts.outRate(ctx, true);
            enc = new Mp3Enc(out, sr, 64);
            JSONArray segs = new JSONArray(); StringBuilder all = new StringBuilder(); long ms = 0; int n = parts.length();
            int fails = 0;
            for (int i = 0; i < n && !cancel; i++) {
                String s = parts.optString(i, "").trim(); if (s.isEmpty()) continue;
                long t0 = ms;
                for (Object[] cl : UzTts.clauses(s)) {
                    if (cancel) break;
                    /* 30.12.2026 — bitta boʻlak butun hujjatni yoʻqqa chiqarmasin.
                       UzTts.pcm() lugʻatda belgisi yoʻq boʻlakda (faqat tinish
                       belgisi, chiziq yoki emoji) xato berishi mumkin; avval shu
                       xato butun audiokitobni bekor qilardi. Telefon ovozi
                       yoʻlida (yuqorida) allaqachon «fails++; continue» bor —
                       oflayn oʻzbek ovozi endi xuddi shunday ishlaydi. */
                    try {
                        byte[] pcm = UzTts.pcm(ctx, (String) cl[0], true, rate); enc.write(pcm, 0, pcm.length); ms += pcm.length * 1000L / (2L * sr);
                        byte[] z = UzTts.silence(Math.round((Integer) cl[1] / Math.max(0.5f, rate)), sr); enc.write(z, 0, z.length); ms += z.length * 1000L / (2L * sr);
                    } catch (Throwable th) { fails++; }
                }
                /* hech narsa yozilmagan gap uchun segment qoʻshilmaydi:
                   t0 == t1 boʻlgan segment ijroda notoʻgʻri matnni belgilardi */
                if (ms > t0) {
                    segs.put(new JSONObject().put("t0", t0).put("t1", ms).put("text", s));
                    if (all.length() > 0) all.append(' '); all.append(s);
                }
                cb.progress(i + 1, n);
            }
            if (cancel && (!keep || ms == 0)) throw new IOException("Bekor qilindi");
            if (ms == 0) throw new IOException(fails > 0
                ? "Hujjatdan ovoz yasab boʻlmadi — matnda oʻqiladigan soʻz topilmadi"
                : "Hujjatda oʻqiladigan matn yoʻq");
            enc.close(); enc = null; out = null;
            if (!part.renameTo(AudioLib.mp3(ctx, id))) throw new IOException("Faylni saqlab boʻlmadi");
            AudioLib.writeText(AudioLib.meta(ctx, id), new JSONObject().put("id", id).put("title", ttl(title)).put("src", "doc").put("lang", "uz")
                .put("created", System.currentTimeMillis()).put("dur", ms).put("text", all.toString()).put("segments", segs).toString());
            cb.done(id);
        } finally { try { if (enc != null) enc.close(); else if (out != null) out.close(); } catch (Throwable ignored) {} }
    }

    /** Minimal WAV reader (PCM 16-bit; stereo is down-mixed to mono). */
    static final class Wav {
        int rate; byte[] pcm;
        static Wav read(File f) throws IOException {
            byte[] d; try (InputStream in = new FileInputStream(f)) { ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n; while ((n = in.read(buf)) > 0) b.write(buf, 0, n); d = b.toByteArray(); }
            if (d.length < 44 || d[0] != 'R' || d[1] != 'I') return null;
            int p = 12, ch = 1, bits = 16; Wav w = new Wav();
            while (p + 8 <= d.length) {
                String id = new String(d, p, 4, StandardCharsets.US_ASCII); int sz = le32(d, p + 4); int b0 = p + 8;
                if (id.equals("fmt ")) { ch = le16(d, b0 + 2); w.rate = le32(d, b0 + 4); bits = le16(d, b0 + 14); }
                else if (id.equals("data")) { int len = Math.min(sz < 0 ? d.length - b0 : sz, d.length - b0); byte[] pc = new byte[len]; System.arraycopy(d, b0, pc, 0, len);
                    if (bits != 16) return null; w.pcm = ch == 2 ? mono(pc) : pc; return w; }
                p = b0 + sz + (sz & 1);
            }
            return null;
        }
        static int le16(byte[] d, int i) { return (d[i] & 0xff) | ((d[i + 1] & 0xff) << 8); }
        static int le32(byte[] d, int i) { return le16(d, i) | (le16(d, i + 2) << 16); }
        static byte[] mono(byte[] s) { byte[] o = new byte[s.length / 2 & ~1]; for (int i = 0, j = 0; j + 1 < o.length; i += 4, j += 2) { int a = (short) ((s[i] & 0xff) | (s[i + 1] << 8)), b = (short) ((s[i + 2] & 0xff) | (s[i + 3] << 8)); int m = (a + b) / 2; o[j] = (byte) m; o[j + 1] = (byte) (m >> 8); } return o; }
        static byte[] resample(byte[] s, int from, int to) {
            int n = s.length / 2, m = (int) ((long) n * to / from); byte[] o = new byte[m * 2];
            for (int j = 0; j < m; j++) { double x = (double) j * from / to; int i = (int) x; double f = x - i;
                int a = (short) ((s[2 * i] & 0xff) | (s[2 * i + 1] << 8)), b = i + 1 < n ? (short) ((s[2 * i + 2] & 0xff) | (s[2 * i + 3] << 8)) : a;
                int v = (int) Math.round(a + (b - a) * f); o[2 * j] = (byte) v; o[2 * j + 1] = (byte) (v >> 8); }
            return o;
        }
    }
}
