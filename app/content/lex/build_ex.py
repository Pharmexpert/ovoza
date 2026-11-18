#!/usr/bin/env python3
"""Krossxavola misollari va mavzu roʻyxatlari.

Har bir soʻzga kamida uchta misol kerak. Oʻz misollari yetmasa — boshqa maqolalardagi,
shu soʻz qatnashgan haqiqiy misollar olinadi (manba soʻz koʻrsatiladi, ustiga bosilsa
shu maqolaga oʻtadi).

Toʻldirish tartibi:
  1. ikki tilli korpus jumlalari (Tatoeba, WikiMatrix, wikimedia — build_corp.py) — rus tarjimasi bilan
  2. boshqa maqolalardagi, shu soʻz qatnashgan Wiktionary misollari (manba soʻz koʻrsatiladi)
  3. boshqa soʻz taʼrifida shu soʻzning ishlatilishi (manba soʻz koʻrsatiladi)

Kirish:  <pack> (lx_*.json), <forms> (lf_*.json), extra.jsonl, [corp_ex.jsonl], [lexcore.jsonl]
Chiqish: <out>/lxe_<shard>.json — {"penguin": [["jumla", "manba soʻz", "rus tarjimasi"], …]}
(mavzu roʻyxatlari — build_lt.py)
"""
import json, os, re, sys, collections, glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lexutil import hits

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import themes

TOK = re.compile(r"[a-z][a-z'-]*")
# tutuq belgisi variantlari oddiy apostrofga keltiriladi (qa/tcontent.py talabi)
APOS = re.compile(r"[\u2018\u2019\u02bb\u02bc`\u00b4]")


def norm(t):
    return APOS.sub("'", t or "")
SHARD = re.compile(r"[^a-z]")
NEED = 3            # har bir soʻzga kerakli misol soni
MAXC = 8            # nomzod misollar soni
PER_THEME = 300     # mavzu roʻyxatidagi soʻzlar soni


def shard_of(w):
    return SHARD.sub("_", (w.lower() + "__")[:2])


def main(pack, formsdir, extraf, out, corpf=None, coref=None):
    os.makedirs(out, exist_ok=True)
    own, info = {}, {}
    for p in sorted(glob.glob(os.path.join(pack, "lx_??.json"))):
        for r in json.load(open(p, encoding="utf-8")):
            lw = r["w"].lower()
            n = (sum(len(b.get("x") or []) for b in r.get("p") or [])
                 + len(r.get("rx") or []) + len(r.get("dx") or []))
            if lw in own:
                n = max(n, own[lw])
            own[lw] = n
            info[lw] = (r.get("t") or "umum", r["w"], (r.get("uz") or [r.get("um") or ""])[0],
                        r.get("lv") or "")
    form = {}
    for p in sorted(glob.glob(os.path.join(formsdir, "lf_??.json"))):
        for k, v in json.load(open(p, encoding="utf-8")).items():
            b = v[0].lower()
            if b in own and b != k:
                form[k] = b
    need = {w for w, n in own.items() if n < NEED}
    st = collections.Counter()
    print("soʻz: %d, misoli kam: %d, shakl: %d" % (len(own), len(need), len(form)), file=sys.stderr)

    cand = collections.defaultdict(list)

    PRI = {"tat": 0, "wmd": 1, "wm": 2}      # inson tarjimasi bor korpuslar ustun

    def add(w, t, src="", ru="", pri=3):
        c = cand[w]
        if len(c) < MAXC and not any(x[0] == t for x in c):
            c.append((t, src, ru, pri))

    # 1. ikki tilli korpus jumlalari
    if corpf and os.path.exists(corpf):
        for ln in open(corpf, encoding="utf-8"):
            try:
                d = json.loads(ln)
            except Exception:
                continue
            w = d["w"]
            if w not in need:
                continue
            for x in d.get("x") or ():
                add(w, x[0], "", x[1] or "", PRI.get(x[2] if len(x) > 2 else "", 2))
        st["corp_words"] = sum(1 for w in cand if cand[w])

    # 2. boshqa maqolalardagi Wiktionary misollari
    for ln in open(extraf, encoding="utf-8"):
        try:
            d = json.loads(ln)
        except Exception:
            continue
        src = d.get("w") or ""
        for t in d.get("x") or ():
            for w in hits(t, need, form):
                if w != src.lower():
                    add(w, t, src, "", 1.5)      # Wiktionary misoli — WikiMatrix dan ishonchli

    # 3. boshqa soʻz taʼrifida ishlatilishi
    if coref and os.path.exists(coref):
        for ln in open(coref, encoding="utf-8"):
            try:
                e = json.loads(ln)
            except Exception:
                continue
            src, sl = e["w"], e["w"].lower()
            for b in e.get("p") or ():
                for t in b.get("d") or ():
                    if not (25 <= len(t) <= 170):
                        continue
                    for w in hits(t, need, form):
                        if w != sl and len(cand[w]) < NEED:
                            add(w, t, src, "", 4)   # taʼrifda ishlatilishi — oxirgi navbatda

    shards = collections.defaultdict(dict)
    for w, c in cand.items():
        k = NEED - own[w]
        # qisqaroq va manbasi lugʻatda bor misollar ustun
        # rus tarjimasi bor va qisqaroq jumlalar ustun; manbasi lugʻatda boʻlsa — havola
        c.sort(key=lambda x: (x[3], 0 if x[2] else 1, abs(len(x[0]) - 70)))
        rows = [[norm(t), (sx if sx.lower() in own else ""), norm(rx)] for t, sx, rx, _ in c[:k]]
        for row in rows:
            while row and not row[-1]:
                row.pop()
        if rows:
            shards[shard_of(w)][w] = rows
            st["words"] += 1
            st["ex"] += len(rows)
    for s, d in sorted(shards.items()):
        json.dump(d, open(os.path.join(out, "lxe_%s.json" % s), "w", encoding="utf-8"),
                  ensure_ascii=False, separators=(",", ":"))

    full = sum(1 for w, n in own.items() if n >= NEED) + st["words"]
    mb = sum(os.path.getsize(p) for p in glob.glob(os.path.join(out, "lxe_*.json"))) / 1048576
    print(json.dumps({**st, "shards": len(shards),
                      "ex3_total": full, "ex3_pct": round(100 * full / max(1, len(own))),
                      "lxe_MB": round(mb, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:7])
