"""Lugʻat reestrini yangilash: (1) reestr ichidagi dublikatlarni birlashtirish (dup belgisi, indekslar saqlanadi),
(2) sinonimlar roʻyxatidagi reestrda yoʻq soʻzlarni A1–C2 daraja va mavzu bilan qoʻshish, (3) kesishuvchi havolalar (xref.json).
Ishga tushirish: python3 tools/registry/merge.py  (bir marta; qayta ishga tushirilsa — oldin qoʻshilganlarni takrorlamaydi)"""
import json, collections, glob, os
A = 'assets'; L = ['a1', 'a2', 'b1', 'b2', 'c1', 'c2']
D = {l: json.load(open(f'{A}/deck_{l}.json')) for l in L}
key = lambda e: e['en'].lower().strip()
# --- 1. dublikatlar: bir xil soʻz + maʼno belgisi (g) + soʻz turkumi + mavzu
grp = collections.defaultdict(list)
for l in L:
    for i, e in enumerate(D[l]):
        if e.get('dup'): continue
        grp[(key(e), (e.get('g') or '').upper(), e.get('pos'), e.get('t'))].append((l, i))
def uniq_join(vals):
    out = []
    for v in vals:
        for p in [x.strip() for x in v.replace(';', ',').split(',')]:
            if p and p.lower() not in [o.lower() for o in out]: out.append(p)
    return ', '.join(out)
ndup = 0
for k, v in grp.items():
    if len(v) < 2: continue
    (cl, ci), rest = v[0], v[1:]
    c = D[cl][ci]
    allv = [D[l][i] for l, i in v]
    c['uz'] = uniq_join([e['uz'] for e in allv]); c['ru'] = uniq_join([e['ru'] for e in allv])
    for f in ('x', 'xu', 'xr'):
        c[f] = list(c.get(f) or [])
    for l, i in rest:
        e = D[l][i]
        for j, s in enumerate(e.get('x') or []):
            if s not in c['x'] and len(c['x']) < 5:
                c['x'].append(s); c['xu'].append((e.get('xu') or [''] * 9)[j] if j < len(e.get('xu') or []) else ''); c['xr'].append((e.get('xr') or [''] * 9)[j] if j < len(e.get('xr') or []) else '')
        e['dup'] = f'{cl}:{ci}'; ndup += 1
# --- 2. yangi soʻzlar
reg = {key(e): (l, i) for l in L for i, e in enumerate(D[l]) if not e.get('dup')}
alias = {}; added = collections.Counter()
for f in sorted(glob.glob('tools/registry/out*.jsonl')):
    for line in open(f):
        o = json.loads(line); term = o['term'].lower().strip()
        target = (o.get('lemma') if o.get('action') == 'link' else o.get('en')) or o.get('en') or o['term']
        tk = target.lower().strip()
        if tk in reg:
            if tk != term: alias[term] = tk
            continue
        lv = o['lvl'].lower()
        e = {'en': target, 'ru': o['ru'], 'uz': o['uz'], 'x': [o['x']], 'xr': [o['xr']], 'xu': [o['xu']], 't': o['t'], 'pos': o.get('pos', ''), 'src': 'syn'}
        D[lv].append(e); reg[tk] = (lv, len(D[lv]) - 1); added[lv] += 1
        if tk != term: alias[term] = tk
# --- 3. kesishuvchi havolalar
syn = json.load(open(f'{A}/syn.json')); sa = json.load(open(f'{A}/synant.json'))
canon = lambda w: alias.get(w.lower().strip(), w.lower().strip())
S = collections.defaultdict(list); AN = collections.defaultdict(list)
def addx(m, a, b):
    a, b = canon(a), canon(b)
    if a != b and a in reg and b not in m[a]: m[a].append(b)
for g in syn:
    for x in g:
        for y in g: addx(S, x, y)
for k, v in sa.items():
    for x in v[0]: addx(S, k, x[0] if isinstance(x, list) else x)
    for x in v[1]: addx(AN, k, x[0] if isinstance(x, list) else x)
xref = {'s': {k: v[:12] for k, v in S.items()}, 'a': {k: v[:8] for k, v in AN.items()}, 'al': alias}
json.dump(xref, open(f'{A}/xref.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for l in L: json.dump(D[l], open(f'{A}/deck_{l}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
live = sum(1 for l in L for e in D[l] if not e.get('dup'))
print(f'dublikat birlashtirildi: {ndup}; yangi: {dict(added)} = {sum(added.values())}; alias: {len(alias)}; xref sin: {len(S)}, ant: {len(AN)}; reestr: {live}')
