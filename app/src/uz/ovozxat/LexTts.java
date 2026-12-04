package uz.ovozxat;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Lex.uz (Qonunchilik maʼlumotlari milliy bazasi) oʻzbekcha nutq sintezi xizmati — lex.uz saytidagi bilan bir xil dvijok va qoidalar.
 *  Soʻrov: POST https://lex.uz/getaudio.ashx {"text": …} → MP3 (24 kHz, mono). Lotin va kirill yozuvi qabul qilinadi. */
final class LexTts {
    static final String URL_UZ = "https://lex.uz/getaudio.ashx";
    /** 11.13.2: lex.uz 401/403 («Invalid or missing token») qaytarsa — xizmat 6 soatga oʻchiriladi, ilova darhol oflayn ovozga oʻtadi. */
    static volatile long offUntil;
    static boolean avail() { return System.currentTimeMillis() >= offUntil; }

    /** Bitta boʻlak → MP3. Xizmat baʼzi boʻlaklarda 500 qaytaradi — unda oxirgi tinish belgisisiz va ikkiga boʻlib qayta soʻraladi. */
    static byte[] synth(String text, int timeoutMs) throws IOException { return synth(text, timeoutMs, 0); }

    private static byte[] synth(String text, int timeoutMs, int depth) throws IOException {
        String t = text.trim();
        if (t.isEmpty()) return new byte[0];
        try { return post(t, timeoutMs); }
        catch (Http500 e) {
            String noPunct = t.replaceAll("[.,;:!?…]+$", "");
            if (!noPunct.equals(t) && !noPunct.isEmpty()) { try { return post(noPunct, timeoutMs); } catch (Http500 ignored) {} }
            if (depth >= 3 || t.length() < 12) throw e;
            int mid = cut(t);
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            o.write(clean(synth(t.substring(0, mid), timeoutMs, depth + 1)));
            o.write(clean(synth(t.substring(mid), timeoutMs, depth + 1)));
            return o.toByteArray();
        }
    }

    private static final class Http500 extends IOException { Http500(String m) { super(m); } }

    private static int cut(String t) {
        int m = t.length() / 2, best = -1;
        for (int d = 0; d < m; d++) {
            for (int s : new int[]{m - d, m + d}) {
                if (s <= 0 || s >= t.length() - 1) continue;
                if (",;:".indexOf(t.charAt(s - 1)) >= 0 && t.charAt(s) == ' ') return s + 1;
                if (best < 0 && t.charAt(s) == ' ') best = s + 1;
            }
        }
        return best > 0 ? best : m;
    }

