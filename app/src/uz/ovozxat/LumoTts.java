package uz.ovozxat;

import android.content.Context;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;

import java.io.File;
import java.nio.FloatBuffer;
import java.nio.LongBuffer;
import java.util.HashMap;
import java.util.Map;
import java.util.Random;

/**
 * 22.12.2026 — Ovoza ovozlari (Nilufar, Madina, Jasur, Bekzod) TELEFONDA, internetsiz.
 *
 * Model `training/lumo/export_lumo.py` bilan ONNX'ga chiqarilgan va ikkiga bo'lingan:
 *   lumo_enc.onnx — tokenlar → yashirin holat va davomiylik
 *   lumo_dec.onnx — kengaytirilgan kadrlar → to'lqin
 * Oradagi «kengaytirish» (har bir tovushni o'z davomiyligicha takrorlash) shu yerda, Java'da
 * bajariladi: ONNX ma'lumotga bog'liq o'lchamni ko'tarmaydi, bu esa oddiy sikl.
 *
 * Model yo'q bo'lsa {@link #ready} false qaytaradi va {@link OvozaTts} serverga murojaat qiladi.
 */
final class LumoTts {

    static final int SR = 24000;        // namuna chastotasi
    static final int HOP = 256;         // bitta kadrga to'g'ri keladigan namunalar
    private static final int CH = 288;  // yashirin o'lcham (config.channels)
    private static final float DUR_MAX = (float) Math.log1p(400.0);

    private static OrtEnvironment env;
    private static OrtSession enc, dec;
    private static String loaded;

    static File dir(Context c) { return new File(new File(c.getFilesDir(), "models"), "lumo"); }
    static File encFile(Context c) { return new File(dir(c), "lumo_enc.onnx"); }
    static File decFile(Context c) { return new File(dir(c), "lumo_dec.onnx"); }

    /** Ikkala fayl ham joyidami. Hajm tekshiruvi — yarim yuklangan faylni rad etish uchun. */
    static boolean ready(Context c) {
        File a = encFile(c), b = decFile(c);
        return a.isFile() && a.length() > 8_000_000L && b.isFile() && b.length() > 16_000_000L;
    }

    static synchronized void close() {
        try { if (enc != null) enc.close(); } catch (Throwable ignored) {}
        try { if (dec != null) dec.close(); } catch (Throwable ignored) {}
        enc = dec = null; loaded = null;
    }

