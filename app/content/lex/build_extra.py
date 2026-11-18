#!/usr/bin/env python3
"""Wiktextract dan qoʻshimcha misollar va mavzu (kategoriya) belgilarini yigʻadi.

Chiqish: extra.jsonl — {"w": soʻz, "x": [misol…], "tp": [mavzu…], "ct": [kategoriya…]}
  x  — har bir soʻz uchun 8 tagacha misol (avval type=example, soʻng quotation)
  tp — senses[].topics (wiktextract mavzu kodlari)
  ct — senses[].categories dan faqat mazmunli (texnik boʻlmagan) yorliqlar
Manba: kaikki.org (English Wiktionary), CC BY-SA 4.0.
"""
import json, re, sys, collections

SKIP_POS = {"character", "symbol", "punct", "romanization", "prefix", "suffix", "infix",
            "circumfix", "interfix", "combining_form", "syllable", "han", "hanzi", "kanji"}
WORD_RE = re.compile(r"^[A-Za-z][A-Za-z'’ .-]{0,40}$")
# texnik/xizmat kategoriyalari — mavzu emas
CAT_JUNK = re.compile(r"(entries|terms with|pages with|translation|rhymes|rhyming|requests?|"
                      r"redlink|category|lemmas|headword|templat|etymolog|script|spelling|"
                      r"nonstandard|misspell|surname|given name|unknown|list of|appendix|"
                      r"link with|suffix|prefix|form of|forms|abbreviation|initialism|idioms|"
                      r"borrowed|derived|inherited|calque|twice-borrowed|doublet|clipping)", re.I)
BAD_EX = re.compile(r"(ISBN|http|@|\|)")
CUT_EX = re.compile(r"\s*(\[…\]|\[\.\.\.\]|\[\s*\]|…)\s*")


def clean_ex(t):
    t = re.sub(r"\s+", " ", (t or "").replace("\n", " ")).strip()
    t = CUT_EX.sub(" ", t)
    t = re.sub(r"^[\-–—•\s\[\]]+", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def main(src, out):
    words = {}
    n = 0
    for line in open(src, encoding="utf-8", errors="ignore"):
        n += 1
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("lang_code") != "en":
            continue
        w = d.get("word", "")
        if d.get("pos", "") in SKIP_POS or not WORD_RE.match(w):
            continue
        e = words.get(w)
        if e is None:
            e = words[w] = {"x": [], "q": [], "tp": collections.Counter(), "ct": collections.Counter()}
        for s in d.get("senses", []) or []:
            for t in s.get("topics") or []:
                e["tp"][t] += 1
            for c in s.get("categories") or []:
                c = c.get("name") if isinstance(c, dict) else c
                if c and not CAT_JUNK.search(c):
                    e["ct"][c] += 1
            for ex in s.get("examples") or []:
                txt = clean_ex(ex.get("text"))
                if not (15 <= len(txt) <= 200) or BAD_EX.search(txt):
                    continue
                box = e["x"] if ex.get("type") == "example" else e["q"]
                if len(box) < 10 and txt not in box:
                    box.append(txt)
        for c in d.get("categories") or []:
            c = c.get("name") if isinstance(c, dict) else c
            if c and not CAT_JUNK.search(c):
                e["ct"][c] += 1
        if n % 2000000 == 0:
            print("…%d satr, %d soʻz" % (n, len(words)), file=sys.stderr, flush=True)
    with open(out, "w", encoding="utf-8") as f:
        for w in sorted(words):
            e = words[w]
            xs = (e["x"] + e["q"])[:10]
            rec = {"w": w, "x": xs,
                   "tp": [k for k, _ in e["tp"].most_common(8)],
                   "ct": [k for k, _ in e["ct"].most_common(6)]}
            if xs or rec["tp"] or rec["ct"]:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    st = collections.Counter()
    for e in words.values():
        st["words"] += 1
        st["ex3"] += 1 if len(e["x"] + e["q"]) >= 3 else 0
        st["ex1"] += 1 if (e["x"] or e["q"]) else 0
        st["topics"] += 1 if e["tp"] else 0
        st["cats"] += 1 if e["ct"] else 0
    print(json.dumps({"lines": n, **st}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
