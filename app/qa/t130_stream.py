# -*- coding: utf-8 -*-
"""t130: brauzerda real vaqtda diktovka (VAD boʻlaklash) va lugʻat hover kartasi.
Statik tekshiruv: nat.web.js va web.ui.js dagi mantiq joyidami."""
import io, os, re, sys
d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nat = io.open(os.path.join(d, 'ext', 'nat.web.js'), encoding='utf-8').read()
ui  = io.open(os.path.join(d, 'ext', 'web.ui.js'), encoding='utf-8').read()
fails = []
def ok(c, m):
    if not c: fails.append(m)

# ——— real vaqtda diktovka ———
ok('function vad()' in nat, 'vad() yoʻq')
ok('vad();' in nat, 'level() vad() ni chaqirmaydi')
ok('function cut()' in nat, 'cut() yoʻq')
ok('function mkRec(' in nat, 'mkRec() yoʻq')
ok('function segPush(' in nat and 'function segPump(' in nat, 'segment navbati yoʻq')
ok('SEG_MIN' in nat and 'SEG_MAX' in nat and 'SEG_SIL' in nat and 'VAD_TH' in nat, 'VAD chegaralari yoʻq')
# boʻlak yopilgach yangisi darhol boshlanadi
ok(re.search(r"if \(!last && RECon\)[\s\S]{0,120}RECmr = mkRec\(RECstream\)", nat), 'yangi boʻlak boshlanmaydi')
# har boʻlak natijasi darhol maydonga qoʻshiladi
ok(re.search(r"fire\('onResult'", nat), 'onResult boʻlak tugaganda chaqirilmaydi')
# tartib: bitta soʻrov — bittalab
ok('if (SEGbusy || !SEGq.length) return;' in nat, 'navbat ketma-ket emas')
# eskirgan javob tashlanadi
ok('it.g !== SEGgen' in nat, 'avlod tekshiruvi yoʻq')
# start yangi avlodni ochadi
ok('SEGgen++; SEGq = [];' in nat, 'start() avlodni yangilamaydi')
# mikrofon ochilgandan keyingina «tinglanmoqda»
i_gum = nat.index('navigator.mediaDevices.getUserMedia')
i_lis = nat.index("state('listening', 'online')")
ok(i_lis > i_gum, '«listening» mikrofondan oldin qoʻyilgan')
ok('vadReset();' in nat, 'vadReset chaqirilmaydi')
# eski bitta-blob yoʻli olib tashlandi
ok('RECbuf' not in nat, 'eski RECbuf qoldi')
ok('function send()' not in nat, 'eski send() qoldi')
# chegaralar maʼnoli
m = re.search(r'SEG_MIN = (\d+), SEG_MAX = (\d+), SEG_SIL = (\d+), VAD_TH = ([\d.]+)', nat)
ok(bool(m), 'chegaralar oʻqilmadi')
if m:
    mn, mx, sl, th = int(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4))
    ok(500 <= mn <= 2000, 'SEG_MIN maʼnosiz: %d' % mn)
    ok(mn < mx <= 20000, 'SEG_MAX maʼnosiz: %d' % mx)
    ok(300 <= sl <= 1200, 'SEG_SIL maʼnosiz: %d' % sl)
    ok(0.01 <= th <= 0.2, 'VAD_TH maʼnosiz: %s' % th)

# ——— lugʻat hover kartasi ———
ok('function hoverCard(' in ui, 'hoverCard() yoʻq')
ok('hoverCard();' in ui, 'hoverCard() ishga tushirilmagan')
ok('#ovzpv' in ui, 'karta uslubi yoʻq')
ok('__o90.lookup' in ui, 'lugʻatdan qidirmaydi')
ok('__o90r.revLookup' in ui, 'teskari qidiruv yoʻq')
ok('(hover:hover) and (pointer:fine)' in ui, 'faqat sichqonchada ishlashi tekshirilmagan')
ok('.w97[data-w]' in ui and '.xw[data-w]' in ui, 'nishon tanlagichlar toʻliq emas')
ok(re.search(r"/\^\\\\d\+\$/\.test\(w\)", ui) or "/^\\d+$/.test(w)" in ui, 'raqamli data-w ajratilmagan')
ok('pointer-events:none' in ui, 'karta sichqonchani ushlab qolmasligi kerak')

