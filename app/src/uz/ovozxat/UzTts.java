package uz.ovozxat;

import java.io.File;
import java.io.IOException;
import java.io.OutputStream;
import java.io.InputStream;
import java.io.FileOutputStream;
import java.io.FileInputStream;
import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;
import android.content.Context;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.LongBuffer;
import java.util.*;

/** Offline Uzbek speech (Meta MMS-TTS, VITS, Uzbek Cyrillic; CC-BY-NC 4.0) via ONNX Runtime.
 *  Works without any Uzbek voice installed on the phone. Latin Uzbek is transliterated to Cyrillic. */
final class UzTts {
    interface Progress { void on(int pct); }
    static final String URL_MODEL = "https://huggingface.co/davron112/mms-tts-uzb-cyrl-onnx/resolve/main/onnx/model.onnx";
    static final long SIZE = 114291987L;
    static final int SR = 16000;       // MMS va v1/v2 modellari
    private static int rateHq = 16000, rateFast = 16000, rateMono = 16000;
    private static final Map<Character, Integer> V = new HashMap<>();
    static {
        String[] kv = {" 44","0 36","1 37","2 38","3 42","4 39","5 43","6 40","а 1","б 9","в 24","г 8","д 6","е 19","ж 30","з 16","и 2","й 20","к 15","л 4","м 11","н 3","о 7","п 28","р 5","с 13","т 12","у 10","ф 31","х 23","ч 22","ш 18","ъ 35","ь 41","э 25","ю 34","я 27","ё 26","ў 17","ғ 29","қ 14","ҳ 21","– 32","— 33"};
        for (String s : kv) { int sp = s.lastIndexOf(' '); V.put(s.charAt(0), Integer.parseInt(s.substring(sp + 1))); }
    }
    private static OrtEnvironment env;
    private static OrtSession sess;
    private static volatile boolean stop;
    private static Thread player;

