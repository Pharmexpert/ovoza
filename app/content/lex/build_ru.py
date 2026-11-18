#!/usr/bin/env python3
"""Rus Vikilugʻatining ingliz soʻzlari boʻlimi (kaikki.org, CC BY-SA 4.0) → en→ru qatlami.

Chiqish: ru_layer.json
  {"abuse": {"ipa": "[əˈbjuːs]",
             "p": [{"pos": "noun", "ru": ["злоупотребление", …],
                    "x": [["Drug abuse.", "Злоупотребление наркотиками."]]}]}}
"""
import json, re, sys

OK = re.compile(r"^[A-Za-z][A-Za-z' -]{0,40}$")
SKIP = {"character", "symbol", "prefix", "suffix", "romanization"}
BAD = {"obsolete", "archaic", "rare"}


def main(src, out):
    res = {}
    n = 0
    for line in open(src, encoding="utf-8", errors="ignore"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        w = d.get("word", "").strip()
        if not OK.match(w) or d.get("pos") in SKIP:
            continue
        ru, xs = [], []
        for s in d.get("senses", []) or []:
            if set(s.get("tags") or []) & BAD:
                continue
            for g in (s.get("glosses") or [])[:1]:
                g = re.sub(r"\s+", " ", g).strip()
                if g and g not in ru and len(ru) < 6:
                    ru.append(g[:120])
            for e in s.get("examples", []) or []:
                t, tr = (e.get("text") or "").strip(), (e.get("translation") or "").strip()
                if t and tr and len(t) <= 160 and len(xs) < 3:
                    xs.append([re.sub(r"\s+", " ", t), re.sub(r"\s+", " ", tr)])
        if not ru:
            continue
        n += 1
        e = res.setdefault(w, {"ipa": "", "p": []})
        if not e["ipa"]:
            for s in d.get("sounds", []) or []:
                if s.get("ipa"):
                    e["ipa"] = s["ipa"]
                    break
        e["p"].append({"pos": d.get("pos", ""), "ru": ru, "x": xs})
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"words": len(res), "pos_blocks": n,
                      "with_examples": sum(1 for v in res.values() if any(p["x"] for p in v["p"])),
                      "with_ipa": sum(1 for v in res.values() if v["ipa"])}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
