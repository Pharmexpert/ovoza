#!/usr/bin/env python3
"""Open English WordNet 2024 (CC BY 4.0) → sinonim / antonim / giperonim aloqalari.

Sinonimlar soʻzning BIRINCHI (eng keng tarqalgan) maʼnosidan olinadi va soʻz turkumi
boʻyicha ajratiladi — aks holda «medicine» ga «music» kabi noyob maʼno sinonimi tushadi.

Chiqish: wn_rel.json
  {"medicine": {"n": {"s": ["medicament","medication"], "h": ["drug"]}},
   "happy":    {"a": {"s": ["glad"], "a": ["unhappy"]}}}
"""
import gzip, json, re, sys, collections
import xml.etree.ElementTree as ET

POS_MAP = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}
WORD = re.compile(r"^[A-Za-z][A-Za-z' -]{0,30}$")


def main(src, out):
    members = collections.defaultdict(list)     # synset -> [lemma]
    hyper = collections.defaultdict(list)       # synset -> [synset]
    sense_lemma = {}                            # sense id -> lemma
    entries = []                                # (lemma, pos, first_synset, [anto sense id])

    op = gzip.open if src.endswith(".gz") else open
    with op(src, "rb") as f:
        for ev, el in ET.iterparse(f, events=("end",)):
            tag = el.tag.split("}")[-1]
            if tag == "LexicalEntry":
                lem = el.find("Lemma")
                if lem is None:
                    el.clear(); continue
                w, pos = lem.get("writtenForm", ""), lem.get("partOfSpeech", "")
                if WORD.match(w) and pos in POS_MAP:
                    first, anto = None, []
                    for s in el.findall("Sense"):
                        sid, syn = s.get("id"), s.get("synset")
                        sense_lemma[sid] = w
                        if syn:
                            members[syn].append(w)
                            if first is None:
                                first = syn
                        for r in s.findall("SenseRelation"):
                            if r.get("relType") == "antonym":
                                anto.append(r.get("target"))
                    if first:
                        entries.append((w, POS_MAP[pos], first, anto))
                el.clear()
            elif tag == "Synset":
                sid = el.get("id")
                for r in el.findall("SynsetRelation"):
                    if r.get("relType") == "hypernym":
                        hyper[sid].append(r.get("target"))
                el.clear()

    res = {}
    for w, pos, syn, anto in entries:
        s = [m for m in members.get(syn, []) if m != w][:6]
        h = []
        for hs in hyper.get(syn, [])[:2]:
            for m in members.get(hs, [])[:1]:
                if m != w and m not in h:
                    h.append(m)
        a = []
        for t in anto:
            t = sense_lemma.get(t)
            if t and t != w and t not in a:
                a.append(t)
        blk = {k: v for k, v in (("s", s), ("a", a[:4]), ("h", h)) if v}
        if blk:
            res.setdefault(w, {})[pos] = blk
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"lemmas": len(res), "synsets": len(members),
                      "with_syn": sum(1 for v in res.values() if any("s" in b for b in v.values())),
                      "with_ant": sum(1 for v in res.values() if any("a" in b for b in v.values())),
                      "with_hyper": sum(1 for v in res.values() if any("h" in b for b in v.values()))}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
