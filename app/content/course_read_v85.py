"""v8.5: unit → reading relink. Rules: level within ±0.5 of the unit level, theme matches the unit title, every text used once."""
import json, os
MAP = {
 'A1':  ['r-a1-20','r-a1-3','r-a1-4','r-a1-1','r-a1-19','r-a1-5','r-a1-7','r-a1-6'],
 'A2':  ['r-a2-9','r-a2-2','r-a2-18','r-a2-4','r-a2-7','r-a2-10','r-a2-14','r-a2-1'],
 'A2+': ['r-a2-5','r-a2-17','r-a2-12','r-a2-13','r-b1-3','r-a2-6','r-a2-8','r-a2-20'],
 'B1':  ['r-b1-5','r-b1-2','r-b1-1','r-b1-12','r-b1-16','r-b1-18','r-b1-13','r-b1-10'],
 'B1+': ['r-b1-14','r-b2-10','r-b1-8','r-b2-14','r-b1-4','r-b2-19','r-b2-16','r-b1-20'],
 'B2':  ['r-b2-17','r-b2-4','r-b2-18','r-b2-20','r-b2-2','r-b2-7','r-b2-6','r-b2-3'],
 'B2+': ['r-b2-8','r-b2-12','r-b2-13','r-b2-5','r-b2-15','r-b2-11','r-c1-17','r-c1-3'],
 'C1':  ['r-c1-10','r-c1-6','r-c1-13','r-c1-14','r-c1-5','r-c1-16','r-c1-15','r-c1-4'],
 'C1+': ['r-c1-20','r-c1-7','r-c1-12','r-c1-2','r-c1-1','r-c2-16','r-c1-8','r-c1-9'],
 'C2':  ['r-c2-8','r-c2-13','r-c2-1','r-c2-3','r-c2-14','r-c2-9','r-c2-15','r-c2-11'],
}
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
C = json.load(open(os.path.join(A, 'course.json'))); R = {r['id']: r for r in json.load(open(os.path.join(A, 'reading.json')))}
ORD = ['A1','A2','B1','B2','C1','C2']; idx = lambda lv: ORD.index(lv.rstrip('+')) + (0.5 if lv.endswith('+') else 0)
allids = [r for v in MAP.values() for r in v]
assert len(allids) == len(set(allids)), 'duplicate text'
for lvl in C:
    ids = MAP[lvl['lv']]; assert len(ids) == len(lvl['units'])
    for u, r in zip(lvl['units'], ids):
        assert r in R, r
        d = ORD.index(R[r]['lv']) - idx(lvl['lv']); assert -0.5 <= d <= 0.5, (lvl['lv'], u['n'], r, d)
        u['read'] = r
json.dump(C, open(os.path.join(A, 'course.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('relinked', len(allids), 'units; unique texts', len(set(allids)))
for lvl in C: print(' ', lvl['lv'], ' | '.join(f"{u['en']} → {R[u['read']]['title']}" for u in lvl['units']))
