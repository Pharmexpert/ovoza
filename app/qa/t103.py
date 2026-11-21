"""11.12 · Reader kichik lugʻati, Katta lugʻat holati va kross-havolalar, qaydlarda diktovka, Profil roʻyxati, majburiy kirish,
Diary kalendari (Google/Samsung/Outlook — CalendarContract mock: qa/mock_cal.js), nutqni tanish sozlamalari.
Ishga tushirish: python3 qa/t103.py"""
import os, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8903'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []; outs = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


BASE = "try{localStorage.removeItem('set97flat');localStorage.removeItem('authOpt')}catch(e){};localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');localStorage.setItem('acct',JSON.stringify({email:'t@example.com',token:'TOK'}));0"
ASR = ("window.__asr={engine:'auto',svc:'',enBig:false};Native.asrInfo=()=>JSON.stringify(Object.assign({device:true,sdk:34,active:'com.google.android.googlequicksearchbox/.Svc',"
       "services:[{id:'com.google.android.googlequicksearchbox/.Svc',pkg:'com.google.android.googlequicksearchbox',label:'Google'},{id:'com.samsung.android.bixby/.Svc',pkg:'com.samsung.android.bixby',label:'Samsung'}]},__asr));"
       "Native.asrSet=(k,v)=>{__asr[k]=k==='enBig'?v==='1':v};Native.asrDeviceDownload=l=>{window.__pk=l;return true};Native.deleteModel=()=>true;0")


def build(prod):
    out = os.path.join(ASSETS, '_t103_%s.html' % prod); outs.append(out)
    subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=prod, OUT_HTML=out), capture_output=True)
    return '_t103_%s.html' % prod


