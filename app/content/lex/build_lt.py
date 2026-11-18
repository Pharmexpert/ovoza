#!/usr/bin/env python3
"""Mavzu (kategoriya) roʻyxatlari: lugʻat shardlaridagi «t» maydoni asosida.

Chiqish: <out>/lt_idx.json   — mavzu kodlari, oʻzbekcha nomlari va soʻz soni
         <out>/lt_<kod>.json — mavzu boʻyicha soʻzlar: [[soʻz, oʻzbekchasi], …]
                               (avval oʻquv bazasidagi — CEFR darajasi bor — qisqa soʻzlar)
Ishlatilishi: python3 build_lt.py <pack> <out>
"""
import json, os, sys, glob, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import themes

PER_THEME = 300


def main(pack, out):
    os.makedirs(out, exist_ok=True)
    byt = collections.defaultdict(list)
    seen = set()
    for p in sorted(glob.glob(os.path.join(pack, "lx_??.json"))):
        for r in json.load(open(p, encoding="utf-8")):
            lw = r["w"].lower()
            if lw in seen:
                continue
            seen.add(lw)
            uz = (r.get("uz") or [r.get("um") or r.get("ut") or ""])[0]
            byt[r.get("t") or "umum"].append((0 if r.get("lv") else 1, len(r["w"]), r["w"], uz))
    for p in glob.glob(os.path.join(out, "lt_*.json")):
        os.remove(p)
    tidx = {}
    for t, rows in byt.items():
        rows.sort()
        tidx[t] = len(rows)
        json.dump([[w, uz] for _, _, w, uz in rows[:PER_THEME]],
                  open(os.path.join(out, "lt_%s.json" % t), "w", encoding="utf-8"),
                  ensure_ascii=False, separators=(",", ":"))
    json.dump({"v": 1, "names": dict(themes.THEMES), "n": tidx},
              open(os.path.join(out, "lt_idx.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"themes": len(tidx), "words": sum(tidx.values()),
                      "top": sorted(tidx.items(), key=lambda x: -x[1])[:6]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
