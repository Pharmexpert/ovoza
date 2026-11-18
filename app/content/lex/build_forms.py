#!/usr/bin/env python3
"""Soʻz shakllari indeksi: «running» → «run», «children» → «child», «went» → «go».

Shakl katta lugʻatda alohida yozuv sifatida boʻlsa ham indeksga kiradi: oʻsha yozuvda
oʻzbekcha tarjima boʻlmasa, ilova asos soʻznikini grammatik belgi bilan koʻrsatadi.

Manba: lexcore.jsonl dagi «plural of X», «past tense of X» kabi taʼriflar (Wiktionary).
Chiqish: <out>/lf_<ikki harf>.json — {"running": ["run", "pp"], …}
  [0] asos soʻz, [1] qisqa belgi: pl (koʻplik), pt (oʻtgan zamon), pp (sifatdosh),
      pr (hozirgi zamon), 3s, cm (qiyosiy), sp (orttirma), alt (muqobil shakl).
Indeks faqat asos soʻz katta lugʻatda bor boʻlsa yoziladi.
"""
import json, os, re, sys, collections

KIND = [
    (re.compile(r"^plural of\s+(.+)$", re.I), "pl"),
    (re.compile(r"^past tense of\s+(.+)$", re.I), "pt"),
    (re.compile(r"^simple past( tense)? (of|and past participle of)\s+(.+)$", re.I), "pt"),
    (re.compile(r"^past participle of\s+(.+)$", re.I), "pp"),
    (re.compile(r"^present participle( and gerund)? of\s+(.+)$", re.I), "pr"),
    (re.compile(r"^gerund of\s+(.+)$", re.I), "pr"),
    (re.compile(r"^third[- ]person singular.*? of\s+(.+)$", re.I), "3s"),
    (re.compile(r"^comparative (degree |form )?of\s+(.+)$", re.I), "cm"),
    (re.compile(r"^superlative (degree |form )?of\s+(.+)$", re.I), "sp"),
    (re.compile(r"^(alternative|obsolete|archaic|dated|informal|nonstandard) (form|spelling) of\s+(.+)$", re.I), "alt"),
    (re.compile(r"^inflection of\s+([^:]+)", re.I), "alt"),
]
WORD = re.compile(r"^[A-Za-z][A-Za-z' -]{0,40}$")
SHARD = re.compile(r"[^a-z]")
TAIL = re.compile(r"\s*[.,;:(\[].*$")


def base_of(gloss):
    for rx, tag in KIND:
        m = rx.match(gloss.strip())
        if m:
            b = TAIL.sub("", m.groups()[-1]).strip().strip(".")
            if WORD.match(b):
                return b, tag
    return None, None


def main(core, packdir, out):
    heads = set()
    idx = json.load(open(os.path.join(packdir, "lx_idx.json"), encoding="utf-8"))
    for s in idx["shards"]:
        for r in json.load(open(os.path.join(packdir, "lx_%s.json" % s), encoding="utf-8")):
            heads.add(r["w"].lower())
    forms, skipped = {}, 0
    for line in open(core, encoding="utf-8"):
        e = json.loads(line)
        w = e["w"]
        lw = w.lower()
        got = None
        for p in e["p"]:
            for d in p["d"]:
                b, tag = base_of(d)
                if b and b.lower() in heads and b.lower() != lw:
                    got = [b, tag]
                    break
            if got:
                break
        if got:
            forms[lw] = got
        else:
            skipped += 1
    sh = collections.defaultdict(dict)
    for f, v in forms.items():
        sh[SHARD.sub("_", (f + "__")[:2])][f] = v
    os.makedirs(out, exist_ok=True)
    total = 0
    counts = {}
    for k, d in sorted(sh.items()):
        js = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(out, "lf_%s.json" % k), "w", encoding="utf-8").write(js)
        total += len(js.encode())
        counts[k] = len(d)
    json.dump({"v": 1, "n": len(forms), "shards": counts},
              open(os.path.join(out, "lf_idx.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"forms": len(forms), "no_base": skipped,
                      "shards": len(counts), "MB": round(total / 1048576, 1)}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