# ——— dizayn ———
ok('box-shadow:0 0 0 1px var(--line' in ui, 'ustun kartasi soyasi yoʻq')
ok('position:sticky;top:0' in ui, 'sarlavha yopishqoq emas')
ok('font-variant-numeric:tabular-nums' in ui, 'raqamlar bir xil enlikda emas')
ok("aria-current=\"true\"]::before" in ui, 'faol boʻlim koʻrsatkichi yoʻq')

print(('t130: %d xato' % len(fails)) if fails else 't130: hammasi oʻtdi')
for f in fails: print('  ✗', f)
if fails: sys.exit(1)

# ——— 11.19.4: moslashuvchan VAD, TTS hodisalari, yetishmagan native funksiyalar ———
fails2 = []
def ok2(c, m):
    if not c: fails2.append(m)

ok2('function vadFloor()' in nat, 'vadFloor() yoʻq')
ok2('VAD_RING' in nat and 'VADring' in nat, 'fon shovqini oynasi yoʻq')
ok2('function vadTh()' in nat and 'VADfloor * 1.6' in nat, 'chegara fonga moslashmaydi')
ok2('n >= 10 ? a3 : a0' in nat, 'fon 10-foizlik qiymat emas (bir lahzalik uzilish buzadi)')
ok2('dur > 8000 ? 260 : dur > 5000 ? 380' in nat, 'uzun boʻlakda pauza talabi qisqarmaydi')
ok2('VADfloor = 0; VADring = []; VADri = 0;' in nat, 'start() fonni tiklamaydi')

# TTS hodisalari — «Tinglash» tugmasi holati
ok2('function ttsFire(' in nat, 'ttsFire() yoʻq')
ok2("ttsFire('start')" in nat and "ttsFire('done')" in nat, 'TTS start/done yuborilmaydi')
ok2(nat.count("ttsFire('done')") >= 3, 'TTS done barcha yoʻllarda emas')
ok2("u.onstart = function () { ttsFire('start'); };" in nat, 'brauzer ovozi start bermaydi')
ok2('if (bor) ttsFire(\'done\');' in nat, 'stopSpeak() done bermaydi')

# Kutubxona: matn kitob
ok2('var TXTB' in nat and 'libSaveText: function' in nat, 'libSaveText yoʻq — kitob qoʻshib boʻlmaydi')
ok2("u.indexOf('file:txt/') === 0" in nat, 'matn kitob uri sxemasi notoʻgʻri')
ok2('var loc = TXTB.get(uri);' in nat, 'parse() mahalliy matn kitobni ochmaydi')
ok2('var CVB' in nat and 'libCoverPut: function' in nat, 'muqova saqlash yoʻq')

# ilova chaqiradigan HAMMA native funksiya mavjudligi
import glob
keys = set(re.findall(r"^\s{2,4}([A-Za-z_$][\w$]*)\s*:\s*function", nat, re.M))
used = set()
for fp in glob.glob(os.path.join(d, 'ext', '*.js')):
    if os.path.basename(fp) in ('nat.web.js', 'web.ui.js'): continue
    t = io.open(fp, encoding='utf-8').read()
    used |= set(re.findall(r"nat\(\s*'([A-Za-z_$][\w$]*)'", t))
    used |= set(re.findall(r"\bN\.([A-Za-z_$][\w$]*)\s*\(", t))
t = io.open(os.path.join(d, 'ext', 'index.base.html'), encoding='utf-8').read()
used |= set(re.findall(r"\bN\.([A-Za-z_$][\w$]*)\s*\(", t))
yoq = sorted(used - keys)
ok2(not yoq, 'nat.web.js da yetishmaydi: ' + ', '.join(yoq))

