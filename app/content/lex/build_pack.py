#!/usr/bin/env python3
"""Ovoza katta lugʻati: manbalarni birlashtirib, ilova uchun shard fayllarini yasaydi.

Kirish:  lexcore.jsonl (en.wiktionary), ru_layer.json (ru.wiktionary), uz_pairs.json (uz),
         app/assets/deck_*.json (mavjud oʻquv bazasi — eng ishonchli uz/ru qatlami)
Chiqish: <out>/lx_<shard>.json  — shard = bosh ikki harf (a-z, aks holda «_»)
         <out>/lx_idx.json      — shardlar roʻyxati, soni, versiya, litsenziya

Yozuv shakli (joy tejash uchun qisqa kalitlar):
  {"w":"water","i":"/ˈwɔːtə/","p":[{"t":"noun","d":["…"],"x":["…"],"s":["…"]}],
   "ru":["вода"],"uz":["suv"],"rx":[["Drug abuse.","Злоупотребление наркотиками."]],"src":"wkt|deck"}
"""
import json, os, re, sys, collections
from wordfreq import zipf_frequency

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import themes   # mavzu (kategoriya) qoidalari

WN_POS = {"noun": "noun", "verb": "verb", "adj": "adj", "adv": "adv"}
POS_RANK = {"noun": 0, "verb": 1, "adj": 2, "adv": 3, "num": 4, "pron": 4, "prep": 4,
            "conj": 4, "det": 4, "particle": 4, "intj": 5, "phrase": 6, "proverb": 7,
            "name": 8, "abbrev": 9}
JUNK_DEF = re.compile(r"^(initialism|abbreviation|acronym|short for|a (male|female) given name|a surname|an? ?mnemonic|alternative letter-case form)", re.I)
MINZ = float(os.environ.get("MINZ", "2.5"))     # bundlega kiradigan eng kam chastota
MINZ_TERM = float(os.environ.get("MINZ_TERM", "1.5"))  # kamyob soʻz: ruscha tarjimasi va haqiqiy taʼrifi boʻlsa
FORM_OF = re.compile(r"^(plural|past tense|past participle|present participle|simple past|third-person|"
                     r"comparative|superlative|alternative (form|spelling)|inflection|misspelling)\b", re.I)
MAXD = 3                                         # bitta POS uchun taʼriflar soni
# taʼrif boshqa soʻzga havola qilsa — soʻz shakli yoki maʼnodosh
PTR_INF = re.compile(r"^(plural|simple past|past tense|past participle|present participle|third-person|"
                     r"comparative|superlative)\b[^.;:]*?\bof\s+([A-Za-z][A-Za-z'\u2019 -]{0,40}?)\s*(?:[.;:,(]|$)", re.I)
PTR_EQ = re.compile(r"^(?:alternative (?:form|spelling|letter-case form)|synonym|misspelling|"
                    r"(?:archaic|obsolete|dated|nonstandard|informal|rare) (?:form|spelling)|"
                    r"eye dialect spelling|abbreviation|initialism|acronym|clipping)\b[^.;]*?\b(?:of|for)\s+"
                    r"([A-Za-z][A-Za-z'\u2019 -]{0,40}?)\s*(?:[.;:,(]|$)", re.I)
INF_TAG = {"plural": "pl", "simple past": "pt", "past tense": "pt", "past participle": "pp",
           "present participle": "pr", "third-person": "3s", "comparative": "cm", "superlative": "sp"}
SHARD = re.compile(r"[^a-z]")


APOS = {"\u2018": "'", "\u2019": "'", "\u02bb": "'", "\u02bc": "'", "`": "'", "\u00b4": "'"}


def plain(t):
    """Har qanday tutuq belgisi variantini oddiy apostrofga keltiradi (ingliz/rus matni uchun)."""
    for k, v in APOS.items():
        t = t.replace(k, v)
    return t


def uzfix(t):
    """Oʻzbekcha matn: «o'»/«g'» → «oʻ»/«gʻ» (U+02BB), qolgan ichki apostrof → «ʼ» (U+02BC)."""
    t = plain(t)
    t = re.sub(r"([oOgG])'", lambda m: m.group(1) + "\u02bb", t)
    t = re.sub(r"(?<=[a-zA-Z\u02bb])'(?=[a-zA-Z])", "\u02bc", t)
    return t


# --- ruscha (kirill) atoqli otni oʻzbek lotin yozuviga oʻgirish: «Джонсон» → «Jonson»
RU2UZ = [("дж", "j"), ("щ", "shch"), ("ш", "sh"), ("ч", "ch"), ("ж", "j"), ("ц", "ts"), ("ё", "yo"),
         ("ю", "yu"), ("я", "ya"), ("х", "x"), ("а", "a"), ("б", "b"), ("в", "v"), ("г", "g"),
         ("д", "d"), ("з", "z"), ("и", "i"), ("й", "y"), ("к", "k"), ("л", "l"), ("м", "m"),
         ("н", "n"), ("о", "o"), ("п", "p"), ("р", "r"), ("с", "s"), ("т", "t"), ("у", "u"),
         ("ф", "f"), ("ы", "i"), ("э", "e"), ("ъ", ""), ("ь", ""), ("е", "e")]


