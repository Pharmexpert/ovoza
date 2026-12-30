"""t133 · Hisobga olinmagan qurilmalar sahifada koʻrinishi.

Nega kerak. Yopiq test kunlab «0/12 tester» boʻlib turdi, lekin bazada
oʻsha ilovalarda 12 ta qurilma ping yuborayotgan edi. Sahifa faqat «0»
koʻrsatardi, NEGA 0 ekanini aytmasdi — shu sababli sabab uzoq
aniqlanmadi. Endi progress() hisobga olinmagan qurilmalarni sanaydi va
sababini ajratadi:
    nomos_kirilmagan — qurilma hech qaysi hisobga ulanmagan
    nomos_begona     — ulangan, lekin egasi testerlar roʻyxatida yoʻq
"""
import datetime as _dt
import importlib.util as _u
import os

QA = os.path.dirname(os.path.abspath(__file__))
_sp = _u.spec_from_file_location(
    'ct3', os.path.join(QA, '..', 'server', 'ovoza_admin', 'closedtest.py'))
CT = _u.module_from_spec(_sp); _sp.loader.exec_module(CT)

bad = []
def ok(c, m):
    if not c: bad.append(m)

today = _dt.date(2026, 12, 30)
d = lambda k: (today - _dt.timedelta(days=k)).isoformat()

# tester-1 to'g'ri ulangan; dev-2 kirilmagan; dev-3 begona (kirgan, tester emas)
rows = CT.progress(
    testers=['t1@gmail.com'],
    acc_devs={'t1@gmail.com': ['dev-1'], 'boshqa@gmail.com': ['dev-3']},
    dev_app={'dev-1': 'reader', 'dev-2': 'reader', 'dev-3': 'reader'},
    daily=[(d(0), 'dev-1', 'reader'), (d(1), 'dev-1', 'reader'),
           (d(0), 'dev-2', 'reader'), (d(1), 'dev-2', 'reader'),
           (d(0), 'dev-3', 'reader')],
    today=today, need=1, window=14)
r = [x for x in rows if x['id'] == 'reader']
ok(bool(r), 'reader qatori yoʻq')
if r:
    r = r[0]
    ok(r['users'] == 1, 'tester soni %s, kutilgan 1' % r['users'])
    ok(r['nomos_kirilmagan'] == 1,
       'kirilmagan qurilma %s, kutilgan 1' % r.get('nomos_kirilmagan'))
    ok(r['nomos_begona'] == 1,
       'begona qurilma %s, kutilgan 1' % r.get('nomos_begona'))
    ok(r['nomos'] == 2, 'jami nomos %s, kutilgan 2' % r.get('nomos'))

# hammasi joyida boʻlsa ogohlantirish chiqmasligi kerak
rows2 = CT.progress(['t1@gmail.com'], {'t1@gmail.com': ['dev-1']},
                    {'dev-1': 'reader'}, [(d(0), 'dev-1', 'reader')],
                    today, need=1, window=14)
r2 = [x for x in rows2 if x['id'] == 'reader'][0]
ok(r2['nomos'] == 0, 'toza holatda nomos %s, kutilgan 0' % r2['nomos'])

# sahifa shu raqamni koʻrsatadimi
html = open(os.path.join(QA, '..', 'server', 'ovoza_admin',
                         'templates', 'testers.html'), encoding='utf-8').read()
ok('p.nomos' in html, 'testers.html: tashxis qatori yoʻq')
ok('nomos_kirilmagan' in html and 'nomos_begona' in html,
   'testers.html: sabablar ajratilmagan')

for b in bad: print('  ✗', b)
if not bad: print('  ✓ tashxis: kirilmagan/begona ajratildi va sahifada koʻrsatiladi')
print('FAILS:', len(bad))