print(('t130b: %d xato' % len(fails2)) if fails2 else 't130b: hammasi oʻtdi')
for f in fails2: print('  ✗', f)
if fails2: sys.exit(1)

# ——— 11.19.5: jonli (oraliq) natija, HUD, buyruq paneli ———
f3 = []
def ok3(c, m):
    if not c: f3.append(m)

srv = io.open(os.path.join(d, 'server', 'ovoza_admin', 'api2.py'), encoding='utf-8').read()
# server: ?partial=1 kunlik hisobga qoʻshilmaydi
ok3('partial = req.query_params.get("partial") == "1"' in srv, 'server oraliq soʻrovni ajratmaydi')
ok3('150 if partial else 30' in srv, 'oraliq soʻrov uchun chegara koʻtarilmagan')
ok3('if partial:\n        return {"text": r.get("text", ""), "partial": True,' in srv,
    'oraliq natija kunlik hisobga qoʻshilmasligi kerak')
i_p = srv.index('if partial:\n        return {"text"')
i_u = srv.index('_web_usage(who, add_sec=')
ok3(i_p < i_u, 'oraliq qaytish _web_usage dan oldin boʻlishi kerak')

# mijoz: oraliq yuborish
ok3('function pSend()' in nat, 'pSend() yoʻq — oraliq natija yuborilmaydi')
ok3("'/api/web/asr?partial=1&lang='" in nat, 'oraliq soʻrov manzili notoʻgʻri')
ok3("fire('onPartial'" in nat, 'onPartial yuborilmaydi')
ok3('ptmr = setInterval(pSend, 1200)' in nat, 'oraliq soʻrov 1,2 s da bir boʻlishi kerak')
ok3('function pStop()' in nat and nat.count('pStop();') >= 2, 'oraliq taymer toʻxtatilmaydi')
ok3("mr !== RECmr" in nat, 'eskirgan oraliq javob ajratilmaydi')
ok3(nat.count('.start(400)') == 2, 'MediaRecorder boʻlagi 400 ms boʻlishi kerak')
ok3("state('listening', 'online')" in nat, "yozuv yorligʻi «oflayn» deb qolgan")

# web.ui: jonli karta, HUD, Ctrl+K
ok3('#live:not(:empty)' in ui, 'jonli matn kartasi uslubi yoʻq')
ok3('@keyframes ovzpulse' in ui and '@keyframes ovzcaret' in ui, 'jonli belgilar animatsiyasi yoʻq')
ok3('function recHud()' in ui and 'recHud();' in ui, 'yozuv koʻrsatkichi yoʻq')
ok3("--ovz-lvl" in ui, 'mikrofon sathi halqasi yoʻq')
ok3("dataset.ovzrec" in ui, 'yozuv holati body ga yozilmaydi')
ok3('#ovzrec' in ui, 'yozuv soati yoʻq')
ok3('function cmdPalette()' in ui and "e.key === 'k'" in ui, 'Ctrl+K buyruq paneli yoʻq')
ok3('function keysSheet()' in ui, 'klaviatura yorliqlari varaqasi yoʻq')
ok3("e.key === 'D'" in ui, 'Ctrl+Shift+D yorligʻi yoʻq')
ok3('#srcPane,body.ovzweb #dstPane{padding-bottom' in ui, 'suzuvchi tugmalar ustma-ust tushadi')

print(('t130c: %d xato' % len(f3)) if f3 else 't130c: hammasi oʻtdi')
for x in f3: print('  ✗', x)
if f3: sys.exit(1)

# ——— 11.19.6: kutubxona — PDF sahifa koʻrinishi, OPDS, mehmon ———
f4 = []
def ok4(c, m):
    if not c: f4.append(m)

e34 = io.open(os.path.join(d, 'ext', 'ext34.js'), encoding='utf-8').read()
ng = io.open(os.path.join(d, 'server', 'ovoza_admin', 'netget.py'), encoding='utf-8').read()

