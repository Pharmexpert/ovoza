"""t131 · «oʻqiladigan soʻz yoʻq» (422) boʻlagi butun ishni bekor qilmasligi.

Nega kerak. 28.12.2026 da jonli trafikda aniqlandi: TTS ga faqat tinish
belgisidan iborat boʻlak yuborilsa server xato qaytaradi, mijoz esa oʻsha
bitta boʻlak tufayli BUTUN oʻqishni/MP3 ni bekor qilardi. Server 29.12 dan
beri bunday holatda 503 emas, 422 «bu boʻlakda oʻqiladigan soʻz yoʻq»
qaytaradi; mijozlar esa boʻlakni oʻtkazib yuborishi shart.

Test statik: tarmoq va brauzer kerak emas.
  1) Serverda 422 sharti bor va Lumo xabarini ham tanaydi.
  2) Kengaytma (chrome) va veb adapteri (nat.web.js) 422 ni oʻtkazib yuboradi.
  3) Filtr serverda JONLI sinalgan natijaga mos: harf yoki raqam boʻlsa
     yuboriladi, faqat belgi boʻlsa — yoʻq.
  4) Oflayn oʻzbek ovozi (DocAudio.synthUz) bitta boʻlak xatosidan toʻxtamaydi.
"""
import os
import re

QA = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(QA, '..'))
R = lambda *p: open(os.path.join(APP, *p), encoding='utf-8').read()

bad = []


def ok(cond, msg):
    if not cond:
        bad.append(msg)


# --- 1) server: 422 va ikkala xato matni -------------------------------------
api = R('server', 'ovoza_admin', 'api2.py')
ok('HTTPException(422' in api, 'api2.py: 422 yoʻq')
ok('oʻqiladigan matn yoʻq' in api, 'api2.py: oddiy ovoz xabari tekshirilmaydi')
ok('nothing in the text could be read' in api,
   'api2.py: tez (Lumo) ovozlar xabari tekshirilmaydi')

# --- 2) mijozlar 422 ni oʻtkazib yuboradi ------------------------------------
for f, needle in [(('extension', 'chrome', 'background.js'), 'kod === 422'),
                  (('extension', 'chrome', 'panel.js'), 'status === 422'),
                  (('extension', 'word', 'taskpane.js'), 'kod === 422'),
                  (('ext', 'nat.web.js'), 'kod === 422')]:
    ok(needle in R(*f), '/'.join(f) + ': 422 oʻtkazish yoʻq')

# --- 3) filtr serverdagi jonli natijaga mos keladimi --------------------------
# 29–30.12.2026 da https://ovoza.cloud/api/web/tts da tekshirilgan:
#   200 — [1][2][3], 1952, 12., A1, matn, kirill, ruscha
#   xato — «— — —», «•••», «()», emoji
JONLI = [('[1][2][3]', True), ('1952', True), ('12.', True), ('1952 y.', True),
         ('A', True), ('A1', True), ('Salom dunyo', True),
         ('Ўзбекистон Республикаси', True), ('Привет мир', True),
         ('— — —', False), ('•••', False), ('()', False), ('👍👍', False),
         ('...', False), ('«»', False), ('  -  ', False), ('★', False)]

# nat.web.js dagi AU_OQ sinfini oʻqib, Python regexiga oʻgiramiz
m = re.search(r'var AU_OQ = /\[([^\n]*?)\]/;', R('ext', 'nat.web.js'))
ok(bool(m), 'nat.web.js: AU_OQ topilmadi')
if m:
    au = re.compile('[' + m.group(1).replace('\\u', '\\u') + ']')
    for t, kut in JONLI:
        ok(bool(au.search(t)) == kut,
           'nat.web.js AU_OQ mos emas: %r kutilgan %s' % (t, kut))

# kengaytmada \p{L}\p{N} ishlatiladi (Chrome 111+) — mavjudligini tekshiramiz
ok(r'[\p{L}\p{N}]' in R('extension', 'chrome', 'content.js'),
   'content.js: harf/raqam filtri yoʻq')
ok(r'[\p{L}\p{N}]' in R('extension', 'word', 'taskpane.js'),
   'taskpane.js: harf/raqam filtri yoʻq')

# --- 4) oflayn oʻzbek ovozi bitta boʻlakdan toʻxtamaydi -----------------------
doc = R('src', 'uz', 'ovozxat', 'DocAudio.java')
i = doc.find('private static void synthUz')
ok(i > 0, 'DocAudio: synthUz topilmadi')
blok = doc[i:i + 3000]
ok('catch (Throwable th) { fails++; }' in blok,
   'DocAudio.synthUz: boʻlak xatosi ushlanmaydi — butun hujjat bekor boʻladi')
ok('if (ms == 0) throw new IOException' in blok,
   'DocAudio.synthUz: boʻsh natija himoyasi yoʻq')

for b in bad:
    print('  ✗', b)
if not bad:
    print('  ✓ 422 oʻtkazish: server, 3 ta mijoz va oflayn ovoz — hammasi joyida')
print('FAILS:', len(bad))
