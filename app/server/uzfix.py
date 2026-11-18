"""Oʻzbekcha nutq tanish natijasida tushib qolgan tutuq belgilarini tiklash: «bolsa» → «boʻlsa», «malum» → «maʼlum».
Lugʻat: uzlex.json (toʻliq soʻz shakllari chastotasi + oʻzak/lemmalar). Faqat ishonchli holatda almashtiradi."""
import json, re, itertools, os
_L = None
def _lex():
    global _L
    if _L is None:
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uzlex.json'), encoding='utf-8'))
        W = d['w']; S = set(d['s'])
        ap = sorted({s for s in S if ('ʻ' in s or 'ʼ' in s) and len(s) >= 3}, key=len, reverse=True)
        pl = sorted({s for s in S if 'ʻ' not in s and 'ʼ' not in s and len(s) >= 3}, key=len, reverse=True)
        _L = (W, ap, pl)
    return _L
V = set('aeiou')
def _cands(w):
    pos = []
    for i in range(len(w) - 1):
        if w[i] in 'og' and w[i + 1].isalpha() and w[i + 1] != 'ʻ': pos.append((i + 1, 'ʻ'))
        if w[i] in V and w[i + 1] not in V and 0 < i <= 3 and w[i + 1].isalpha(): pos.append((i + 1, 'ʼ'))  # arabcha oʻzlashmalar: maʼlum, taʼlim, eʼlon
    out = set()
    for k in (1, 2):
        for comb in itertools.combinations(pos, k):
            if len({p for p, _ in comb}) < k or sum(ch == 'ʼ' for _, ch in comb) > 1: continue
            s = w
            for p, ch in sorted(comb, reverse=True): s = s[:p] + ch + s[p:]
            out.add(s)
    return out
def _pref(w, stems):
    for s in stems:
        if w.startswith(s): return len(s)
    return 0
def fix_word(tok):
    w = tok.lower()
    if len(w) < 3 or not w.isalpha() or not w.isascii(): return tok
    W, ap, pl = _lex()
    if w in W: return tok
    best, bs = None, 0
    for c in _cands(w):
        if c in W:
            sc = 1000 + W[c]
        else:
            p = _pref(c, ap)
            sc = p if p >= 4 else 0
        if sc > bs: best, bs = c, sc
    if not best: return tok
    if bs < 1000 and bs <= _pref(w, pl): return tok   # oddiy oʻzak ham tushuntiradi — tegmaymiz
    r = best
    if tok[:1].isupper(): r = r[:1].upper() + r[1:]
    return r
def fix(text):
    return re.sub(r"[A-Za-z]+", lambda m: fix_word(m.group()), text or '')
if __name__ == '__main__':
    import sys; print(fix(sys.stdin.read()))