    private static synchronized void open(Context c) throws Exception {
        String key = encFile(c).getPath() + "|" + encFile(c).lastModified();
        if (enc != null && key.equals(loaded)) return;
        close();
        if (env == null) env = OrtEnvironment.getEnvironment();
        OrtSession.SessionOptions o = new OrtSession.SessionOptions();
        int cores = Math.max(1, Math.min(4, Runtime.getRuntime().availableProcessors()));
        o.setIntraOpNumThreads(cores);
        o.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.ALL_OPT);
        enc = env.createSession(encFile(c).getPath(), o);
        dec = env.createSession(decFile(c).getPath(), o);
        loaded = key;
        LumoText.loadLoans(c);
    }

    /**
     * Matnni ovozga aylantiradi.
     *
     * @param voice {@link OvozaTts#VOICES} dan biri
     * @param rate  tezlik (1.0 — odatiy); 0.5…2.0 oralig'iga siqiladi
     * @return 24 kHz, mono, [-1, 1] oralig'ida; null — o'qiladigan matn bo'lmasa
     */
    static float[] synth(Context c, String text, String voice, float rate) throws Exception {
        LumoText.loadLoans(c);
        LumoText.Out ph = LumoText.phonemize(text);
        if (ph == null) return null;
        open(c);
        float speed = Math.max(0.5f, Math.min(2.0f, rate <= 0 ? 1f : rate));
        int vi = 0;
        for (int i = 0; i < OvozaTts.VOICES.length; i++) if (OvozaTts.VOICES[i].equals(voice)) vi = i;

        int n = ph.size();
        float[] hidden;
        long[] durations = new long[n];
        long[] vowel;
        try (OnnxTensor tk = OnnxTensor.createTensor(env, LongBuffer.wrap(ph.ids), new long[]{1, n});
             OnnxTensor st = OnnxTensor.createTensor(env, LongBuffer.wrap(ph.stress), new long[]{1, n});
             OnnxTensor sp = OnnxTensor.createTensor(env, LongBuffer.wrap(new long[]{vi}), new long[]{1})) {
            Map<String, OnnxTensor> in = new HashMap<>();
            in.put("tokens", tk); in.put("stress", st); in.put("speaker", sp);
            try (OrtSession.Result r = enc.run(in)) {
                hidden = flat((float[][][]) r.get(0).getValue());
                float[][][] d = (float[][][]) r.get(1).getValue();
                long[][] phone = (long[][]) r.get(2).getValue();
                vowel = ((long[][]) r.get(3).getValue())[0];
                for (int i = 0; i < n; i++) {
                    float raw = Math.max(0f, Math.min(DUR_MAX, d[0][i][0]));
                    long frames = Math.max(1L, Math.round(Math.expm1(raw) / speed));
                    boolean present = phone[0][i] != 0 || d[0][i][1] > 0;
                    durations[i] = present ? frames : 0L;
                }
            }
        }

        // ——— kengaytirish: har bir kadr qaysi tokenniki va token ichida qayerda ———
        long total = 0;
        for (long d : durations) total += d;
        if (total <= 0) return null;
        if (total > 3000) total = 3000;                 // config.max_frames — uzun matn bo'linadi
        int F = (int) total;
        long[] index = new long[F];
        float[] feat = new float[F * 3];
        long[] fvowel = new long[F];
        int tok = 0; long seen = 0;
        for (int f = 0; f < F; f++) {
            while (tok < n - 1 && seen + durations[tok] <= f) { seen += durations[tok]; tok++; }
            long owned = Math.max(1L, durations[tok]);
            float rel = (float) ((f - seen) + 0.5) / owned;
            index[f] = tok;
            feat[f * 3] = rel;
            feat[f * 3 + 1] = 1f - rel;
            feat[f * 3 + 2] = (float) (Math.log1p(owned) / 4.0);
            fvowel[f] = vowel[tok];
        }

        int samples = F * HOP;
        float[] noise = new float[samples];
        // Qat'iy urug': bir xil matn har safar bir xil eshitiladi (serverdagi kesh bilan ham mos)
        Random rnd = new Random(20261222L);
        for (int i = 0; i < samples; i++) noise[i] = (float) rnd.nextGaussian();

        try (OnnxTensor h = OnnxTensor.createTensor(env, FloatBuffer.wrap(hidden), new long[]{1, n, CH});
             OnnxTensor ix = OnnxTensor.createTensor(env, LongBuffer.wrap(index), new long[]{1, F});
             OnnxTensor ft = OnnxTensor.createTensor(env, FloatBuffer.wrap(feat), new long[]{1, F, 3});
             OnnxTensor sp = OnnxTensor.createTensor(env, LongBuffer.wrap(new long[]{vi}), new long[]{1});
             OnnxTensor vw = OnnxTensor.createTensor(env, LongBuffer.wrap(fvowel), new long[]{1, F});
             OnnxTensor nz = OnnxTensor.createTensor(env, FloatBuffer.wrap(noise), new long[]{1, samples});
             OnnxTensor ps = OnnxTensor.createTensor(env, FloatBuffer.wrap(new float[]{0f}), new long[]{})) {
            Map<String, OnnxTensor> in = new HashMap<>();
            in.put("hidden", h); in.put("index", ix); in.put("feat", ft); in.put("speaker", sp);
            in.put("vowel", vw); in.put("noise", nz); in.put("pitch_shift", ps);
            try (OrtSession.Result r = dec.run(in)) {
                float[] wave = ((float[][]) r.get(0).getValue())[0];
                float peak = 0f;
                for (float v : wave) { float a = Math.abs(v); if (a > peak) peak = a; }
                if (peak > 1e-6f) { float g = 0.95f / peak; for (int i = 0; i < wave.length; i++) wave[i] *= g; }
                return wave;
            }
        }
    }

    interface Progress { void on(int percent); }

    /**
     * Ikkala modelni ham serverdan yuklab oladi (jami ≈46 MB) va sha256 bo'yicha tekshiradi.
     * Yarim yuklangan fayl `.part` bo'lib qoladi va joyiga ko'chirilmaydi.
     */
    static void download(Context c, Progress p) throws Exception {
        Models.refresh(c);
        String[] keys = {"lumo_enc", "lumo_dec"};
        File[] dst = {encFile(c), decFile(c)};
        long total = 0;
        Models.Entry[] e = new Models.Entry[2];
        for (int i = 0; i < 2; i++) {
            e[i] = Models.get(c, keys[i]);
            if (e[i] == null) throw new java.io.IOException("Model roʻyxatda yoʻq: " + keys[i]);
            total += Math.max(1, e[i].size);
        }
        dir(c).mkdirs();
        long done = 0;
        File[] part = new File[2];
        for (int i = 0; i < 2; i++) {
            part[i] = new File(dst[i].getPath() + ".part");
            java.net.HttpURLConnection h = (java.net.HttpURLConnection) new java.net.URL(e[i].url).openConnection();
            h.setInstanceFollowRedirects(true); h.setConnectTimeout(20000); h.setReadTimeout(60000);
            try (java.io.InputStream in = new java.io.BufferedInputStream(h.getInputStream());
                 java.io.OutputStream out = new java.io.BufferedOutputStream(new java.io.FileOutputStream(part[i]))) {
                byte[] b = new byte[65536]; int n; int last = -1;
                while ((n = in.read(b)) > 0) {
                    out.write(b, 0, n); done += n;
                    int pct = (int) (done * 100 / total);
                    if (pct != last) { last = pct; p.on(Math.min(99, pct)); }
                }
            } finally { h.disconnect(); }
            if (e[i].size > 0 && part[i].length() != e[i].size) { part[i].delete(); throw new java.io.IOException("Fayl toʻliq yuklanmadi"); }
            Models.check(c, keys[i], part[i]);
        }
        synchronized (LumoTts.class) {
            close();
            for (int i = 0; i < 2; i++) {
                dst[i].delete(); new File(dst[i].getPath() + ".ort.opt").delete();
                if (!part[i].renameTo(dst[i])) throw new java.io.IOException("Saqlab boʻlmadi");
            }
        }
        p.on(100);
    }

    /** Modelni o'chirish — joyni bo'shatish uchun. */
    static void remove(Context c) {
        synchronized (LumoTts.class) { close(); }
        for (File f : new File[]{encFile(c), decFile(c)}) {
            f.delete(); new File(f.getPath() + ".ort.opt").delete(); new File(f.getPath() + ".part").delete();
        }
    }

    /** Ikkala faylning jami hajmi (bayt) — sozlamalarda ko'rsatish uchun. */
    static long bytes(Context c) {
        return (encFile(c).isFile() ? encFile(c).length() : 0) + (decFile(c).isFile() ? decFile(c).length() : 0);
    }

    /** PCM → WAV bayt massivi. MediaPlayer WAV ni ham MP3 kabi o'ynatadi, kodlash shart emas. */
    static byte[] wav(float[] pcm) {
        int n = pcm.length, bytes = n * 2;
        byte[] out = new byte[44 + bytes];
        java.nio.ByteBuffer b = java.nio.ByteBuffer.wrap(out).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        b.put("RIFF".getBytes(java.nio.charset.StandardCharsets.US_ASCII)).putInt(36 + bytes)
         .put("WAVEfmt ".getBytes(java.nio.charset.StandardCharsets.US_ASCII)).putInt(16)
         .putShort((short) 1).putShort((short) 1).putInt(SR).putInt(SR * 2)
         .putShort((short) 2).putShort((short) 16)
         .put("data".getBytes(java.nio.charset.StandardCharsets.US_ASCII)).putInt(bytes);
        for (float v : pcm) {
            int s = Math.round(Math.max(-1f, Math.min(1f, v)) * 32767f);
            b.putShort((short) s);
        }
        return out;
    }

    private static float[] flat(float[][][] a) {
        int n = a[0].length, c = a[0][0].length;
        float[] out = new float[n * c];
        for (int i = 0; i < n; i++) System.arraycopy(a[0][i], 0, out, i * c, c);
        return out;
    }

    private LumoTts() {}
}