# PDF endigina yuklangan boʻlsa ham sahifa koʻrinishida ochilsin
ok4("ext: ((f.kind || '') === 'pdf' ? 'pdf' : 'txt')" in nat, 'PDF matn rejimida ochiladi')
ok4("LIBW.big['srv:' + f.id] = f.hajm;" in nat, 'PDF hajmi big ga yozilmaydi — Range oʻqish ishlamaydi')
ok4('self.MAXB * 2) return;' in nat, 'juda katta PDF butunlay xotiraga tortiladi')

# OPDS kataloglari
ok4("libHttp: function (url, id)" in nat, 'libHttp hali stub')
ok4("'/api/web/net?url='" in nat, 'OPDS vositachisi ishlatilmaydi')
ok4("fire('onLibHttp'" in nat, 'onLibHttp qaytarilmaydi')
ok4("libDownload: function (url, nom, id)" in nat, 'libDownload hali stub')
ok4("'/api/web/import'" in nat and 'ochiq:' in nat, 'katalogdan yuklash ochiq rejimda emas')
ok4('@app.get("/api/web/net")' in srv, 'server vositachisi yoʻq')
ok4('def fetch(url, ochiq=False)' in ng, 'netget ochiq rejimi yoʻq')
ok4('if not _public_ip(urllib.parse.urlparse(u).hostname)' in ng, 'ochiq rejimda SSRF tekshiruvi yoʻq')
ok4('not u.lower().startswith("https://")' in ng, 'ochiq rejim http ni rad etmaydi')
ok4('bookserver.archive.org' not in e34, 'oʻlik katalog manzili qolgan (archive.org)')
ok4('public_domain.atom' not in e34, 'oʻlik katalog manzili qolgan (feedbooks)')
ok4('catalog.feedbooks.com/catalog/index.atom' in e34, 'yangi Feedbooks manzili yoʻq')

# papka tanlash va mehmon
ok4('libPickFolder: function(){ LIBW.pick(true); }' in nat, 'papka tanlash fayl tanlash bilan bir xil')
ok4('inp.webkitdirectory = true' in nat, 'papka tanlash haqiqiy emas')
ok4('meYangila: function ()' in nat, 'kirish tekshiruvi yoʻq')
ok4("fire('onLibNeedLogin'" in nat, 'mehmonga tushunarli xabar yoʻq')
ok4('function libGuest()' in ui and 'libGuest();' in ui, 'Kutubxonada mehmon ogohlantirishi yoʻq')
ok4('#ovzguest' in ui, 'mehmon ogohlantirishi uslubi yoʻq')
# ilova chaqiradigan funksiyalarda stub qolmasin (kutubxona)
for fn in ('libHttp', 'libDownload', 'libSaveText', 'libPickFolder'):
    ok4(("miss('%s')" % fn) not in nat, '%s hali stub' % fn)

print(('t130d: %d xato' % len(f4)) if f4 else 't130d: hammasi oʻtdi')
for x in f4: print('  ✗', x)
if f4: sys.exit(1)

# ——— 11.19.7: Audiolar (au*), Google Drive, kvota mantigʻi ———
f5 = []
def ok5(c, m):
    if not c: f5.append(m)

AU = ('auList','auMeta','auOpen','auPlay','auPause','auStop','auSeek','auSpeed','auLoop',
      'auState','auTitle','auRename','auDelete','auEditSeg','auShare','auSynth',
      'auSynthCancel','auSynthStopKeep')
for fn in AU:
    ok5(("miss('%s')" % fn) not in nat, '%s hali stub' % fn)
    ok5(re.search(r"^  %s: function" % fn, nat, re.M) is not None, '%s joriy qilinmagan' % fn)
ok5('var AUD = {' in nat, 'AUD saqlagichi yoʻq')
ok5("indexedDB.open(self.DB" in nat, 'audio IndexedDB da saqlanmaydi')
ok5('function auTts(' in nat and 'function auDur(' in nat, 'sintez yordamchilari yoʻq')
ok5("fire('onAuProg'" in nat and "fire('onAuSaved'" in nat and "fire('onAuErr'" in nat,
    'sintez hodisalari yuborilmaydi')
