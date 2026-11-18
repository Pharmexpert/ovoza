#!/usr/bin/env python3
"""Ikki tilli (en-ru) korpuslardan lugʻat soʻzlari uchun misol jumlalarini tanlaydi.

Manbalar (OPUS, moses zip: en-ru.txt.zip ichida *.en va *.ru fayllari):
  • Tatoeba          — CC BY 2.0 FR, kundalik, qisqa va toza jumlalar (birinchi navbatda)
  • WikiMatrix       — CC BY-SA 4.0 (Vikipediya asosida), ilmiy/atamaviy soʻzlar uchun

Chiqish: corp_ex.jsonl — {"w": soʻz, "x": [[ingliz jumla, rus tarjimasi, manba], …]}
Ishlatilishi: python3 build_corp.py <pack> <forms> <out.jsonl> <zip1> [<zip2> …]
"""
import json, os, re, sys, glob, zipfile, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lexutil import hits

TOK = re.compile(r"[a-z][a-z'-]*")
EN_OK = re.compile(r"^[A-Z\"'][A-Za-z0-9 ,.;:!?'\"()’‘“”%&/+-]*[.!?\"']$")
BAD = re.compile(r"(http|www\.|@|\||\[|\]|\{|<|>|_|\d{4,}|ISBN|\.\.\.)")
RU_CYR = re.compile(r"[Ѐ-ӿ]")
MAXW = 5           # bitta soʻzga saqlanadigan nomzod jumlalar soni
SHARD = re.compile(r"[^a-z]")


def ok_en(s):
    if not (25 <= len(s) <= 170) or BAD.search(s) or not EN_OK.match(s):
        return False
    w = s.split()
    if not (4 <= len(w) <= 28):
        return False
    # sarlavha/iqtibos koʻrinishidagi qatorlar («Whale Sharks, Rhincodon typus») — misol emas
    cap = sum(1 for t in w[1:] if t[:1].isupper())
    if cap > max(2, len(w) * 2 // 5):
        return False
    return True


def ok_ru(s, en):
    if not (15 <= len(s) <= 180) or BAD.search(s) or not RU_CYR.search(s):
        return False
    r = len(s) / max(1, len(en))
    return 0.5 <= r <= 2.3


def members(z):
    en = ru = None
    for n in z.namelist():
        if n.endswith(".en"):
            en = n
        elif n.endswith(".ru"):
            ru = n
    return en, ru


def main(pack, formsdir, out, *zips):
    hw = set()
    for p in sorted(glob.glob(os.path.join(pack, "lx_??.json"))):
        for r in json.load(open(p, encoding="utf-8")):
            hw.add(r["w"].lower())
    form = {}
    for p in sorted(glob.glob(os.path.join(formsdir, "lf_??.json"))):
        for k, v in json.load(open(p, encoding="utf-8")).items():
            b = v[0].lower()
            if b in hw and b != k:
                form[k] = b
    print("soʻz: %d, shakl: %d" % (len(hw), len(form)), file=sys.stderr, flush=True)

    res = collections.defaultdict(list)
    seen = set()
    st = collections.Counter()
    for zp in zips:
        b0 = os.path.basename(zp).lower()
        tag = "tat" if "tatoeba" in b0 else ("wmd" if "wikimedia" in b0 else "wm")
        with zipfile.ZipFile(zp) as z:
            ne, nr = members(z)
            if not ne or not nr:
                print("zip ichida .en/.ru yoʻq: %s" % zp, file=sys.stderr)
                continue
            fe = z.open(ne); fr = z.open(nr)
            for i, (le, lr) in enumerate(zip(fe, fr)):
                if i % 2000000 == 0 and i:
                    print("…%s %d" % (tag, i), file=sys.stderr, flush=True)
                try:
                    en = le.decode("utf-8", "ignore").strip()
                    ru = lr.decode("utf-8", "ignore").strip()
                except Exception:
                    continue
                if not ok_en(en):
                    continue
                # rus tarjimasi faqat inson tarjimasi boʻlgan korpuslardan olinadi:
                # WikiMatrix avtomatik moslashtirilgan — tarjimasi notoʻgʻri boʻlishi mumkin
                if tag == "wm" or not ok_ru(ru, en):
                    ru = ""
                h = en.lower()
                if h in seen:
                    continue
                seen.add(h)
                st[tag] += 1
                for w in hits(h, hw, form):
                    c = res[w]
                    if len(c) < MAXW:
                        c.append([en, ru, tag])
    with open(out, "w", encoding="utf-8") as f:
        for w in sorted(res):
            f.write(json.dumps({"w": w, "x": res[w]}, ensure_ascii=False) + "\n")
    st["words"] = len(res)
    st["with_ru"] = sum(1 for v in res.values() if any(x[1] for x in v))
    st["ge3"] = sum(1 for v in res.values() if len(v) >= 3)
    print(json.dumps(st, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
