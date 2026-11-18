#!/usr/bin/env python3
"""kaikki.org Uzbek (English Wiktionary, CC BY-SA 4.0) dan en→uz juftliklarini ajratadi.

Uzbek soʻzining inglizcha izohi («kun → day») teskari yoʻnaltiriladi: day → kun.
Chiqish: uz_pairs.json  {"day": ["kun", "kunduz"], …}
"""
import json, re, sys, collections

OK = re.compile(r"^[a-z][a-z' -]{0,30}$")
STRIP = re.compile(r"\s*\([^)]*\)|\s*\[[^\]]*\]")
LEAD = re.compile(r"^(to|a|an|the)\s+", re.I)


def main(src, out):
    pairs = collections.defaultdict(list)
    for line in open(src, encoding="utf-8", errors="ignore"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        uz = d.get("word", "").strip()
        if not uz or d.get("pos") in ("character", "suffix", "prefix", "name"):
            continue
        if re.search(r"[Ѐ-ӿ]", uz):      # kirill shakli — lotin bazaga qoʻshilmaydi
            continue
        for s in d.get("senses", []) or []:
            if set(s.get("tags") or []) & {"obsolete", "archaic", "rare", "dialectal"}:
                continue
            for g in s.get("glosses", []) or []:
                g = LEAD.sub("", STRIP.sub("", g)).strip().lower()
                if OK.match(g) and uz not in pairs[g] and len(pairs[g]) < 6:
                    pairs[g].append(uz)
    pairs = {k: v for k, v in pairs.items() if v}
    json.dump(pairs, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"en_headwords": len(pairs),
                      "uz_forms": sum(len(v) for v in pairs.values())}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
