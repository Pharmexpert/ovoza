#!/usr/bin/env python3
"""Lugʻat yigʻish skriptlari uchun umumiy yordamchilar."""
import re

TOK = re.compile(r"[a-z][a-z'’-]*")
MAXN = 5          # koʻp soʻzli bosh soʻzlar uchun eng uzun birikma


# Iboralardagi oʻrinbosarlar: «hold one's horses» → «hold your horses»,
# «drive someone crazy» → «drove the kids crazy».
POSS = {"my", "your", "his", "her", "its", "our", "their", "one's"}
REFL = {"myself", "yourself", "himself", "herself", "itself", "ourselves",
        "yourselves", "themselves", "oneself"}
OBJ1 = {"me", "you", "him", "her", "it", "us", "them", "everyone", "everybody",
        "someone", "somebody", "people", "anyone", "anybody"}
DET = {"the", "a", "an", "my", "your", "his", "her", "its", "our", "their",
       "this", "that", "these", "those", "some", "every"}
FUNC = {"and", "or", "but", "to", "of", "in", "on", "at", "for", "with", "by",
        "from", "is", "was", "be", "been", "are", "were", "not", "no", "as",
        "if", "so", "than", "that", "which", "who", "what", "when"}
# Faqat shu soʻzlardan iborat qoliplar («this is someone», «do sb good»)
# har qanday matnga mos tushadi — ular oʻrinbosarli qidiruvdan chiqariladi.
COMMON = FUNC | DET | {
    "be", "am", "do", "does", "did", "have", "has", "had", "get", "got", "go",
    "come", "make", "take", "give", "put", "know", "think", "see", "say", "tell",
    "want", "like", "it", "this", "you", "i", "me", "he", "she", "we", "they",
    "little", "good", "well", "very", "much", "more", "most", "all", "up", "out",
    "off", "down", "over", "about", "into", "just", "one", "there", "here",
    "how", "now", "then", "can", "will", "would", "could", "should", "may",
    "might", "must", "about", "after", "before", "back", "away", "it's"}
SOFT = {"very", "good", "bit", "lot", "little", "few", "much", "more", "most",
        "new", "old", "great", "big", "same", "other", "only", "own", "really"}
SLOT = {"one's": "P", "someone's": "Q", "somebody's": "Q", "sb's": "Q",
        "oneself": "R", "someone": "O", "somebody": "O", "sb": "O",
        "something": "S", "sth": "S", "someplace": "S", "somewhere": "S"}
_PAT = {}


def _pats(hw):
    k = id(hw)
    if k in _PAT:
        return _PAT[k]
    idx = {}
    for w in hw:
        if " " not in w:
            continue
        ts = TOK.findall(w.lower().replace("’", "'"))
        sl = [SLOT.get(t) for t in ts]
        fixed = [t for t, s in zip(ts, sl) if not s]
        if (not any(sl) or len(fixed) < 2 or len(ts) > 7
                or all(t in COMMON for t in fixed)):
            continue
        pat = [("#" + s) if s else t for t, s in zip(ts, sl)]
        first = pat[0]
        keys = ([first] if not first.startswith("#") else
                sorted(POSS) if first == "#P" else
                sorted(REFL) if first == "#R" else ["'s"] if first == "#Q" else [])
        for kk in keys:
            idx.setdefault(kk, []).append((pat, w))
    _PAT.clear()
    _PAT[k] = idx
    return idx


def _slot(kind, toks, j):
    """oʻrinbosar toks[j:] boshidan qaysi uzunliklarni egallay oladi."""
    n = len(toks)
    if j >= n:
        return []
    t = toks[j]
    if kind == "P":
        return [1] if t in POSS else []
    if kind == "R":
        return [1] if t in REFL else []
    if kind == "Q":
        r = [1] if (t in POSS or t.endswith("'s")) else []
        if t in DET and j + 1 < n and toks[j + 1].endswith("'s"):
            r.append(2)
        return r
    if kind == "O":
        if t in OBJ1:
            return [1]
        if t in DET and j + 1 < n and toks[j + 1] not in FUNC and toks[j + 1] not in SOFT:
            return [2]
        return [1] if t not in FUNC and t not in DET and t not in POSS else []
    if kind == "S":
        return [m for m in (1, 2, 3) if j + m <= n and toks[j + m - 1] not in FUNC]
    return []


def _match(pat, toks, i, form, first=True):
    if not pat:
        return True
    p = pat[0]
    if i >= len(toks):
        return False
    if p.startswith("#"):
        return any(_match(pat[1:], toks, i + m, form, False) for m in _slot(p[1], toks, i))
    t = toks[i]
    if t == p or (first and form and form.get(t) == p):
        return _match(pat[1:], toks, i + 1, form, False)
    return False


def hits(text, hw, form=None, maxn=MAXN):
    """Matnda uchragan bosh soʻzlar (bir va koʻp soʻzlilar, soʻz shakllari ham)."""
    toks = TOK.findall(text.lower().replace("’", "'"))
    out = set()
    n = len(toks)
    pidx = _pats(hw)
    for i, t in enumerate(toks):
        if pidx:
            ks = [t]
            if form and form.get(t):
                ks.append(form[t])
            if t.endswith("'s"):
                ks.append("'s")
            for kk in ks:
                for pat, w in pidx.get(kk, ()):
                    if w not in out and _match(pat, toks, i, form):
                        out.add(w)
        if t in hw:
            out.add(t)
        if form:
            b = form.get(t)
            if b:
                out.add(b)
        for k in range(2, maxn + 1):
            if i + k > n:
                break
            g = " ".join(toks[i:i + k])
            if g in hw:
                out.add(g)
            elif form:
                b = form.get(g)
                if b:
                    out.add(b)
    return out
