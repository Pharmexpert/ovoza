"""11.13 · ext113: diktovkadan keyin «Tuzatish» paneli (past ishonchli soʻzlar, 3 tagacha variant, qoʻlda tahrir),
«Bu gap notoʻgʻri yozildi» — juftlik telefonda saqlanadi; Sozlamalar → Maxfiylik rozilisiz hech narsa yuborilmaydi,
rozilik yoqilgach navbat /api/stt_fix ga ketadi; qayd muharririda ham panel chiqadi. Java koʻprigi: Google n-best (alts) maydoni.
Ishga tushirish: python3 qa/t113.py"""
import os, sys, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8913')); OUT = os.path.join(ASSETS, '_t113.html')


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT='ovoza', OUT_HTML=OUT), capture_output=True, text=True)
ok(r.returncode == 0, 'ovoza varianti yigʻildi')
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
API = """setTimeout(()=>{window.__api=[];Native.apiDevice=()=>'dev-qa';Native.api=(id,path,body)=>{let b={};try{b=JSON.parse(body||'{}')}catch(e){}
  window.__api.push([path,b]);setTimeout(()=>App.onApi(id,JSON.stringify({ok:true})),20)}},0);"""
java = open(os.path.join(ROOT, 'src', 'uz', 'ovozxat', 'MainActivity.java'), encoding='utf-8').read()
ok('MainActivity.resJson(bundle, first)' in java and '"alts"' in java and 'MAX_RESULTS", 3' in java, 'Java: Google natijasida n-best (alts) va ishonch (conf)')

def dictate(pg, payload, lang='uz'):
    pg.evaluate("l=>document.querySelector('#langs [data-l=\"'+l+'\"]').click()", lang); pg.wait_for_timeout(150)
    pg.evaluate("()=>document.getElementById('mic').click()"); pg.wait_for_timeout(250)
    pg.evaluate("p=>{clearInterval(window.__recT);App.onResult(JSON.stringify(p))}", payload); pg.wait_for_timeout(120)
    pg.evaluate("()=>{window.__rec=false;clearInterval(window.__recT);App.onState('idle','')}"); pg.wait_for_timeout(450)

