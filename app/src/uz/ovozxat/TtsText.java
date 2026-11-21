package uz.ovozxat;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Ovozli oʻqish uchun matnni tayyorlash: belgilar va raqamlarni soʻzga aylantirish, oʻzbek kirill → lotin (onlayn ovoz uchun)
 *  va lex.uz uslubida boʻlaklash (birinchi boʻlak qisqa — tez boshlanadi; tinish belgisi yoki «va/yoki» oldidan boʻlinadi). */
final class TtsText {
    private TtsText() {}

    /* ---------------- normalizatsiya ---------------- */
    static String normalize(String raw, String lang) {
        if (raw == null) return "";
        boolean uz = "uz".equals(lang), ru = "ru".equals(lang);
        if (uz) raw = UzNorm.applyUser(raw);   // 11.13: foydalanuvchi talaffuz lugʻati
        String t = raw.replaceAll("<[^>]*>", " ")
                .replace("&nbsp;", " ").replace("&amp;", uz ? " va " : ru ? " и " : " and ")
                .replaceAll("[\\u200B\\uFEFF\\u00AD]", "").replace(' ', ' ');
        String[][] sym = {
            {"±", " ortiqcha-kam ", " плюс-минус ", " plus or minus "},
            {"°C", " daraja Selsiy ", " градусов Цельсия ", " degrees Celsius "},
            {"℃", " daraja Selsiy ", " градусов Цельсия ", " degrees Celsius "},
            {"°", " daraja ", " градусов ", " degrees "},
            {"α", " alfa ", " альфа ", " alpha "}, {"β", " beta ", " бета ", " beta "}, {"γ", " gamma ", " гамма ", " gamma "},
            {"δ", " delta ", " дельта ", " delta "}, {"µ", " mikro", " микро", " micro"}, {"μ", " mikro", " микро", " micro"},
            {"×", " koʻpaytirilgan ", " умножить на ", " times "}, {"≥", " katta yoki teng ", " больше или равно ", " greater than or equal to "},
            {"≤", " kichik yoki teng ", " меньше или равно ", " less than or equal to "}, {"≈", " taxminan ", " приблизительно ", " approximately "},
            {"%", " foiz", " процентов", " percent"}, {"№", " raqam ", " номер ", " number "}, {"§", " paragraf ", " параграф ", " section "},
        };
        int k = uz ? 1 : ru ? 2 : 3;
        t = tidy(t, uz ? "havola" : ru ? "ссылка" : "link");
        for (String[] r : sym) t = t.replace(r[0], r[k]);
        t = t.replaceAll("\\s+[—–]\\s+", ", ").replaceAll("[«»“”„]", "\"").replace("…", ".");
        t = t.replaceAll("(?<![\\p{L}])(?:pH|рН|pН)(?![\\p{L}])", uz ? "pe ash" : ru ? "пэ аш" : "p H");
        if (uz) t = uzNumbers(uzLegal(t));
        else if (ru) t = t.replaceAll("(?<=\\d)[,.](?=\\d)", " целых ");
        t = t.replaceAll("[ \\t]+", " ").replaceAll(" ([,.;:!?])", "$1").replaceAll(" *\\n *", "\n").trim();
        return t;
    }


    private static final Pattern CAPS = Pattern.compile("[\\p{L}]*\\p{Ll}\\p{Lu}[\\p{L}]*");
    /** 10.2.3: havolalar, «/ / /», belgi qatorlari va kichik bosh harf nuqsonlari («NewfouNdlaNd aNd») — ovoz ularni harfma-harf oʻqimasin. */
    static String tidy(String t, String link) {
        t = t.replaceAll("(?i)\\b(?:https?://|www\\.)\\s?[^\\s,;)\"»”]+", " " + link + " ")
             .replaceAll("\\b[\\w.+-]+@[\\w-]+\\.[\\w.]+\\b", " " + link + " ")
             .replaceAll("(?i)(?:(?:havola|ссылка|link)[ ,;.:]*){2,}", link + " ")
             .replaceAll("(?i)\\b(and|or)/(or|and)\\b", "$1 $2")
             .replaceAll("(?<=\\p{L})/(?=\\p{L})", " ")
             .replaceAll("\\s*/{2,}\\s*", " ")
             .replaceAll("(^|\\s)/(?=\\s|$)", " ")
             .replaceAll("[*_=~#|\\\\]{2,}", " ")
             .replaceAll("\\.{4,}", " ")
             .replaceAll("(^|\\s)[•·▪●◦■□►▸‣](?=\\s)", " ");
        Matcher m = CAPS.matcher(t); int n = 0; while (m.find() && n < 2) n++;
        if (n >= 2) {
            m = CAPS.matcher(t); StringBuffer b = new StringBuffer();
            while (m.find()) { String w = m.group(); String r = w.matches("^(?:Mc|Mac|O').*") ? w : w.charAt(0) + w.substring(1).toLowerCase(Locale.ROOT); m.appendReplacement(b, Matcher.quoteReplacement(r)); }
            m.appendTail(b); t = b.toString();
        }
        return t;
    }

