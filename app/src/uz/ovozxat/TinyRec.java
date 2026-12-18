package uz.ovozxat;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * tinyasr sessiyasi, eski Vosk `Recognizer` bilan bir xil interfeysda:
 * acceptWaveForm / getResult / getPartialResult / getFinalResult / close.
 * Shu sababli MainActivity dagi diktovka oqimi oʻzgarishsiz qoladi.
 */
final class TinyRec {
    private long s;
    private final StringBuilder done = new StringBuilder(); // hali olinmagan yakuniy matn
    private String partial = "";
    private boolean ended;

    TinyRec(long models, String langs, int beam, boolean lowCpu) {
        s = Tiny.nSessionNew(models, langs, langs, beam, lowCpu);
    }

    boolean ok() { return s != 0; }

    /** Vosk mosligi uchun; tinyasr soʻz ishonchini bermaydi. */
    void setWords(boolean on) { }

    /** @param b 16-bit LE PCM, @param n baytlar soni. @return true — yakuniy natija tayyor. */
    boolean acceptWaveForm(byte[] b, int n) {
        if (s == 0 || n <= 0) return false;
        int m = n / 2;
        float[] f = new float[m];
        for (int i = 0, j = 0; i < m; i++, j += 2) {
            f[i] = ((short) ((b[j] & 0xFF) | (b[j + 1] << 8))) / 32768.0f;
        }
        return events(Tiny.nPush(s, f, m));
    }

    private boolean events(String json) {
        if (json == null) return false;
        boolean fin = false;
        try {
            JSONArray a = new JSONArray(json);
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o == null) continue;
                String t = o.optString("type");
                if ("commit".equals(t)) {
                    String w = words(o.optJSONArray("words"));
                    if (!w.isEmpty()) { if (done.length() > 0) done.append(' '); done.append(w); fin = true; }
                    partial = "";
                } else if ("replace".equals(t)) {
                    done.setLength(0);
                    done.append(words(o.optJSONArray("words")));
                    partial = "";
                    fin = done.length() > 0;
                } else if ("partial".equals(t)) {
                    String open = words(o.optJSONArray("open")), tail = words(o.optJSONArray("tail"));
                    partial = open.isEmpty() ? tail : (tail.isEmpty() ? open : open + " " + tail);
                }
            }
        } catch (Throwable ignored) { }
        return fin;
    }

    private static String words(JSONArray w) {
        if (w == null) return "";
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < w.length(); i++) {
            JSONObject o = w.optJSONObject(i);
            if (o == null) continue;
            String t = o.optString("text");
            if (t.isEmpty()) continue;
            if (b.length() > 0 && !o.optBoolean("join")) b.append(' ');
            b.append(t);
        }
        return uz(b.toString());
    }

    /** tinyasr oʻzbekcha lotinni ş/ç/ö/ğ bilan yozadi — standart imloga keltiramiz. */
    static String uz(String t) {
        if (t.indexOf('\u015f') < 0 && t.indexOf('\u00e7') < 0 && t.indexOf('\u00f6') < 0 && t.indexOf('\u011f') < 0
                && t.indexOf('\u015e') < 0 && t.indexOf('\u00c7') < 0 && t.indexOf('\u00d6') < 0 && t.indexOf('\u011e') < 0) return t;
        StringBuilder b = new StringBuilder(t.length() + 8);
        for (int i = 0; i < t.length(); i++) {
            char c = t.charAt(i);
            switch (c) {
                case '\u015f': b.append("sh"); break;   // ş
                case '\u015e': b.append("Sh"); break;   // Ş
                case '\u00e7': b.append("ch"); break;   // ç
                case '\u00c7': b.append("Ch"); break;   // Ç
                case '\u00f6': b.append("o\u02bb"); break; // ö -> oʻ
                case '\u00d6': b.append("O\u02bb"); break;
                case '\u011f': b.append("g\u02bb"); break; // ğ -> gʻ
                case '\u011e': b.append("G\u02bb"); break;
                default: b.append(c);
            }
        }
        return b.toString();
    }

    private static String json(String key, String val) {
        try { return new JSONObject().put(key, val).toString(); } catch (Throwable t) { return "{\"" + key + "\":\"\"}"; }
    }

    String getResult() { String t = done.toString(); done.setLength(0); return json("text", t); }
    String getPartialResult() { return json("partial", partial); }

    String getFinalResult() {
        if (s != 0 && !ended) { ended = true; events(Tiny.nFinish(s)); }
        String t = done.toString();
        if (t.isEmpty()) t = partial;
        done.setLength(0);
        partial = "";
        return json("text", t);
    }

    synchronized void close() {
        if (s != 0) { Tiny.nSessionFree(s); s = 0; }
    }
}
