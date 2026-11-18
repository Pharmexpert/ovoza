#!/usr/bin/env python3
"""Teskari indeks va oʻzbek-rus qatlami.

Kirish : <pack> (lx_*.json), uz_ru.json (uz.wiktionary: oʻzbekcha → ruscha)
Chiqish: <out>/lv_<harf>.json  — oʻzbekcha soʻz → [inglizcha soʻzlar]
         <out>/lr_<NN>.json    — ruscha soʻz → [inglizcha soʻzlar] (kirill harfi raqami)
         <out>/lz.json         — oʻzbekcha → ruscha (mustaqil uz-ru lugʻati)
         <out>/li_idx.json     — indeks tavsifi
Kirill shardining nomi raqamlanadi, chunki ilova fayl nomidan lotin boʻlmagan
belgilarni olib tashlaydi.
"""
import json, os, re, sys, collections

RU_AB = "абвгдеёжзийклмнопрстуфхцчшщыэюя"
LAT = re.compile(r"[^a-z]")


def _has(lst, en):
    """«Water» va «water» — bitta soʻz; kichik harfli shakli ustun."""
    le = en.lower()
    for i, x in enumerate(lst):
        if x.lower() == le:
            if en.islower() and not x.islower():
                lst[i] = en
            return True
    return False


def uz_key(w):
    w = w.lower().replace("ʻ", "").replace("ʼ", "")
    return LAT.sub("_", (w + "_")[:1])


def ru_key(w):
    c = w[:1].lower()
    i = RU_AB.find(c)
    return "%02d" % (i if i >= 0 else len(RU_AB))


def main(pack, uzru, out):
    os.makedirs(out, exist_ok=True)
    uz2en = collections.defaultdict(list)
    ru2en = collections.defaultdict(list)
    idx = json.load(open(os.path.join(pack, "lx_idx.json"), encoding="utf-8"))
    for s in idx["shards"]:
        for r in json.load(open(os.path.join(pack, "lx_%s.json" % s), encoding="utf-8")):
            en = r["w"]
            for u in r.get("uz", [])[:4]:
                u = u.strip().lower()
                if 2 <= len(u) <= 40 and len(uz2en[u]) < 8 and not _has(uz2en[u], en):
                    uz2en[u].append(en)
            for g in r.get("ru", [])[:3]:
                for part in re.split(r"[;,/]", g):
                    part = re.sub(r"\([^)]*\)|^(?:[а-яё]{2,10}\.\s*)+", "", part).strip().lower()
                    if 2 <= len(part) <= 40 and re.match(r"^[а-яё][а-яё -]*$", part):
                        if len(ru2en[part]) < 8 and not _has(ru2en[part], en):
                            ru2en[part].append(en)

    sh = collections.defaultdict(dict)
    for w, v in uz2en.items():
        sh["lv_" + uz_key(w)][w] = v
    for w, v in ru2en.items():
        sh["lr_" + ru_key(w)][w] = v
    uzru = json.load(open(uzru, encoding="utf-8"))
    lz = {k.lower(): v[:4] for k, v in uzru.items()}

    total = 0
    counts = {}
    for name, d in sorted(sh.items()):
        js = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(out, name + ".json"), "w", encoding="utf-8").write(js)
        total += len(js.encode()); counts[name] = len(d)
    js = json.dumps(lz, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(out, "lz.json"), "w", encoding="utf-8").write(js)
    total += len(js.encode())
    json.dump({"v": 1, "uz": len(uz2en), "ru": len(ru2en), "uzru": len(lz), "shards": counts},
              open(os.path.join(out, "li_idx.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"uz_heads": len(uz2en), "ru_heads": len(ru2en), "uz_ru": len(lz),
                      "files": len(counts) + 1, "MB": round(total / 1048576, 1)}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