    /** 10.2.3: gap oxiridagi pauza (ms, 1× tezlikda) — tinish belgisiga qarab; sarlavha/belgisiz qatordan keyin uzunroq. */
    static int endPause(String t) {
        String s = t == null ? "" : t.trim().replaceAll("[\"»”’')\\]]+$", "");
        if (s.isEmpty()) return 0;
        char c = s.charAt(s.length() - 1);
        if (c == '?' || c == '!') return 380;
        if (c == '.' || c == '…') return 300;
        if (c == ':' || c == ';') return 220;
        if (c == ',') return 120;
        return 420;
    }

    private static final String[] MON = {"yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"};
    /** lex.uz matnlari: sanalar (04.01.2016 → 2016-yil 4-yanvar) va hujjat turlari qisqartmalari. */
    private static String uzLegal(String t) {
        Matcher m = Pattern.compile("(?<![\\d.])(\\d{1,2})\\.(\\d{1,2})\\.((?:19|20)\\d{2})(?:\\s*(?:й\\.|y\\.|йил|yil)(?![\\p{L}]))?").matcher(t);
        StringBuffer b = new StringBuffer();
        while (m.find()) {
            int d = Integer.parseInt(m.group(1)), mo = Integer.parseInt(m.group(2));
            String r = d >= 1 && d <= 31 && mo >= 1 && mo <= 12 ? m.group(3) + "-yil " + d + "-" + MON[mo - 1] : m.group();
            m.appendReplacement(b, Matcher.quoteReplacement(r));
        }
        m.appendTail(b); t = b.toString();
        t = t.replaceAll("(?<![\\p{L}])(?:ЎРҚ|OʻRQ|O'RQ|O‘RQ|ПФ|PF|ПҚ|PQ)-(\\d+)-(?:сонли|sonli)", "$1-sonli");
        t = t.replaceAll("(?<![\\p{L}])(?:ЎРҚ|OʻRQ|O'RQ|O‘RQ)-(\\d+)-(?:сон|son)(?![\\p{L}])", "Oʻzbekiston Respublikasi Qonuni, $1-son");
        t = t.replaceAll("(?<=\\d)/(?=\\d)", " ");
        t = t.replaceAll("(?<![\\p{L}])(?:ПФ|PF)-(\\d+)-(?:сон|son)(?![\\p{L}])", "Prezident Farmoni, $1-son");
        t = t.replaceAll("(?<![\\p{L}])(?:ПҚ|PQ)-(\\d+)-(?:сон|son)(?![\\p{L}])", "Prezident qarori, $1-son");
        t = t.replaceAll("(?<![\\p{L}])(?:ВМҚ|VMQ)", "Vazirlar Mahkamasining qarori");
        t = t.replaceAll("(?<![\\p{L}])(?:ЎзР|OʻzR|O'zR)(?![\\p{L}])", "Oʻzbekiston Respublikasi");
        return t;
    }

    /** Oʻzbekcha: 0,05 → «nol butun nol besh» va boshqalar (raqamlar soʻzga ovoz dvijogining oʻzida aylanadi). */
    private static String uzNumbers(String t) {
        Matcher m = Pattern.compile("(?<![\\d.,])(\\d+)([.,])(\\d+)(?![\\d.,]*\\d)").matcher(t);
        StringBuffer b = new StringBuffer();
        while (m.find()) {
            String ip = m.group(1), sep = m.group(2), dp = m.group(3);
            if (".".equals(sep) && dp.length() == 3 && !ip.equals("0")) { m.appendReplacement(b, Matcher.quoteReplacement(m.group())); continue; } // 1.000 kabi minglik ajratuvchi
            StringBuilder r = new StringBuilder(ip.equals("0") ? "nol" : ip).append(" butun ");
            int i = 0; while (i < dp.length() - 1 && dp.charAt(i) == '0') { r.append("nol "); i++; }
            r.append(dp.substring(i));
            m.appendReplacement(b, Matcher.quoteReplacement(r.toString()));
        }
        m.appendTail(b);
        return b.toString().replaceAll("(?<![\\d\\p{L}])0(?![\\d])", "nol");
    }

    /* ---------------- oʻzbek kirill → lotin ---------------- */
    static boolean hasCyr(String s) { for (int i = 0; i < s.length(); i++) { char c = s.charAt(i); if (c >= 0x400 && c <= 0x4FF) return true; } return false; }