    /** Ilova ichidagi «Ovozxat UZ v2» modeli (lex.uz ovozi yozuvlarida oʻqitilgan; ogʻirliklari fp16): ikki qism —
     *  uz_text.onnx (matn → latent) va dekoder: uz_dec_hq.onnx (yuqori sifat) yoki uz_dec_fast.onnx (≈3× tez, distillyatsiya).
     *  11.12 (21.11.2026): uz_dec_hq.onnx — Ovoza dekoderi 148000 EMA (g_ema_148000.pt, 24 kHz, hop 384, fp32, 57,4 MB);
     *  manba ONNX SHA-256 8ca4c362…c856, chiqishi [b,s] ga keltirilgan va sample_rate=24000 metamaʼlumoti qoʻshilgan.
     *  Birinchi ishlatilganda assets'dan files/models ga bir marta koʻchiriladi (ONNX Runtime fayl yoʻli bilan ochadi). */
    static final String A_TEXT = "uz_text.onnx", A_HQ = "uz_dec_hq.onnx", A_FAST = "uz_dec_fast.onnx";
    private static Boolean hasBundled;
    /** 11.8: model APK assets'da yoki Play'dan yuklangan «voicepack» paketida (fast-follow). */
    private static InputStream openModel(Context c, String name) throws IOException {
        try { return c.getAssets().open(name); }
        catch (IOException e) { InputStream p = Pad.open(c, "voicepack", name); if (p == null) throw e; return p; }
    }
    private static boolean asset(Context c, String name) { try (InputStream in = openModel(c, name)) { return true; } catch (Throwable e) { return false; } }
    /** Model ilova ichida (assets) yoki foydalanuvchi fayldan oʻrnatgan (lite APK). */
    static boolean bundled(Context c) {
        if (hasBundled == null || !hasBundled) hasBundled = asset(c, A_TEXT) || (imported(c, A_TEXT) && (imported(c, A_HQ) || imported(c, A_FAST)));
        return hasBundled;
    }
    static boolean imported(Context c, String name) { File f = bundledFile(c, name); return f.exists() && f.length() > 1000000 && new File(f.getPath() + ".imp").exists(); }
    static void invalidate() { hasBundled = null; }
    static File bundledFile(Context c, String name) { return new File(new File(c.getFilesDir(), "models"), name); }
    private static synchronized File ensureBundled(Context c, String name) throws IOException {
        File f = bundledFile(c, name), mark = new File(f.getPath() + ".ok");
        if (!asset(c, name)) {
            if (imported(c, name)) return f;
            if (A_FAST.equals(name) && imported(c, A_HQ)) return bundledFile(c, A_HQ);
            if (A_HQ.equals(name) && imported(c, A_FAST)) return bundledFile(c, A_FAST);
            throw new IOException("Model fayli topilmadi: " + name);
        }
        long ver = 0; try { ver = c.getPackageManager().getPackageInfo(c.getPackageName(), 0).lastUpdateTime; } catch (Throwable ignored) {}
        if (f.exists() && mark.exists()) { try (InputStream in = new FileInputStream(mark)) { byte[] b = new byte[32]; int n = in.read(b); if (n > 0 && new String(b, 0, n).trim().equals(String.valueOf(ver))) return f; } catch (Throwable ignored) {} }
        f.getParentFile().mkdirs(); File tmp = new File(f.getPath() + ".tmp");
        try (InputStream in = openModel(c, name); OutputStream out = new FileOutputStream(tmp)) { byte[] b = new byte[1 << 16]; int n; while ((n = in.read(b)) > 0) out.write(b, 0, n); }
        if (!tmp.renameTo(f)) throw new IOException("model copy");
        new File(f.getPath() + ".ort.opt").delete();
        try (OutputStream o = new FileOutputStream(mark)) { o.write(String.valueOf(ver).getBytes()); }
        // eski v1 fayli joy egallamasin
        try { new File(f.getParentFile(), "uzlex.onnx").delete(); new File(f.getParentFile(), "uzlex.onnx.ok").delete(); new File(f.getParentFile(), "uzlex.onnx.ort.opt").delete(); } catch (Throwable ignored) {}
        return f;
    }
    /** Oflayn oʻzbekcha ovoz: «lex» — ilova ichidagi «Ovozxat UZ» (odatiy), «mms» — yuklab olinadigan MMS. */
    static String offlineModel(Context c) { return c.getSharedPreferences("tts", 0).getString("uzOffline", "lex"); }
    static synchronized void setOfflineModel(Context c, String v) {
        c.getSharedPreferences("tts", 0).edit().putString("uzOffline", "mms".equals(v) || isVoice(v) ? v : "lex").apply(); reset();
    }
    /* ---------- 10.3: «Yangi ovoz (sinov)» — Ovoza oʻz bazaviy modeli (MMS siz, noldan oʻqitilgan; tijorat ruxsatli).
       Bitta ONNX (input_ids, attention_mask → waveform, 16 kHz), serverdan yuklab olinadi; roʻyxat va SHA-256 — Models («uz_base»). */
    /* 10.3: yuklab olinadigan bitta-ONNX ovozlar (input_ids, attention_mask → waveform, 16 kHz):
       «base» — Ovoza bazaviy modeli (sinov); «fem» — Ovoza ayol ovozi; «male» — Ovoza erkak ovozi (tijorat ruxsatli).
       Roʻyxat, URL va SHA-256 — Models (uz_base / uz_fem / uz_male). */
    static boolean isVoice(String v) { return "base".equals(v) || "fem".equals(v) || "male".equals(v); }
    static String voiceKey(String v) { return "fem".equals(v) ? "uz_fem" : "male".equals(v) ? "uz_male" : "uz_base"; }
    static File voiceFile(Context c, String v) { return new File(new File(c.getFilesDir(), "models"), "fem".equals(v) ? "uzfem.onnx" : "male".equals(v) ? "uzmale.onnx" : "uzbase.onnx"); }
    static boolean voiceReady(Context c, String v) {
        if (!isVoice(v)) return false;
        File f = voiceFile(c, v); if (!f.exists()) return false;
        Models.Entry e = Models.get(c, voiceKey(v)); return e == null || e.size <= 0 || f.length() == e.size;
    }
    static void voiceDelete(Context c, String v) { if (!isVoice(v)) return; synchronized (UzTts.class) { reset(); } File f = voiceFile(c, v); f.delete(); new File(f.getPath() + ".ort.opt").delete(); }
    static void voiceDownload(Context c, String v, Progress p) throws IOException {
        if (!isVoice(v)) throw new IOException("Nomaʼlum ovoz");
        Models.refresh(c);
        String key = voiceKey(v); Models.Entry e = Models.get(c, key);
        if (e == null) throw new IOException("Model roʻyxatda yoʻq");
        File f = voiceFile(c, v), part = new File(f.getPath() + ".part"); f.getParentFile().mkdirs();
        HttpURLConnection h = (HttpURLConnection) new URL(e.url).openConnection();
        h.setInstanceFollowRedirects(true); h.setConnectTimeout(20000); h.setReadTimeout(60000);
        try (InputStream in = new BufferedInputStream(h.getInputStream()); OutputStream out = new BufferedOutputStream(new FileOutputStream(part))) {
            byte[] b = new byte[65536]; long got = 0; int n, lastPct = -1; long tot = e.size > 0 ? e.size : Math.max(1, h.getContentLengthLong());
            while ((n = in.read(b)) > 0) { out.write(b, 0, n); got += n; int pct = (int) (got * 100 / tot); if (pct != lastPct) { lastPct = pct; p.on(Math.min(99, pct)); } }
        } finally { h.disconnect(); }
        if (e.size > 0 && part.length() != e.size) { part.delete(); throw new IOException("Fayl toʻliq yuklanmadi"); }
        Models.check(c, key, part);
        synchronized (UzTts.class) { reset(); f.delete(); new File(f.getPath() + ".ort.opt").delete(); if (!part.renameTo(f)) throw new IOException("Saqlab boʻlmadi"); }
        p.on(100);
    }
    static File baseFile(Context c) { return voiceFile(c, "base"); }
    static boolean baseReady(Context c) { return voiceReady(c, "base"); }
    static void baseDelete(Context c) { voiceDelete(c, "base"); }
    static void baseDownload(Context c, Progress p) throws IOException { voiceDownload(c, "base", p); }
    /** Tanlangan yuklab olinadigan ovoz tayyor boʻlsa — uning nomi, aks holda null. */
    static String activeVoice(Context c) { String m = offlineModel(c); return isVoice(m) && voiceReady(c, m) ? m : null; }
    /** Dekoder: «auto» (odatiy) — jonli oʻqishda yuqori sifat (sintez ijrodan oldinda ketadi), MP3 ga aylantirishda tezkor;
     *  «hq» — har doim yuqori sifat; «fast» — har doim tezkor (≈3× tez). */
    static String quality(Context c) { return c.getSharedPreferences("tts", 0).getString("uzQ", "hq"); }
    static synchronized void setQuality(Context c, String v) { c.getSharedPreferences("tts", 0).edit().putString("uzQ", "hq".equals(v) || "fast".equals(v) ? v : "auto").apply(); reset(); }
    private static synchronized void reset() {
        try { if (sess != null) sess.close(); } catch (Throwable ignored) {} sess = null;
        try { if (decHq != null) decHq.close(); } catch (Throwable ignored) {} decHq = null;
        try { if (decFast != null) decFast.close(); } catch (Throwable ignored) {} decFast = null;
        mono = false;
    }
    static boolean mmsReady(Context c) { File f = file(c); return f.exists() && f.length() == SIZE; }
    static File file(Context c) { return new File(new File(c.getFilesDir(), "models"), "uztts.onnx"); }
    static boolean ready(Context c) { if (bundled(c)) return true; if (activeVoice(c) != null) return true; File f = file(c); return f.exists() && f.length() == SIZE; }
    static void delete(Context c) { synchronized (UzTts.class) { reset(); } file(c).delete(); }

