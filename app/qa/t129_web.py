"""11.19.2 · Brauzer adapteri (ext/nat.web.js) — Akmal 27.12 da aytgan nuqsonlar.

Muammolar: diktovka yozmasdi, Katta lugʻat boʻsh edi, rejim chipi «Ovoza modeli» (oflayn) deb turardi.
Sabablari: asset() har doim '[]' qaytarardi; state('listening') mikrofon ochilishidan oldin qoʻyilardi;
asrInfo().engine ilova tanimaydigan 'tinyasr-server' edi.
Ishga tushirish: python3 qa/t129_web.py"""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import checker

fails, ok = checker()
APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda p: io.open(os.path.join(APP, p), encoding='utf-8').read()
nw = rd('ext/nat.web.js')

# --- asset(): ilova assetlarini haqiqatan oʻqiydi ---
ok("asset: function () { return '[]'; }" not in nw, "asset() endi boʻsh '[]' qaytarmaydi")
m = re.search(r"asset: function \(name\)(.{0,700})", nw, re.S)
ok(bool(m), 'asset(name) argument oladi')
blok = m.group(1) if m else ''
ok('XMLHttpRequest' in blok and ', false)' in blok, 'asset(): sinxron XHR (ilova javobni darhol kutadi)')
ok('ASSET[n] = t' in blok and 'hasOwnProperty.call(ASSET, n)' in blok, 'asset(): natija keshlanadi')
ok('var ASSET = {};' in nw, 'ASSET keshi eʼlon qilingan')

# --- start(): «tinglanmoqda» faqat mikrofon ochilgach ---
st = nw[nw.index('start: function (lang, offline)'):nw.index('stop: function ()')]
gum = st.index('navigator.mediaDevices.getUserMedia')   # izohdagi soʻzni emas, haqiqiy chaqiruvni olamiz
ok(st.index("state('thinking')") < gum, 'start(): getUserMedia oldidan «thinking», «listening» emas')
ok(st.index("state('listening', 'online')") > gum, 'start(): «listening» getUserMedia dan keyin')
# 11.19.3: MediaRecorder endi mkRec() ichida yaratiladi — start() uni chaqiradi
ok("state('listening', 'online')" in st and st.index('mkRec(st)') < st.index("state('listening', 'online')"),
   'start(): «listening» MediaRecorder tayyor boʻlgach beriladi')
ok('setTimeout(function () {' in st and '}, 20000);' in st, 'start(): mikrofon uchun 20 s kutish chegarasi')
ok(st.count('clearTimeout(tmr)') >= 2, 'start(): chegara ikkala yoʻlda ham bekor qilinadi')
ok('Mikrofon ochilmadi' in st, 'start(): chegara tugasa tushunarli xabar')
ok('freeMic(); state(\'idle\')' in st, 'start(): xatoda mikrofon boʻshatiladi')

# --- asrInfo va pad ---
ok("engine: 'srv'" in nw and 'tinyasr-server' not in nw, "asrInfo(): engine 'srv' (ilova tanigan nom)")
ok('padState: function () { return \'{"s":"ready"}\'; }' in nw, 'padState(): «tayyor» — banner osilib qolmaydi')
ok(nw.count("miss('padFetch')") == 0, 'padFetch(): eski stub olib tashlangan')
ok("localStorage.getItem('uzLex')" in nw, 'uzLexGet(): talaffuz lugʻati localStorage dan')

# --- ext117: rejim chipi ---
e117 = rd('ext/ext117.js')
ok("if(eng==='srv')return" in e117, 'ext117: server dvigateli alohida tanilади')
ok("'Ovoza serveri'" in e117, 'ext117: chip «Ovoza serveri» deb yozadi')
ok("info().engine)==='srv'" in e117 and "seg117').style.display='none'" in e117,
   'ext117: brauzerda Onlayn/Internetsiz almashtirgichi yashiriladi')

print('\nNATIJA:', 'OK' if not fails else 'XATO %d' % len(fails))
sys.exit(1 if fails else 0)
