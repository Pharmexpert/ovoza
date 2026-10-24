"""UzNorm 2.0 oltin toʻplam: python3 gold2.py → har bir qator kutilgan oʻqilishga mosligini tekshiradi (Python twin)."""
import sys; sys.path.insert(0, '/home/claude/ttstrain/pc'); import uznorm
bad = 0; n = 0
for l in open(__file__.replace('gold2.py', 'gold2.tsv'), encoding='utf-8'):
    if l.startswith('#') or '\t' not in l: continue
    s, e = l.rstrip('\n').split('\t'); n += 1; g = ' | '.join(c for c, _ in uznorm.clauses(s))
    if g != e: bad += 1; print('XATO:', s, '\n  kutilgan:', e, '\n  chiqdi:  ', g)
print(f'oltin toʻplam: {n - bad}/{n} toʻgʻri'); sys.exit(1 if bad else 0)
