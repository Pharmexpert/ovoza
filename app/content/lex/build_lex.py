#!/usr/bin/env python3
"""Wiktextract (kaikki.org, English Wiktionary, CC BY-SA 4.0) dan Ovoza leksik bazasini yigʻadi.

Chiqish: lexcore.jsonl — har bir soʻz uchun bitta satr:
  {"w": headword, "p": [{"pos","ipa","d":[gloss…],"x":[example…],"syn":[…],"ant":[…]}],
   "ru": [...], "uz": [...]}
Manba litsenziyasi CC BY-SA 4.0 — hosilaviy baza ham shu litsenziyada tarqatiladi.
"""
import json, re, sys, collections

SKIP_POS = {"character", "symbol", "punct", "romanization", "prefix", "suffix", "infix",
            "circumfix", "interfix", "combining_form", "syllable", "han", "hanzi", "kanji"}
BAD_TAG = {"obsolete", "archaic", "rare", "dated", "misspelling", "nonstandard", "vulgar"}
WORD_RE = re.compile(r"^[A-Za-z][A-Za-z'’ .-]{0,40}$")
IPA_PREF = ("General-American", "US", "GA", "Received-Pronunciation", "UK")


def pick_ipa(sounds):
    best = None
    for s in sounds or []:
        ipa = s.get("ipa")
        if not ipa:
            continue
        tags = s.get("tags") or []
        rank = 9
        for i, t in enumerate(IPA_PREF):
            if t in tags:
                rank = i
                break
        if best is None or rank < best[0]:
            best = (rank, ipa)
    return best[1] if best else ""


def clean_gloss(g):
    g = re.sub(r"\s+", " ", g).strip()
    return g[:220]


def main(src, out):
    words = {}
    n = kept = 0
    for line in open(src, encoding="utf-8", errors="ignore"):
        n += 1
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("lang_code") != "en":
            continue
        w = d.get("word", "")
        pos = d.get("pos", "")
        if pos in SKIP_POS or not WORD_RE.match(w):
            continue
        defs, exs = [], []
        for s in d.get("senses", []) or []:
            tags = set(s.get("tags") or [])
            if tags & BAD_TAG:
                continue
            for g in (s.get("glosses") or [])[:1]:
                if g and len(defs) < 4:
                    defs.append(clean_gloss(g))
            for e in (s.get("examples") or []):
                t = e.get("text") or ""
                if 15 <= len(t) <= 160 and len(exs) < 3 and e.get("type") == "example":
                    exs.append(re.sub(r"\s+", " ", t).strip())
        if not defs:
            continue
        kept += 1
        e = words.setdefault(w, {"w": w, "p": [], "ru": [], "uz": []})
        syn = [x.get("word") for x in (d.get("synonyms") or []) if x.get("word") and WORD_RE.match(x.get("word", ""))][:6]
        ant = [x.get("word") for x in (d.get("antonyms") or []) if x.get("word") and WORD_RE.match(x.get("word", ""))][:4]
        e["p"].append({"pos": pos, "ipa": pick_ipa(d.get("sounds")), "d": defs, "x": exs,
                       "syn": syn, "ant": ant})
        for t in d.get("translations") or []:
            lc = t.get("lang_code") or t.get("code")
            tw = (t.get("word") or "").strip()
            if not tw or lc not in ("ru", "uz"):
                continue
            rec = {"t": tw, "s": (t.get("sense") or "")[:90]}
            if t.get("roman"):
                rec["r"] = t["roman"]
            if rec not in e[lc] and len(e[lc]) < 12:
                e[lc].append(rec)
    with open(out, "w", encoding="utf-8") as f:
        for w in sorted(words):
            f.write(json.dumps(words[w], ensure_ascii=False) + "\n")
    st = collections.Counter()
    for e in words.values():
        st["words"] += 1
        st["ru"] += 1 if e["ru"] else 0
        st["uz"] += 1 if e["uz"] else 0
        st["ipa"] += 1 if any(p["ipa"] for p in e["p"]) else 0
        st["ex"] += 1 if any(p["x"] for p in e["p"]) else 0
    print(json.dumps({"lines": n, "senses_kept": kept, **st}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
