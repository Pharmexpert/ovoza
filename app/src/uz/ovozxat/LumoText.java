package uz.ovozxat;

import android.content.Context;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 22.12.2026 — Lumo (tiny-voca) ning o'zbek fonemizatori, Java'ga ko'chirilgan.
 *
 * Manba: {@code tiny_voca/text.py} (Apache-2.0), 84 qator, qoidalarga asoslangan. Oflayn ovoz
 * uchun kerak: modelga matn emas, tovush raqamlari beriladi, va ularni telefonning o'zi
 * hisoblashi shart.
 *
 * MUHIM: belgilar ro'yxati va ularning TARTIBI modeldagi lug'at bilan bitta-bitta mos bo'lishi
 * kerak (vocab_size = 48). Tartib o'zgarsa — model boshqa tovushni o'qiydi. Shuning uchun
 * {@link #SYMBOLS} ni Python'dagi ketma-ketlikdan nusxa olingan holda qoldiring.
 */
final class LumoText {

    private static final String PAD = "<pad>", BOS = "<bos>", EOS = "<eos>", SP = "<sp>", UNK = "<unk>";

    /** Python: SPECIALS + PUNCTUATION + CONSONANTS + VOWELS — aynan shu tartibda. */
    static final String[] SYMBOLS = {
            PAD, BOS, EOS, SP, UNK,
            ",", ".", "?", "!", ";", ":", "\"", "'", "(", ")", "—", "…",
            "p", "b", "t", "d", "k", "ɡ", "q", "f", "v", "s", "z", "ʃ", "ʒ", "h", "x", "ɣ",
            "m", "n", "ŋ", "l", "r", "j", "tʃ", "dʒ", "ʔ",
            "a", "e", "i", "ɒ", "o", "u",
    };

    private static final Set<String> PUNCT = new HashSet<>();
    private static final Set<String> PHONES = new HashSet<>();
    private static final Set<String> VOWELS = new HashSet<>();
    private static final Map<String, Integer> ID = new HashMap<>();
    /** Harf (yoki ikki harfli birikma) → tovush. */
    private static final Map<String, String> MAP = new HashMap<>();

    static {
        for (int i = 0; i < SYMBOLS.length; i++) ID.put(SYMBOLS[i], i);
        String[] p = {",", ".", "?", "!", ";", ":", "\"", "'", "(", ")", "—", "…"};
        for (String s : p) PUNCT.add(s);
        String[] v = {"a", "e", "i", "ɒ", "o", "u"};
        for (String s : v) VOWELS.add(s);
        for (int i = 17; i < SYMBOLS.length; i++) PHONES.add(SYMBOLS[i]);   // undoshlar + unlilar
        String[][] m = {
                {"a", "a"}, {"b", "b"}, {"d", "d"}, {"e", "e"}, {"f", "f"}, {"g", "ɡ"}, {"h", "h"},
                {"i", "i"}, {"j", "dʒ"}, {"k", "k"}, {"l", "l"}, {"m", "m"}, {"n", "n"}, {"o", "ɒ"},
                {"p", "p"}, {"q", "q"}, {"r", "r"}, {"s", "s"}, {"t", "t"}, {"u", "u"}, {"v", "v"},
                {"x", "x"}, {"y", "j"}, {"z", "z"}, {"sh", "ʃ"}, {"ch", "tʃ"}, {"ng", "ŋ"},
                {"o'", "o"}, {"g'", "ɣ"}, {"'", "ʔ"}, {"c", "s"}, {"w", "v"},
        };
        for (String[] e : m) MAP.put(e[0], e[1]);
    }

    /** Ruscha o'zlashmalar: urg'udan oldingi «o» «a» bo'lib aytiladi (model → madel). */
    private static Map<String, String> loan;

    static synchronized void loadLoans(Context c) {
        if (loan != null) return;
        Map<String, String> out = new HashMap<>();
        try (InputStream in = c.getAssets().open("lumo/loan_o.json");
             BufferedReader r = new BufferedReader(new InputStreamReader(in, "UTF-8"))) {
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = r.readLine()) != null) sb.append(line);
            JSONObject w = new JSONObject(sb.toString()).getJSONObject("words");
            for (java.util.Iterator<String> it = w.keys(); it.hasNext(); ) {
                String k = it.next();
                out.put(k, w.optString(k, k));
            }
        } catch (Throwable ignored) {
            // ro'yxat bo'lmasa ham ishlaydi — faqat o'zlashmalar biroz boshqacha aytiladi
        }
        loan = out;
    }

    private static String respell(String word) {
        if (loan == null || loan.isEmpty()) return word;
        String r = loan.get(word);
        if (r != null) return r;
        // qo'shimchali shakl: «modeliman» → «madeliman». Python ham shunday qidiradi.
        for (int cut = word.length() - 1; cut > 3; cut--) {
            if (word.length() - cut > 6) continue;
            String base = loan.get(word.substring(0, cut));
            if (base != null) return base + word.substring(cut);
        }
        return word;
    }

    /** Natija: token raqamlari, urg'u belgilari va tanilmagan bo'laklar soni. */
    static final class Out {
        final long[] ids;
        final long[] stress;
        final int unknown;
        Out(long[] i, long[] s, int u) { ids = i; stress = s; unknown = u; }
        int size() { return ids.length; }
    }

    static String normalize(String text) {
        String t = Normalizer.normalize(text, Normalizer.Form.NFKC);
        StringBuilder sb = new StringBuilder(t.length());
        for (int i = 0; i < t.length(); i++) {
            char ch = t.charAt(i);
            switch (ch) {
                case '\u2018': case '\u2019': case '\u02BB': case '\u02BC':
                case '`': case '\u00B4': case '\u02B9': sb.append('\''); break;
                case '\u2013': sb.append('\u2014'); break;                      // – → —
                case '\u00AB': case '\u00BB': case '\u201C': case '\u201D': sb.append('"'); break;
                default: sb.append(ch);
            }
        }
        return sb.toString().toLowerCase(new java.util.Locale("uz")).replaceAll("\\s+", " ").trim();
    }

    private static boolean isWordChar(char c) { return c >= 'a' && c <= 'z'; }

    /**
     * Matnni tovush raqamlariga aylantiradi. Raqamlar oldindan so'z bilan yozilgan bo'lishi
     * kerak — model raqam o'qishni bilmaydi ({@link TtsText} shu ishni bajaradi).
     *
     * @return null — o'qiladigan o'zbekcha so'z topilmasa.
     */
    static Out phonemize(String text) {
        if (text == null) return null;
        String t = normalize(text);
        if (t.isEmpty()) return null;
        List<String> sym = new ArrayList<>();
        List<Long> str = new ArrayList<>();
        sym.add(BOS); str.add(0L);
        int unknown = 0;
        int i = 0, n = t.length();
        while (i < n) {
            char c = t.charAt(i);
            if (c == ' ') { i++; continue; }
            if (isWordChar(c)) {
                // Python: [a-z]+(?:'[a-z]*)*
                int j = i;
                while (j < n && (isWordChar(t.charAt(j)) || (t.charAt(j) == '\'' && j > i))) j++;
                while (j > i && t.charAt(j - 1) == '\'' && (j - i) == 1) j--;
                String piece = t.substring(i, j);
                i = j;
                if (PHONES.contains(last(sym))) { sym.add(SP); str.add(0L); }
                piece = respell(piece);
                List<String> ph = new ArrayList<>();
                int k = 0;
                while (k < piece.length()) {
                    String two = k + 2 <= piece.length() ? piece.substring(k, k + 2) : null;
                    String unit = (two != null && MAP.containsKey(two)) ? two : piece.substring(k, k + 1);
                    String got = MAP.get(unit);
                    if (got == null) { unknown++; got = UNK; }
                    ph.add(got);
                    k += unit.length();
                }
                int lastVowel = -1;
                for (int q = ph.size() - 1; q >= 0; q--) if (VOWELS.contains(ph.get(q))) { lastVowel = q; break; }
                for (int q = 0; q < ph.size(); q++) { sym.add(ph.get(q)); str.add(q == lastVowel ? 1L : 0L); }
                continue;
            }
            String one = String.valueOf(c);
            i++;
            if (PUNCT.contains(one)) {
                if (!one.equals(last(sym))) { sym.add(one); str.add(0L); }
            } else if (c == '-') {
                if (PHONES.contains(last(sym))) { sym.add(SP); str.add(0L); }
            } else if (!Character.isWhitespace(c)) {
                unknown++; sym.add(UNK); str.add(0L);
            }
        }
        boolean any = false;
        for (String s : sym) if (PHONES.contains(s)) { any = true; break; }
        if (!any) return null;
        sym.add(EOS); str.add(0L);
        long[] ids = new long[sym.size()], st = new long[sym.size()];
        for (int q = 0; q < sym.size(); q++) {
            Integer id = ID.get(sym.get(q));
            ids[q] = id == null ? ID.get(UNK) : id;
            st[q] = str.get(q);
        }
        return new Out(ids, st, unknown);
    }

    private static String last(List<String> l) { return l.isEmpty() ? "" : l.get(l.size() - 1); }

    private LumoText() {}
}
