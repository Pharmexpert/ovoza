"""v8.5: B2 3D «Music lover» — 'band' C2:355 (halqa, tasma) → A1:477 (musiqiy guruh, ansambl)."""
import json, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
C = json.load(open(os.path.join(A, 'course.json'))); n = 0
for l in C:
    if l['lv'] != 'B2': continue
    for u in l['units']:
        for ls in u['ls']:
            if ls['c'] == '3D' and 'C2:355' in ls['k']:
                ls['k'] = ['A1:477' if k == 'C2:355' else k for k in ls['k']]; n += 1
json.dump(C, open(os.path.join(A, 'course.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('fixed', n)