    private static byte[] post(String text, int timeoutMs) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(URL_UZ).openConnection();
        try {
            c.setConnectTimeout(Math.min(timeoutMs, 10000)); c.setReadTimeout(timeoutMs);
            c.setRequestMethod("POST"); c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            c.setRequestProperty("Accept", "audio/mpeg,*/*");
            c.setRequestProperty("Referer", "https://lex.uz/");
            c.setRequestProperty("User-Agent", "Ovoza/8.8 (Android)");
            byte[] body;
            body = ("{\"text\":" + json(text) + "}").getBytes(StandardCharsets.UTF_8);
            c.setFixedLengthStreamingMode(body.length);
            try (OutputStream o = c.getOutputStream()) { o.write(body); }
            int code = c.getResponseCode();
            if (code == 500) throw new Http500("lex.uz 500");
            if (code == 401 || code == 403) { offUntil = System.currentTimeMillis() + 6 * 3600000L; throw new IOException("lex.uz yopiq: " + code); }
            if (code != 200) throw new IOException("lex.uz javobi: " + code);
            String ct = c.getContentType();
            if (ct != null && !ct.startsWith("audio")) throw new IOException("lex.uz audio qaytarmadi: " + ct);
            ByteArrayOutputStream b = new ByteArrayOutputStream();
            try (InputStream in = c.getInputStream()) { byte[] buf = new byte[32768]; int n; while ((n = in.read(buf)) > 0) b.write(buf, 0, n); }
            if (b.size() < 400) throw new IOException("lex.uz boʻsh audio");
            return b.toByteArray();
        } finally { c.disconnect(); }
    }

    static String json(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '"' || c == '\\') b.append('\\').append(c);
            else if (c < 0x20) b.append(String.format(java.util.Locale.ROOT, "\\u%04x", (int) c));
            else b.append(c);
        }
        return b.append('"').toString();
    }

    /** Bir nechta MP3 ni bitta faylga ulash uchun: ID3 teglari va LAME/Xing «Info» kadri olib tashlanadi (davomiylik toʻgʻri koʻrinsin). */
    static byte[] clean(byte[] d) {
        int i = 0;
        if (d.length > 10 && d[0] == 'I' && d[1] == 'D' && d[2] == '3') i = 10 + ((d[6] & 0x7f) << 21 | (d[7] & 0x7f) << 14 | (d[8] & 0x7f) << 7 | (d[9] & 0x7f));
        while (i + 4 < d.length && !((d[i] & 0xff) == 0xff && (d[i + 1] & 0xe0) == 0xe0)) i++;
        int len = frameLen(d, i);
        if (len > 0 && i + len <= d.length) {
            String f = new String(d, i, Math.min(len, 200), StandardCharsets.ISO_8859_1);
            if (f.contains("Xing") || f.contains("Info")) i += len;
        }
        int end = d.length;
        if (end - 128 >= i && d[end - 128] == 'T' && d[end - 127] == 'A' && d[end - 126] == 'G') end -= 128;
        return Arrays.copyOfRange(d, Math.min(i, end), end);
    }

    private static int frameLen(byte[] d, int i) {
        if (i + 4 > d.length) return -1;
        int ver = (d[i + 1] >> 3) & 3, layer = (d[i + 1] >> 1) & 3, bi = (d[i + 2] >> 4) & 15, si = (d[i + 2] >> 2) & 3, pad = (d[i + 2] >> 1) & 1;
        if (layer != 1 || bi == 0 || bi == 15 || si == 3 || ver == 1) return -1;
        int[][] br = {{0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320}, {0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160}};
        int[][] srs = {{44100, 48000, 32000}, {22050, 24000, 16000}};
        int v = ver == 3 ? 0 : 1; int sr = srs[v][si]; if (ver == 0) sr /= 2;
        return ((v == 0 ? 1152 : 576) / 8) * br[v][bi] * 1000 / sr + pad;
    }

    /* ---------------- lex.uz saytining boʻlaklash qoidalari (lx_splitText) — aynan koʻchirilgan ---------------- */
    private static final int[][] PRESETS = {{50, 100}, {70, 150}, {70, 200}, {70, 300}};
    private static final String SPLIT_BEFORE_CHARS = "«“(—";
    private static final Set<String> CONJ = new HashSet<>(Arrays.asList("ва", "ёки", "va", "yoki", "and", "or", "и", "или"));
    private static final String SPLIT_AFTER_CHARS = ".,;:!?»”—";

    static List<String> split(String text) {
        List<String[]> w = new ArrayList<>(); // [text, canBefore, canAfter, nextChars]
        for (String line : text.split("[\\n\\r\\t]+")) {
            if (line.trim().isEmpty()) continue;
            List<String> ws = new ArrayList<>();
            for (String x : line.split("[ \\u00A0]+")) if (!x.trim().isEmpty()) ws.add(x.trim());
            for (int i = 0; i < ws.size(); i++) {
                String x = ws.get(i);
                boolean before = i == 0 || SPLIT_BEFORE_CHARS.indexOf(x.charAt(0)) >= 0 || CONJ.contains(x);
                boolean after = i == ws.size() - 1 || SPLIT_AFTER_CHARS.indexOf(x.charAt(x.length() - 1)) >= 0 || CONJ.contains(x);
                w.add(new String[]{x, before ? "1" : "", after ? "1" : "", " "});
            }
            if (!w.isEmpty()) {
                String[] last = w.get(w.size() - 1);
                last[3] = ".,:;?!".indexOf(last[0].charAt(last[0].length() - 1)) >= 0 ? " \n" : ". \n";
            }
        }
        List<String> parts = new ArrayList<>();
        StringBuilder line = new StringBuilder(); int count = 0; int[] lim = PRESETS[0];
        List<String[]> cur = new ArrayList<>();
        for (String[] x : w) {
            int wl = x[0].length() + x[3].length();
            if (!x[2].isEmpty() && count + wl > lim[0]) {
                cur.add(x); count += wl;
                count = push(parts, cur); lim = PRESETS[Math.min(parts.size(), PRESETS.length - 1)]; continue;
            }
            if ((!x[1].isEmpty() && count > lim[0]) || count + wl > lim[1]) { count = push(parts, cur); lim = PRESETS[Math.min(parts.size(), PRESETS.length - 1)]; }
            cur.add(x); count += wl;
            if (count > lim[1]) { count = push(parts, cur); lim = PRESETS[Math.min(parts.size(), PRESETS.length - 1)]; }
        }
        push(parts, cur);
        return parts;
    }

    private static int push(List<String> parts, List<String[]> cur) {
        if (cur.isEmpty()) return 0;
        StringBuilder b = new StringBuilder(); for (String[] x : cur) b.append(x[0]).append(x[3]);
        String s = b.toString();
        if (!s.trim().isEmpty()) parts.add(s.replace('\n', ' ').trim());
        cur.clear();
        return 0;
    }

    /** Lex.uz da ishlatiladigan matn tozalash: HTML va koʻrinmas belgilar olib tashlanadi; qolgani xizmatning oʻzida qayta ishlanadi. */
    static String prepare(String raw) {
        return UzNorm.applyUser(raw).replaceAll("<[^>]*>", " ").replaceAll("[\\u200B\\uFEFF\\u00AD]", "").replace(' ', ' ');
    }
}
