package uz.ovozxat;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Oflayn oʻzbekcha ovoz (VITS, kirill alifbosi) uchun matnni «oʻqiladigan» shaklga keltirish.
 *  Model faqat oʻzbek kirill harflari va boʻsh joyni biladi: raqam, belgi, lotin, qisqartma — barchasi soʻzga aylantiriladi.
 *  Qoidalar: tartib sonlar (1-modda → биринчи модда), sanalar, kasrlar (0,5 → нол бутун ўндан беш), foiz, oʻlchov birliklari,
 *  rim raqamlari, qisqartmalar lugʻati, harflab oʻqiladigan abbreviaturalar, lotin → kirill, apostrof turlari. */
final class UzNorm {
    private UzNorm() {}

    static final Locale UZ = new Locale("uz");
    private static final String[] ONE = {"нол", "бир", "икки", "уч", "тўрт", "беш", "олти", "етти", "саккиз", "тўққиз"};
    private static final String[] TEN = {"", "ўн", "йигирма", "ўттиз", "қирқ", "эллик", "олтмиш", "етмиш", "саксон", "тўқсон"};
    private static final String[] MON = {"январ", "феврал", "март", "апрел", "май", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"};

    /* ---------------- sonlar ---------------- */
    static String num(long n) {
        if (n < 0) return "минус " + num(-n);
        if (n < 10) return ONE[(int) n];
        if (n < 100) { int t = (int) (n / 10), u = (int) (n % 10); return TEN[t] + (u > 0 ? " " + ONE[u] : ""); }
        if (n < 1000) { int h = (int) (n / 100); long r = n % 100; return ONE[h] + " юз" + (r > 0 ? " " + num(r) : ""); }
        String[] big = {"минг", "миллион", "миллиард", "триллион"}; long[] div = {1000L, 1000000L, 1000000000L, 1000000000000L};
        for (int i = 3; i >= 0; i--) if (n >= div[i]) { long q = n / div[i], r = n % div[i]; return num(q) + " " + big[i] + (r > 0 ? " " + num(r) : ""); }
        return String.valueOf(n);
    }
    /** Raqamlar qatorini soʻz bilan (juda uzun boʻlsa — raqamma-raqam). */
    static String numStr(String d) {
        d = d.replaceAll("[^0-9]", "");
        if (d.isEmpty()) return "";
        if (d.length() > 15 || (d.length() > 1 && d.charAt(0) == '0')) { StringBuilder b = new StringBuilder(); for (char c : d.toCharArray()) b.append(ONE[c - '0']).append(' '); return b.toString().trim(); }
        return num(Long.parseLong(d));
    }
    /** Tartib son: бир → биринчи, икки → иккинчи, олти → олтинчи, тўрт → тўртинчи. */
    static String ord(String cardinal) {
        String c = cardinal.trim();
        if (c.endsWith("нол")) return c + "инчи";
        char last = c.charAt(c.length() - 1);
        return c + ("аеёиоуэюяў".indexOf(last) >= 0 ? "нчи" : "инчи");
    }
    /** Kasr qismi: 1 xona — ўндан, 2 — юздан, 3 — мингдан … */
    private static String frac(String ip, String dp) {
        String[] den = {"ўндан", "юздан", "мингдан", "ўн мингдан", "юз мингдан", "миллиондан"};
        String i = numStr(ip.replaceAll("[\\s\\u00A0]", ""));
        if (dp.length() > den.length) return i + " бутун " + numStr(dp);
        String f = dp.replaceFirst("^0+(?=\\d)", "");
        if (f.equals("0")) return i + " бутун нол";
        return i + " бутун " + den[dp.length() - 1] + " " + numStr(f);
    }

    /* ---------------- lugʻatlar ---------------- */
    private static final Map<String, String> ABBR = new HashMap<>();
    private static final Map<String, String> UNIT = new HashMap<>();
    static {
        String[][] a = {
            {"ЎзР", "Ўзбекистон Республикаси"}, {"ЎЗР", "Ўзбекистон Республикаси"}, {"OʻzR", "Ўзбекистон Республикаси"},
            {"АҚШ", "Америка Қўшма Штатлари"}, {"AQSH", "Америка Қўшма Штатлари"}, {"МДҲ", "Мустақил Давлатлар Ҳамдўстлиги"},
            {"ЖССТ", "Жаҳон соғлиқни сақлаш ташкилоти"}, {"JSST", "Жаҳон соғлиқни сақлаш ташкилоти"}, {"ВОЗ", "Жаҳон соғлиқни сақлаш ташкилоти"},
            {"WHO", "Жаҳон соғлиқни сақлаш ташкилоти"}, {"БМТ", "Бирлашган Миллатлар Ташкилоти"}, {"BMT", "Бирлашган Миллатлар Ташкилоти"},
            {"ЕОИИ", "Евроосиё иқтисодий иттифоқи"}, {"ЕАЭС", "Евроосиё иқтисодий иттифоқи"}, {"ДФ", "Давлат фармакопеяси"},
            {"ВМҚ", "Вазирлар Маҳкамасининг қарори"}, {"VMQ", "Вазирлар Маҳкамасининг қарори"}, {"ВМ", "Вазирлар Маҳкамаси"},
            {"ЎРҚ", "Ўзбекистон Республикаси Қонуни"}, {"OʻRQ", "Ўзбекистон Республикаси Қонуни"},
            {"ПФ", "Президент Фармони"}, {"PF", "Президент Фармони"}, {"ПҚ", "Президент қарори"}, {"PQ", "Президент қарори"},
            {"ТошДУ", "Тошкент давлат университети"}, {"ЎзМУ", "Ўзбекистон Миллий университети"}, {"ФА", "Фанлар академияси"},
            {"pH", "пэ аш"}, {"рН", "пэ аш"}, {"ДНК", "дэ эн ка"}, {"РНК", "эр эн ка"}, {"DNA", "дэ эн ка"}, {"RNA", "эр эн ка"},
            {"IT", "ай ти"}, {"AI", "сунъий интеллект"}, {"OK", "окей"}, {"USB", "ю эс би"}, {"SMS", "эс эм эс"}, {"PDF", "пе де эф"},
            {"GMP", "жи эм пи"}, {"ISO", "исо"}, {"ICH", "ай си эйч"}, {"USP", "ю эс пи"}, {"EDQM", "и ди кю эм"},
        };
        for (String[] r : a) ABBR.put(r[0], r[1]);
        String[][] u = {
            {"мг", "миллиграмм"}, {"mg", "миллиграмм"}, {"мкг", "микрограмм"}, {"mkg", "микрограмм"}, {"mcg", "микрограмм"}, {"µg", "микрограмм"}, {"μg", "микрограмм"},
            {"г", "грамм"}, {"g", "грамм"}, {"гр", "грамм"}, {"кг", "килограмм"}, {"kg", "килограмм"}, {"т", "тонна"},
            {"мл", "миллилитр"}, {"ml", "миллилитр"}, {"мкл", "микролитр"}, {"µl", "микролитр"}, {"л", "литр"}, {"l", "литр"}, {"дл", "децилитр"},
            {"км", "километр"}, {"km", "километр"}, {"м", "метр"}, {"m", "метр"}, {"см", "сантиметр"}, {"cm", "сантиметр"}, {"мм", "миллиметр"}, {"mm", "миллиметр"},
            {"мкм", "микрометр"}, {"µm", "микрометр"}, {"нм", "нанометр"}, {"nm", "нанометр"},
            {"ммоль", "миллимоль"}, {"mmol", "миллимоль"}, {"моль", "моль"}, {"mol", "моль"}, {"М", "моляр"},
            {"соат", "соат"}, {"ч", "соат"}, {"h", "соат"}, {"мин", "минут"}, {"min", "минут"}, {"сек", "секунд"}, {"с", "секунд"}, {"s", "секунд"},
            {"МЕ", "халқаро бирлик"}, {"ХБ", "халқаро бирлик"}, {"IU", "халқаро бирлик"}, {"ЕД", "бирлик"},
            {"кВт", "киловатт"}, {"Вт", "ватт"}, {"W", "ватт"}, {"В", "вольт"}, {"V", "вольт"}, {"Гц", "герц"}, {"Hz", "герц"}, {"МГц", "мегагерц"},
            {"сўм", "сўм"}, {"so'm", "сўм"}, {"$", "доллар"}, {"€", "евро"}, {"₽", "рубль"},
            {"mg/ml", "миллиграмм миллилитрга"}, {"мг/мл", "миллиграмм миллилитрга"}, {"mg/kg", "миллиграмм килограммга"}, {"мг/кг", "миллиграмм килограммга"},
            {"g/l", "грамм литрга"}, {"г/л", "грамм литрга"}, {"mmol/l", "миллимоль литрга"}, {"ммоль/л", "миллимоль литрга"}, {"km/h", "километр соатига"}, {"км/соат", "километр соатига"}, {"km/soat", "километр соатига"}, {"км/ч", "километр соатига"},
            {"MB", "мегабайт"}, {"МБ", "мегабайт"}, {"GB", "гигабайт"}, {"ГБ", "гигабайт"}, {"KB", "килобайт"}, {"КБ", "килобайт"},
            {"Па", "паскал"}, {"кПа", "килопаскал"}, {"бар", "бар"}, {"об/мин", "айланиш минутига"}, {"rpm", "айланиш минутига"},
        };
        for (String[] r : u) UNIT.put(r[0], r[1]);
    }

    /* ---------------- foydalanuvchi talaffuz lugʻati ---------------- */
    private static volatile List<Object[]> USER = new ArrayList<>();
    static volatile boolean userLoaded = false;
    /** Har qatorda: «yozilishi = oʻqilishi» (masalan: «Ph. Eur. = Yevropa farmakopeyasi»). # bilan boshlangan qator — izoh. */
    static void setUser(String spec) {
        List<Object[]> l = new ArrayList<>();
        if (spec != null) for (String line : spec.split("\n")) {
            int i = line.indexOf('='); if (i <= 0 || line.trim().startsWith("#")) continue;
            String k = line.substring(0, i).trim(), v = line.substring(i + 1).trim(); if (k.isEmpty()) continue;
            k = k.replaceAll("(?i)([og])[ʻ‘’`´'ʼ‛]", "$1ʻ");
            l.add(new Object[]{Pattern.compile("(?<![\\p{L}\\d])" + Pattern.quote(k) + "(?![\\p{L}\\d])", Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE), " " + v + " "});
        }
        l.sort((a, b) -> ((Pattern) b[0]).pattern().length() - ((Pattern) a[0]).pattern().length());
        USER = l; userLoaded = true;
    }
    private static String user(String t) {
        for (Object[] r : USER) t = ((Pattern) r[0]).matcher(t).replaceAll(java.util.regex.Matcher.quoteReplacement((String) r[1]));
        return t;
    }
    /** 11.13: foydalanuvchi lugʻatini onlayn/telefon TTS matniga ham qoʻllash (oflayn UzTts — normalize() ichida). */
    static String applyUser(String t) {
        if (t == null || USER.isEmpty()) return t;
        return user(t.replaceAll("(?i)([og])[ʻ‘’`´'ʼ‛]", "$1ʻ"));
    }
    /** 11.13: gaplar orasidagi pauza koeffitsienti (Sozlamalar → Ovoz → «Gaplar orasidagi pauza»): 0,5–2,5. */
    static volatile float pauseK = 1f;
    static int pause(int ms) { return Math.round(ms * pauseK); }

    /* ---------------- asosiy funksiya ---------------- */
    /** Matn → kirill, faqat soʻz va tinish belgilari (pauza uchun). */
    static String normalize(String raw) {
        if (raw == null) return "";
        String t = raw.replaceAll("<[^>]*>", " ").replace("&nbsp;", " ").replace("&amp;", " ва ").replace("&quot;", "\"")
                .replaceAll("[\\u200B-\\u200D\\uFEFF\\u00AD]", "")
                .replace(' ', ' ').replace(' ', ' ').replace(' ', ' ');
        // apostroflar: oʻ gʻ (ʻ ‘ ’ ` ´ ' ʼ) → yagona belgi
        t = t.replaceAll("(?i)([og])[ʻ‘’`´'ʼ‛]", "$1ʻ").replaceAll("[‘’`´ʼ‛]", "'");
        t = t.replaceAll("[“”„«»]", "\"").replace("…", ".").replace("−", "-").replace("–", " – ").replace("—", " – ");
        t = user(t);
        // URL, e-mail
        t = t.replaceAll("\\S+@\\S+\\.\\w+", " электрон почта манзили "); t = url(t);
        t = extra(t);
        t = symbols(t);
        t = dates(t);
        t = legal(t);
        t = numbers(t);
        t = romans(t);
        t = words(t);
        t = t.replaceAll("[ \\t]+", " ").replaceAll(" ([,.;:!?])", "$1").replaceAll(" *\\n *", "\n").trim();
        return t;
    }


    /* ---------------- UzNorm 2.0: qoʻshimcha qoidalar (uznorm.py bilan bir xil) ---------------- */
    private static final String UP = "A-ZА-ЯЁЎҚҒҲ", LO = "a-zа-яёўқғҳʻ'";
    private static final String TLD = "uz|com|org|net|ru|cloud|io|gov|edu|info|app|ai|me|tv|dev";
    private static final Pattern URL = Pattern.compile("(?i)(?:https?://)?((?:www\\.)?(?:[A-Za-z0-9-]+\\.)+(?:" + TLD + "))(?![A-Za-z0-9-])(?:/[^\\s]*[^\\s.,;:!?)\"])?");
    private static String url(String t) {
        Matcher m = URL.matcher(t); StringBuffer b = new StringBuffer();
        while (m.find()) { String h = m.group(1).toLowerCase(Locale.ROOT); if (h.startsWith("www.")) h = h.substring(4);
            m.appendReplacement(b, Matcher.quoteReplacement(" " + String.join(" нуқта ", h.split("\\.")) + " ")); }
        m.appendTail(b); return b.toString();
    }
    private static final Map<String, String> CUR = new HashMap<>(), EL = new HashMap<>();
    static {
        CUR.put("$", "доллар"); CUR.put("€", "евро"); CUR.put("₽", "рубль"); CUR.put("£", "фунт стерлинг");
        String[] e = {"H", "аш", "O", "о", "C", "це", "N", "эн", "S", "эс", "P", "пэ", "K", "калий", "Na", "натрий", "Cl", "хлор", "Ca", "кальций",
            "Mg", "магний", "Fe", "феррум", "Cu", "купрум", "Zn", "цинк", "Al", "алюминий", "Ag", "аргентум", "Br", "бром", "I", "йод",
            "F", "фтор", "Si", "силициум", "Mn", "марганец", "Li", "литий", "Ba", "барий", "Hg", "гидраргирум", "Pb", "плюмбум", "Au", "аурум", "B", "бор"};
        for (int i = 0; i < e.length; i += 2) EL.put(e[i], e[i + 1]);
    }
    private static final String ROMW = "jahon|жаҳон|чақириқ|chaqiriq|съезд|syezd|қурултой|quriltoy|сессия|sessiya|олимпиада|olimpiada|конференция|konferensiya|форум|forum|пленум|plenum";
    private static String dat(String w) { return w + (w.endsWith("қ") ? "қа" : w.endsWith("к") ? "ка" : "га"); }
    interface Fn { String f(Matcher m); }
    private static String sub(String t, String rx, Fn fn) {
        Matcher m = Pattern.compile(rx).matcher(t); StringBuffer b = new StringBuffer();
        while (m.find()) m.appendReplacement(b, Matcher.quoteReplacement(fn.f(m)));
        m.appendTail(b); return b.toString();
    }
    private static String romVal(String r) {
        int v = 0; String rest = r;
        for (int k = 0; k < ROM.length && !rest.isEmpty(); ) { if (rest.startsWith(ROM[k])) { v += ROMV[k]; rest = rest.substring(ROM[k].length()); } else k++; }
        return rest.isEmpty() && v > 0 ? ord(num(v)) : null;
    }
    private static String chem(String tok) {
        Matcher p = Pattern.compile("([A-Z][a-z]?)(\\d*)").matcher(tok); StringBuilder chk = new StringBuilder(), out = new StringBuilder(" ");
        int n = 0; boolean dig = false, two = false;
        while (p.find()) { String a = p.group(1), d = p.group(2); chk.append(a).append(d); n++;
            if (!EL.containsKey(a)) return tok; if (!d.isEmpty()) dig = true; if (a.length() == 2) two = true;
            out.append(n > 1 ? " " : "").append(EL.get(a)); if (!d.isEmpty()) out.append(" ").append(num(Long.parseLong(d))); }
        if (!chk.toString().equals(tok) || n < 2 || !dig && !two) return tok;
        return out.append(" ").toString();
    }
    private static String extra(String t) {
        /* 11.9: nuqtali qisqartmalar va farmakopeyalar (Akmal sohasi): «va h.k.», «va b.», «sh.k.», «Ph. Eur.», «USP–NF», «Ph. Int.» */
        t = t.replaceAll("(?iu)\\b(?:h\\.\\s?k|ҳ\\.\\s?к)\\.", "ҳоказо");
        t = t.replaceAll("(?iu)\\b(?:sh\\.\\s?k|ш\\.\\s?к)\\.", "шу кабилар");
        t = t.replaceAll("(?iu)\\b(va|ва)\\s+(?:b|б)\\.(?=\\s|$|[,;)])", "$1 бошқалар");
        t = t.replaceAll("(?u)\\bPh\\.?\\s?Eur\\.?", "Европа фармакопеяси");
        t = t.replaceAll("(?u)\\bPh\\.?\\s?Int\\.?", "Халқаро фармакопея");
        t = t.replaceAll("(?u)\\bUSP[-–\\s]?NF\\b", "ю эс пи эн эф");
        t = t.replaceAll("(?u)\\bEAEU\\b|\\bEAEC\\b", "Евроосиё иқтисодий иттифоқи");
        /* «COVID-19» → «COVID 19» (chiziqcha oʻqilmasin); «2026 y.» → «2026 йил» */
        t = t.replaceAll("(?u)([\\p{L}])-(\\d)", "$1 $2");
        t = t.replaceAll("(?u)(\\d)\\s?(?:y|й)\\.(?=\\s|$|[,;)])", "$1 йил");
        /* vaqt + qoʻshimcha: «14:30 da» → «14:30да» (bitta soʻz boʻlib oʻqilsin) */
        t = t.replaceAll("(?u)(\\b\\d{1,2}:\\d{2})\\s+(da|dan|gacha|ga|да|дан|гача|га)\\b", "$1$2");
        t = sub(t, "([$€₽£])\\s?(\\d{1,3}(?: \\d{3})+|\\d+(?:[.,]\\d+)?)", m -> " " + m.group(2) + " " + CUR.get(m.group(1)) + " ");
        t = t.replaceAll("(\\d)\\s*(mlrd|млрд)\\.?(?![\\p{L}])", "$1 миллиард");
        t = t.replaceAll("(\\d)\\s*(mln|млн)\\.?(?![\\p{L}])", "$1 миллион");
        t = t.replaceAll("(\\d)\\s*(trln|трлн)\\.?(?![\\p{L}])", "$1 триллион");
        t = sub(t, "(?<![\\d:])(\\d{1,4}):(\\d{1,4})(?=\\s*(?:nisbat|нисбат))", m -> " " + dat(num(Long.parseLong(m.group(1)))) + " " + num(Long.parseLong(m.group(2))) + " ");
        t = sub(t, "(?<![\\d/.,])(\\d{1,3})/(\\d{1,3})(?![\\d/])", m -> Integer.parseInt(m.group(2)) > 0 ? " " + num(Long.parseLong(m.group(2))) + "дан " + num(Long.parseLong(m.group(1))) + " " : m.group());
        t = t.replaceAll("(?<=[\\d\\s])=(?=[\\s\\d-])", " тенг ");
        t = t.replaceAll("(?<=\\d)\\s*>\\s*(?=-?\\d)", " катта ").replaceAll("(?<=\\d)\\s*<\\s*(?=-?\\d)", " кичик ");
        t = sub(t, "(?<![\\d.])(\\d+(?:\\.\\d+){2,})(?![\\d])", m -> { String[] p = m.group(1).split("\\.");
            if (p.length == 3 && p[2].length() == 4 && p[0].length() <= 2 && p[1].length() <= 2) return m.group(); return String.join(" нуқта ", p); });
        String[][] ad = {{"sh|ш", "шаҳри"}, {"t|т|tum|тум", "тумани"}, {"vil|вил", "вилояти"}, {"koʻch|кўч", "кўчаси"}, {"mah|маҳ", "маҳалласи"}};
        for (String[] a : ad) t = t.replaceAll("([" + UP + "][" + LO + "]+)\\s+(?:" + a[0] + ")\\.", "$1 " + a[1]);
        t = t.replaceAll("(\\d)-(kv|кв)\\.", "$1-мавзе");
        Fn rom = m -> { String v = romVal(m.group(2)); return v == null ? m.group() : m.group(1) + v; };
        t = sub(t, "([" + UP + "][" + LO + "]{2,} )(I{1,3}|IV|VI{0,3}|IX|XI{0,3})(?![" + UP + LO + "\\d])", rom);
        t = sub(t, "(?<![\\p{L}])()([IVXLC]{1,7})(?![\\p{L}])(?=\\s*-?\\s*(?:" + ROMW + "))", rom);
        t = sub(t, "(?<![\\p{L}\\d])((?:[A-Z][a-z]?\\d*){2,})(?![\\p{L}\\d])", m -> chem(m.group(1)));
        return t;
    }

    private static String symbols(String t) {
        String[][] s = {
            {"±", " плюс минус "}, {"°C", " даража Цельсий "}, {"℃", " даража Цельсий "}, {"°", " даража "}, {"‰", " промилле"},
            {"≥", " катта ёки тенг "}, {"≤", " кичик ёки тенг "}, {"≈", " тахминан "}, {"≠", " тенг эмас "}, {"×", " кўпайтирилган "},
            {"÷", " бўлинган "}, {"∑", " йиғинди "}, {"√", " илдиз "}, {"∞", " чексизлик "}, {"→", " "}, {"←", " "},
            {"α", " альфа "}, {"β", " бета "}, {"γ", " гамма "}, {"δ", " дельта "}, {"λ", " лямбда "}, {"π", " пи "}, {"σ", " сигма "}, {"Δ", " дельта "}, {"Ω", " ом "},
            {"№", " рақам "}, {"§", " параграф "}, {"&", " ва "}, {"@", " эт "}, {"©", " "}, {"®", " "}, {"™", " "}, {"*", " "}, {"_", " "}, {"|", ", "}, {"•", ", "}, {"·", " "},
        };
        for (String[] r : s) t = t.replace(r[0], r[1]);
        // µ, μ — mikro old qoʻshimchasi (µg kabi birliklarda lugʻatdan oʻqiladi)
        return t;
    }

    private static String dates(String t) {
        // 04.01.2016 [й.|yil] → 2016 йил 4 январ (tartib)
        Matcher m = Pattern.compile("(?<![\\d.])(\\d{1,2})\\.(\\d{1,2})\\.((?:19|20)\\d{2})(?:\\s*(?:й\\.|y\\.|йил|yil)(даги|dagi|да|da|дан|dan)?(?![\\p{L}]))?").matcher(t);
        StringBuffer b = new StringBuffer();
        while (m.find()) {
            int d = Integer.parseInt(m.group(1)), mo = Integer.parseInt(m.group(2));
            String suf = m.group(4) == null ? "" : toCyr(m.group(4));
            String r = d >= 1 && d <= 31 && mo >= 1 && mo <= 12 ? " " + ord(num(Long.parseLong(m.group(3)))) + " йил " + ord(num(d)) + " " + MON[mo - 1] + suf + " " : m.group();
            m.appendReplacement(b, Matcher.quoteReplacement(r));
        }
        m.appendTail(b); t = b.toString();
        t = times(t);
        // 14:30 → ўн тўрт ўттиз
        m = Pattern.compile("(?<![\\d:])([01]?\\d|2[0-3]):([0-5]\\d)(?![\\d:])").matcher(t); b = new StringBuffer();
        while (m.find()) { int mm = Integer.parseInt(m.group(2)); m.appendReplacement(b, Matcher.quoteReplacement(" " + num(Integer.parseInt(m.group(1))) + (mm == 0 ? " нол нол" : (mm < 10 ? " нол " : " ") + num(mm)) + " ")); }
        m.appendTail(b);
        return b.toString();
    }

    private static String legal(String t) {
        // ЎРҚ-123-сон, ПФ-5-сон → «… Қонуни, бир юз йигирма учинчи сон»
        Matcher m = Pattern.compile("(?iu)(?<![\\p{L}])(ЎРҚ|OʻRQ|O'RQ|ПФ|PF|ПҚ|PQ|ВМҚ|VMQ)[\\s-]*(\\d+)[\\s-]*(сонли|sonli|сон|son)?(?![\\p{L}])(\\s+(?:қарори|фармони|қонуни|қарор|фармон|қонун|qarori|farmoni|qonuni|qaror|farmon|qonun))?").matcher(t);
        StringBuffer b = new StringBuffer();
        while (m.find()) {
            String k = m.group(1).replace("O'RQ", "OʻRQ"); String full = ABBR.getOrDefault(k, k);
            String n = ord(numStr(m.group(2))); String suf = m.group(3) == null ? "" : m.group(3).toLowerCase(UZ).startsWith("сонли") || m.group(3).startsWith("sonli") ? " сонли" : " сон";
            String r;
            if (m.group(4) != null) { // «ПҚ-2468-сон қарори» → «Президентнинг … сон қарори»
                String gen = k.startsWith("П") || k.startsWith("P") ? "Президентнинг" : k.startsWith("В") || k.startsWith("V") ? "Вазирлар Маҳкамасининг" : "Ўзбекистон Республикасининг";
                String before = t.substring(Math.max(0, m.start() - 120), m.start()).toLowerCase(UZ);
                if (before.matches("(?s).*(президент|prezident|вазирлар|vazirlar|республикаси|respublikasi|қонуни|qonuni).*")) gen = "";
                r = " " + (gen.isEmpty() ? "" : gen + " ") + n + suf + m.group(4) + " ";
            } else r = " " + full + ", " + n + suf + " ";
            m.appendReplacement(b, Matcher.quoteReplacement(r));
        }
        m.appendTail(b);
        return b.toString();
    }

    private static final Pattern NUM = Pattern.compile(
        "(?<![\\p{L}\\d])([+-])?(\\d{1,3}(?: \\d{3})+|\\d+)(?:([.,])(\\d+))?(?:\\s*([-–])\\s*(\\d+)(?:[.,](\\d+))?)?" +
        "(?:-(?=\\p{L})([\\p{L}ʻ']+))?(?:\\s*(%|‰))?");

    private static final Pattern PHONE = Pattern.compile("(\\+?\\d{3})[ -](\\d{2})[ -](\\d{3})[ -](\\d{2})[ -](\\d{2})(?!\\d)|(\\(?\\d{2}\\)?)[ -](\\d{3})[ -](\\d{2})[ -](\\d{2})(?!\\d)");
    private static final Pattern TIME = Pattern.compile("(?<![\\d:.,])([01]?\\d|2[0-3]):([0-5]\\d)\\s*[–—-]\\s*([01]?\\d|2[0-3]):([0-5]\\d)(?![\\d:])(?:\\s*(?:gacha|гача)(?![\\p{L}]))?");
    private static String hm(String h, String m) { String r = numStr(String.valueOf(Integer.parseInt(h))); int mi = Integer.parseInt(m);
        if (mi == 0) return r; return r + " " + (mi < 10 ? "нол " : "") + numStr(String.valueOf(mi)); }
    /** Vaqt oraligʻi: 10:00–18:00 → «ўндан ўн саккизгача», 9:30–13:00 → «тўққиз ўттиздан ўн учгача» (yakka vaqt — dates() da) */
    private static String times(String t) {
        Matcher m = TIME.matcher(t); StringBuffer b = new StringBuffer();
        while (m.find()) { String r = hm(m.group(1), m.group(2)) + "дан " + hm(m.group(3), m.group(4)) + "гача";
            m.appendReplacement(b, Matcher.quoteReplacement(" " + r + " ")); }
        m.appendTail(b); return b.toString();
    }
    private static String numbers(String t) {
        // telefon raqamlari: guruhma-guruh
        Matcher ph = PHONE.matcher(t); StringBuffer pb = new StringBuffer();
        while (ph.find()) { StringBuilder r = new StringBuilder(" ");
            for (int g = 1; g <= ph.groupCount(); g++) { String x = ph.group(g); if (x == null) continue; if (x.startsWith("+")) r.append("плюс "); r.append(numStr(x)).append(", "); }
            ph.appendReplacement(pb, Matcher.quoteReplacement(r.toString().replaceAll(", $", " "))); }
        ph.appendTail(pb); t = pb.toString();
        Matcher m = NUM.matcher(t); StringBuffer b = new StringBuffer();
        while (m.find()) {
            String sign = m.group(1), ip = m.group(2).replace(" ", ""), sep = m.group(3), dp = m.group(4), rangeTo = m.group(6), rdp = m.group(7), suf = m.group(8), pct = m.group(9);
            if (dp != null && ".".equals(sep) && dp.length() == 3 && !ip.startsWith("0") && pct == null) { ip = ip + dp; dp = null; } // 1.000 — minglik ajratuvchi
            String pre = "";
            if (sign != null) {
                int s = m.start(); char before = s > 0 ? t.charAt(s - 1) : ' ';
                pre = Character.isWhitespace(before) || "(=:;,".indexOf(before) >= 0 ? ("+".equals(sign) ? "плюс " : "минус ") : " ";
            }
            String a = dp != null ? frac(ip, dp) : numStr(ip);
            StringBuilder r = new StringBuilder(" ").append(pre);
            if (rangeTo != null) {
                String bn = rdp != null ? frac(rangeTo, rdp) : numStr(rangeTo);
                if (suf != null) { r.append(ord(a)).append("дан ").append(ord(bn)).append("гача"); suf = ordSuf(suf) == 0 ? null : ordSuf(suf) == 1 ? null : suf; }
                else if (dp == null && rdp == null && Long.parseLong(rangeTo.length() > 15 ? "0" : rangeTo) - Long.parseLong(ip.length() > 15 ? "0" : ip) == 1) r.append(a).append(" ").append(bn);
                else r.append(a).append("дан ").append(bn).append("гача");
            } else if (suf != null && dp == null) {
                int k = ordSuf(suf);
                if (k == 0) { r.append(ord(a)); suf = null; }
                else if (k == 1) { r.append(ord(a)).append(suf.toLowerCase(UZ)); suf = null; }
                else r.append(ord(a));
            } else r.append(a);
            if (pct != null) r.append("%".equals(pct) ? " фоиз" : " промилле");
            if (suf != null) r.append(" ").append(suf);
            r.append(' ');
            // keyingi oʻlchov birligi
            m.appendReplacement(b, Matcher.quoteReplacement(r.toString()));
        }
        m.appendTail(b);
        t = b.toString();
        // son + birlik (mg, мл, …): faqat sondan keyin turgan qisqa soʻz
        Matcher u = Pattern.compile("((?:нол|бир|икки|уч|тўрт|беш|олти|етти|саккиз|тўққиз|ўн|йигирма|ўттиз|қирқ|эллик|олтмиш|етмиш|саксон|тўқсон|юз|минг|миллион|миллиард) +)(?!(?:нол|бир|икки|уч|тўрт|беш|олти|етти|саккиз|тўққиз|ўн|йигирма|ўттиз|қирқ|эллик|олтмиш|етмиш|саксон|тўқсон|юз|минг|миллион|миллиард|бутун|ўндан|юздан|мингдан)(?![\\p{L}]))([\\p{L}$€₽µμ]{1,7}(?:/[\\p{L}]{1,5})?)\\.?(?![\\p{L}/])").matcher(t);
        b = new StringBuffer();
        while (u.find()) { String w = u.group(2); String f = UNIT.get(w); if (f == null) f = UNIT.get(w.replace('μ', 'µ')); u.appendReplacement(b, Matcher.quoteReplacement(u.group(1) + (f != null ? f : w))); }
        u.appendTail(b);
        return b.toString();
    }
    /** 0 — tartib qoʻshimchasi (tushiriladi), 1 — kelishik qoʻshimchasi (qoʻshib yoziladi), 2 — oddiy soʻz. */
    private static int ordSuf(String s) {
        String x = s.toLowerCase(UZ);
        if (x.matches("(инчи|нчи|чи|inchi|nchi|chi)")) return 0;
        if (x.matches("(ни|га|да|дан|нинг|ning|ga|da|dan|ni|гача|gacha|си|si|лар|lar)")) return 1;
        return 2;
    }

    private static final String[] ROM = {"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"};
    private static final int[] ROMV = {1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
    private static String romans(String t) {
        Matcher m = Pattern.compile("(?<![\\p{L}])([IVXLC]{1,7})(?![\\p{L}])(?=\\s*-?\\s*(боб|bob|қисм|qism|бўлим|boʻlim|bo'lim|аср|asr|синф|sinf|даража|daraja|босқич|bosqich|глава|раздел|том|tom|жилд|jild|курс|kurs|чорак|chorak|бўғин|guruh|гуруҳ))").matcher(t);
        StringBuffer b = new StringBuffer();
        while (m.find()) {
            String r = m.group(1); int v = 0, i = 0; String rest = r;
            for (int k = 0; k < ROM.length && !rest.isEmpty(); ) { if (rest.startsWith(ROM[k])) { v += ROMV[k]; rest = rest.substring(ROM[k].length()); } else k++; }
            m.appendReplacement(b, Matcher.quoteReplacement(rest.isEmpty() && v > 0 ? ord(num(v)) : r));
        }
        m.appendTail(b);
        return b.toString();
    }

    /* ---------------- soʻzlar: qisqartma, harflab oʻqish, lotin → kirill ---------------- */
    private static final Pattern WORD = Pattern.compile("[\\p{L}ʻ'][\\p{L}ʻ'\\d]*");
    private static String words(String t) {
        StringBuilder out = new StringBuilder();
        for (String line : t.split("\n", -1)) {
            if (out.length() > 0) out.append('\n');
            int letters = 0, upper = 0; for (char c : line.toCharArray()) if (Character.isLetter(c)) { letters++; if (Character.isUpperCase(c)) upper++; }
            boolean heading = letters > 12 && upper > letters * 0.7;
            Matcher m = WORD.matcher(line); int last = 0;
            while (m.find()) {
                out.append(line, last, m.start()); last = m.end();
                out.append(word(m.group(), heading));
            }
            out.append(line.substring(last));
        }
        return out.toString();
    }

    private static String word(String w, boolean heading) {
        String clean = w.replaceAll("'+$", "");
        String ab = ABBR.get(clean); if (ab == null) ab = ABBR.get(clean.replace('\'', 'ʻ'));
        if (ab != null) return ab;
        if (!heading && isAcronym(clean)) return spell(clean);
        return toCyr(clean);
    }
    private static boolean isAcronym(String w) {
        int n = w.length(); if (n < 2 || n > 5) return false;
        int up = 0, vow = 0;
        for (char c : w.toCharArray()) { if (!Character.isLetter(c)) return false; if (Character.isUpperCase(c)) up++; if ("AEIOUYАЕЁИОУЭЮЯЎaeiouаеёиоуэюяў".indexOf(c) >= 0) vow++; }
        if (up < n) return false;
        if (n == 2) return true;
        // talaffuz qilinadigan (НАТО, ЮНЕСКО) — undosh-unli navbatlashsa harflab oʻqilmaydi
        boolean cc = false; String L = w.toUpperCase(UZ);
        for (int i = 1; i < n; i++) if ("AEIOUYАЕЁИОУЭЮЯЎ".indexOf(L.charAt(i)) < 0 && "AEIOUYАЕЁИОУЭЮЯЎ".indexOf(L.charAt(i - 1)) < 0) cc = true;
        return vow == 0 || cc || n == 3 && vow == 1 && "AEIOUYАЕЁИОУЭЮЯЎ".indexOf(L.charAt(0)) >= 0;
    }
    private static final Map<Character, String> LN = new HashMap<>();
    static {
        String[] k = {"Аа", "Ббе", "Вве", "Гге", "Дде", "Ее", "Ёё", "Жже", "Ззе", "Ии", "Йй", "Кка", "Лэл", "Мэм", "Нэн", "Оо", "Ппе", "Рэр", "Сэс", "Тте", "Уу", "Фэф", "Хха", "Цце", "Чче", "Шша", "Ээ", "Юю", "Яя", "Ўў", "Ққа", "Ғға", "Ҳҳа", "Ыи",
            "Aэй", "Bби", "Cси", "Dди", "Eи", "Fэф", "Gжи", "Hэйч", "Iай", "Jжей", "Kкей", "Lэл", "Mэм", "Nэн", "Oоу", "Pпи", "Qкю", "Rар", "Sэс", "Tти", "Uю", "Vви", "Wдаблю", "Xэкс", "Yуай", "Zзед"};
        for (String s : k) LN.put(s.charAt(0), s.substring(1));
    }
    static String spell(String w) {
        boolean lat = w.matches("[A-Za-z]+");
        StringBuilder b = new StringBuilder();
        for (char c : w.toUpperCase(UZ).toCharArray()) {
            String n = LN.get(c);
            if (n == null) continue;
            if (lat && c == 'E') n = "и";
            b.append(b.length() > 0 ? " " : "").append(n);
        }
        return b.toString();
    }

    private static boolean ap(char c) { return c == '\'' || c == 'ʻ'; }
    private static boolean vowelLat(char c) { return "aeiouаеёиоуэюяў".indexOf(c) >= 0; }
    /** Oʻzbek lotin → kirill (kirill matn oʻzgarmaydi; rus harflari yaqinlashtiriladi). */
    static String toCyr(String s) {
        s = s.toLowerCase(UZ);
        StringBuilder o = new StringBuilder(s.length());
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i), n = i + 1 < s.length() ? s.charAt(i + 1) : 0;
            char p = i > 0 ? s.charAt(i - 1) : 0;
            boolean start = i == 0 || !Character.isLetter(p) && !ap(p);
            if (c == 'o' && ap(n)) { o.append('ў'); i++; continue; }
            if (c == 'g' && ap(n)) { o.append('ғ'); i++; continue; }
            if (c == 's' && n == 'h') { o.append('ш'); i++; continue; }
            if (c == 'c' && n == 'h') { o.append('ч'); i++; continue; }
            if (c == 'y' && (n == 'o' || n == 'u' || n == 'a' || n == 'e')) {
                if (n == 'o' && i + 2 < s.length() && ap(s.charAt(i + 2))) { o.append('й'); continue; }
                o.append(n == 'o' ? 'ё' : n == 'u' ? 'ю' : n == 'a' ? 'я' : 'е'); i++; continue;
            }
            if (c == 't' && n == 's' && !start && i + 2 < s.length() && vowelLat(s.charAt(i + 2)) && i >= 1 && vowelLat(p)) { o.append("ц"); i++; continue; }
            if (c == 'e') { o.append(start || vowelLat(p) ? 'э' : 'е'); continue; }
            if (ap(c)) { if (i > 0 && Character.isLetter(p) && Character.isLetter(n)) o.append('ъ'); continue; }
            if (c == 'c') { o.append(n == 'e' || n == 'i' || n == 'y' ? 'с' : 'к'); continue; } // lotin c (ch dan tashqari) — chet soʻzlar
            int k = "abdfghijklmnopqrstuvxyzcw".indexOf(c);
            if (k >= 0) { o.append("абдфгҳижклмнопқрстувхйзсв".charAt(k)); continue; }
            o.append(c);
        }
        // rus harflari, ruscha imlo: ц → тс, щ → ш, ы → и
        String r = o.toString();
        StringBuilder q = new StringBuilder(r.length());
        for (int i = 0; i < r.length(); i++) {
            char c = r.charAt(i);
            if (c == 'ц') q.append(i == 0 || !Character.isLetter(r.charAt(i - 1)) ? "с" : "тс");
            else if (c == 'щ') q.append('ш');
            else if (c == 'ы') q.append('и');
            else if (c == 'ä' || c == 'á' || c == 'à') q.append('а');
            else if (c == 'é' || c == 'è' || c == 'ê') q.append('е');
            else if (c == 'ö' || c == 'ó') q.append('о');
            else if (c == 'ü' || c == 'ú') q.append('у');
            else if (c == 'ñ') q.append('н');
            else q.append(c);
        }
        return q.toString();
    }