def ru2uz(t):
    t = re.sub(r"\s*\(.*?\)", "", t).strip()
    if not re.fullmatch(r"[А-ЯЁ][а-яёА-ЯЁ\- ]{1,40}", t):
        return ""                                    # «английская фамилия» kabi izoh — nom emas
    out, i, low = [], 0, t.lower()
    while i < len(low):
        prev = low[i - 1] if i else " "
        if low[i] == "е" and (prev in " -аеёиоуыэюяъь"):
            rep, n = "ye", 1                          # soʻz boshi va unlidan keyin: «Евгений» → Yevgeniy
        else:
            rep, n = None, 1
            for a, b in RU2UZ:
                if low.startswith(a, i):
                    rep, n = b, len(a)
                    break
            if rep is None:
                rep = low[i]
        if t[i].isupper() and rep:
            rep = rep[0].upper() + rep[1:]
        out.append(rep)
        i += n
    return "".join(out)


# --- bir soʻzli yangi soʻz transkripsiyasi: lugʻatdagi qismlardan (ipa-dict uslubida, AQSh talaffuzi)
SUF_IPA = [("nesses", "nəsəz"), ("ness", "nəs"), ("lessly", "ɫəsɫi"), ("less", "ɫəs"), ("fully", "fəɫi"),
           ("ful", "fəɫ"), ("ments", "mənts"), ("ment", "mənt"), ("ably", "əbɫi"), ("able", "əbəɫ"),
           ("ibly", "əbɫi"), ("ible", "əbəɫ"), ("isms", "ɪzəmz"), ("ism", "ɪzəm"), ("ists", "ɪsts"),
           ("ist", "ɪst"), ("ships", "ʃɪps"), ("ship", "ʃɪp"), ("hoods", "hʊdz"), ("hood", "hʊd"),
           ("doms", "dəmz"), ("dom", "dəm"), ("like", "ɫaɪk"), ("wise", "waɪz"), ("wards", "wɝdz"),
           ("ward", "wɝd"), ("ers", "ɝz"), ("er", "ɝ"), ("ings", "ɪŋz"), ("ing", "ɪŋ"), ("ish", "ɪʃ"),
           ("ly", "ɫi"), ("ity", "ɪti"), ("ically", "ɪkɫi"), ("ical", "ɪkəɫ"), ("ic", "ɪk"),
           ("ous", "əs"), ("ize", "aɪz"), ("ise", "aɪz"), ("ized", "aɪzd"), ("ization", "əˈzeɪʃən")]
PRE_IPA = [("counter", "ˌkaʊntɝ"), ("pseudo", "ˌsudoʊ"), ("hyper", "ˌhaɪpɝ"), ("super", "ˌsupɝ"),
           ("inter", "ˌɪntɝ"), ("under", "ˌəndɝ"), ("micro", "ˌmaɪkɹoʊ"), ("ultra", "ˌəɫtɹə"),
           ("proto", "ˌpɹoʊtoʊ"), ("multi", "ˌməɫti"), ("cross", "ˌkɹɔs"), ("anti", "ˌænti"),
           ("over", "ˌoʊvɝ"), ("semi", "ˌsɛmi"), ("mega", "ˌmɛɡə"), ("mini", "ˌmɪni"), ("auto", "ˌɔtoʊ"),
           ("self", "ˌsɛɫf"), ("post", "ˌpoʊst"), ("half", "ˌhæf"), ("fore", "ˌfɔɹ"), ("arch", "ˌɑɹtʃ"),
           ("non", "ˌnɑn"), ("pre", "ˌpɹi"), ("sub", "ˌsəb"), ("mis", "ˌmɪs"), ("dis", "ˌdɪs"),
           ("bio", "ˌbaɪoʊ"), ("neo", "ˌnioʊ"), ("out", "ˌaʊt"), ("mid", "ˌmɪd"), ("un", "ən"),
           ("re", "ˌɹi"), ("co", "ˌkoʊ")]
VOICELESS = "ptkfθ"


def _bare(v):
    return v.split(",")[0].strip().strip("/[]").strip()


