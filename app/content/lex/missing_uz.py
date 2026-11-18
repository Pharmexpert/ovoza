#!/usr/bin/env python3
"""Oʻzbekchasi yetishmaydigan eng kerakli soʻzlar roʻyxati (tarjima uchun ish fayli).

Chastota boʻyicha tartiblangan; soʻz shakli orqali asos soʻzda tarjima bor boʻlsa,
roʻyxatga kirmaydi. Har satrda tarjimonga kerak boʻladigan kontekst beriladi:
soʻz | turkum | inglizcha taʼrif | ruscha tarjima
"""
import json, os, re, sys
from wordfreq import top_n_list

SKIP_POS = {"name"}
SKIP_DEF = re.compile(r"^(initialism|abbreviation|acronym|short for|a (male|female) given name|"
                      r"a surname|alternative letter-case|ellipsis of|obsolete form|alternative form|"
                      r"alternative spelling|clipping of|contraction of|pronunciation spelling|"
                      r"plural of|present participle|simple past|third-person|the name of the|"
                      r"a syllable used|a letter of|radiotelephony)", re.I)
# ruscha izohida atoqli ot belgisi boʻlsa — lugʻatga kerak emas
SKIP_RU = re.compile(r"фамилия|мужское имя|женское имя|имя собственное|сокр\. от|название буквы")


def main(pack, forms, out, n="10000"):
    idx = json.load(open(os.path.join(pack, "lx_idx.json"), encoding="utf-8"))
    rows = {}
    for s in idx["shards"]:
        for r in json.load(open(os.path.join(pack, "lx_%s.json" % s), encoding="utf-8")):
            rows[r["w"].lower()] = r
    fmap = {}
    fi = json.load(open(os.path.join(forms, "lf_idx.json"), encoding="utf-8"))
    for s in fi["shards"]:
        fmap.update(json.load(open(os.path.join(forms, "lf_%s.json" % s), encoding="utf-8")))

    out_rows = []
    for w in top_n_list("en", int(n)):
        r = rows.get(w)
        if not r or r.get("uz"):
            continue
        b = fmap.get(w)
        if b and (rows.get(b[0].lower(), {}).get("uz")):
            continue                       # asos soʻzida tarjima bor
        p = (r.get("p") or [{}])[0]
        if p.get("t") in SKIP_POS or len(r["w"]) < 2:
            continue
        if all(SKIP_DEF.match(d) for d in (p.get("d") or ["x"])):
            continue
        ru_txt = "; ".join(r.get("ru", [])[:2])
        if SKIP_RU.search(ru_txt):
            continue
        out_rows.append({"w": r["w"], "pos": p.get("t", ""), "ipa": r.get("i", ""),
                         "d": (p.get("d") or [""])[0][:140],
                         "ru": ru_txt[:90]})
    json.dump(out_rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps({"missing": len(out_rows), "of_top": int(n),
                      "with_ru": sum(1 for x in out_rows if x["ru"])}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
