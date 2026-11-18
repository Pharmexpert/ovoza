# -*- coding: utf-8 -*-
"""Ovozxat — oʻzbekcha matnni oflayn ovoz modeli uchun tayyorlash (Android ilovadagi UzNorm.java bilan bir xil qoidalar).

Raqamlar, tartib sonlar (1-modda → биринчи модда), sanalar, kasrlar (0,5 → нол бутун ўндан беш), foiz, oʻlchov birliklari,
telefon raqamlari, rim raqamlari, qisqartmalar (ЎзР, ЖССТ, ДФ, ПҚ-…-сон), harflab oʻqiladigan abbreviaturalar, lotin → kirill.
"""
import re

ONE = ["нол", "бир", "икки", "уч", "тўрт", "беш", "олти", "етти", "саккиз", "тўққиз"]
TEN = ["", "ўн", "йигирма", "ўттиз", "қирқ", "эллик", "олтмиш", "етмиш", "саксон", "тўқсон"]
MON = ["январ", "феврал", "март", "апрел", "май", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"]
L = r"[^\W\d_]"            # harf (\p{L})
NL = r"(?<![^\W\d_])"      # oldida harf yoʻq
NLD = r"(?<![^\W_])"       # oldida harf ham, raqam ham yoʻq


def num(n):
    if n < 0: return "минус " + num(-n)
    if n < 10: return ONE[n]
    if n < 100: return TEN[n // 10] + (" " + ONE[n % 10] if n % 10 else "")
    if n < 1000: return ONE[n // 100] + " юз" + (" " + num(n % 100) if n % 100 else "")
    for name, d in (("триллион", 10**12), ("миллиард", 10**9), ("миллион", 10**6), ("минг", 1000)):
        if n >= d:
            q, r = divmod(n, d)
            return num(q) + " " + name + (" " + num(r) if r else "")
    return str(n)


def num_str(d):
    d = re.sub(r"[^0-9]", "", d)
    if not d: return ""
    if len(d) > 15 or (len(d) > 1 and d[0] == "0"): return " ".join(ONE[int(c)] for c in d)
    return num(int(d))


def ord_(c):
    c = c.strip()
    if c.endswith("нол"): return c + "инчи"
    return c + ("нчи" if c[-1] in "аеёиоуэюяў" else "инчи")


def frac(ip, dp):
    den = ["ўндан", "юздан", "мингдан", "ўн мингдан", "юз мингдан", "миллиондан"]
    i = num_str(re.sub(r"[\s ]", "", ip))
    if len(dp) > len(den): return i + " бутун " + num_str(dp)
    f = re.sub(r"^0+(?=\d)", "", dp)
    if f == "0": return i + " бутун нол"
    return i + " бутун " + den[len(dp) - 1] + " " + num_str(f)


ABBR = {"ЎзР": "Ўзбекистон Республикаси", "ЎЗР": "Ўзбекистон Республикаси", "OʻzR": "Ўзбекистон Республикаси",
        "АҚШ": "Америка Қўшма Штатлари", "AQSH": "Америка Қўшма Штатлари", "МДҲ": "Мустақил Давлатлар Ҳамдўстлиги",
        "ЖССТ": "Жаҳон соғлиқни сақлаш ташкилоти", "JSST": "Жаҳон соғлиқни сақлаш ташкилоти", "ВОЗ": "Жаҳон соғлиқни сақлаш ташкилоти",
        "WHO": "Жаҳон соғлиқни сақлаш ташкилоти", "БМТ": "Бирлашган Миллатлар Ташкилоти", "BMT": "Бирлашган Миллатлар Ташкилоти",
        "ЕОИИ": "Евроосиё иқтисодий иттифоқи", "ЕАЭС": "Евроосиё иқтисодий иттифоқи", "ДФ": "Давлат фармакопеяси",
        "ВМҚ": "Вазирлар Маҳкамасининг қарори", "VMQ": "Вазирлар Маҳкамасининг қарори", "ВМ": "Вазирлар Маҳкамаси",
        "ЎРҚ": "Ўзбекистон Республикаси Қонуни", "OʻRQ": "Ўзбекистон Республикаси Қонуни",
        "ПФ": "Президент Фармони", "PF": "Президент Фармони", "ПҚ": "Президент қарори", "PQ": "Президент қарори",
        "ТошДУ": "Тошкент давлат университети", "ЎзМУ": "Ўзбекистон Миллий университети", "ФА": "Фанлар академияси",
        "pH": "пэ аш", "рН": "пэ аш", "ДНК": "дэ эн ка", "РНК": "эр эн ка", "DNA": "дэ эн ка", "RNA": "эр эн ка",
        "IT": "ай ти", "AI": "сунъий интеллект", "OK": "окей", "USB": "ю эс би", "SMS": "эс эм эс", "PDF": "пе де эф",
        "GMP": "жи эм пи", "ISO": "исо", "ICH": "ай си эйч", "USP": "ю эс пи", "EDQM": "и ди кю эм"}
UNIT = {"мг": "миллиграмм", "mg": "миллиграмм", "мкг": "микрограмм", "mkg": "микрограмм", "mcg": "микрограмм", "µg": "микрограмм", "μg": "микрограмм",
        "г": "грамм", "g": "грамм", "гр": "грамм", "кг": "килограмм", "kg": "килограмм", "т": "тонна",
        "мл": "миллилитр", "ml": "миллилитр", "мкл": "микролитр", "µl": "микролитр", "л": "литр", "l": "литр", "дл": "децилитр",
        "км": "километр", "km": "километр", "м": "метр", "m": "метр", "см": "сантиметр", "cm": "сантиметр", "мм": "миллиметр", "mm": "миллиметр",
        "мкм": "микрометр", "µm": "микрометр", "нм": "нанометр", "nm": "нанометр",
        "ммоль": "миллимоль", "mmol": "миллимоль", "моль": "моль", "mol": "моль", "М": "моляр",
        "соат": "соат", "ч": "соат", "h": "соат", "мин": "минут", "min": "минут", "сек": "секунд", "с": "секунд", "s": "секунд",
        "МЕ": "халқаро бирлик", "ХБ": "халқаро бирлик", "IU": "халқаро бирлик", "ЕД": "бирлик",
        "кВт": "киловатт", "Вт": "ватт", "W": "ватт", "В": "вольт", "V": "вольт", "Гц": "герц", "Hz": "герц", "МГц": "мегагерц",
        "сўм": "сўм", "so'm": "сўм", "$": "доллар", "€": "евро", "₽": "рубль",
        "mg/ml": "миллиграмм миллилитрга", "мг/мл": "миллиграмм миллилитрга", "mg/kg": "миллиграмм килограммга", "мг/кг": "миллиграмм килограммга",
        "g/l": "грамм литрга", "г/л": "грамм литрга", "mmol/l": "миллимоль литрга", "ммоль/л": "миллимоль литрга", "km/h": "километр соатига",
        "км/соат": "километр соатига", "km/soat": "километр соатига", "км/ч": "километр соатига",
        "MB": "мегабайт", "МБ": "мегабайт", "GB": "гигабайт", "ГБ": "гигабайт", "KB": "килобайт", "КБ": "килобайт",
        "Па": "паскал", "кПа": "килопаскал", "бар": "бар", "об/мин": "айланиш минутига", "rpm": "айланиш минутига"}
SYM = [("±", " плюс минус "), ("°C", " даража Цельсий "), ("℃", " даража Цельсий "), ("°", " даража "), ("‰", " промилле"),
       ("≥", " катта ёки тенг "), ("≤", " кичик ёки тенг "), ("≈", " тахминан "), ("≠", " тенг эмас "), ("×", " кўпайтирилган "),
       ("÷", " бўлинган "), ("∑", " йиғинди "), ("√", " илдиз "), ("∞", " чексизлик "), ("→", " "), ("←", " "),
       ("α", " альфа "), ("β", " бета "), ("γ", " гамма "), ("δ", " дельта "), ("λ", " лямбда "), ("π", " пи "), ("σ", " сигма "), ("Δ", " дельта "), ("Ω", " ом "),
       ("№", " рақам "), ("§", " параграф "), ("&", " ва "), ("@", " эт "), ("©", " "), ("®", " "), ("™", " "), ("*", " "), ("_", " "), ("|", ", "), ("•", ", "), ("·", " ")]


USER = []


def set_user(spec):
    """Foydalanuvchi talaffuz lugʻati: har qatorda «yozilishi = oʻqilishi» (# — izoh). Ilovadagi UzNorm.setUser bilan bir xil."""
    global USER
    out = []
    for line in (spec or "").split("\n"):
        i = line.find("=")
        if i <= 0 or line.strip().startswith("#"): continue
        k, v = line[:i].strip(), line[i + 1:].strip()
        if not k: continue
        k = re.sub(r"(?i)([og])[ʻ‘’`´'ʼ‛]", r"\1ʻ", k)
        out.append((re.compile(r"(?<![^\W\d_])(?<!\d)" + re.escape(k) + r"(?![^\W\d_])(?!\d)", re.I), " " + v + " "))
    out.sort(key=lambda r: -len(r[0].pattern))
    USER = out


def normalize(raw):
    if not raw: return ""
    t = re.sub(r"<[^>]*>", " ", raw).replace("&nbsp;", " ").replace("&amp;", " ва ").replace("&quot;", '"')
    t = re.sub("[​-‍﻿­]", "", t).replace(" ", " ").replace(" ", " ").replace(" ", " ")
    t = re.sub(r"(?i)([og])[ʻ‘’`´'ʼ‛]", r"\1ʻ", t); t = re.sub(r"[‘’`´ʼ‛]", "'", t)
    t = re.sub(r"[“”„«»]", '"', t).replace("…", ".").replace("−", "-").replace("–", " – ").replace("—", " – ")
    for rx, v in USER: t = rx.sub(lambda m: v, t)
    t = re.sub(r"\S+@\S+\.\w+", " электрон почта манзили ", t); t = url(t)
    t = extra(t)
    for a, b in SYM: t = t.replace(a, b)
    t = dates(t); t = legal(t); t = numbers(t); t = romans(t); t = words(t)
    t = re.sub(r"[ \t]+", " ", t); t = re.sub(r" ([,.;:!?])", r"\1", t); t = re.sub(r" *\n *", "\n", t).strip()
    return t


# ---------------- UzNorm 2.0: qoʻshimcha qoidalar (UzNorm.java bilan bir xil) ----------------
UP = "A-ZА-ЯЁЎҚҒҲ"; LO = "a-zа-яёўқғҳʻ'"
TLD = "uz|com|org|net|ru|cloud|io|gov|edu|info|app|ai|me|tv|dev"
def url(t):
    def f(m):
        h = m.group(1).lower()
        if h.startswith("www."): h = h[4:]
        return " " + " нуқта ".join(h.split(".")) + " "
    return re.sub(r"(?:https?://)?((?:www\.)?(?:[A-Za-z0-9-]+\.)+(?:" + TLD + r"))(?![A-Za-z0-9-])(?:/[^\s]*[^\s.,;:!?)\"])?", f, t, flags=re.I)

CUR = {"$": "доллар", "€": "евро", "₽": "рубль", "£": "фунт стерлинг"}
EL = {"H": "аш", "O": "о", "C": "це", "N": "эн", "S": "эс", "P": "пэ", "K": "калий", "Na": "натрий", "Cl": "хлор", "Ca": "кальций",
      "Mg": "магний", "Fe": "феррум", "Cu": "купрум", "Zn": "цинк", "Al": "алюминий", "Ag": "аргентум", "Br": "бром", "I": "йод",
      "F": "фтор", "Si": "силициум", "Mn": "марганец", "Li": "литий", "Ba": "барий", "Hg": "гидраргирум", "Pb": "плюмбум", "Au": "аурум", "B": "бор"}
ROMW = "jahon|жаҳон|чақириқ|chaqiriq|съезд|syezd|қурултой|quriltoy|сессия|sessiya|олимпиада|olimpiada|конференция|konferensiya|форум|forum|пленум|plenum"

def dat(w):  # -га / -қа / -ка
    return w + ("қа" if w.endswith("қ") else "ка" if w.endswith("к") else "га")

def chem(m):
    tok = m.group(1); parts = re.findall(r"([A-Z][a-z]?)(\d*)", tok)
    if "".join(a + b for a, b in parts) != tok or len(parts) < 2 or any(a not in EL for a, _ in parts): return tok
    if not any(b for _, b in parts) and not any(len(a) == 2 for a, _ in parts): return tok
    return " " + " ".join(EL[a] + (" " + num(int(b)) if b else "") for a, b in parts) + " "

def extra(t):
    # valyuta belgisi oldida: $1 250 → 1 250 доллар
    t = re.sub(r"([$€₽£])\s?(\d{1,3}(?: \d{3})+|\d+(?:[.,]\d+)?)", lambda m: " " + m.group(2) + " " + CUR[m.group(1)] + " ", t)
    # mln, mlrd, trln
    t = re.sub(r"(\d)\s*(mlrd|млрд)\.?(?!" + L + ")", r"\1 миллиард", t)
    t = re.sub(r"(\d)\s*(mln|млн)\.?(?!" + L + ")", r"\1 миллион", t)
    t = re.sub(r"(\d)\s*(trln|трлн)\.?(?!" + L + ")", r"\1 триллион", t)
    # nisbat: 2:1 nisbatda → иккига бир
    t = re.sub(r"(?<![\d:])(\d{1,4}):(\d{1,4})(?=\s*(?:nisbat|нисбат))", lambda m: " " + dat(num(int(m.group(1)))) + " " + num(int(m.group(2))) + " ", t)
    # oddiy kasr: 3/4 → тўртдан уч
    t = re.sub(r"(?<![\d/.,])(\d{1,3})/(\d{1,3})(?![\d/])", lambda m: " " + num(int(m.group(2))) + "дан " + num(int(m.group(1))) + " " if int(m.group(2)) > 0 else m.group(0), t)
    # matematik belgilar
    t = re.sub(r"(?<=[\d\s])=(?=[\s\d-])", " тенг ", t)
    t = re.sub(r"(?<=\d)\s*>\s*(?=-?\d)", " катта ", t); t = re.sub(r"(?<=\d)\s*<\s*(?=-?\d)", " кичик ", t)
    # bandlar/versiyalar: 2.3.1-band, 10.1.5 → икки нуқта уч нуқта бир (sana emas)
    def dots(m):
        p = m.group(1).split(".")
        if len(p) == 3 and len(p[2]) == 4 and len(p[0]) <= 2 and len(p[1]) <= 2: return m.group(0)
        return " нуқта ".join(p)
    t = re.sub(r"(?<![\d.])(\d+(?:\.\d+){2,})(?![\d])", dots, t)
    # manzil qisqartmalari: Toshkent sh., Chilonzor t., 7-kv.
    for ab, full in (("sh|ш", "шаҳри"), ("t|т|tum|тум", "тумани"), ("vil|вил", "вилояти"), ("koʻch|кўч", "кўчаси"), ("mah|маҳ", "маҳалласи")):
        t = re.sub("([" + UP + "][" + LO + "]+)\\s+(?:" + ab + r")\.", r"\1 " + full, t)
    t = re.sub(r"(\d)-(kv|кв)\.", r"\1-мавзе", t)
    # rim raqami: hukmdor ismidan keyin (Pyotr I) va qoʻshimcha soʻzlar oldida (II jahon urushi)
    def rom(m):
        r, v = m.group(2), 0
        for k, val in ROM:
            while r.startswith(k): v += val; r = r[len(k):]
        return m.group(1) + ord_(num(v)) if not r and v > 0 else m.group(0)
    t = re.sub("([" + UP + "][" + LO + "]{2,} )(I{1,3}|IV|VI{0,3}|IX|XI{0,3})(?![" + UP + LO + r"\d])", rom, t)
    t = re.sub(NL + r"()([IVXLC]{1,7})(?!" + L + r")(?=\s*-?\s*(?:" + ROMW + "))", rom, t)
    # kimyoviy formulalar: H2O, CO2, NaCl
    t = re.sub(r"(?<![^\W_])((?:[A-Z][a-z]?\d*){2,})(?![^\W_])", chem, t)
    return t


def dates(t):
    def f(m):
        d, mo = int(m.group(1)), int(m.group(2))
        if not (1 <= d <= 31 and 1 <= mo <= 12): return m.group(0)
        suf = to_cyr(m.group(4)) if m.group(4) else ""
        return " " + ord_(num(int(m.group(3)))) + " йил " + ord_(num(d)) + " " + MON[mo - 1] + suf + " "
    t = re.sub(r"(?<![\d.])(\d{1,2})\.(\d{1,2})\.((?:19|20)\d{2})(?:\s*(?:й\.|y\.|йил|yil)(даги|dagi|да|da|дан|dan)?(?!" + L + "))?", f, t)
    def hm(h, m):
        r = num(int(h)); mi = int(m)
        return r if mi == 0 else r + " " + ("нол " if mi < 10 else "") + num(mi)
    # vaqt oraligʻi: 10:00–18:00 → ўндан ўн саккизгача (UzNorm.java times() bilan bir xil)
    t = re.sub(r"(?<![\d:.,])([01]?\d|2[0-3]):([0-5]\d)\s*[–—-]\s*([01]?\d|2[0-3]):([0-5]\d)(?![\d:])(?:\s*(?:gacha|гача)(?!" + L + "))?",
               lambda m: " " + hm(m.group(1), m.group(2)) + "дан " + hm(m.group(3), m.group(4)) + "гача ", t)
    def g(m):
        mm = int(m.group(2))
        return " " + num(int(m.group(1))) + (" нол нол" if mm == 0 else (" нол " if mm < 10 else " ") + num(mm)) + " "
    return re.sub(r"(?<![\d:])([01]?\d|2[0-3]):([0-5]\d)(?![\d:])", g, t)


def legal(t):
    pat = re.compile(r"(?i)" + NL + r"(ЎРҚ|OʻRQ|O'RQ|ПФ|PF|ПҚ|PQ|ВМҚ|VMQ)[\s-]*(\d+)[\s-]*(сонли|sonli|сон|son)?(?!" + L + r")(\s+(?:қарори|фармони|қонуни|қарор|фармон|қонун|qarori|farmoni|qonuni|qaror|farmon|qonun))?")
    def f(m):
        k = m.group(1).replace("O'RQ", "OʻRQ"); full = ABBR.get(k, k)
        n = ord_(num_str(m.group(2)))
        suf = "" if m.group(3) is None else (" сонли" if m.group(3).lower().startswith(("сонли", "sonli")) else " сон")
        if m.group(4) is not None:
            gen = "Президентнинг" if k[0] in "ПP" else "Вазирлар Маҳкамасининг" if k[0] in "ВV" else "Ўзбекистон Республикасининг"
            before = m.string[max(0, m.start() - 120):m.start()].lower()
            if re.search(r"президент|prezident|вазирлар|vazirlar|республикаси|respublikasi|қонуни|qonuni", before): gen = ""
            return " " + (gen + " " if gen else "") + n + suf + m.group(4) + " "
        return " " + full + ", " + n + suf + " "
    return pat.sub(f, t)


NUM = re.compile(NLD + r"([+-])?(\d{1,3}(?: \d{3})+|\d+)(?:([.,])(\d+))?(?:\s*([-–])\s*(\d+)(?:[.,](\d+))?)?(?:-(?=" + L + r")((?:" + L + r"|[ʻ'])+))?(?:\s*(%|‰))?")
PHONE = re.compile(r"(\+?\d{3})[ -](\d{2})[ -](\d{3})[ -](\d{2})[ -](\d{2})(?!\d)|(\(?\d{2}\)?)[ -](\d{3})[ -](\d{2})[ -](\d{2})(?!\d)")
NUMW = "нол|бир|икки|уч|тўрт|беш|олти|етти|саккиз|тўққиз|ўн|йигирма|ўттиз|қирқ|эллик|олтмиш|етмиш|саксон|тўқсон|юз|минг|миллион|миллиард"
UNITP = re.compile(r"((?:" + NUMW + r") +)(?!(?:" + NUMW + r"|бутун|ўндан|юздан|мингдан)(?!" + L + r"))((?:" + L + r"|[$€₽µμ]){1,7}(?:/" + L + r"{1,5})?)\.?(?!" + L + r"|/)")


def ord_suf(s):
    x = s.lower()
    if re.fullmatch(r"инчи|нчи|чи|inchi|nchi|chi", x): return 0
    if re.fullmatch(r"ни|га|да|дан|нинг|ning|ga|da|dan|ni|гача|gacha|си|si|лар|lar", x): return 1
    return 2


def numbers(t):
    def ph(m):
        r = " "
        for x in m.groups():
            if x is None: continue
            if x.startswith("+"): r += "плюс "
            r += num_str(x) + ", "
        return re.sub(", $", " ", r)
    t = PHONE.sub(ph, t)
    def f(m):
        sign, ip, sep, dp, rto, rdp, suf, pct = m.group(1), m.group(2).replace(" ", ""), m.group(3), m.group(4), m.group(6), m.group(7), m.group(8), m.group(9)
        if dp is not None and sep == "." and len(dp) == 3 and not ip.startswith("0") and pct is None: ip, dp = ip + dp, None
        pre = ""
        if sign is not None:
            s = m.start(); before = m.string[s - 1] if s > 0 else " "
            pre = ("плюс " if sign == "+" else "минус ") if (before.isspace() or before in "(=:;,") else " "
        a = frac(ip, dp) if dp is not None else num_str(ip)
        r = " " + pre
        if rto is not None:
            bn = frac(rto, rdp) if rdp is not None else num_str(rto)
            if suf is not None:
                r += ord_(a) + "дан " + ord_(bn) + "гача"; suf = None if ord_suf(suf) in (0, 1) else suf
            elif dp is None and rdp is None and int(rto if len(rto) <= 15 else "0") - int(ip if len(ip) <= 15 else "0") == 1: r += a + " " + bn
            else: r += a + "дан " + bn + "гача"
        elif suf is not None and dp is None:
            k = ord_suf(suf)
            if k == 0: r += ord_(a); suf = None
            elif k == 1: r += ord_(a) + suf.lower(); suf = None
            else: r += ord_(a)
        else: r += a
        if pct is not None: r += " фоиз" if pct == "%" else " промилле"
        if suf is not None: r += " " + suf
        return r + " "
    t = NUM.sub(f, t)
    return UNITP.sub(lambda u: u.group(1) + (UNIT.get(u.group(2)) or UNIT.get(u.group(2).replace("μ", "µ")) or u.group(2)), t)


ROM = [("M", 1000), ("CM", 900), ("D", 500), ("CD", 400), ("C", 100), ("XC", 90), ("L", 50), ("XL", 40), ("X", 10), ("IX", 9), ("V", 5), ("IV", 4), ("I", 1)]


def romans(t):
    def f(m):
        rest, v = m.group(1), 0
        for k, val in ROM:
            while rest.startswith(k): v += val; rest = rest[len(k):]
        return ord_(num(v)) if not rest and v > 0 else m.group(1)
    return re.sub(NL + r"([IVXLC]{1,7})(?!" + L + r")(?=\s*-?\s*(боб|bob|қисм|qism|бўлим|boʻlim|bo'lim|аср|asr|синф|sinf|даража|daraja|босқич|bosqich|глава|раздел|том|tom|жилд|jild|курс|kurs|чорак|chorak|бўғин|guruh|гуруҳ))", f, t)


WORD = re.compile(r"(?:" + L + r"|[ʻ'])(?:" + L + r"|[ʻ'\d])*")
VOW = "AEIOUYАЕЁИОУЭЮЯЎ"


def words(t):
    out = []
    for line in t.split("\n"):
        letters = sum(1 for c in line if c.isalpha()); upper = sum(1 for c in line if c.isalpha() and c.isupper())
        heading = letters > 12 and upper > letters * 0.7
        out.append(WORD.sub(lambda m: word(m.group(0), heading), line))
    return "\n".join(out)


def word(w, heading):
    clean = re.sub(r"'+$", "", w)
    ab = ABBR.get(clean) or ABBR.get(clean.replace("'", "ʻ"))
    if ab: return ab
    if not heading and is_acronym(clean): return spell(clean)
    return to_cyr(clean)


def is_acronym(w):
    n = len(w)
    if n < 2 or n > 5: return False
    if not all(c.isalpha() for c in w) or not all(c.isupper() for c in w): return False
    if n == 2: return True
    U = w.upper(); vow = sum(1 for c in U if c in VOW)
    cc = any(U[i] not in VOW and U[i - 1] not in VOW for i in range(1, n))
    return vow == 0 or cc or (n == 3 and vow == 1 and U[0] in VOW)


LN = {}
for s in ["Аа", "Ббе", "Вве", "Гге", "Дде", "Ее", "Ёё", "Жже", "Ззе", "Ии", "Йй", "Кка", "Лэл", "Мэм", "Нэн", "Оо", "Ппе", "Рэр", "Сэс", "Тте", "Уу", "Фэф", "Хха", "Цце", "Чче", "Шша", "Ээ", "Юю", "Яя", "Ўў", "Ққа", "Ғға", "Ҳҳа", "Ыи",
          "Aэй", "Bби", "Cси", "Dди", "Eи", "Fэф", "Gжи", "Hэйч", "Iай", "Jжей", "Kкей", "Lэл", "Mэм", "Nэн", "Oоу", "Pпи", "Qкю", "Rар", "Sэс", "Tти", "Uю", "Vви", "Wдаблю", "Xэкс", "Yуай", "Zзед"]:
    LN[s[0]] = s[1:]


def spell(w):
    lat = bool(re.fullmatch(r"[A-Za-z]+", w)); out = []
    for c in w.upper():
        n = LN.get(c)
        if n is None: continue
        out.append("и" if lat and c == "E" else n)
    return " ".join(out)


def _ap(c): return c != "" and c in "'ʻ"
def _vl(c): return c != "" and c in "aeiouаеёиоуэюяў"


def to_cyr(s):
    s = s.lower(); o = []; i = 0
    while i < len(s):
        c = s[i]; n = s[i + 1] if i + 1 < len(s) else ""; p = s[i - 1] if i > 0 else ""
        start = i == 0 or (not p.isalpha() and not _ap(p))
        if c == "o" and _ap(n): o.append("ў"); i += 2; continue
        if c == "g" and _ap(n): o.append("ғ"); i += 2; continue
        if c == "s" and n == "h": o.append("ш"); i += 2; continue
        if c == "c" and n == "h": o.append("ч"); i += 2; continue
        if c == "y" and n in ("o", "u", "a", "e"):
            if n == "o" and i + 2 < len(s) and _ap(s[i + 2]): o.append("й"); i += 1; continue
            o.append({"o": "ё", "u": "ю", "a": "я", "e": "е"}[n]); i += 2; continue
        if c == "t" and n == "s" and not start and i + 2 < len(s) and _vl(s[i + 2]) and i >= 1 and _vl(p): o.append("ц"); i += 2; continue
        if c == "e": o.append("э" if start or _vl(p) else "е"); i += 1; continue
        if _ap(c):
            if i > 0 and p.isalpha() and n.isalpha(): o.append("ъ")
            i += 1; continue
        if c == "c": o.append("с" if n in ("e", "i", "y") else "к"); i += 1; continue  # lotin c (ch dan tashqari) — chet soʻzlar
        k = "abdfghijklmnopqrstuvxyzcw".find(c)
        o.append("абдфгҳижклмнопқрстувхйзсв"[k] if k >= 0 else c); i += 1
    r = "".join(o); q = []
    for i, c in enumerate(r):
        if c == "ц": q.append("с" if i == 0 or not r[i - 1].isalpha() else "тс")
        elif c == "щ": q.append("ш")
        elif c == "ы": q.append("и")
        elif c in "äáà": q.append("а")
        elif c in "éèê": q.append("е")
        elif c in "öó": q.append("о")
        elif c in "üú": q.append("у")
        elif c == "ñ": q.append("н")
        else: q.append(c)
    return "".join(q)


VOCAB = " абвгдежзийклмнопрстуфхчшъьэюяёўғқҳ"
PUNCT = True


PROS = False  # True — v3 matn modeli (savol «0», undov «1» belgilari bilan oʻqitilgan) uchun


def clauses(text):
    """Matn → [(boʻlak, pauza_ms), …]; vergul va h.k. modelda «–» pauza belgisi."""
    c = normalize(text).lower(); out = []; cur = []
    def add(p):
        s = re.sub(r"\s+", " ", "".join(cur)); s = re.sub(r"^[\s–]+|[\s–]+$", "", s); s = re.sub(r"(\s*–\s*)+", " – ", s).strip(); cur.clear()
        if not re.sub(r"[^\w]|[\d_]", "", s):
            if out: out[-1] = (out[-1][0], max(out[-1][1], p))
            return
        out.append((s, p))
    for ch in c:
        if ch in "!?" and PROS and "".join(cur).strip(" –"): cur.append(" 0" if ch == "?" else " 1")  # v3 prosodiya belgisi
        if ch in ".!?" or ch == "\n": add(420 if ch == "\n" else 280); continue
        if ch in ',;:()"–':
            if not PUNCT: add(320 if ch in ";:" else 220); continue
            lim = 90 if not out else 160
            if len("".join(cur)) > lim: add(160); continue
            sc = "".join(cur).strip()
            if sc and not sc.endswith("–"): cur.append(" – ")
            continue
        cur.append(ch if ch in VOCAB else " ")
        if len("".join(cur)) > (150 if not out else 230) and ch == " ": add(120)
    add(300)
    return out