def seg_ipa(w, known, depth=0):
    """Lugʻatda yoʻq soʻz: asos + qoʻshimcha, old qoʻshimcha + asos yoki ikki soʻzli qoʻshma."""
    if depth > 2 or len(w) < 4:
        return ""
    if w in known:
        return _bare(known[w])
    for suf, si in SUF_IPA:                       # happiness → happy + nəs, hoping → hope + ɪŋ
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            st = w[:-len(suf)]
            for c in (st, st + "e", st[:-1] + "y" if st.endswith("i") else "",
                      st[:-1] if len(st) > 3 and st[-1] == st[-2] else ""):
                if c and c in known:
                    return _bare(known[c]) + si
    if w.endswith("s") and not w.endswith("ss") and w[:-1] in known:   # koʻplik
        b = _bare(known[w[:-1]])
        return b + ("s" if b[-1:] in VOICELESS else "əz" if b[-1:] in "szʃʒ" or b.endswith(("tʃ", "dʒ")) else "z")
    if w.endswith("ed") and len(w) > 5:            # oʻtgan zamon
        for c in (w[:-2], w[:-1], w[:-3] if w[-3] == w[-4] else ""):
            if c and c in known:
                b = _bare(known[c])
                return b + ("ɪd" if b[-1:] in "td" else "t" if b[-1:] in VOICELESS + "sʃ" else "d")
    for pre, pi in PRE_IPA:                        # unhappy → ən + ˈhæpi
        if w.startswith(pre) and len(w) - len(pre) >= 3:
            r = seg_ipa(w[len(pre):], known, depth + 1)
            if r:
                return pi + r
    best = ""                                      # qoʻshma: archduchess → arch + duchess
    for i in range(3, len(w) - 2):
        a, b = w[:i], w[i:]
        if a in known and b in known and min(len(a), len(b)) > len(best.split("|")[0] if best else ""):
            best = _bare(known[a]) + "|" + _bare(known[b]).replace("ˈ", "ˌ")
    return best.replace("|", "") if best else ""


def shard_of(w):
    s = (w.lower() + "__")[:2]
    return SHARD.sub("_", s)


def load_decks(appdir):
    """Mavjud oʻquv bazasi: en → (uz, ru, misollar). Eng ishonchli qatlam."""
    out = {}
    for lv in ("a1", "a2", "b1", "b2", "c1", "c2"):
        p = os.path.join(appdir, "assets", "deck_%s.json" % lv)
        if not os.path.exists(p):
            continue
        for e in json.load(open(p, encoding="utf-8")):
            if e.get("dup"):
                continue
            w = (e.get("en") or "").strip()
            if not w:
                continue
            d = out.setdefault(w.lower(), {"uz": [], "ru": [], "lv": lv.upper(), "x": [],
                                           "t": None, "tc": collections.Counter()})
            for k in ("uz", "ru"):
                v = (e.get(k) or "").strip()
                if v and v not in d[k]:
                    d[k].append(v)
            tt = themes.deck_theme(e.get("t"))
            if tt and themes.GRAMMAR_DECK.search(e.get("t") or ""):
                d["tc"][tt] += 100                  # grammatik birlik ustun
            if tt:
                # bir soʻz bir nechta kartada boʻlsa — mavzu koʻpchilik ovozi bilan
                d["tc"][tt] += 1
                d["t"] = d["tc"].most_common(1)[0][0]
            if e.get("x") and e.get("xu") and not d["x"]:
                xu, xr = e.get("xu") or [], e.get("xr") or []
                for i, sx in enumerate(e["x"][:3]):     # oʻquv bazasida uchta uch tilli misol
                    d["x"].append([sx.replace("*", ""), xu[i] if i < len(xu) else "",
                                   xr[i] if i < len(xr) else ""])
    return out


def load_ipa(path):
    """open-dict-data/ipa-dict (MIT) — en_US transkripsiyasi."""
    d = {}
    if not path or not os.path.exists(path):
        return d
    for ln in open(path, encoding="utf-8"):
        if "\t" not in ln:
            continue
        w, ipa = ln.split("\t", 1)
        ipa = ipa.strip().split(",")[0].strip()
        if w and ipa and w.lower() not in d:
            d[w.lower()] = ipa
    return d


# ot birikmasida mavzu beruvchi «bosh soʻz» boʻla olmaydigan soʻzlar
HEAD_STOP = {"the", "and", "out", "off", "for", "with", "from", "into", "over", "time", "way",
             "thing", "one", "ones", "one's", "someone", "something", "all", "any", "its", "own",
             "side", "end", "day", "kind", "sort", "lot", "bit", "part", "piece", "place"}


# Iboraning «maʼnosi» (gm) — birinchi taʼrifning mashina tarjimasi. Quyidagi hollarda
# koʻrsatilmaydi: birinchi taʼrif jinsiy/haqoratli maʼnoda yoki tor soha atamasi boʻlsa
# («be with» → «jinsiy aloqa», «go to» → GOTO), ibora faqat eng koʻp ishlatiladigan
# soʻzlardan tuzilgan boʻlsa («for you», «be on» — maʼnosi qoʻlda beriladi), tarjima buzuq boʻlsa.
GM_PTR = re.compile(r"(?i)^(used other than|alternative|plural|simple past|past participle|"
                    r"present participle|third-person|synonym of|ellipsis|eye dialect|misspelling)")
