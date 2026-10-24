package uz.ovozxat;

import android.content.Context;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import org.json.JSONObject;

/**
 * Onlayn neyron ovoz — rasmiy Microsoft Azure AI Speech (REST, MP3).
 * Obuna kaliti ilovada saqlanmaydi: Ovoza serveri Premium foydalanuvchiga 10 daqiqalik token beradi (/api/tts-token),
 * ilova shu token bilan toʻgʻridan-toʻgʻri Azure'ga murojaat qiladi. Token olinmasa — IOException (chaqiruvchi oflayn ovozga oʻtadi).
 */
final class AzureTts {
    static final String FORMAT = "audio-24khz-96kbitrate-mono-mp3";
    private static volatile Context app;
    private static volatile String token, region; private static volatile long exp;

    static void init(Context c) { if (app == null && c != null) app = c.getApplicationContext(); }

    static String voice(String lang, boolean male) {
        if ("uz".equals(lang)) return male ? "uz-UZ-SardorNeural" : "uz-UZ-MadinaNeural";
        if ("ru".equals(lang)) return male ? "ru-RU-DmitryNeural" : "ru-RU-SvetlanaNeural";
        return male ? "en-US-AndrewNeural" : "en-US-AvaNeural";
    }

    /** 10.1.5: server Azure kalitisiz («off»), Premium boʻlmagan qurilma («premium») yoki limit («rate») — bir muddat
     *  ruscha/inglizcha onlayn ovoz soʻralmaydi (har bosishda kutish va «ulanib boʻlmadi» xabari boʻlmasin). */
    static volatile long offUntil; static volatile String offWhy = "";
    static boolean avail() { return System.currentTimeMillis() >= offUntil; }
    private static synchronized void ensureToken() throws IOException {
        if (token != null && System.currentTimeMillis() < exp - 30000) return;
        if (!avail()) throw new IOException("token: " + offWhy);
        if (app == null) throw new IOException("no context");
        String r;
        try { r = Pro.post("/tts-token", new JSONObject().put("dev", Pro.device(app)).toString()); } catch (Throwable e) { throw new IOException("token"); }
        if (r == null) throw new IOException("token: net");
        try {
            JSONObject o = new JSONObject(r);
            if (!o.optBoolean("ok")) {
                String err = o.optString("err");
                if ("off".equals(err) || "premium".equals(err) || err.startsWith("azure")) { offWhy = err; offUntil = System.currentTimeMillis() + 30 * 60000L; }
                else if ("rate".equals(err)) { offWhy = err; offUntil = System.currentTimeMillis() + 15 * 60000L; }
                throw new IOException("token: " + err);
            }
            offUntil = 0;
            token = o.getString("token"); region = o.getString("region");
            exp = System.currentTimeMillis() + Math.max(60, o.optInt("ttl", 540)) * 1000L;
        } catch (IOException e) { throw e; } catch (Throwable e) { throw new IOException("token: bad"); }
    }

    static String esc(String s) { return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;").replace("'", "&apos;"); }

    /** rate: 1.0 = odatiy tezlik (0.5…2.0). */
    static byte[] synth(String text, String voice, float rate, int timeoutMs) throws IOException {
        ensureToken();
        int pct = Math.round((rate - 1f) * 100f);
        String lang = voice.substring(0, 5);
        String ssml = "<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='" + lang + "'><voice name='" + voice + "'><prosody rate='"
                + (pct >= 0 ? "+" : "") + pct + "%'>" + esc(text) + "</prosody></voice></speak>";
        HttpURLConnection h = (HttpURLConnection) new URL("https://" + region + ".tts.speech.microsoft.com/cognitiveservices/v1").openConnection();
        h.setConnectTimeout(Math.min(timeoutMs, 10000)); h.setReadTimeout(timeoutMs); h.setRequestMethod("POST"); h.setDoOutput(true);
        h.setRequestProperty("Authorization", "Bearer " + token);
        h.setRequestProperty("Content-Type", "application/ssml+xml");
        h.setRequestProperty("X-Microsoft-OutputFormat", FORMAT);
        h.setRequestProperty("User-Agent", "Ovoza");
        try (OutputStream os = h.getOutputStream()) { os.write(ssml.getBytes(StandardCharsets.UTF_8)); }
        int c = h.getResponseCode();
        if (c == 401) { token = null; throw new IOException("azure 401"); }
        if (c != 200) throw new IOException("azure " + c);
        try (InputStream in = h.getInputStream()) {
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n;
            while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
            byte[] d = b.toByteArray(); if (d.length < 200) throw new IOException("azure empty");
            return d;
        }
    }

    /** MP3 davomiyligi (ms) — kadrlarni sanab. */
    static long mp3Ms(byte[] d) {
        int i = 0; long samples = 0; int sr = 24000;
        if (d.length > 10 && d[0] == 'I' && d[1] == 'D' && d[2] == '3') i = 10 + ((d[6] & 0x7f) << 21 | (d[7] & 0x7f) << 14 | (d[8] & 0x7f) << 7 | (d[9] & 0x7f));
        int[][] br = {{0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320}, {0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160}};
        int[][] srs = {{44100, 48000, 32000}, {22050, 24000, 16000}};
        while (i + 4 <= d.length) {
            if ((d[i] & 0xff) != 0xff || (d[i + 1] & 0xe0) != 0xe0) { i++; continue; }
            int ver = (d[i + 1] >> 3) & 3, layer = (d[i + 1] >> 1) & 3, bi = (d[i + 2] >> 4) & 15, si = (d[i + 2] >> 2) & 3, pad = (d[i + 2] >> 1) & 1;
            if (layer != 1 || bi == 0 || bi == 15 || si == 3 || ver == 1) { i++; continue; }
            int v = ver == 3 ? 0 : 1; sr = srs[v][si]; if (ver == 0) sr /= 2;
            int spf = v == 0 ? 1152 : 576;
            int len = (spf / 8) * br[v][bi] * 1000 / sr + pad;
            if (len <= 4) { i++; continue; }
            samples += spf; i += len;
        }
        return samples * 1000L / Math.max(1, sr);
    }
}