    private static OrtSession decHq, decFast;
    private static boolean mono;        // true — bitta (MMS) model, dekoder alohida emas
    private static synchronized OrtSession dec(Context c, boolean batch) throws Exception {
        String q = quality(c); boolean fast = ("fast".equals(q) || ("auto".equals(q) && batch)) && (asset(c, A_FAST) || imported(c, A_FAST));
        if (fast) { if (decFast == null) { File d = ensureBundled(c, A_FAST); decFast = env.createSession(d.getAbsolutePath(), opts(d)); rateFast = srOf(decFast); } return decFast; }
        if (decHq == null) { File d = ensureBundled(c, A_HQ); decHq = env.createSession(d.getAbsolutePath(), opts(d)); rateHq = srOf(decHq); }
        return decHq;
    }
    /** Dekoder chiqish chastotasi ONNX metamaʼlumotidan («sample_rate»; 24 kHz modeli), boʻlmasa 16 kHz. */
    private static int srOf(OrtSession s) {
        try { String v = s.getMetadata().getCustomMetadata().get("sample_rate"); if (v != null) return Integer.parseInt(v.trim()); } catch (Throwable ignored) {}
        return SR;
    }
    /** Jonli (batch=false) yoki MP3 (batch=true) uchun chiqish chastotasi; kerak boʻlsa modellarni yuklaydi. */
    static synchronized int outRate(Context c, boolean batch) {
        try { session(c); if (mono) return rateMono; OrtSession d = dec(c, batch); return d == decFast ? rateFast : rateHq; } catch (Throwable e) { return SR; }
    }
    private static OrtSession.SessionOptions opts(File model) throws Exception {
        OrtSession.SessionOptions o = new OrtSession.SessionOptions();
        int cores = Runtime.getRuntime().availableProcessors();
        o.setIntraOpNumThreads(Math.max(2, Math.min(4, cores >= 8 ? 4 : cores / 2)));
        try { o.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.ALL_OPT); } catch (Throwable ignored) {}
        try { o.addConfigEntry("session.intra_op.allow_spinning", "1"); } catch (Throwable ignored) {}
        try { o.setOptimizedModelFilePath(new File(model.getPath() + ".ort.opt").getAbsolutePath()); } catch (Throwable ignored) {}
        return o;
    }
    private static synchronized OrtSession session(Context c) throws Exception {
        if (!UzNorm.userLoaded) UzNorm.setUser(c.getSharedPreferences("tts", 0).getString("uzLex", ""));
        if (sess != null) return sess;
        if (!ready(c)) throw new IOException("Oʻzbekcha ovoz modeli yuklab olinmagan");
        env = OrtEnvironment.getEnvironment();
        String av = activeVoice(c); if (av != null) { File bf = voiceFile(c, av); sess = env.createSession(bf.getAbsolutePath(), opts(bf)); mono = true; rateMono = srOf(sess); return sess; }
        File mms = file(c); boolean useMms = "mms".equals(offlineModel(c)) && mms.exists() && mms.length() == SIZE;
        if (useMms || !bundled(c)) { sess = env.createSession(mms.getAbsolutePath(), opts(mms)); mono = true; rateMono = srOf(sess); return sess; }
        File t = ensureBundled(c, A_TEXT);
        sess = env.createSession(t.getAbsolutePath(), opts(t)); mono = false;
        return sess;
    }

    /* ---------- matn: UzNorm (raqam, sana, qisqartma, lotin → kirill, pauzalar) ---------- */
    static String num(long n) { return UzNorm.num(n); }
    static String toCyr(String s) { return UzNorm.toCyr(s); }
    /** Text → speakable clauses; each item: [text, pauseMs]. */
    static List<Object[]> clauses(String text) { return UzNorm.clauses(text); }
    /** One clause → 16-bit PCM (16 kHz mono). */
    static byte[] pcm(Context c, String clause) throws Exception { return pcm(c, clause, false, 1f); }
    static byte[] pcm(Context c, String clause, boolean batch) throws Exception { return pcm(c, clause, batch, 1f); }
    /** Model tezlikni oʻzi boshqaradimi («speed» kirishi) — unda ovoz choʻzilmaydi/siqilmaydi, tabiiy tez yoki sekin aytiladi. */
    static synchronized boolean nativeSpeed(Context c) { try { return session(c).getInputNames().contains("speed"); } catch (Throwable e) { return false; } }
    /** batch=true — hujjatni MP3 ga aylantirish (avto rejimda tezkor dekoder). */
    static synchronized byte[] pcm(Context c, String clause, boolean batch, float rate) throws Exception {
        OrtSession s = session(c);
        long[] ids = new long[clause.length() * 2 + 1]; int k = 0; ids[k++] = 0;
        for (int i = 0; i < clause.length(); i++) { Integer v = V.get(clause.charAt(i)); if (v == null) continue; ids[k++] = v; ids[k++] = 0; }
        ids = Arrays.copyOf(ids, k);
        long[] mask = new long[k]; Arrays.fill(mask, 1);
        float[] w;
        try (OnnxTensor a = OnnxTensor.createTensor(env, LongBuffer.wrap(ids), new long[]{1, k});
             OnnxTensor b = OnnxTensor.createTensor(env, LongBuffer.wrap(mask), new long[]{1, k});
             OnnxTensor sp = OnnxTensor.createTensor(env, java.nio.FloatBuffer.wrap(new float[]{Math.max(0.5f, Math.min(2f, rate))}), new long[]{1});
             OrtSession.Result r = s.run(feed(s, a, b, sp))) {
            if (mono) w = ((float[][]) r.get("waveform").get().getValue())[0];
            else {
                OnnxTensor z = (OnnxTensor) r.get(0);
                java.util.Map<String, OnnxTensor> in = new HashMap<>(); in.put("z", z);
                try (OrtSession.Result r2 = dec(c, batch).run(in)) { Object v = r2.get(0).getValue(); w = v instanceof float[][][] ? ((float[][][]) v)[0][0] : ((float[][]) v)[0]; } /* 11.12: [b,s] yoki [b,1,s] */
            }
        }
        w = trim(w, mono ? rateMono : (dec(c, batch) == decFast ? rateFast : rateHq));
        byte[] o = new byte[w.length * 2];
        for (int i = 0; i < w.length; i++) { int v = Math.round(Math.max(-1f, Math.min(1f, w[i])) * 32767f); o[2 * i] = (byte) v; o[2 * i + 1] = (byte) (v >> 8); }
        return o;
    }
    /** Boʻlak boshidagi/oxiridagi ortiqcha jimlikni kesish (model har boʻlakka ≈150 ms jimlik qoʻshadi) — pauzalarni faqat UzNorm boshqaradi. */
    static float[] trim(float[] w, int sr) {
        int f = Math.max(1, sr / 100), n = w.length / f; if (n < 8) return w;
        float mx = 0; for (float v : w) mx = Math.max(mx, Math.abs(v)); float thr = Math.max(0.004f, mx * 0.03f);
        int a = -1, b = -1;
        for (int i = 0; i < n && a < 0; i++) for (int j = i * f; j < (i + 1) * f; j++) if (Math.abs(w[j]) > thr) { a = i; break; }
        for (int i = n - 1; i >= 0 && b < 0; i--) for (int j = i * f; j < (i + 1) * f; j++) if (Math.abs(w[j]) > thr) { b = i; break; }
        if (a < 0 || b <= a) return w;
        int s0 = Math.max(0, (a - 3) * f), e0 = Math.min(w.length, (b + 7) * f);
        float[] o = Arrays.copyOfRange(w, s0, e0);
        for (int i = 0; i < f && i < o.length; i++) { float g = i / (float) f; o[i] *= g; o[o.length - 1 - i] *= g; }
        return o;
    }
    private static Map<String, OnnxTensor> feed(OrtSession s, OnnxTensor a, OnnxTensor b, OnnxTensor sp) {
        Map<String, OnnxTensor> m = mapOf("input_ids", a, "attention_mask", b);
        if (s.getInputNames().contains("speed")) m.put("speed", sp);
        return m;
    }
    private static Map<String, OnnxTensor> mapOf(String k1, OnnxTensor v1, String k2, OnnxTensor v2) { Map<String, OnnxTensor> m = new HashMap<>(); m.put(k1, v1); m.put(k2, v2); return m; }
    static byte[] silence(int ms) { return silence(ms, SR); }
    static byte[] silence(int ms, int sr) { return new byte[(int) ((long) sr * 2 * ms / 1000) & ~1]; }

    /* ---------- ijro: sintez va ijro parallel (oldindan 3 boʻlak tayyorlanadi), gaplar orasida uzilish yoʻq ---------- */
    interface Listener { void start(); void sentence(int i); void done(); void error(String m); }
    private static volatile int gen = 0;
    private static final Object LOCK = new Object();

    static void play(final Context c, final String text, final Runnable onErr) {
        play(c, java.util.Collections.singletonList(text), 0, 1f, new Listener() {
            public void start() {} public void sentence(int i) {} public void done() {}
            public void error(String m) { if (onErr != null) onErr.run(); } });
    }

    /** Gaplar roʻyxatini ketma-ket oʻqish; har bir gap boshlanganda sentence(i) chaqiriladi (matn bilan sinxron ajratish uchun). */
    static void play(final Context c, final List<String> sents, final int from, final float rate, final Listener l) {
        stopPlay();
        final int my = ++gen; stop = false;
        final boolean[] nsh = {false};
        final java.util.concurrent.ArrayBlockingQueue<Object[]> q = new java.util.concurrent.ArrayBlockingQueue<>(3);
        final Object[] END = new Object[0];
        final Thread prod = new Thread(new Runnable() {
          private void put(Object[] o) throws InterruptedException { while (gen == my) { if (q.offer(o, 150, java.util.concurrent.TimeUnit.MILLISECONDS)) return; } }
          public void run() {
            try {
                for (int si = Math.max(0, from); si < sents.size() && gen == my; si++) {
                    List<Object[]> cl = clauses(sents.get(si));
                    if (cl.isEmpty()) { put(new Object[]{si, new byte[0], 0}); continue; }
                    for (int k = 0; k < cl.size() && gen == my; k++) {
                        byte[] p = pcm(c, (String) cl.get(k)[0], false, nsh[0] ? rate : 1f);
                        put(new Object[]{k == 0 ? si : -1, p, cl.get(k)[1]});
                    }
                }
            } catch (Throwable e) { if (gen == my) { try { put(new Object[]{-2, String.valueOf(e.getMessage())}); } catch (Throwable ignored) {} } return; }
            try { put(END); } catch (Throwable ignored) {}
        } }, "uztts-synth");
        prod.setPriority(Thread.MAX_PRIORITY);
        player = new Thread(new Runnable() { public void run() {
            AudioTrack at = null; final List<long[]> marks = java.util.Collections.synchronizedList(new ArrayList<long[]>());
            Thread mon = null; long written = 0; boolean started = false, err = false;
            try {
                nsh[0] = nativeSpeed(c); final int sr = outRate(c, false);
                int min = AudioTrack.getMinBufferSize(sr, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT);
                at = new AudioTrack(AudioManager.STREAM_MUSIC, sr, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(min, sr / 2), AudioTrack.MODE_STREAM);
                if (!nsh[0] && Math.abs(rate - 1f) > 0.02f) { try { at.setPlaybackParams(at.getPlaybackParams().setSpeed(Math.max(0.5f, Math.min(2f, rate)))); } catch (Throwable ignored) {} }
                at.play();
                final AudioTrack fat = at;
                mon = new Thread(new Runnable() { public void run() {
                    int next = 0;
                    while (gen == my) {
                        try { Thread.sleep(40); } catch (InterruptedException e) { break; }
                        long head; try { head = fat.getPlaybackHeadPosition() & 0xffffffffL; } catch (Throwable e) { break; }
                        while (next < marks.size() && head >= marks.get(next)[0]) { if (gen == my) l.sentence((int) marks.get(next)[1]); next++; }
                    }
                } }, "uztts-mon");
                mon.start();
                prod.start();
                while (gen == my) {
                    Object[] it = q.poll(200, java.util.concurrent.TimeUnit.MILLISECONDS);
                    if (it == null) continue;
                    if (it == END) break;
                    int si = (Integer) it[0];
                    if (si == -2) { err = true; l.error((String) it[1]); break; }
                    if (!started) { started = true; l.start(); }
                    if (si >= 0) marks.add(new long[]{written, si});
                    byte[] p = (byte[]) it[1];
                    if (p.length > 0) { at.write(p, 0, p.length); written += p.length / 2; }
                    byte[] z = silence((Integer) it[2], sr); at.write(z, 0, z.length); written += z.length / 2;
                }
                if (gen == my && !err) {
                    byte[] z = silence(250, sr); at.write(z, 0, z.length); written += z.length / 2;
                    long deadline = System.currentTimeMillis() + 2000 + written * 1000 / sr;
                    while (gen == my && ((at.getPlaybackHeadPosition() & 0xffffffffL) < written) && System.currentTimeMillis() < deadline) Thread.sleep(30);
                    if (gen == my) { try { Thread.sleep(60); } catch (Throwable ignored) {} l.done(); }
                }
            } catch (Throwable e) { if (gen == my && !err) l.error(String.valueOf(e.getMessage())); }
            finally {
                try { if (at != null) { at.pause(); at.flush(); at.stop(); at.release(); } } catch (Throwable ignored) {}
                if (mon != null) mon.interrupt();
            }
        } }, "uztts");
        player.start();
    }
    static void stopPlay() { stop = true; gen++; }
    static boolean playing() { Thread p = player; return p != null && p.isAlive() && !stop; }

    /** Sessiyani oldindan tayyorlash (birinchi oʻqish kutilmasin). */
    static void warmUp(final Context c) {
        new Thread(new Runnable() { public void run() { try { if (ready(c)) pcm(c, "салом", false); } catch (Throwable ignored) {} } }, "uztts-warm").start();
    }

    /* ---------- download ---------- */
    static void download(Context c, Progress p) throws IOException {
        File f = file(c), part = new File(f.getPath() + ".part");
        f.getParentFile().mkdirs();
        Models.refresh(c);
        HttpURLConnection h = (HttpURLConnection) new URL(Models.url(c, "mms_uz", URL_MODEL)).openConnection();
        h.setInstanceFollowRedirects(true); h.setConnectTimeout(20000); h.setReadTimeout(60000);
        try (InputStream in = new BufferedInputStream(h.getInputStream()); OutputStream out = new BufferedOutputStream(new FileOutputStream(part))) {
            byte[] b = new byte[65536]; long got = 0; int n, lastPct = -1;
            while ((n = in.read(b)) > 0) { out.write(b, 0, n); got += n; int pct = (int) (got * 100 / SIZE); if (pct != lastPct) { lastPct = pct; p.on(Math.min(99, pct)); } }
        } finally { h.disconnect(); }
        if (part.length() != SIZE) { part.delete(); throw new IOException("Fayl toʻliq yuklanmadi"); }
        Models.check(c, "mms_uz", part); // SHA-256 (10.0)
        if (!part.renameTo(f)) throw new IOException("Saqlab boʻlmadi");
        p.on(100);
    }
}
