"""t132 · Gmail nuqtalari tufayli tester jim ravishda sanalmay qolmasligi.

Nega kerak. Tester botga Gmail'ini qoʻlda yozadi («akmal.zaynidinov@gmail.com»),
ilovaga esa Google orqali kiradi va u yerda manzil boshqacha yozilishi mumkin
(«akmalzaynidinov@gmail.com»). Gmail uchun bu bitta hisob, lekin oddiy
.lower() solishtiruvi uchun ikki xil satr. Natijada qurilma hisobga
ulangan boʻlsa ham tester sifatida SANALMAYDI va /testlar sahifasida
«0/12 tester» turadi — hech qanday xato xabarisiz.

Test statik: tarmoq, baza va brauzer kerak emas. closedtest.py to'g'ridan-
to'g'ri yuklanadi va progress() haqiqiy maʼlumot bilan ishlatiladi.
"""
import datetime as _dt
import importlib.util as _u
import os

QA = os.path.dirname(os.path.abspath(__file__))
CTP = os.path.join(QA, '..', 'server', 'ovoza_admin', 'closedtest.py')

_sp = _u.spec_from_file_location('ct_test', CTP)
CT = _u.module_from_spec(_sp)
_sp.loader.exec_module(CT)

bad = []


def ok(cond, msg):
    if not cond:
        bad.append(msg)


# --- 1) canon_email ----------------------------------------------------------
for src, kut in [
    ('A.K.Mal@Gmail.com', 'akmal@gmail.com'),       # nuqta + katta harf
    ('ab+test@googlemail.com', 'ab@gmail.com'),     # +qoʻshimcha va googlemail
    ('ab@gmail.com', 'ab@gmail.com'),
    ('a.b@mail.ru', 'a.b@mail.ru'),                 # boshqa domen: nuqta MUHIM
    ('A.B@Mail.RU', 'a.b@mail.ru'),
    ('', ''),
    ('nomanzil', 'nomanzil'),
]:
    r = CT.canon_email(src)
    ok(r == kut, 'canon_email(%r) = %r, kutilgan %r' % (src, r, kut))

# --- 2) progress(): nuqtali tester ham sanalishi kerak ------------------------
# tester botga nuqta bilan yozgan, ilovaga nuqtasiz kirgan
TESTERS = ['Ali.Valiyev@gmail.com']
ACC_DEVS = {'alivaliyev@gmail.com': ['dev-1']}
DEV_APP = {'dev-1': 'reader'}
today = _dt.date(2026, 12, 30)
DAILY = [((today - _dt.timedelta(days=k)).isoformat(), 'dev-1', 'reader') for k in range(3)]

rows = CT.progress(TESTERS, ACC_DEVS, DEV_APP, DAILY, today, need=1, window=14)
rd = [r for r in rows if r.get('id') == 'reader']
ok(bool(rd), 'progress(): reader qatori yoʻq')
if rd:
    ok(rd[0]['users'] >= 1,
       'nuqtali Gmail sanalmadi: tester soni %s (kutilgan ≥1) — '
       'aynan shu nosozlik /testlar da «0/12» koʻrsatardi' % rd[0]['users'])
    ok(rd[0]['streak'] >= 1, 'uzluksiz kunlar sanalmadi: %s' % rd[0]['streak'])

# --- 3) boshqa domenda nuqta farq qilishi SHART -------------------------------
rows2 = CT.progress(['a.b@mail.ru'], {'ab@mail.ru': ['dev-2']},
                    {'dev-2': 'reader'},
                    [(today.isoformat(), 'dev-2', 'reader')], today, need=1, window=14)
rd2 = [r for r in rows2 if r.get('id') == 'reader']
if rd2:
    ok(rd2[0]['users'] == 0,
       'mail.ru da nuqta eʼtiborsiz qoldirildi — bu notoʻgʻri, '
       'faqat Gmail nuqtalarni eʼtiborga olmaydi')

# --- 4) solishtirishlar kanonik shaklga oʻtkazilganmi --------------------------
tg = open(os.path.join(QA, '..', 'server', 'ovoza_admin', 'tgbot.py'),
          encoding='utf-8').read()
ok('CT.canon_email(e) for e in (tg_cfg().get("testers")' in tg,
   'tgbot.testers(): kanonik shakl ishlatilmagan')
for frag, nom in [('CT.canon_email(u["email"]) in testers()', 'optin tekshiruvi'),
                  ('CT.canon_email(r["email"]) in ts', 'tester_chats()'),
                  ('known = CT.canon_email(em) in testers()', 'reg_finish()')]:
    ok(frag in tg, 'tgbot: %s kanonik shaklga oʻtkazilmagan' % nom)
ok('.lower() in testers()' not in tg, 'tgbot: eski .lower() solishtiruvi qolgan')

for b in bad:
    print('  ✗', b)
if not bad:
    print('  ✓ Gmail kanonik solishtiruvi: canon_email, progress() va 4 ta '
          'tgbot tekshiruvi — hammasi joyida')
print('FAILS:', len(bad))
