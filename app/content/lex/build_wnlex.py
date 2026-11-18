#!/usr/bin/env python3
"""Open English WordNet (CC BY 4.0) dan har bir soʻz uchun semantik sinf (lexicographer file) raqamini oladi.

Sense id ichida WordNet sense-key qolgan: «__1.18.00..» → tur 1 (ot), fayl 18 (noun.person).
Chiqish: wn_lex.json — {"doctor": 18, …} (eng birinchi, ya'ni asosiy maʼnoning sinfi).
"""
import gzip, json, re, sys, collections

RE_E = re.compile(r'<LexicalEntry id="[^"]*">')
RE_L = re.compile(r'<Lemma writtenForm="([^"]*)" partOfSpeech="([^"]*)"')
RE_S = re.compile(r'<Sense id="[^"]*?__(\d)\.(\d\d)\.')
UNESC = {"&apos;": "'", "&quot;": '"', "&amp;": "&", "&lt;": "<", "&gt;": ">"}


def unesc(s):
    for k, v in UNESC.items():
        s = s.replace(k, v)
    return s


def main(src, out):
    res, cur = {}, None
    for line in gzip.open(src, "rt", encoding="utf-8"):
        m = RE_L.search(line)
        if m:
            cur = unesc(m.group(1))
            continue
        if cur is None:
            continue
        m = RE_S.search(line)
        if m and cur not in res:
            res[cur] = int(m.group(2))
            cur = None
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    c = collections.Counter(res.values())
    print(json.dumps({"lemmas": len(res), "files": len(c), "top": c.most_common(8)}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
