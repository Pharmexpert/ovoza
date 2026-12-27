"""11.19 · Edge-to-edge: WebView butun ekranni egallaydi (setDecorFitsSystemWindows(false)),
shuning uchun viewport metasida `viewport-fit=cover` boʻlishi SHART — usiz CSS'dagi
`env(safe-area-inset-*)` har doim 0 qaytaradi va pastki panellar navigatsiya paneli ostida qoladi.
Ishga tushirish: python3 qa/t128_edge.py"""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import checker

fails, ok = checker()
APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda p: io.open(os.path.join(APP, p), encoding='utf-8').read()

base = rd('ext/index.base.html')
m = re.search(r'<meta name="viewport" content="([^"]+)"', base)
ok(bool(m), 'index.base.html: viewport metasi bor')
vp = (m.group(1) if m else '')
ok('viewport-fit=cover' in vp, 'viewport-fit=cover bor (env(safe-area-inset-*) ishlashi uchun)')
ok('width=device-width' in vp and 'initial-scale=1' in vp, 'viewport: width va initial-scale joyida')

mainact = rd('src/uz/ovozxat/MainActivity.java')
ok('setDecorFitsSystemWindows(false)' in mainact, 'MainActivity: edge-to-edge yoqilgan')

# CSS/JS da safe-area ishlatilgan joylar — viewport-fit shular uchun kerak
n = 0
for d in ('ext',):
    for f in sorted(os.listdir(os.path.join(APP, d))):
        if f.endswith(('.css', '.js')):
            n += rd(os.path.join(d, f)).count('env(safe-area-inset')
ok(n >= 20, 'safe-area-inset koʻp joyda ishlatilgan: %d' % n)

# yigʻilgan sahifa ham shu metani olishi kerak (build.py base'dan koʻchiradi)
p = os.path.join(APP, 'assets/index.html')
if os.path.exists(p):
    built = rd('assets/index.html')
    mv = re.search(r'<meta name="viewport" content="([^"]+)"', built)
    ok(bool(mv) and 'viewport-fit=cover' in mv.group(1), 'assets/index.html: viewport-fit=cover yigʻilgan sahifada ham bor')
else:
    ok(True, 'assets/index.html hali yigʻilmagan — oʻtkazildi')

print('\nNATIJA:', 'OK' if not fails else 'XATO %d' % len(fails))
sys.exit(1 if fails else 0)