    /* ---------------- boʻlaklash (pauzalar bilan) ---------------- */
    static final String VOCAB = " абвгдежзийклмнопрстуфхчшъьэюяёўғқҳ";
    /** v2 modeli vergul, nuqtali vergul, qavs va tirelarni «–» pauza belgisi sifatida oʻrgangan: gap bitta boʻlak boʻlib sintez qilinadi
     *  (ohang tabiiyroq), faqat juda uzun gap vergul joyidan boʻlinadi. false — eski uslub: har bir vergulda alohida boʻlak. */
    static volatile boolean PUNCT = true;
    /** true — v3 matn modeli (gap oxiridagi «?» → «0», «!» → «1» tokenlari bilan oʻqitilgan): savol va undov ohangi. */
    static volatile boolean PROS = false;
    /** Normallashtirilgan matn → [matn, pauzaMs] roʻyxati. Birinchi boʻlak qisqaroq — ovoz tez boshlanadi. */
    static List<Object[]> clauses(String text) {
        String c = normalize(text).toLowerCase(UZ);
        List<Object[]> out = new ArrayList<>();
        StringBuilder cur = new StringBuilder();
        for (int i = 0; i < c.length(); i++) {
            char ch = c.charAt(i);
            boolean end = ".!?".indexOf(ch) >= 0, nl = ch == '\n', soft = ",;:()\"–".indexOf(ch) >= 0;
            if ((ch == '?' || ch == '!') && PROS && cur.toString().replaceAll("[\\s–]", "").length() > 0) cur.append(ch == '?' ? " 0" : " 1"); // v3 prosodiya belgisi
            if (end || nl) { add(out, cur, pause(nl ? 420 : 280)); continue; }
            if (soft) {
                if (!PUNCT) { add(out, cur, ";:".indexOf(ch) >= 0 ? 320 : 220); continue; }
                int lim = out.isEmpty() ? 90 : 160;
                if (cur.length() > lim) { add(out, cur, 160); continue; }
                if (cur.toString().trim().length() > 0 && !cur.toString().trim().endsWith("–")) cur.append(" – ");
                continue;
            }
            cur.append(VOCAB.indexOf(ch) >= 0 ? ch : ' ');
            if (cur.length() > (out.isEmpty() ? 150 : 230) && ch == ' ') add(out, cur, 120);
        }
        add(out, cur, pause(300));
        return out;
    }
    private static void add(List<Object[]> out, StringBuilder cur, int p) {
        String s = cur.toString().replaceAll("\\s+", " ").replaceAll("^[\\s–]+|[\\s–]+$", "").replaceAll("(\\s*–\\s*)+", " – ").trim(); cur.setLength(0);
        if (s.replaceAll("[^\\p{L}]", "").isEmpty()) { if (!out.isEmpty()) out.get(out.size() - 1)[1] = Math.max((Integer) out.get(out.size() - 1)[1], p); return; }
        out.add(new Object[]{s, p});
    }
}
