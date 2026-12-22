package uz.ovozxat;

import android.content.Context;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

/** 11.16: ovoza.cloud serveridagi oʻzbekcha ovozlar — Nilufar, Madina, Jasur, Bekzod (Lumo, Apache-2.0).
 *
 *  Model serverda turadi: telefonga 40 MB yuklab olinmaydi, lekin internet kerak.
 *  Javob — MP3; `OnlineTts` uni odatdagidek keshlaydi, shuning uchun bir marta oʻqilgan
 *  matn keyin internetsiz ham eshitiladi. Hisobga kirgan foydalanuvchi uchun server
 *  chegarasi kengroq: shuning uchun hisob tokeni sarlavhada yuboriladi. */
final class OvozaTts {
    private OvozaTts() {}

    static final String URL_TTS = "https://ovoza.cloud/api/web/tts";
    static final String[] VOICES = {"nilufar", "madina", "jasur", "bekzod"};
    static final String[] NAMES = {"Nilufar (ayol)", "Madina (ayol)", "Jasur (erkak)", "Bekzod (erkak)"};
    private static final String PREF = "tts";

    /** Server rad etsa (401/403/5xx ketma-ket), bir muddat urinilmaydi. */
    private static volatile long offUntil;

    static boolean avail() { return System.currentTimeMillis() > offUntil; }

    static boolean isVoice(String v) {
        for (String s : VOICES) if (s.equals(v)) return true;
        return false;
    }

    static String voice(Context c) {
        String v = c.getSharedPreferences(PREF, 0).getString("ovozaVoice", VOICES[0]);
        return isVoice(v) ? v : VOICES[0];
    }

    static void setVoice(Context c, String v) {
        if (isVoice(v)) c.getSharedPreferences(PREF, 0).edit().putString("ovozaVoice", v).apply();
    }

    /** Ovozlar roʻyxati JSON: [{id,nom}] — sozlamalar oynasi uchun. */
    static String voicesJson() {
        StringBuilder b = new StringBuilder("[");
        for (int i = 0; i < VOICES.length; i++) {
            if (i > 0) b.append(',');
            b.append("{\"id\":\"").append(VOICES[i]).append("\",\"nom\":\"").append(NAMES[i]).append("\"}");
        }
        return b.append(']').toString();
    }

    /** Hisob tokeni — interfeys uni `store/acct` faylida saqlaydi ({email, token}). */
    static String acctToken(Context c) {
        try {
            java.io.File f = new java.io.File(new java.io.File(c.getFilesDir(), "store"), "acct");
            if (!f.exists() || f.length() > 8192) return "";
            byte[] b = new byte[(int) f.length()];
            try (java.io.FileInputStream in = new java.io.FileInputStream(f)) { if (in.read(b) != b.length) return ""; }
            return new org.json.JSONObject(new String(b, StandardCharsets.UTF_8)).optString("token", "");
        } catch (Throwable e) { return ""; }
    }

    /** Bitta boʻlak → MP3. Hisob tokeni boʻlsa yuboriladi (chegarasi kengroq). */
    static byte[] synth(Context c, String text, String voice, float rate, int timeoutMs) throws IOException {
        return synth(c, text, voice, rate, timeoutMs, "uz");
    }

    /** `lang` — "uz" boʻlsa tanlangan Ovoza ovozi, "ru"/"en" boʻlsa serverdagi mos ovoz. */
    static byte[] synth(Context c, String text, String voice, float rate, int timeoutMs, String lang) throws IOException {
        String t = text == null ? "" : text.trim();
        if (t.isEmpty()) return new byte[0];
        HttpURLConnection h = (HttpURLConnection) new URL(URL_TTS).openConnection();
        try {
            h.setConnectTimeout(Math.min(timeoutMs, 10000));
            h.setReadTimeout(timeoutMs);
            h.setRequestMethod("POST");
            h.setDoOutput(true);
            h.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            h.setRequestProperty("Accept", "audio/mpeg,*/*");
            h.setRequestProperty("User-Agent", "Ovoza (Android)");
            try {
                String tok = acctToken(c), dev = Pro.device(c);
                if (!tok.isEmpty() && dev != null && !dev.isEmpty()) {
                    h.setRequestProperty("X-Ovoza-Acct", tok);
                    h.setRequestProperty("X-Ovoza-Dev", dev);
                }
            } catch (Throwable ignored) {}
            // 11.17: «lang» berilsa server shu til uchun oʻz ovozini tanlaydi (ru/en — Piper)
            String pick = (lang == null || lang.isEmpty() || "uz".equals(lang))
                    ? "\"voice\":\"" + (isVoice(voice) ? voice : VOICES[0]) + "\""
                    : "\"lang\":\"" + lang + "\"";
            String body = "{\"text\":" + LexTts.json(t) + "," + pick
                    + ",\"speed\":" + Math.max(0.5f, Math.min(2f, rate)) + ",\"fmt\":\"mp3\"}";
            byte[] raw = body.getBytes(StandardCharsets.UTF_8);
            h.setFixedLengthStreamingMode(raw.length);
            try (OutputStream o = h.getOutputStream()) { o.write(raw); }
            int code = h.getResponseCode();
            if (code == 429) throw new IOException("ovoza.cloud: kunlik chegara");
            if (code == 401 || code == 403) { offUntil = System.currentTimeMillis() + 3600000L; throw new IOException("ovoza.cloud yopiq: " + code); }
            if (code != 200) throw new IOException("ovoza.cloud javobi: " + code);
            String ct = h.getContentType();
            if (ct != null && !ct.startsWith("audio")) throw new IOException("ovoza.cloud audio qaytarmadi: " + ct);
            ByteArrayOutputStream b = new ByteArrayOutputStream();
            try (InputStream in = h.getInputStream()) {
                byte[] buf = new byte[32768]; int n;
                while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
            }
            if (b.size() < 400) throw new IOException("ovoza.cloud boʻsh audio");
            return b.toByteArray();
        } finally { h.disconnect(); }
    }
}
