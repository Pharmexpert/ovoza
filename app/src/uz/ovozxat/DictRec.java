package uz.ovozxat;

import android.content.Context;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import android.media.audiofx.AutomaticGainControl;
import android.media.audiofx.NoiseSuppressor;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.*;

/** Microphone capture for dictation: one 16 kHz mono PCM stream is fed to the recogniser (sink)
 *  and, in parallel, encoded to MP3 in the audio library together with time-stamped transcript segments. */
final class DictRec {
    interface Sink { void pcm(byte[] b, int n); }
    static final int SR = 16000;
    private final Context ctx;
    private final String lang;
    private volatile boolean run;
    private volatile Sink sink;
    private volatile boolean paused;
    void setPaused(boolean p) { paused = p; }
    private Thread th;
    private AudioRecord ar;
    private Mp3Enc enc;
    private OutputStream mp3out;
    private String id;
    private long bytes;              // PCM bytes captured so far (16-bit mono => 32 bytes per ms)
    private long segStart;           // ms where the current segment started
    private final JSONArray segs = new JSONArray();
    private final StringBuilder text = new StringBuilder();

    DictRec(Context c, String lang, boolean save) {
        this.ctx = c.getApplicationContext(); this.lang = lang;
        if (save) {
            id = AudioLib.newId("dict");
            try { mp3out = new BufferedOutputStream(new FileOutputStream(new File(AudioLib.dir(ctx), id + ".mp3.part"))); enc = new Mp3Enc(mp3out, SR, 64); }
            catch (Throwable e) { enc = null; mp3out = null; id = null; }
        }
    }
    void setSink(Sink s) { sink = s; }
    long nowMs() { return bytes / 32; }
    boolean saving() { return enc != null; }

    /** Starts capture; throws if the microphone cannot be opened. */
    void start() {
        int min = AudioRecord.getMinBufferSize(SR, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
        ar = new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, SR, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(min * 4, 16000));
        if (ar.getState() != AudioRecord.STATE_INITIALIZED) { ar.release(); ar = null; throw new IllegalStateException("AudioRecord init"); }
        /* 11.9: shovqinda aniqlik — qurilmaning shovqin bostirgichi va avtomatik sath (mavjud boʻlsa) + 100 Hz past chastota filtri.
           Sozlama: Sozlamalar → «Shovqinni bostirish» (prefs dict/ns, odatiy yoqiq). */
        hpf = denoise(ctx);
        if (hpf) {
            int sid = ar.getAudioSessionId();
            try { if (NoiseSuppressor.isAvailable()) { ns = NoiseSuppressor.create(sid); if (ns != null) ns.setEnabled(true); } } catch (Throwable ignored) { ns = null; }
            try { if (AutomaticGainControl.isAvailable()) { agc = AutomaticGainControl.create(sid); if (agc != null) agc.setEnabled(true); } } catch (Throwable ignored) { agc = null; }
        }
        ar.startRecording();
        run = true;
        th = new Thread(new Runnable() { public void run() { loop(); } }, "dictrec");
        th.start();
    }
    /** 10.4: mikrofon sathi 0..1 (Daftardagi toʻlqin uchun, Bridge.micLevel orqali) */
    static volatile float LEVEL = 0f;
    private NoiseSuppressor ns; private AutomaticGainControl agc; private boolean hpf; private float hx, hy;
    static boolean denoise(Context c) { return c.getSharedPreferences("dict", 0).getBoolean("ns", true); }
    static void setDenoise(Context c, boolean on) { c.getSharedPreferences("dict", 0).edit().putBoolean("ns", on).apply(); }
    /** birinchi tartibli yuqori chastota filtri (fc ≈ 100 Hz, 16 kHz): ventilyator, mashina, shamol gʻuvillashi */
    private void highPass(byte[] b, int n) {
        final float a = 0.962f;
        for (int i = 0; i + 1 < n; i += 2) {
            float x = (short) ((b[i] & 0xff) | (b[i + 1] << 8));
            float y = a * (hy + x - hx); hx = x; hy = y;
            int v = Math.max(-32768, Math.min(32767, Math.round(y)));
            b[i] = (byte) v; b[i + 1] = (byte) (v >> 8);
        }
    }
    private void loop() {
        byte[] b = new byte[3200]; // 100 ms
        while (run) {
            int n = ar.read(b, 0, b.length);
            if (n <= 0) { if (n < 0) break; continue; }
            if (paused) continue;
            if (hpf) highPass(b, n);
            bytes += n;
            { long acc = 0; int cnt = n / 2; for (int i = 0; i + 1 < n; i += 2) { int v = (short) ((b[i] & 0xff) | (b[i + 1] << 8)); acc += (long) v * v; }
              double rms = cnt > 0 ? Math.sqrt(acc / (double) cnt) : 0; LEVEL = (float) Math.min(1.0, rms / 6000.0); }
            if (enc != null) try { enc.write(b, 0, n); } catch (Throwable e) { enc = null; }
            Sink s = sink; if (s != null) try { s.pcm(b, n); } catch (Throwable ignored) {}
        }
    }
    /** Adds a recognised phrase as a transcript segment ending now. */
    synchronized void segment(String t) {
        if (t == null || (t = t.trim()).isEmpty()) return;
        long end = nowMs();
        try { segs.put(new JSONObject().put("t0", Math.max(0, segStart)).put("t1", Math.max(segStart + 300, end)).put("text", t)); } catch (Exception ignored) {}
        if (text.length() > 0) text.append(' ');
        text.append(t);
        segStart = end;
    }
    /** Stops the microphone and the capture thread (the recogniser can then be flushed). */
    void halt() {
        run = false; LEVEL = 0f;
        try { if (th != null && th != Thread.currentThread()) th.join(1500); } catch (InterruptedException ignored) {}
        try { if (ar != null) { ar.stop(); ar.release(); } } catch (Throwable ignored) {}
        try { if (ns != null) ns.release(); } catch (Throwable ignored) {}
        try { if (agc != null) agc.release(); } catch (Throwable ignored) {}
        ar = null; sink = null; ns = null; agc = null;
    }
    /** Closes the MP3; returns the saved library id, or null if nothing worth keeping was recorded. */
    synchronized String finish() {
        if (id == null) return null;
        File part = new File(AudioLib.dir(ctx), id + ".mp3.part");
        try { if (enc != null) enc.close(); else if (mp3out != null) mp3out.close(); } catch (Throwable ignored) {}
        long dur = nowMs();
        if (dur < 1500 || enc == null) { part.delete(); return null; }
        try {
            String t = text.toString();
            String title = t.isEmpty() ? "Diktovka" : (t.length() > 48 ? t.substring(0, 48).trim() + "…" : t);
            JSONObject o = new JSONObject().put("id", id).put("title", title).put("src", "dict").put("lang", lang)
                .put("created", System.currentTimeMillis()).put("dur", dur).put("text", t).put("segments", segs);
            if (!part.renameTo(AudioLib.mp3(ctx, id))) return null;
            AudioLib.writeText(AudioLib.meta(ctx, id), o.toString());
            return id;
        } catch (Exception e) { part.delete(); return null; }
    }
}