GM_BAD = re.compile(r"(?i)\b(sex|sexual|intercourse|penis|vagina|genital|erection|orgasm|"
                    r"masturbat|copulat|fellatio|buttocks|anus|feces|faeces|excrement|urinat|"
                    r"defecat|slur|derogatory|offensive|whore|prostitut|constructor|"
                    r"programming|goto|batsman|batter|wicket|baseball|cricket|poker|card game|"
                    r"sheepdog|nautical|vessel)")
GM_COMMON = {"a", "an", "the", "and", "or", "but", "to", "of", "in", "on", "at", "for", "with",
             "by", "from", "up", "out", "off", "down", "over", "about", "as", "so", "that",
             "this", "it", "is", "be", "was", "do", "does", "did", "have", "has", "had", "get",
             "got", "go", "come", "make", "take", "give", "put", "know", "see", "say", "you",
             "i", "me", "he", "him", "she", "her", "we", "us", "they", "them", "my", "your",
             "what", "how", "why", "who", "not", "no", "yes", "all", "one", "some", "more",
             "like", "there", "here", "now", "then", "can", "will", "good", "time", "way",
             "man", "new", "first", "two", "me", "into", "back", "well", "much", "very", "just"}


IDIOM_CAT = re.compile(r"^English (idioms|phrasal verbs|.*(prepositional|adverbial|verb) phrases|"
                       r"phrasal verbs formed with|catchphrases|interjections)", re.I)


def gm_ok(rec):
    d0 = ""
    for b in rec.get("p") or ():
        for x in b.get("d") or ():
            if not GM_PTR.match(x):
                d0 = x
                break
        if d0:
            break
    if not d0 or GM_BAD.search(d0):
        return False
    toks = re.findall(r"[a-z']+", rec["w"].lower())
    if toks and all(t in GM_COMMON for t in toks):
        return False
    t = rec["gm"]
    if (t[:1] in "\"'«(" or t.endswith(":") or re.search(r"(?i)perfect|o ' t|\bsingular\b", t)
            or len(t) > 120):
        return False
    return True


