#!/usr/bin/env python3
"""en → ru → uz: rus tili orqali oʻzbekcha tarjima nomzodlari (ishonch bahosi bilan).

Kirish: ru_layer.json (en→ru, ru.wiktionary), ru_uz.json (ru→uz, uz.wiktionary)
Chiqish: pivot_uz.json  {"ammunition": [["oʻq-dori", 2], ["jabduq", 1]]}
  Baho = shu oʻzbekcha soʻzni bergan turli ruscha ekvivalentlar soni.
  Baho ≥ 2 — ikki mustaqil ruscha soʻz bir xil oʻzbekchaga olib keldi (ishonchliroq).

Pivot tarjima taxminiy: ruscha soʻzning koʻp maʼnoliligi xatoga olib kelishi mumkin,
shuning uchun natija alohida maydonda saqlanadi va ilovada «rus orqali» deb belgilanadi.
"""
import json, re, sys, collections

MARK = re.compile(r"^(?:[а-яё]{2,10}\.\s*)+")          # «биол.», «разг.» kabi belgilar
PAREN = re.compile(r"\([^)]*\)")
CYR = re.compile(r"^[а-яё][а-яё-]{1,24}$")
# juda koʻp maʼnoli yoki yordamchi — pivot uchun yaroqsiz
STOP = {"быть", "дело", "вид", "род", "образ", "часть", "знак", "лицо", "число", "место",
        "сила", "вещь", "способ", "случай", "мера", "ряд", "вес", "тело", "состав"}
# atoqli ot izohlari — bunday maʼnolardan pivot olinmaydi
NAME = re.compile(r"фамилия|имя|название|город|река|остров|штат|округ|провинц|графств")


def lemmas(gloss):
    g = PAREN.sub("", gloss).lower()
    if NAME.search(g):
        return []
    out = []
    for part in re.split(r"[;,/]", g):
        part = MARK.sub("", part).strip()
        if CYR.match(part) and part not in STOP:
            out.append(part)
    return out


def main(rul, ruuz, out):
    ru = json.load(open(rul, encoding="utf-8"))
    ru_uz = json.load(open(ruuz, encoding="utf-8"))
    res = {}
    for w, v in ru.items():
        score = collections.Counter()
        for p in v["p"]:
            for i, g in enumerate(p["ru"][:3]):          # faqat dastlabki maʼnolar
                for lem in lemmas(g):
                    for u in ru_uz.get(lem, [])[:3]:
                        if 2 <= len(u) <= 30:
                            score[u] += 1
        if score:
            res[w] = [[u, n] for u, n in score.most_common(4)]
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    b = sum(1 for v in res.values() if v[0][1] >= 2)
    print(json.dumps({"words": len(res), "score>=2": b, "score=1": len(res) - b}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
