#!/usr/bin/env python3
"""Oʻzbek Vikilugʻatidan (uz.wiktionary, CC BY-SA 4.0) uz↔ru lugʻatini ajratadi.

`{{Tarjimalar |ru = …}}` bloklarida oʻzbekcha soʻzning ruscha ekvivalentlari
[[havola]] koʻrinishida beriladi. Chiqish: ru_uz.json  {"делать": ["qilmoq", …]}
va uz_ru.json {"qilmoq": ["делать", "производить", …]}.
"""
import json, re, sys, collections

CYR = re.compile(r"^[а-яёА-ЯЁ][а-яёА-ЯЁ -]{1,28}$")
LINK = re.compile(r"\[\[([^\]|#]+)")
# yordamchi/juda umumiy soʻzlar — pivot sifatida ishonchsiz
STOP = {"быть", "в", "и", "на", "с", "не", "что", "как", "для", "по", "из", "к", "о", "а",
        "же", "ли", "бы", "уметь", "надо", "или", "то", "этот", "тот", "весь", "мочь", "т"}


def main(xml, out_ru, out_uz):
    t = open(xml, encoding="utf-8", errors="ignore").read()
    pages = re.findall(r"<title>([^<]*)</title>.*?<text[^>]*>(.*?)</text>", t, re.S)
    uz_ru, n = {}, 0
    for ti, tx in pages:
        if ":" in ti or not re.match(r"^[a-zʻʼoʻgʻ'\- ]{2,30}$", ti, re.I):
            continue
        # sahifada bir nechta {{Tarjimalar}} bloki boʻladi; birinchisi koʻpincha boʻsh
        body = ""
        for m in re.finditer(r"\{\{Tarjimalar[^}]*?\|\s*ru\s*=[ \t]*(.{0,1500}?)\}\}", tx, re.S):
            cand = m.group(1).strip()
            if len(cand) > len(body):
                body = cand
        if not body:
            continue
        body = re.split(r"\{\{(?:tarjmisoli|misol|izoh)", body)[0]   # misollarsiz
        ru = []
        for w in LINK.findall(body):
            w = w.strip().lower()
            if CYR.match(w) and w not in STOP and w not in ru and " " not in w:
                ru.append(w)
            if len(ru) >= 6:
                break
        if ru:
            uz_ru[ti.strip()] = ru
            n += 1
    ru_uz = collections.defaultdict(list)
    for uz, rus in uz_ru.items():
        for r in rus:
            if uz not in ru_uz[r] and len(ru_uz[r]) < 6:
                ru_uz[r].append(uz)
    json.dump(uz_ru, open(out_uz, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(ru_uz, open(out_ru, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"uz_entries": n, "ru_heads": len(ru_uz)}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