def main(core, rul, uzp, appdir, out, ipaf=None, wikiuz=None, wnf=None, manual=None,
         mt_uz=None, mt_ru=None, extraf=None, wnlexf=None, gmf=None):
    os.makedirs(out, exist_ok=True)
    ipa_db = load_ipa(ipaf)
    wuz = json.load(open(wikiuz, encoding="utf-8")) if wikiuz and os.path.exists(wikiuz) else {}
    wn = json.load(open(wnf, encoding="utf-8")) if wnf and os.path.exists(wnf) else {}
    wnlex = json.load(open(wnlexf, encoding="utf-8")) if wnlexf and os.path.exists(wnlexf) else {}
    # qoʻshimcha misollar va mavzu belgilari (build_extra.py)
    ex_x, ex_tp, ex_ct = {}, {}, {}
    if extraf and os.path.exists(extraf):
        for ln in open(extraf, encoding="utf-8"):
            try:
                r = json.loads(ln)
            except Exception:
                continue
            w0 = r["w"]
            if r.get("x"):
                ex_x[w0] = r["x"][:4]
            if r.get("tp"):
                ex_tp[w0] = r["tp"]
            if r.get("ct"):
                ex_ct[w0] = r["ct"]
    # qoʻlda tekshirilgan tarjimalar — eng ustun qatlam
    man = json.load(open(manual, encoding="utf-8")) if manual and os.path.exists(manual) else {}
    man = {k.lower(): v for k, v in man.items()}      # kalitlar kichik harfda qidiriladi

    def mt_ok(w, t, cyr):
        """Aniq buzuq mashina tarjimalarini chetlab oʻtadi."""
        if not t or len(t) < 2 or len(t) > 60:
            return False
        tl, wl = t.lower(), w.lower()
        if tl == wl or tl.strip(".") == wl:
            return False
        has_cyr = bool(re.search(r"[а-яё]", tl))
        if cyr != has_cyr:                      # ru da kirill boʻlishi, uz da boʻlmasligi shart
            return False
        parts = tl.split()
        if len(parts) > 2 and len(set(parts)) <= len(parts) // 2:
            return False                        # «xorijda xorijda xorijda»
        if wl in parts and len(parts) > 1:
            return False                        # «compressor compressor»
        if len(parts) > max(4, 3 * len(wl.split()) + 2):
            return False                        # soʻz oʻrniga gap toʻqilgan
        if re.search(r"(.)\1{4,}", tl):
            return False                        # «yiyiyiyiy»
        return True

    def load_mt(path, cyr):
        """NLLB natijasi (jsonl): {"w": soʻz, "t": tarjima}. CC-BY-NC — alohida maydonda."""
        d = {}
        if path and os.path.exists(path):
            for ln in open(path, encoding="utf-8"):
                try:
                    r = json.loads(ln)
                except Exception:
                    continue
                t = (r.get("t") or "").strip().strip(".").strip()
                w = r.get("w", "")
                if mt_ok(w, t, cyr):
                    d[w] = t
        return d

    mtu, mtr = load_mt(mt_uz, False), load_mt(mt_ru, True)
    # iboralar maʼnosi: inglizcha taʼrifning mashina tarjimasi (soʻzma-soʻz tarjima idiomada xato boʻladi:
    # «piece of cake» → «kekning bir qismi», maʼnosi esa «juda oson narsa»)
    gm = {}
    if gmf and os.path.exists(gmf):
        for ln in open(gmf, encoding="utf-8"):
            try:
                r = json.loads(ln)
            except Exception:
                continue
            t = re.sub(r"\s+([,.;:!?])", r"\1", (r.get("t") or "").strip()).rstrip(".").strip()
            # «To belittle» → «Kamsitish uchun»: infinitiv «… uchun» boʻlib tarjima boʻladi
            if len(t.split()) >= 2 and t.lower().endswith(" uchun"):
                t = t[:-6].rstrip(" ,")
            if len(t) >= 3 and not re.search(r"[а-яё]", t.lower()) and t.lower() != r["w"].lower():
                gm[r["w"]] = t[0].lower() + t[1:] if t[:2] != t[:2].upper() else t
    ru = json.load(open(rul, encoding="utf-8"))
    uz = json.load(open(uzp, encoding="utf-8"))
    deck = load_decks(appdir)
    shards = collections.defaultdict(list)
    bykey = {}
    st = collections.Counter()
    seen = set()

    for line in open(core, encoding="utf-8"):
        e = json.loads(line)
        w = e["w"]
        lw = w.lower()
        z = zipf_frequency(lw, "en")
        in_deck = lw in deck
        if z < MINZ and not in_deck:
            # kasbiy/ilmiy atama: kamyob, lekin haqiqiy taʼrifi bor («excipient», «solubility»).
            # Soʻz shakllari («plural of…», «past tense of…») kirmaydi — ular bazani shishiradi.
            term = (z >= MINZ_TERM
                    and any(d for p in e["p"] for d in p["d"] if not FORM_OF.match(d)))
            if not term:
                st["skipped_rare"] += 1
                continue
            st["terms"] += 1
        rec = {"w": w, "i": "", "p": []}
        for p in e["p"]:
            if not rec["i"] and p.get("ipa"):
                rec["i"] = p["ipa"]
            b = {"t": p["pos"], "d": p["d"][:MAXD]}
            if p.get("x"):
                b["x"] = p["x"][:2]
            # sinonim/antonim/giperonim: avval WordNet (soʻz turkumi va asosiy maʼno boʻyicha),
            # boʻlmasa Wiktionary roʻyxati
            wb = (wn.get(w) or wn.get(lw) or {}).get(WN_POS.get(p["pos"], p["pos"]))
            if wb:
                if wb.get("s"):
                    b["s"] = wb["s"][:5]
                if wb.get("a"):
                    b["a"] = wb["a"][:3]
                if wb.get("h"):
                    b["h"] = wb["h"][:2]
            if not b.get("s") and p.get("syn"):
                b["s"] = p["syn"][:4]
            if not b.get("a") and p.get("ant"):
                b["a"] = p["ant"][:3]
            # eng foydali maʼno birinchi boʻlsin: ot → feʼl → sifat → …, atoqli ot va
            # qisqartmalar oxirida (aks holda «doctor» uchun avval mnemonika chiqadi)
            rank = POS_RANK.get(p["pos"], 7)
            if all(JUNK_DEF.match(d) for d in b["d"]):
                rank += 10
            b["_r"] = rank
            rec["p"].append(b)
        # --- ru: deck (tasdiqlangan) → ru.wiktionary → en.wiktionary tarjimalari
        rr, uu = [], []
        mv = man.get(lw)
        if mv:
            uu += [x for x in mv.get("uz", []) if x]
            rr += [x for x in mv.get("ru", []) if x]
        if in_deck:
            rr += deck[lw]["ru"]
            uu += deck[lw]["uz"]
        if not rec["i"]:
            rec["i"] = ipa_db.get(lw, "")
        rv = ru.get(w) or ru.get(lw) or ru.get(w.capitalize())
        if rv:
            if not rec["i"] and rv.get("ipa"):
                rec["i"] = rv["ipa"]
            for p in rv["p"]:
                for g in p["ru"]:
                    if g not in rr and len(rr) < 6:
                        rr.append(g)
                for x in p.get("x", []):
                    rec.setdefault("rx", [])
                    if len(rec["rx"]) < 2 and x not in rec["rx"]:
                        rec["rx"].append(x)
        for t in e.get("ru", []):
            if t["t"] not in rr and len(rr) < 6:
                rr.append(t["t"])
        # --- uz: deck → en.wiktionary tarjimalari → uz.wiktionary teskari juftlik
        for t in e.get("uz", []):
            if t["t"] not in uu and len(uu) < 6:
                uu.append(t["t"])
        for t in uz.get(lw, []):
            if t not in uu and len(uu) < 6:
                uu.append(t)
        for t in wuz.get(lw, []):          # Vikipediya atamalari — oxirgi navbatda
            if t not in uu and len(uu) < 6:
                uu.append(t)
        rec["p"].sort(key=lambda b: b["_r"])
        rec["p"] = rec["p"][:4]                      # saralashdan keyin kesiladi
        for b in rec["p"]:
            b.pop("_r", None)
        if rr:
            rec["ru"] = rr
        else:
            m = mtr.get(w) or mtr.get(lw)
            if m:
                rec["rm"] = m          # mashina tarjimasi (NLLB, CC-BY-NC)
        if uu:
            rec["uz"] = uu
        else:
            m = mtu.get(w) or mtu.get(lw)
            if m:
                rec["um"] = m          # mashina tarjimasi (NLLB, CC-BY-NC)
        if not uu and gm.get(w):
            rec["gm"] = gm[w]
        if in_deck:
            rec["lv"] = deck[lw]["lv"]
            if deck[lw]["x"]:
                rec["dx"] = deck[lw]["x"][:3]
        # --- kamida uchta misol: oʻz misollari yetmasa, Wiktionary zaxirasidan toʻldiriladi
        nx = (sum(len(b.get("x") or []) for b in rec["p"])
              + len(rec.get("rx") or []) + len(rec.get("dx") or []))
        if nx < 3 and rec["p"]:
            have = {x for b in rec["p"] for x in (b.get("x") or [])}
            add = [x for x in (ex_x.get(w) or ex_x.get(lw) or []) if x not in have][:3 - nx]
            if add:
                rec["p"][0].setdefault("x", []).extend(add)
                nx += len(add)
        st["w_ex3"] += 1 if nx >= 3 else 0
        # --- mavzu (kategoriya): oʻquv bazasi → Wiktionary mavzusi/kategoriyasi → WordNet → taʼrif
        if in_deck and deck[lw].get("t"):
            rec["t"], rec["_tl"] = deck[lw]["t"], 0
        else:
            rec["t"], rec["_tl"] = themes.theme2(
                ex_tp.get(w) or ex_tp.get(lw) or (), ex_ct.get(w) or ex_ct.get(lw) or (),
                wnlex.get(w, wnlex.get(lw)), [d for b in rec["p"] for d in b.get("d") or ()][:4],
                rec["p"][0]["t"] if rec["p"] else None)
        prev = bykey.get(lw)
        if prev is None:
            bykey[lw] = rec
        else:
            # «Book» va «book» — bitta maqola: kichik harfli shakl ustun, bloklar qoʻshiladi
            if w.islower() and not prev["w"].islower():
                rec["p"] = rec["p"] + prev["p"]
                for k in ("ru", "uz", "rx", "dx", "lv", "t", "_tl"):
                    if not rec.get(k) and prev.get(k):
                        rec[k] = prev[k]
                if not rec["i"]:
                    rec["i"] = prev["i"]
                bykey[lw] = rec
            else:
                prev["p"] = prev["p"] + rec["p"]
                for k in ("ru", "uz", "rx", "dx", "lv", "t", "_tl"):
                    if not prev.get(k) and rec.get(k):
                        prev[k] = rec[k]
                if not prev["i"]:
                    prev["i"] = rec["i"]
            bykey[lw]["p"] = bykey[lw]["p"][:4]
        seen.add(lw)
        st["words"] += 1
        st["w_ru"] += 1 if rr else 0
        st["w_uz"] += 1 if uu else 0
        st["w_um"] += 1 if rec.get("um") else 0
        st["w_rm"] += 1 if rec.get("rm") else 0
        st["w_ipa"] += 1 if rec["i"] else 0
        st["w_ex"] += 1 if any(p.get("x") for p in rec["p"]) or rec.get("rx") else 0

    # deckda bor, lekin wiktionaryda topilmagan soʻzlar ham tushib qolmasin
    for lw, d in deck.items():
        if lw in seen:
            continue
        rec = {"w": lw, "i": ipa_db.get(lw, ""), "p": [], "lv": d["lv"],
               "t": d.get("t") or "umum", "_tl": 0 if d.get("t") else 4}
        if d["ru"]:
            rec["ru"] = d["ru"]
        if d["uz"]:
            rec["uz"] = d["uz"]
        if d["x"]:
            rec["dx"] = d["x"][:3]
        bykey[lw] = rec
        st["words"] += 1
        st["deck_only"] += 1

    # --- havola qiluvchi taʼriflar va qoʻshma soʻzlar: tarjima va mavzu merosi
    #   «alternative form/spelling of X», «synonym of X», «abbreviation of X» — X bilan bir xil maʼno:
    #     X ning tasdiqlangan tarjimasi olinadi (mashina tarjimasi oʻrniga);
    #   «plural of X», «past tense of X» … — soʻz shakli: oʻz mashina tarjimasi koʻrsatilmaydi,
    #     ilova X ni va uning tarjimasini «koʻplik: X — …» qatorida koʻrsatadi (rf maydoni).
    for lw, rec in bykey.items():
        tgt = tag = None
        for bi, b in enumerate(rec.get("p") or ()):
            for di, d in enumerate(b.get("d") or ()):
                m = PTR_INF.match(d)
                if m:
                    tgt, tag = m.group(2), INF_TAG.get(m.group(1).lower(), "pl")
                elif bi == 0 and di == 0 and all(
                        PTR_EQ.match((bb.get("d") or [""])[0]) or PTR_INF.match((bb.get("d") or [""])[0])
                        for bb in rec["p"]):
                    # maʼnodosh shakl faqat asosiy (birinchi) maʼno boʻlsa: «done» = «clipping of
                    # methadone» — kamyob maʼno, uni «done» ning tarjimasi qilib boʻlmaydi
                    m = PTR_EQ.match(d)
                    if m:
                        tgt, tag = m.group(1), "eq"
                if tgt:
                    break
            if tgt:
                break
        if not tgt:
            continue
        # «plural of work in its countable senses» → work: avval toʻliq nom, soʻng izohsiz qismi,
        # oxirida birinchi soʻz (oraliq boshlanmalar — «work in» kabi boshqa ibora boʻlib qoladi)
        tl = tgt.strip().lower()
        x = bykey.get(tl)
        if not x:
            tl = re.split(r"\s+(?:in (?:its|the|all|some|most)|when|especially|used|as in)\b", tl)[0].strip()
            x = bykey.get(tl)
        if not x:
            tl = tl.split()[0] if tl.split() else tl
            x = bykey.get(tl)
        if not x or tl == lw:
            continue
        rec["rf"] = [x["w"], tag]
        st["ref_" + tag] += 1
        if tag == "eq":
            if not rec.get("uz") and x.get("uz"):
                rec["uz"] = x["uz"][:3]
                rec.pop("um", None)
                st["ref_uz_verified"] += 1
            if not rec.get("ru") and x.get("ru"):
                rec["ru"] = x["ru"][:3]
                rec.pop("rm", None)
                st["ref_ru_verified"] += 1
        elif tag in ("pt", "pp", "pr", "3s") or re.search(r"[\s\u2011-]", lw):
            # feʼl shakllari va koʻp soʻzli shakllar — alohida MT koʻpincha xato («hung» →
            # «oʻgʻirlab qoʻyilgan»); oʻrniga «oʻtgan zamon: hang — …» qatori koʻrsatiladi
            if not rec.get("uz") and (x.get("uz") or x.get("um")) and rec.pop("um", None):
                st["ref_um_hidden"] += 1
            if not rec.get("ru") and (x.get("ru") or x.get("rm")) and rec.pop("rm", None):
                st["ref_rm_hidden"] += 1
        if rec.get("_tl", 4) >= 3 and x.get("_tl", 4) <= 2:
            rec["t"], rec["_tl"] = x["t"], x["_tl"]
            st["theme_from_ref"] += 1
    for lw, rec in bykey.items():
        pos0 = rec["p"][0].get("t") if rec.get("p") else None
        if (rec.get("_tl", 4) in (1, 2) and pos0 not in (None, "noun", "name")
                and re.search(r"[\s-]", lw)):
            # idioma/phrasal verb: Wiktionary mavzulari barcha maʼnolar boʻyicha jamlangan,
            # shuning uchun noyob maʼno («come by» — itga buyruq → hayvonot; «man up» —
            # harbiy) iboraga mavzu boʻlib qoladi. Bunday iboralarda mavzu birinchi
            # taʼrifdan olinadi, topilmasa — «Iboralar va frazeologiya».
            cats = ex_ct.get(rec["w"]) or ex_ct.get(lw) or ()
            if any(IDIOM_CAT.search(c) for c in cats):
                d0 = next((x for b in rec["p"] for x in b.get("d") or () if not GM_PTR.match(x)), "")
                g = themes.theme2(glosses=[d0] if d0 else (), pos=pos0)
                t = g[0] if g[1] == 3 else "ibor"
                if t != rec["t"]:
                    rec["t"], rec["_tl"] = t, 3
                    st["theme_idiom_cat"] += 1
                continue
        if rec.get("_tl", 4) < 3 or not re.search(r"[\s-]", lw):
            continue
        if pos0 not in (None, "noun", "name"):
            # feʼlli ibora, ravish/undov iboralari («take it out on», «come by», «man up»):
            # oxirgi soʻzdan mavzu olish notoʻgʻri («out» → geografiya). Taʼrif kalit
            # soʻzidan topilgan mavzu (3) qoladi, aks holda — «Iboralar va frazeologiya».
            if rec.get("_tl", 4) >= 4 or rec.get("t") in ("hara", "shak", "mulo", "umum"):
                rec["t"], rec["_tl"] = "ibor", 3
                st["theme_idiom"] += 1
            continue
        parts = [p for p in re.split(r"[\s\u2011-]+", lw) if len(p) > 2 and p not in HEAD_STOP]
        for p in reversed(parts):                    # asosiy (oxirgi) soʻz ustun: «whale shark» → shark
            x = bykey.get(p)
            if x and x.get("_tl", 4) <= 2 and x["t"] != "umum":
                rec["t"], rec["_tl"] = x["t"], 3
                st["theme_from_head"] += 1
                break

    # --- atoqli otlar: oʻzbekcha yozilishi ruscha shaklidan («Ehrlich» → «Эрлих» → «Erlix»)
    for lw, rec in bykey.items():
        if rec.get("uz") or rec.get("um") or not rec["w"][:1].isupper():
            continue
        x = bykey.get(rec["rf"][0].lower()) if rec.get("rf") else None
        if x and (x.get("uz") or x.get("um")):
            continue
        for cand in (rec.get("ru") or []) + ([rec["rm"]] if rec.get("rm") else []):
            u = ru2uz(cand)
            if u and u.lower() != lw:
                rec["ut"] = u
                st["uz_translit"] += 1
                break

    # --- transkripsiya: koʻp soʻzli/qoʻshma bosh soʻz — tarkibidagi soʻzlarning IPA sidan
    #     («whale shark» → /ˈweɪl ˈʃɑɹk/); tarkibdagi har bir soʻzning transkripsiyasi boʻlsagina
    known = dict(ipa_db)
    for lw, rec in bykey.items():
        if rec.get("i"):
            known.setdefault(lw, rec["i"])
    for lw, rec in bykey.items():
        if rec.get("i"):
            continue
        parts = [x for x in re.split(r"[\s\u2011-]+", lw) if x]
        if len(parts) < 2:
            continue
        got = []
        for x in parts:
            v = known.get(x) or known.get(x.strip("'.,"))
            v = _bare(v) if v else seg_ipa(x.strip("'.,"), known)
            if not v:
                got = None
                break
            got.append(v)
        if got:
            rec["i"] = "/" + " ".join(got) + "/"
            st["ipa_composed"] += 1
    for lw, rec in bykey.items():                  # bir soʻzli: qismlardan
        if rec.get("i") or not re.fullmatch(r"[a-z]{5,}", lw):
            continue
        v = seg_ipa(lw, known)
        if v:
            rec["i"] = "/" + v + "/"
            st["ipa_segmented"] += 1

    for lw, rec in bykey.items():
        st["ipa_final"] += 1 if rec.get("i") else 0
        st["t_" + str(rec.pop("_tl", 4))] += 1
        st["t_umum"] += 1 if rec.get("t") == "umum" else 0
        shards[shard_of(rec["w"])].append(rec)

    def clean(rec):
        rec["w"] = plain(rec["w"])
        if rec.get("i"):
            rec["i"] = rec["i"]
        for p in rec.get("p", []):
            p["d"] = [plain(x) for x in p.get("d", [])]
            if p.get("x"):
                p["x"] = [plain(x) for x in p["x"]]
            for k in ("s", "a", "h"):
                if p.get(k):
                    p[k] = [plain(x) for x in p[k]]
        if rec.get("ru"):
            rec["ru"] = [plain(x) for x in rec["ru"]]
        if rec.get("uz"):
            rec["uz"] = [uzfix(x) for x in rec["uz"]]
        if rec.get("um"):
            rec["um"] = uzfix(rec["um"])
        if rec.get("gm") and not gm_ok(rec):
            del rec["gm"]
            st["gm_dropped"] += 1
        if rec.get("gm"):
            rec["gm"] = uzfix(rec["gm"])
        if rec.get("rm"):
            rec["rm"] = plain(rec["rm"])
        if rec.get("rx"):
            rec["rx"] = [[plain(a), plain(b)] for a, b in rec["rx"]]
        if rec.get("dx"):
            rec["dx"] = [[plain(d[0]), uzfix(d[1] if len(d) > 1 else ""),
                          plain(d[2] if len(d) > 2 else "")] for d in rec["dx"]]
        return rec

    idx = {}
    total = 0
    for s, rows in sorted(shards.items()):
        rows = [clean(r) for r in rows]
        rows.sort(key=lambda r: r["w"].lower())
        p = os.path.join(out, "lx_%s.json" % s)
        js = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
        open(p, "w", encoding="utf-8").write(js)
        idx[s] = len(rows)
        total += len(js.encode())
    json.dump({"v": 1, "n": sum(idx.values()), "shards": idx, "minz": MINZ,
               "lic": "CC BY-SA 4.0 (Wiktionary) + Ovoza"},
              open(os.path.join(out, "lx_idx.json"), "w", encoding="utf-8"), ensure_ascii=False)
    st["words"] = sum(idx.values())
    print(json.dumps({**st, "shards": len(idx), "bytes": total,
                      "MB": round(total / 1048576, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:15])
