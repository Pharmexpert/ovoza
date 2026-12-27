"""11.19 · Kechki eslatma (server/ovoza_admin/nudge.py) — faqat yopiq sinovdagi oila ilovalari uchun.

27.12.2026: uz.ovoza Production'da, shuning uchun eslatma Ovoza ochilgan-ochilmaganiga qaramaydi.
Ishga tushirish: python3 qa/t127_nudge.py"""
import importlib.util, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import checker

fails, ok = checker()
HERE = os.path.dirname(os.path.abspath(__file__))
SRV = os.path.join(HERE, '..', 'server', 'ovoza_admin')


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SRV, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


CT = _load('closedtest')
# nudge.py `from . import closedtest` va `from .app import db` qiladi — paketsiz yuklash uchun soxta paket
import types
pkg = types.ModuleType('ovoza_admin'); pkg.__path__ = [os.path.abspath(SRV)]
sys.modules['ovoza_admin'] = pkg
sys.modules['ovoza_admin.closedtest'] = CT
fake_app = types.ModuleType('ovoza_admin.app'); fake_app.db = lambda: None; fake_app.audit = lambda *a: None
sys.modules['ovoza_admin.app'] = fake_app
spec = importlib.util.spec_from_file_location('ovoza_admin.nudge', os.path.join(SRV, 'nudge.py'))
N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)

# --- split: kimga nima kerak ---
dev_app = {'d-r': 'reader', 'd-e': 'english', 'd-d': 'diary', 'd-o': 'ovoza'}

ok(N.split(['d-r', 'd-e', 'd-d'], dev_app, {'reader', 'english', 'diary'}) == ([], []),
   'uchalasini bugun ochgan — eslatma yoʻq')
ok(N.split(['d-r', 'd-e', 'd-d'], dev_app, {'reader'}) == (['english', 'diary'], []),
   'ikkitasini ochmagan — faqat oʻshalar')
ok(N.split(['d-o'], dev_app, set()) == ([], ['reader', 'english', 'diary']),
   'faqat Ovoza oʻrnatgan — uchalasi ham hali oʻrnatilmagan')
ok(N.split(['d-o'], dev_app, {'ovoza'}) == ([], ['reader', 'english', 'diary']),
   'Ovoza ochilgani oila ilovalarini ochilgan qilmaydi')
ok(N.split(['d-r', 'd-o'], dev_app, {'ovoza'}) == (['reader'], ['english', 'diary']),
   'Ovoza ochilgan, Reader oʻrnatilgan-ochilmagan')
ok(N.split([], dev_app, set()) == ([], ['reader', 'english', 'diary']), 'qurilmasi yoʻq')
ok(N.split(['d-x'], dev_app, set()) == ([], ['reader', 'english', 'diary']), 'nomaʼlum qurilma — ovoza hisoblanadi')

# --- matn va tugmalar ---
row = {'lang': 'uz', 'miss': ['Ovoza Reader'], 'apps': ['Ovoza Diary'], 'installed': True}
s = N._msg(row)
ok('Ovoza Reader' in s and 'Ovoza Diary' in s and 'Sinov ilovasi bugun ochilmadi' in s, 'uz: ochilmagan + oʻrnatilmagan')
ok('Bugun Ovoza ochilmadi' not in s, 'eski «Bugun Ovoza ochilmadi» matni yoʻq')
kb = N._kb(row)['inline_keyboard']
ok(len(kb) == 2 and kb[0][0]['url'].startswith('https://play.google.com/store/apps/details?id=uz.ovoza.reader')
   and kb[1][0]['url'] == 'https://play.google.com/apps/testing/uz.ovoza.diary',
   'tugmalar: ochilmaganga doʻkon, oʻrnatilmaganga opt-in')

row2 = {'lang': 'ru', 'miss': [], 'apps': ['Ovoza Reader', 'Ovoza English', 'Ovoza Diary'], 'installed': False}
s2 = N._msg(row2)
ok('не установлены' in s2 and 'Ovoza Diary' in s2, 'ru: hech biri oʻrnatilmagan')
ok(len(N._kb(row2)['inline_keyboard']) == 1 and len(N._kb(row2)['inline_keyboard'][0]) == 3, 'ru: uchta opt-in tugmasi')

row3 = {'lang': 'en', 'miss': ['Ovoza English'], 'apps': [], 'installed': True}
s3 = N._msg(row3)
ok('Ovoza English' in s3 and 'Not installed yet' not in s3, 'en: faqat ochilmagan')
ok(all(k in N.TXT[l] for l in ('uz', 'ru', 'en') for k in ('miss', 'open', 'none', 'left', 'btn')), 'uch tilda kalitlar toʻliq')
ok('uz.ovoza"' not in str(N._kb(row)) and 'id=uz.ovoza&' not in str(N._kb(row3)), 'tugmalarda uz.ovoza yoʻq')


# --- due_none: oʻrnatmaganlarga chastota cheklovi ---
import datetime as _d
T0 = _d.date(2026, 12, 27)
ok(N.due_none({}, T0) is True, 'birinchi marta — yuboriladi')
ok(N.due_none({'last_none': '2026-12-27'}, T0) is False, 'bugun yuborilgan — takror yoʻq')
ok(N.due_none({'last_none': '2026-12-26'}, T0) is False, '1 kun oʻtdi — hali erta')
ok(N.due_none({'last_none': '2026-12-24'}, T0) is True, '3 kun oʻtdi — yuboriladi')
ok(N.due_none({'last_none': '2026-12-24', 'none_every': 7}, T0) is False, 'none_every=7 — hali erta')
ok(N.due_none({'last_none': '2026-12-26', 'none_every': 1}, T0) is True, 'none_every=1 — har kuni')
ok(N.due_none({'last_none': 'buzuq'}, T0) is True, 'buzuq sana — yuboriladi')
ok(N.NONE_EVERY == 3, 'standart: 3 kunda bir')

print('\nNATIJA:', 'OK' if not fails else 'XATO %d' % len(fails))
sys.exit(1 if fails else 0)
