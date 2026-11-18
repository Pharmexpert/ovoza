"""v8.5: replace 135 stub examples (phrase-only or trailing '...') with full sentences + uz/ru."""
import json, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub_examples_v85.json')))
by = {}
for o in F: by.setdefault(o['L'], []).append(o)
n = 0
for L, items in by.items():
    p = os.path.join(A, f'deck_{L}.json'); D = json.load(open(p))
    for o in items:
        e = D[o['i']]; j = o['j']
        assert j < len(e['x']), (L, o['i'], j)
        e['x'][j], e['xu'][j], e['xr'][j] = o['x'], o['xu'], o['xr']; n += 1
    json.dump(D, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print('replaced', n)