ok5('created: r.created' in nat, 'roʻyxatda `created` yoʻq — sana 1970 boʻlib chiqadi')
ok5('goPart:' in nat and 'upto:' in nat, 'boʻlaklab ijro yoʻq')

# kvota: 0 = cheksiz
ok5('!m.limit.quota_mb' not in nat, 'quota_mb=0 notoʻgʻri «joy yoʻq» deb hisoblanmoqda')
ok5('!m.limit.quota_mb' not in ui, 'quota_mb=0 notoʻgʻri «joy yoʻq» deb hisoblanmoqda (ui)')

# Google Drive
ok5('const DRIVE=' in e34 and 'async function driveBook(' in e34, 'Drive havolasi yoʻli yoʻq')
ok5("else if(k==='drive')driveBook();" in e34, 'menyuda Drive bandi yoʻq')
ok5("if(DRIVE.test(u)){driveBook(u);return}" in e34, 'Drive havolasi sahifa matni sifatida olinmoqda')
ok5('drive' in nat and 'onedrive' in nat and 'ochiq:' in nat, 'libDownload Drive havolasini ajratmaydi')

print(('t130e: %d xato' % len(f5)) if f5 else 't130e: hammasi oʻtdi')
for x in f5: print('  ✗', x)
if f5: sys.exit(1)

# ——— 11.19.8: imo-ishora, watchdog, moslashuv, ovozlash, marshrut ———
f6 = []
def ok6(c, m):
    if not c: f6.append(m)

# fayl oynasi SINXRON ochilishi kerak (await dan keyin brauzer bloklaydi)
ok6('tekshir: function ()' not in nat, 'pick() hali asinxron tekshiruvdan keyin ochilmoqda')
ok6('me: null,' in nat and 'meYangila: function ()' in nat, 'kirish holati keshlanmagan')
i_pick = nat.index('pick: function (papka)')
i_p2 = nat.index('pick2: function (papka)')
seg = nat[i_pick:i_p2]
ok6('.then(' not in seg, 'pick() ichida then() bor — fayl oynasi bloklanadi')
ok6('self.pick2(papka);' in seg, 'pick() pick2 ni chaqirmaydi')
ok6('LIBW.meYangila();' in nat, 'start da kirish holati olinmaydi')

# watchdog — «koʻz» rejimida sakramasin
ok6("koRin('textV')" in ui, 'watchdog textV ni hisobga olmaydi')
ok6('if (++yoq < 5) return;' in ui, 'watchdog darhol sakraydi (kutish yoʻq)')
ok6("koRin('srcPane')" in ui, 'watchdog srcPane ni hisobga olmaydi')

# oyna moslashuvi
ok6('--ovz-wrap:min(880px,calc(100vw - var(--ovz-rail) - 40px))' in ui, 'ustun kengligi oynaga moslashmaydi')
ok6("'html{overflow-x:hidden}'" in ui, 'gorizontal siljish toʻsilmagan')

# matnni ovozlash
ok6('function spkBtn()' in ui and 'spkBtn();' in ui, 'matnni ovozlash tugmasi yoʻq')
ok6("getElementById('text')" in ui and 'N.speak(' in ui, 'ovozlash matn maydonini oʻqimaydi')
ok6('function spkLang()' in ui, 'ovozlash tili aniqlanmaydi')

# boʻlim manzillari
ok6('var SLUG = {' in ui and 'function router()' in ui, 'marshrutlagich yoʻq')
ok6('history.pushState' in ui and "popstate" in ui, 'manzil almashmaydi yoki orqaga ishlamaydi')
ok6('_APP_SLUGS' in srv and 'class _AppSF(_SF)' in srv, 'serverda boʻlim manzillari yoʻq')
ok6('@app.get("/app/{slug}")' not in srv,
    'alohida /app/{slug} yoʻli lugʻat fayllarini 404 qiladi — StaticFiles ichida boʻlishi kerak')
ok6('str(path).strip("/") in _APP_SLUGS' in srv, 'StaticFiles boʻlim manzilini index.html ga yoʻnaltirmaydi')