def page(b, html, errs, extra='0'):
    pg = b.new_context(viewport={'width': 360, 'height': 780}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_cal.js'))
    pg.add_init_script(BASE); pg.add_init_script(ASR); pg.add_init_script(extra)
    pg.goto(f'http://127.0.0.1:{PORT}/{html}'); pg.wait_for_timeout(2300); return pg


try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        # ---------- Reader: kichik lugʻat va Katta lugʻat holati ----------
        pg = page(b, build('reader'), errs, "Native.padState=()=>JSON.stringify({s:'none',p:0});0")
        pg.evaluate("__o20.navTo('lib')"); pg.wait_for_timeout(900)
        t = pg.inner_text('#flt')
        ok('15406' in t.replace(' ', '').replace(' ', ''), f'Reader: kichik lugʻat 0 emas ({t[:40]!r})')
        ok('387' in pg.inner_text('#big97go') and 'yuklab' not in pg.inner_text('#big97go'), 'APK ichidagi baza: «Katta lugʻat · 387 121», «yuklab olinadi» yozuvi yoʻq (paket holati none)')
        # ---------- Katta lugʻat: kross-havolalar ----------
        pg.evaluate("__o97.bigOpen('book')"); pg.wait_for_timeout(800)
        ok(pg.locator('#bgBody li.lx90 .xw-en').count() > 20 and pg.locator('#bgBody li.lx90 .xw-uz').count() >= 2 and pg.locator('#bgBody li.lx90 .xw-ru').count() >= 2, 'taʼrif, misol va UZ/RU tarjimalardagi soʻzlar bosiladigan')
        pg.evaluate("[...document.querySelectorAll('#bgBody .lxp .xw-en')].find(x=>x.dataset.w==='collection').click()"); pg.wait_for_timeout(700)
        ok(pg.evaluate("__o97.state().w") == 'collection' and 'collection' in pg.inner_text('#bgBody li.lx90 .en'), 'inglizcha soʻz bosilganda — shu soʻz kartasi (collection)')
        ok(pg.evaluate("App.back()") is True and pg.inner_text('#bgBody li.lx90 .en').startswith('book'), '«Orqaga» — oldingi soʻzga (book)')
        pg.wait_for_timeout(400); pg.evaluate("[...document.querySelectorAll('#bgBody .o .xw-ru')][0].click()"); pg.wait_for_timeout(800)
        st = pg.evaluate("__o97.state()")
        ok(st['q'] == 'книга' and pg.locator('#bgBody .w97[data-w=book]').count() + pg.locator('#bgBody li.lx90').count() >= 1, f'ruscha soʻz bosilganda — teskari qidiruv («{st["q"]}» → book)')
        pg.evaluate("__o97.bigOpen('book')"); pg.wait_for_timeout(600)
        pg.evaluate("[...document.querySelectorAll('#bgBody .o .xw-uz')].find(x=>x.dataset.w==='kitob').click()"); pg.wait_for_timeout(800)
        ok(pg.evaluate("__o97.state().q") == 'kitob' and pg.locator('#bgBody .w97[data-w=book]').count() == 1, 'oʻzbekcha soʻz bosilganda — teskari qidiruv (kitob → book)')
        bg = pg.evaluate("getComputedStyle(document.querySelector('#bgBody li.lx90 .lxp ol>li')||document.body).backgroundColor") if pg.locator('#bgBody li.lx90').count() else 'rgba(0, 0, 0, 0)'
        # ---------- Profil roʻyxati ----------
        pg.evaluate("__o97.bigClose();__o20.navTo('pf')"); pg.wait_for_timeout(900)
        ok(pg.is_visible('#pf108') and pg.locator('#pf108 .n97').count() >= 6 and not pg.is_visible('#pfBody .pfsafe'), f"Profil — guruhlangan roʻyxat ({pg.locator('#pf108 .n97').count()} qator), kartalar yashirin")
        pg.evaluate("[...document.querySelectorAll('#pf108 .n97')].find(b=>/Barcha sozlamalar/.test(b.textContent)).click()"); pg.wait_for_timeout(700)
        ok(pg.evaluate("document.getElementById('set').classList.contains('on')"), 'qator bosilganda asl amal bajariladi (Sozlamalar ochildi)')
        # ---------- Qaydlarda diktovka ----------
        pg.evaluate("document.getElementById('set').classList.remove('on');__o37.qdOpen()"); pg.wait_for_timeout(600)
        ok(pg.locator('#qdMic107').count() == 1, 'qaydlar roʻyxatida 🎙 «Ovozli qayd» tugmasi')
        pg.evaluate("document.getElementById('qdMic107').click()"); pg.wait_for_timeout(900)
        ok(pg.locator('#qeMic107.on').count() == 1 and any(c[0] == 'start' and c[1] == 'uz' for c in pg.evaluate('__calls')), 'yangi qayd ochildi va oʻzbekcha tinglash boshlandi')
        pg.evaluate("App.onResult(JSON.stringify({text:'bugun yigʻilish boʻldi'}))"); pg.wait_for_timeout(200)
        pg.evaluate("document.getElementById('qeMic107').click()"); pg.wait_for_timeout(300)
        ok(pg.locator('#qeMic107.on').count() == 0 and 'ilish' in pg.inner_text('#qeB'), 'qayta bosilganda toʻxtadi, matn qaydda')
        ok(not errs, f'Reader: JS xatosi yoʻq ({errs[:2]})')
        # ---------- Majburiy kirish ----------
        errs2 = []
        pg = page(b, build('ovoza'), errs2, "localStorage.removeItem('acct');localStorage.setItem('gateForce','1');0")
        pg.wait_for_timeout(900)
        ok(pg.is_visible('#gate') and pg.locator('#gtLater').count() == 0, 'hisob yoʻq — kirish ekrani, «Keyinroq» yoʻq')
        ok(pg.evaluate("App.back()") is True and pg.is_visible('#gate'), '«Orqaga» bilan yopilmaydi')
        ok(pg.locator('#gtGrace').count() == 0, 'internet bor — «internetsiz davom etish» koʻrsatilmaydi')
        pg.evaluate("localStorage.setItem('acct',JSON.stringify({email:'a@b.uz',token:'T'}));__o66.check()"); pg.wait_for_timeout(500)
        ok(not pg.is_visible('#gate'), 'kirgandan keyin ekran yopiladi')
        pg.evaluate("localStorage.setItem('acctStale',String(Date.now()))"); pg.wait_for_timeout(4500)
        ok(not pg.is_visible('#gate') and pg.evaluate("__o66.need()") is False, 'keyin kirish qayta soʻralmaydi (token eskirsa ham — bir marta)')
        pg = page(b, '_t103_ovoza.html', errs2, "localStorage.removeItem('acct');localStorage.setItem('gateForce','1');Native.isOnline=()=>false;0")
        pg.wait_for_timeout(900)
        ok(pg.is_visible('#gtGrace'), 'internet yoʻq — «Hozircha internetsiz davom etish»')
        pg.click('#gtGrace'); pg.wait_for_timeout(5000)
        ok(not pg.is_visible('#gate'), 'internetsiz vaqtincha ishlash mumkin (4 s tekshiruvdan keyin ham)')
        pg = page(b, '_t103_ovoza.html', errs2, "localStorage.removeItem('acct');localStorage.removeItem('onb');localStorage.setItem('onbForce','1');0")
        pg.click('#onbNext'); pg.wait_for_timeout(500)
        ok(pg.locator('#onbLater').count() == 0 and 'Hisobga kiring' in pg.inner_text('#onbBody'), 'onboarding: «Hisobsiz davom etish» yoʻq')
        pg.evaluate("document.getElementById('onbSkip').click()"); pg.wait_for_timeout(500)
        ok(pg.is_visible('#gate'), '«Keyinroq» (yuqorida) ham kirish ekranini ochadi')
        ok(not errs2, f'Ovoza: JS xatosi yoʻq ({errs2[:2]})')
        # ---------- Nutqni tanish sozlamalari ----------
        pg = page(b, '_t103_ovoza.html', errs2)
        pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(700); pg.click('#nav97 .n97[data-k=learn]'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#asr111') and 'Avto' in pg.inner_text('#asr111') and 'Google' in pg.inner_text('#asr111'), 'Diktovka: «Nutqni tanish — Avto · Google»')
        pg.click('#asr111'); pg.wait_for_timeout(400); pg.click('#pkSheet.on [data-k=device]'); pg.wait_for_timeout(300)
        ok(pg.evaluate("__asr.engine") == 'device', 'dvigatel tanlandi: telefon ichida')
        pg.click('#asrPk111'); pg.wait_for_timeout(400); pg.click('#pkSheet.on [data-k=uz]'); pg.wait_for_timeout(300)
        ok(pg.evaluate("window.__pk") == 'uz', 'oʻzbekcha til paketi yuklab olish soʻraldi')
        pg.evaluate("window.__calls.length=0"); pg.click('#asrBig111'); pg.wait_for_timeout(400); pg.click('#askOk'); pg.wait_for_timeout(400)
        ok(pg.evaluate("__asr.enBig") is True and any(c[0] == 'download' and c[1] == 'en' for c in pg.evaluate('__calls')), 'kengaytirilgan inglizcha model: yoqildi va yuklab olinmoqda')
        # ---------- Diary kalendari ----------
        errs3 = []
        pg = page(b, build('diary'), errs3)
        pg.evaluate("__o37.qdOpen()"); pg.wait_for_timeout(800)
        ok(pg.is_visible('#cal110') and pg.is_visible('#c110pa') and not pg.is_visible('#dCalWrap'), 'kalendar: ruxsat kartasi, eski kalendar yashirin')
        pg.click('#c110pa'); pg.wait_for_timeout(700)
        ok(pg.locator('#cal110 .c110d .bars i').count() >= 5, f"ruxsatdan keyin Google/Outlook voqealari kunlarda ({pg.locator('#cal110 .c110d .bars i').count()} chiziq)")
        ok('Vosiljon aka' in pg.inner_text('#cal110 .c110a') and 'Kun boʻyi' in pg.inner_text('#cal110 .c110a'), 'bugungi kun jadvali: kun boʻyi voqea')
        ok('↻' in pg.inner_text('#cal110 .c110a'), 'takrorlanuvchi voqea belgisi')
        pg.fill('#c110qi', 'Farmakopeya yigʻilishi'); pg.click('#c110qa'); pg.wait_for_timeout(500)
        ok(pg.is_visible('#ev110') and pg.input_value('#evT') == 'Farmakopeya yigʻilishi', 'tez qoʻshish → voqea oynasi nomi bilan')
        pg.select_option('#evC', '4'); pg.select_option('#evM', '60'); pg.select_option('#evP', 'FREQ=WEEKLY'); pg.fill('#evL', 'FMXM')
        pg.click('#evS'); pg.wait_for_timeout(600)
        sv = pg.evaluate("__calDB.saved")[-1]
        ok(sv['cal'] == 4 and sv['remind'] == 60 and sv['rrule'] == 'FREQ=WEEKLY' and sv['loc'] == 'FMXM' and sv['end'] > sv['begin'], f'Outlook kalendariga saqlandi: eslatma 60 daq, haftalik, joy ({sv["cal"]}, {sv["rrule"]})')
        ok('Farmakopeya yigʻilishi' in pg.inner_text('#cal110 .c110a') and pg.evaluate("__calDB.synced") >= 1, 'yangi voqea kun jadvalida, sinxronlash soʻraldi')
        pg.evaluate("[...document.querySelectorAll('.c110i[data-e]')].find(b=>/Farmakopeya/.test(b.textContent)).click()"); pg.wait_for_timeout(500)
        pg.fill('#evT', 'Farmakopeya kengashi'); pg.click('#evS'); pg.wait_for_timeout(500)
        ok(pg.evaluate("__calDB.saved")[-1].get('id') and 'Farmakopeya kengashi' in pg.inner_text('#cal110 .c110a'), 'tahrirlash: shu voqea yangilandi (id bilan)')
        pg.evaluate("[...document.querySelectorAll('.c110i[data-e]')].find(b=>/kengashi/.test(b.textContent)).click()"); pg.wait_for_timeout(500)
        pg.click('#evDel'); pg.wait_for_timeout(400); pg.click('#askOk'); pg.wait_for_timeout(600)
        ok('kengashi' not in pg.inner_text('#cal110 .c110a'), 'oʻchirish tasdiq bilan')
        pg.evaluate("document.getElementById('c110n').click()"); pg.wait_for_timeout(400)
        nm = pg.inner_text('#cal110 .c110h h3')
        pg.evaluate("document.getElementById('c110t').click()"); pg.wait_for_timeout(400)
        ok(nm != pg.inner_text('#cal110 .c110h h3'), 'oy almashtirish va «Bugun»')
        pg.evaluate("document.getElementById('c110c').click()"); pg.wait_for_timeout(500)
        ok(pg.locator('#cl110 .clR').count() == 4 and 'akmal@outlook.com' in pg.inner_text('#cl110'), 'kalendarlar roʻyxati (Google va Outlook hisoblari)')
        pg.evaluate("document.querySelector('#cl110 [data-c=\"4\"]').click()"); pg.evaluate("document.getElementById('clX').click()"); pg.wait_for_timeout(600)
        ok(pg.evaluate("JSON.parse(localStorage.cal110hide)") == ['4'] and pg.evaluate("__o110.state().ev.every(e=>e.cal!==4)"), 'Outlook kalendari yashirildi')
        ok(not errs3, f'Diary: JS xatosi yoʻq ({errs3[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for o in outs:
        try: os.remove(o)
        except Exception: pass
print('t103:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