errs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 360, 'height': 800}); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(API)
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('lang',JSON.stringify('uz'))")
        pg.goto(f'http://127.0.0.1:{PORT}/_t113.html'); pg.wait_for_timeout(2000)
        pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(300)
        # 1) Vosk ishonchi: past conf soʻz belgilanadi
        dictate(pg, {'text': 'bugun havo juda issiq qalaysz', 'result': [{'word': 'bugun', 'conf': 1}, {'word': 'havo', 'conf': .97}, {'word': 'juda', 'conf': .99}, {'word': 'issiq', 'conf': .9}, {'word': 'qalaysz', 'conf': .31}]})
        ok(pg.is_visible('#fx113'), 'diktovka toʻxtagach «Tuzatish» paneli chiqdi')
        w = pg.eval_on_selector_all('#fx113 .fxw', 'e=>e.map(x=>x.textContent)')
        ok(w == ['qalaysz'], f'past ishonchli soʻz belgilandi: {w}')
        bx = pg.eval_on_selector('#fx113 .fxw', 'e=>{const r=e.getBoundingClientRect();return [r.width,r.height]}')
        ok(bx[0] >= 48 and bx[1] >= 48, f'soʻz tugmasi ≥ 48×48 ({bx})')
        ok(all(pg.eval_on_selector_all('#fx113 button', 'e=>e.map(x=>!!(x.getAttribute("aria-label")||x.textContent.trim()))')), 'panel tugmalarida yorliq bor')
        pg.click('#fx113 .fxw'); pg.wait_for_timeout(300)
        opts = pg.eval_on_selector_all('#pkSheet [data-k]', 'e=>e.map(x=>x.dataset.k)')
        alts = [o[2:] for o in opts if o.startswith('a:')]
        ok(1 <= len(alts) <= 3 and 'edit' in opts and 'ok' in opts, f'3 tagacha variant + «Oʻzim yozaman» + «Toʻgʻri»: {alts}')
        ok(alts and alts[0] == 'qalaysiz', f'lugʻatdan yaqin soʻz birinchi: «qalaysiz» ({alts})')
        pg.click('#pkSheet [data-k="a:qalaysiz"]'); pg.wait_for_timeout(300)
        v = pg.evaluate("document.getElementById('text').value")
        ok('qalaysiz' in v and 'qalaysz' not in v, f'variant matnga qoʻllandi: «{v[-40:]}»')
        ok(pg.evaluate("JSON.parse(localStorage.texts||'{}').uz||''").find('qalaysiz') >= 0, 'oʻzgarish saqlandi (LS texts)')
        # 2) «Bu gap notoʻgʻri yozildi» — rozilik yoʻq: faqat telefonda
        pg.click('#fx113 .fxe'); pg.wait_for_timeout(300)
        ok(pg.is_visible('#fxIn') and pg.evaluate("document.getElementById('fxIn').maxLength") < 0, 'gap tahrirlash oynasi (textarea, uzunlik cheklovisiz)')
        pg.fill('#fxIn', 'Bugun havo juda issiq, qalaysiz?'); pg.click('#fxOk'); pg.wait_for_timeout(400)
        v = pg.evaluate("document.getElementById('text').value")
        fb = pg.evaluate("JSON.parse(localStorage.asrFb||'[]')")
        ok(v.endswith('Bugun havo juda issiq, qalaysiz?'), 'tuzatilgan gap matnga yozildi')
        ok(len(fb) >= 2 and fb[-1]['heard'] == 'bugun havo juda issiq qalaysz' and fb[-1]['fixed'] == 'Bugun havo juda issiq, qalaysiz?' and fb[-1]['lang'] == 'uz' and 'eng' in fb[-1], f'juftlik telefonda saqlandi (heard/fixed/eng/lang)')
        ok(not [a for a in pg.evaluate('__api') if a[0] == '/stt_fix'], 'rozilik yoʻq — /stt_fix ga hech narsa yuborilmadi')
        ok('telefonda saqlandi' in pg.inner_text('#toast') and 'Yuborishni yoqish' in pg.inner_text('#toast'), 'xabar: «shu telefonda saqlandi» + «Yuborishni yoqish»')
        ok(pg.evaluate("JSON.parse(localStorage.asrFbQ||'[]').length") == 0, 'navbat boʻsh (rozilik yoʻq)')
        # 3) Sozlamalar → Maxfiylik: rozilik → navbat yuboriladi
        pg.evaluate("()=>{__o20.navTo('hub');document.getElementById('hubSet').click()}"); pg.wait_for_timeout(500)
        ok(pg.locator('#asrFb113').count() == 1 and pg.get_attribute('#asrFb113', 'aria-checked') == 'false', 'Maxfiylik: «Diktovka tuzatishlarini yuborish» (odatiy oʻchiq)')
        pg.evaluate("()=>document.getElementById('asrFb113').click()"); pg.wait_for_timeout(700)
        sent = [a[1] for a in pg.evaluate('__api') if a[0] == '/stt_fix']
        ok(pg.get_attribute('#asrFb113', 'aria-checked') == 'true' and len(sent) == len(fb), f'rozilik yoqildi → saqlangan {len(fb)} ta juftlik yuborildi')
        ok(sent and sent[-1]['raw'] == 'bugun havo juda issiq qalaysz' and sent[-1]['fixed'].startswith('Bugun') and sent[-1]['lang'] == 'uz' and sent[-1]['dev'] == 'dev-qa' and 'audio' not in json.dumps(sent[-1]), 'yuborilgan maydonlar: dev, lang, raw, fixed, eng, ver (ovoz yoʻq)')
        ok(pg.evaluate("JSON.parse(localStorage.asrFbQ||'[]').length") == 0, 'yuborilgach navbat tozalandi')
        pg.evaluate("()=>document.getElementById('setBack').click()"); pg.wait_for_timeout(300)
        pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(1700)
        # 4) Google n-best: farq qilgan soʻz belgilanadi, variant n-best dan
        dictate(pg, {'text': 'i like the wether today', 'alts': ['i like the weather today', 'i like the whether today']}, 'en')
        w = pg.eval_on_selector_all('#fx113 .fxw', 'e=>e.map(x=>x.textContent)')
        ok(w == ['wether'], f'n-best boʻyicha belgilandi: {w}')
        pg.click('#fx113 .fxw'); pg.wait_for_timeout(300)
        alts = [o[2:] for o in pg.eval_on_selector_all('#pkSheet [data-k]', 'e=>e.map(x=>x.dataset.k)') if o.startswith('a:')]
        ok(alts[:2] == ['weather', 'whether'], f'variantlar avval tanish xizmatidan: {alts}')
        pg.click('#pkSheet [data-k="edit"]'); pg.wait_for_timeout(300)
        pg.fill('#askIn', 'weather'); pg.click('#askOk'); pg.wait_for_timeout(400)
        ok('I like the weather today.' in pg.evaluate("document.getElementById('text').value"), '«Oʻzim yozaman» — qoʻlda tahrir qoʻllandi')
        sent2 = [a[1] for a in pg.evaluate('__api') if a[0] == '/stt_fix']
        ok(len(sent2) == len(sent) + 1 and sent2[-1]['lang'] == 'en', 'rozilik yoqiq — yangi soʻz tuzatishi ham yuborildi')
        pg.wait_for_timeout(1700)
        # 5) ishonch yoʻq — lugʻatda yoʻq soʻz
        dictate(pg, {'text': 'this is a simple tset'}, 'en')
        w = pg.eval_on_selector_all('#fx113 .fxw', 'e=>e.map(x=>x.textContent)')
        ok(w == ['tset'], f'lugʻatda yoʻq soʻz belgilandi: {w}')
        pg.click('#fx113 .fxw'); pg.wait_for_timeout(300)
        alts = [o[2:] for o in pg.eval_on_selector_all('#pkSheet [data-k]', 'e=>e.map(x=>x.dataset.k)') if o.startswith('a:')]
        ok('test' in alts and len(alts) <= 3, f'tahrir masofasi boʻyicha variantlar: {alts}')
        pg.click('#pkSheet [data-k="ok"]'); pg.wait_for_timeout(300)
        ok(pg.locator('#fx113 .fxw').count() == 0, '«Toʻgʻri» — belgi olib tashlandi')
        pg.click('#fx113 .fxx'); pg.wait_for_timeout(200); ok(not pg.is_visible('#fx113'), 'panel yopildi (✕)')
        # 6) rozilikni oʻchirish — yangi tuzatish yuborilmaydi
        pg.evaluate("localStorage.setItem('asrFbSend','false')")
        n0 = len([a for a in pg.evaluate('__api') if a[0] == '/stt_fix'])
        pg.evaluate("()=>{const t=document.getElementById('text');t.value+=' Oxirgi gap.'}")
        pg.evaluate("__o113._test.show([{raw:'salom dunyo',text:'Oxirgi gap.',lang:'uz',eng:'offline'}])"); pg.wait_for_timeout(200)
        pg.click('#fx113 .fxe'); pg.wait_for_timeout(300); pg.fill('#fxIn', 'Oxirgi gap, toʻgʻrisi.'); pg.click('#fxOk'); pg.wait_for_timeout(500)
        ok(len([a for a in pg.evaluate('__api') if a[0] == '/stt_fix']) == n0, 'rozilik oʻchirilgach yuborilmaydi')
        # 7) Orqaga — tahrir oynasi yopiladi, qoralama yoʻqolmaydi
        pg.click('#fx113 .fxe'); pg.wait_for_timeout(300); pg.fill('#fxIn', 'qoralama matn'); pg.evaluate('App.back()'); pg.wait_for_timeout(300)
        ok(not pg.evaluate("document.getElementById('fxSheet').classList.contains('on')"), '«Orqaga» tahrir oynasini yopdi')
        pg.click('#fx113 .fxe'); pg.wait_for_timeout(300)
        ok(pg.input_value('#fxIn') == 'qoralama matn', 'qayta ochilganda qoralama tiklandi')
        pg.click('#fxNo'); pg.wait_for_timeout(200)
        # 8) qayd muharriri
        pg.evaluate("__o37.edit(null,{title:'t113'})"); pg.wait_for_timeout(400)
        pg.evaluate("__o37.startDict('uz')"); pg.wait_for_timeout(300)
        pg.evaluate("()=>{clearInterval(window.__recT);App.onResult(JSON.stringify({text:'ertaga majlis bor'}))}"); pg.wait_for_timeout(150)
        pg.evaluate("__o37.stopDict()"); pg.wait_for_timeout(500)
        ok(pg.is_visible('#qe #fx113') and 'Ertaga majlis bor.' in pg.inner_text('#fx113'), 'qayd muharriri: diktovkadan keyin panel chiqdi')
        pg.click('#fx113 .fxe'); pg.wait_for_timeout(300); pg.fill('#fxIn', 'Ertaga soat 10 da majlis bor.'); pg.click('#fxOk'); pg.wait_for_timeout(400)
        ok('Ertaga soat 10 da majlis bor.' in pg.inner_text('#qeB'), 'qaydda gap tuzatildi')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        # RU interfeys: panel matnlari tarjima qilingan
        pg2 = ctx.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)))
        pg2.add_init_script("localStorage.setItem('uiLang',JSON.stringify('ru'))")
        pg2.goto(f'http://127.0.0.1:{PORT}/_t113.html'); pg2.wait_for_timeout(1800); pg2.evaluate("__o20.navTo('main')")
        pg2.wait_for_timeout(300); pg2.evaluate("()=>{document.getElementById('text').value='Salom dunyo qalaysz.'}")
        pg2.evaluate("__o113._test.show([{raw:'salom',text:'Salom dunyo qalaysz.',lang:'uz',eng:''}])"); pg2.wait_for_timeout(200)
        t = pg2.inner_text('#fx113')
        ok('Исправление' in t and 'Это предложение записано неверно' in t, f'ruscha: «{t[:80]}»')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(OUT)
    except Exception: pass
print(('t113: ✓ hammasi joyida' if not fails else 't113: ✗ %d kamchilik' % len(fails)))
print('FAILS:', len(fails))
sys.exit(1 if fails else 0)