    static String uzCyrToLat(String s) {
        StringBuilder o = new StringBuilder(s.length() + 16);
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i); boolean up = Character.isUpperCase(c); char l = Character.toLowerCase(c);
            char prev = i > 0 ? Character.toLowerCase(s.charAt(i - 1)) : ' ';
            boolean wordStart = !Character.isLetter(prev);
            String r;
            switch (l) {
                case 'а': r = "a"; break; case 'б': r = "b"; break; case 'в': r = "v"; break; case 'г': r = "g"; break; case 'д': r = "d"; break;
                case 'е': r = wordStart || "аеёиоуэюяў".indexOf(prev) >= 0 ? "ye" : "e"; break;
                case 'ё': r = "yo"; break; case 'ж': r = "j"; break; case 'з': r = "z"; break; case 'и': r = "i"; break; case 'й': r = "y"; break;
                case 'к': r = "k"; break; case 'л': r = "l"; break; case 'м': r = "m"; break; case 'н': r = "n"; break; case 'о': r = "o"; break;
                case 'п': r = "p"; break; case 'р': r = "r"; break; case 'с': r = "s"; break; case 'т': r = "t"; break; case 'у': r = "u"; break;
                case 'ф': r = "f"; break; case 'х': r = "x"; break; case 'ц': r = wordStart ? "s" : "ts"; break; case 'ч': r = "ch"; break;
                case 'ш': r = "sh"; break; case 'щ': r = "sh"; break; case 'ъ': r = "ʼ"; break; case 'ь': r = ""; break; case 'ы': r = "i"; break;
                case 'э': r = "e"; break; case 'ю': r = "yu"; break; case 'я': r = "ya"; break;
                case 'ў': r = "oʻ"; break; case 'қ': r = "q"; break; case 'ғ': r = "gʻ"; break; case 'ҳ': r = "h"; break;
                default: o.append(c); continue;
            }
            if (up && !r.isEmpty()) {
                boolean nextUp = i + 1 < s.length() && Character.isUpperCase(s.charAt(i + 1));
                r = nextUp || r.length() == 1 ? r.toUpperCase(Locale.ROOT) : Character.toUpperCase(r.charAt(0)) + r.substring(1);
            }
            o.append(r);
        }
        return o.toString();
    }

    /** Onlayn oʻzbek ovozi faqat lotin yozuvini oʻqiydi; ruscha matn bilan aralashgan boʻlsa ham oʻzbekcha deb olinadi. */
    static String forOnline(String text, String lang) {
        return "uz".equals(lang) && hasCyr(text) ? uzCyrToLat(text) : text;
    }

    /* ---------------- boʻlaklash (lex.uz gʻoyasi: birinchi boʻlak qisqa — ovoz tez boshlanadi, keyingilari uzunroq) ---------------- */
    private static final int[][] PRESETS = {{50, 160}, {80, 260}, {100, 380}};
    private static final Set<String> CONJ = new HashSet<>(Arrays.asList("ва", "ёки", "va", "yoki", "and", "or", "и", "или", "lekin", "ammo", "но", "лекин", "аммо", "but"));

    static List<String> split(String text) { return split(text, 1); }

    /** Boʻlak chegarasi ustuvorligi: gap oxiri (. ! ?) → (; :) → vergul → «va/yoki» oldi → boʻsh joy. Ibora oʻrtasida kesilmaydi.
     *  scale: 1 = jonli oʻqish; 3 — hujjatni MP3 ga aylantirishda (kamroq soʻrov). */
    static List<String> split(String text, int scale) {
        List<String> out = new ArrayList<>();
        for (String para : text.split("\\s*[\\n\\r]+\\s*")) {
            String p = para.trim(); if (p.isEmpty()) continue;
            if (".,:;?!".indexOf(p.charAt(p.length() - 1)) < 0) p = p + ".";
            while (!p.isEmpty()) {
                int[] lim = PRESETS[Math.min(out.size(), PRESETS.length - 1)];
                int min = lim[0] * scale, max = lim[1] * scale;
                if (p.length() <= max) { out.add(p); break; }
                int cut = best(p, min, max);
                out.add(p.substring(0, cut).trim()); p = p.substring(cut).trim();
            }
        }
        return out;
    }

    private static int best(String p, int min, int max) {
        int[] score = new int[1]; int bestPos = -1, bestScore = -1;
        for (int i = Math.min(max, p.length() - 1); i >= min; i--) {
            char c = p.charAt(i - 1); if (p.charAt(i) != ' ') continue;
            int sc = ".!?".indexOf(c) >= 0 ? 5 : ";:".indexOf(c) >= 0 ? 4 : c == ',' ? 3 : 0;
            if (sc == 0) { int e = p.indexOf(' ', i + 1); String nw = p.substring(i + 1, e < 0 ? p.length() : e).toLowerCase(Locale.ROOT); if (CONJ.contains(nw)) sc = 2; }
            if (sc > bestScore) { bestScore = sc; bestPos = i; if (sc == 5) break; }
        }
        if (bestScore >= 2) return bestPos + 1;
        int sp = p.lastIndexOf(' ', max); return sp > min / 2 ? sp + 1 : max;
    }
}