print(('t130f: %d xato' % len(f6)) if f6 else 't130f: hammasi oʻtdi')
for x in f6: print('  ✗', x)
if f6: sys.exit(1)

# ——— 11.19.9: ASR xatolari va oraliq soʻrovning ustuvorligi ———
f7 = []
def ok7(c, m):
    if not c: f7.append(m)

asr = io.open(os.path.join(d, 'server', 'ovoza_admin', 'asrweb.py'), encoding='utf-8').read()
ok7('def recognise(raw, lang="uz", role="guest", wait=30, max_sec=None)' in asr,
    'recognise() wait/max_sec qabul qilmaydi')
ok7('POOL.transcribe(lang, f32, wait=wait)' in asr, 'wait hovuzga uzatilmaydi')
ok7('asrweb.recognise(raw, lang=lang, role=role, wait=2, max_sec=24)' in srv,
    'oraliq soʻrov yakuniyni kutib qoldiradi')
ok7('if (SEGbusy || SEGq.length) return;' in nat, 'oraliq soʻrov yakuniyga yoʻl bermaydi')
ok7('if (yosh > 9000) return;' in nat, 'uzun boʻlakda oraliq soʻrov toʻxtamaydi')
ok7('err.kod = r.status;' in nat, 'xato kodi olinmaydi — 429 «javob bermadi» boʻlib chiqadi')
ok7("if (kod === 429)" in nat and '/kunlik/i.test(m)' in nat, 'kunlik chegara ajratilmagan')
ok7("kod === 413" in nat, 'juda katta yozuv xabari yoʻq')
ok7('if (!it.r) { it.r = 1; SEGq.unshift(it); return; }' in nat, 'server band boʻlsa qayta urinilmaydi')
ok7("it.waited = 1;" in nat, 'qayta urinish darhol — server boʻshashiga vaqt yoʻq')
ok7('ASRqolgan' in nat and 'qolgan' in ui, 'qolgan chegara koʻrsatilmaydi')

print(('t130g: %d xato' % len(f7)) if f7 else 't130g: hammasi oʻtdi')
for x in f7: print('  ✗', x)

# ——— t130h: audiolarni qurilmalar orasida sinxronlash (11.20) ———
f8 = []
def ok8(c, m):
    if not c: f8.append(m)

for k in ("SNOM: 'audio'", 'syncPull: function', 'syncPush: function',
          'rebuild: function', 'ochirilgan', 'auQayta'):
    ok8(k in nat, 'nat.web.js da yoʻq: ' + k)
ok8('if (!(r.parts > 0))' in nat, 'auOpen bulutdagi yozuvni ajratmaydi')
ok8('AUD.ochirilgan.push' in nat, 'auDelete qabr toshi qoʻymaydi — oʻchirish tarqalmaydi')
ok8(nat.count('AUD.syncPush()') >= 3, 'syncPush synth/rename/delete dan chaqirilmaydi')
_i = nat.index('syncPush: function'); _j = nat.index('rebuild: function', _i)
ok8('blob' not in nat[_i:_j], 'syncPush MP3 boʻlaklarini yuboradi — kvota yeyiladi')
ok8('(?<=' not in nat, 'lookbehind ishlatilgan — eski Safari da yiqiladi')
ok8("fetch('/api/web/sync/' + self.SNOM" in nat, 'sinxron yoʻli notoʻgʻri')
ok8('auSync: function' in nat, 'qoʻlda sinxronlash funksiyasi yoʻq')
ok8('var hammasi = self.recs.slice()' in nat,
    'oʻchirishda roʻyxat ustida yurilmoqda — yozuvlar oʻtkazib yuboriladi')
srv_sync = io.open(os.path.join(d, 'server', 'ovoza_admin', 'syncweb.py'), encoding='utf-8').read()
ok8('"audio"' in srv_sync, 'serverda audio toʻplami ruxsat etilmagan')

print(('t130h: %d xato' % len(f8)) if f8 else 't130h: hammasi oʻtdi')
for x in f8: print('  ✗', x)
sys.exit(1 if (f7 or f8) else 0)
