package uz.ovozxat;

import android.content.Context;
import android.content.SharedPreferences;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.security.MessageDigest;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import org.json.JSONObject;

/**
 * Yuklab olinadigan modellar roʻyxati va SHA-256 tekshiruvi (10.0, xavfsizlik).
 * Har model uchun {url, sha256, size}: avval serverdagi https://ovoza.cloud/api/models.json (soʻnggi nusxasi «models»
 * prefs da saqlanadi), boʻlmasa shu yerdagi oʻrnatilgan qiymat. sha256 = null boʻlsa tekshirilmaydi (faqat hajm).
 * models.json shakli: {"nllb_enc":{"url":"…","sha256":"…","size":419120483}, …}.
 */
final class Models {
    static final class Entry {
        final String url, sha256; final long size;
        Entry(String u, String s, long n) { url = u; sha256 = s; size = n; }
    }
    private static final Map<String, Entry> BUILTIN = new LinkedHashMap<>();
    static {
        // NLLB-200 distilled 600M (Xenova, ONNX int8) — xeshlar HF LFS ETag (= SHA-256) dan olingan
        BUILTIN.put("nllb_enc", new Entry("https://huggingface.co/Xenova/nllb-200-distilled-600M/resolve/main/onnx/encoder_model_quantized.onnx",
                "5cde664eacba07a62f198857ec6c06e09572b1ebb77c8137f1fa99ac604a3a28", 419120483L));
        BUILTIN.put("nllb_dec", new Entry("https://huggingface.co/Xenova/nllb-200-distilled-600M/resolve/main/onnx/decoder_model_merged_quantized.onnx",
                "dd66608c2a4194e78f95548fa0e64f24302303698c5b09fa8e1f9e16ec00676b", 475505771L));
        // MMS-TTS uzb-cyrl (Meta, CC-BY-NC) — zaxira oʻzbek ovozi
        BUILTIN.put("mms_uz", new Entry("https://huggingface.co/davron112/mms-tts-uzb-cyrl-onnx/resolve/main/onnx/model.onnx",
                "13800c7f9d6abce31c7471e5677576a9cbd97e895825d42e0a716d28172d0a68", 114291987L));
        // Ovozxat UZ v2 (ilova ichida, assets) — «fayldan oʻrnatish» (lite APK) uchun kutilgan xeshlar
        BUILTIN.put("uz_text", new Entry("https://ovoza.cloud/ovoza/api/model/uz_text.onnx", "4de11dec69ea3eeb64fe02b62828d33f1824efea134ecb10fb8ce0b3fdb6259f", 29066085L));
        // 10.1.3: dekoder v3 (Colab, 8000-qadam; DNSMOS P808 3,34 → 3,54, WER 16,3% → 14,3%) — yangi nom, eski ilovalar eski xeshni buzmasin
        // 10.2: «Yangi ovoz (sinov)» — Ovoza oʻz bazaviy modeli (MMS siz, noldan; 32 000-qadam, fp16 ogʻirliklar). Yangi versiyalar models.json orqali keladi.
        BUILTIN.put("uz_base", new Entry("https://ovoza.cloud/ovoza/api/model/uz_base1.onnx", "7e1f019aabfa8d7f45e48683252e33c428f3fd2fecb22e31407bbadc591fdd9d", 61328067L));
        BUILTIN.put("uz_dec_hq", new Entry("https://ovoza.cloud/ovoza/api/model/uz_dec_hq3.onnx", "77484f74641298f70fce20b4669b213e8616b42a52d7d9c915b031032087c37c", 28751064L));
    }
    private static volatile JSONObject remote;

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences("models", 0); }

    /** Serverdan roʻyxatni yangilash (fon ipida chaqiriladi; xato boʻlsa jim). */
    static void refresh(Context c) {
        try {
            String r = Pro.get("/models.json");
            if (r != null && r.trim().startsWith("{")) { JSONObject o = new JSONObject(r); remote = o; prefs(c).edit().putString("json", r).apply(); }
        } catch (Throwable ignored) {}
    }
    private static JSONObject remote(Context c) {
        JSONObject o = remote;
        if (o == null) { try { String s = prefs(c).getString("json", null); if (s != null) { o = new JSONObject(s); remote = o; } } catch (Throwable ignored) {} }
        return o;
    }
    /** Model yozuvi: server qiymati (boʻlsa) oʻrnatilgan qiymat ustiga qoʻyiladi. */
    static Entry get(Context c, String name) {
        Entry b = BUILTIN.get(name);
        JSONObject r = remote(c); JSONObject m = r == null ? null : r.optJSONObject(name);
        if (m == null) return b;
        /* 10.0: JSON null → "null" matni boʻlib qolmasin; faqat https; server boʻsh xesh yuborsa ham oʻrnatilgan xesh tekshiruvi oʻchmaydi */
        String url = m.isNull("url") ? null : m.optString("url", null);
        if (url == null || url.isEmpty() || !url.startsWith("https://")) url = b == null ? null : b.url;
        String sha = m.has("sha256") && !m.isNull("sha256") ? m.optString("sha256").trim().toLowerCase(Locale.ROOT) : null;
        if (sha == null || !sha.matches("[0-9a-f]{64}")) sha = b == null ? null : b.sha256;
        long size = m.optLong("size", b == null ? -1 : b.size);
        return new Entry(url, sha, size);
    }
    static String url(Context c, String name, String fallback) { Entry e = get(c, name); return e == null || e.url == null ? fallback : e.url; }
    static String sha(Context c, String name) { Entry e = get(c, name); return e == null ? null : e.sha256; }

    /** Fayl SHA-256 (hex, kichik harf). */
    static String sha256(File f) throws IOException {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            try (InputStream in = new FileInputStream(f)) { byte[] b = new byte[1 << 16]; int n; while ((n = in.read(b)) > 0) md.update(b, 0, n); }
            StringBuilder sb = new StringBuilder(); for (byte x : md.digest()) sb.append(String.format(Locale.ROOT, "%02x", x));
            return sb.toString();
        } catch (IOException e) { throw e; } catch (Exception e) { throw new IOException(e); }
    }
    /** Kutilgan xesh berilgan boʻlsa — taqqoslaydi; null boʻlsa — tekshirilmaydi (true). */
    static boolean verify(File f, String expected) throws IOException {
        if (expected == null || expected.isEmpty()) return true;
        return expected.equalsIgnoreCase(sha256(f));
    }
    /** Tekshiruv muvaffaqiyatsiz boʻlsa faylni oʻchirib, xato beradi. */
    /** 10.1.3: oʻrnatilgan (yuklab olingan / fayldan) model kutilgan versiyadami. «.imp» belgisida fayl xeshi saqlanadi;
     *  eski belgi («dl» yoki 1 bayt) boʻlsa xesh bir marta hisoblanib yoziladi. Xato boʻlsa «joriy» deb hisoblanadi (keraksiz yuklab olish boʻlmasin). */
    static boolean current(Context c, String name, File f) {
        try {
            Entry e = get(c, name); File imp = new File(f.getPath() + ".imp");
            if (!f.exists() || !imp.exists()) return false;
            if (e == null || e.sha256 == null) return e == null || e.size <= 0 || f.length() == e.size;
            String s = "";
            try (InputStream in = new FileInputStream(imp)) { byte[] b = new byte[80]; int n = in.read(b); if (n > 0) s = new String(b, 0, n, "UTF-8").trim(); }
            if (!s.matches("[0-9a-f]{64}")) { s = sha256(f); stamp(f, s); }
            return s.equalsIgnoreCase(e.sha256);
        } catch (Throwable t) { return true; }
    }
    /** «.imp» belgisiga fayl xeshini yozish. */
    static void stamp(File f, String sha) throws IOException {
        try (java.io.OutputStream o = new java.io.FileOutputStream(new File(f.getPath() + ".imp"))) { o.write((sha == null ? "dl" : sha).getBytes("UTF-8")); }
    }
    static void check(Context c, String name, File f) throws IOException {
        if (!verify(f, sha(c, name))) { f.delete(); throw new IOException("Model fayli buzilgan (SHA-256 mos emas): " + name); }
    }
}
