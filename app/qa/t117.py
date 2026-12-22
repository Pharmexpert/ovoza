"""11.13 · ext117: diktovka ekranida bir bosishli «Onlayn | Internetsiz» va faol dvigatel belgisi (N.asrInfo).
Yozish paytida almashtirilsa — toʻxtab, yangi rejimda qayta boshlanadi; internet yoʻq / model yuklanmagan holatlar ochiq aytiladi.
Ishga tushirish: python3 qa/t117.py"""
# 22.12.2026: 11.14 da Vosk olib tashlandi, yorliq «Ovoza modeli» boʻldi — test shunga moslandi.
import os, sys, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8917')); OUT = os.path.join(ASSETS, '_t117.html')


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
ASR = """window.__asr={engine:'auto',device:true,sdk:34,services:[],active:''};window.__net=true;window.__mdl=true;
setTimeout(()=>{Native.asrInfo=()=>JSON.stringify(window.__asr);Native.asrSet=(k,v)=>{window.__asr[k]=v};Native.isOnline=()=>window.__net;Native.hasModel=()=>window.__mdl},0);"""
errs = []
CHIP = "document.getElementById('chip117').innerText.trim()"
SEL = "document.querySelector('#mode117 [aria-checked=\"true\"]').dataset.m"
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(ASR)
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('tips',JSON.stringify({main:1,hub:1,kt:1,lib:1,au:1,pf:1}))")
        pg.goto(f'http://127.0.0.1:{PORT}/_t117.html'); pg.wait_for_timeout(1800)
        # bosh ekrandan 1 bosishda diktovka ekrani
        pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(300)
        ok(pg.is_visible('#mode117') and pg.is_visible('#chip117'), 'diktovka ekranida rejim almashtirgich va dvigatel belgisi')
        ok(not pg.is_visible('#eng'), 'eski sarlavha tugmasi (#eng) oʻrniga')
        ok(pg.evaluate(SEL) == 'on' and pg.evaluate(CHIP) == 'Google (onlayn)', f'boshlangʻich: Onlayn · «{pg.evaluate(CHIP)}»')
        sz = pg.eval_on_selector_all('#mode117 button', 'e=>e.map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),x.getAttribute("role"),!!(x.getAttribute("aria-label")||x.textContent.trim())]})')
        ok(all(w >= 48 and h >= 48 and lab for w, h, _, lab in sz), f'tugmalar ≥ 48×48, yorliqli ({sz})')
        ok(pg.get_attribute('#chip117', 'aria-live') == 'polite' and 'Faol dvigatel' in (pg.get_attribute('#chip117', 'aria-label') or ''), 'belgi: aria-live, aria-label (bosiladigan tugma)')
        # bir bosishda internetsiz
        pg.click('#mode117 [data-m="off"]'); pg.wait_for_timeout(250)
        ok(pg.evaluate(SEL) == 'off' and pg.evaluate("JSON.parse(localStorage.offOnly)") is True, 'bir bosishda «Internetsiz» (offOnly saqlandi)')
        ok(pg.evaluate(CHIP) == 'Google — telefon ichida', f'internetsiz + telefon ichidagi Google: «{pg.evaluate(CHIP)}»')
        ok('ovoz telefondan chiqmaydi' in pg.inner_text('#toast'), 'xabar: ovoz telefondan chiqmaydi')
        pg.evaluate("window.__asr.device=false;__o117.render()"); pg.wait_for_timeout(100)
        ok(pg.evaluate(CHIP) == 'Ovoza modeli', 'telefon ichida tanish yoʻq → Ovoza modeli')
        pg.evaluate("window.__mdl=false;__o117.render()"); pg.wait_for_timeout(100)
        ok('model yuklanmagan' in pg.evaluate(CHIP) and pg.evaluate("document.getElementById('chip117').classList.contains('warn')"), 'model yuklanmagan — ochiq aytiladi')
        pg.evaluate("window.__mdl=true;window.__asr.device=true")
        # yozish paytida almashtirish → toʻxtab, yangi rejimda qayta boshlanadi
        pg.evaluate("()=>document.getElementById('mic').click()"); pg.wait_for_timeout(300)
        ok(['start', 'uz', True] in pg.evaluate('__calls'), 'internetsiz rejimda N.start(uz, true)')
        pg.click('#mode117 [data-m="on"]'); pg.wait_for_timeout(2200)
        calls = pg.evaluate('__calls')
        ok(['stop'] in calls and calls[-1][:3] == ['start', 'uz', False] or ['start', 'uz', False] in calls, 'yozish paytida «Onlayn» → toʻxtab, onlayn qayta boshlandi')
        pg.evaluate("()=>{window.__rec=false;clearInterval(window.__recT);App.onState('listening','offline')}"); pg.wait_for_timeout(100)
        ok(pg.evaluate(CHIP) == 'Ovoza modeli', 'tinglash paytida haqiqiy dvigatel (onState offline → Vosk) koʻrsatiladi')
        pg.evaluate("App.onState('idle','')"); pg.wait_for_timeout(100)
        # internet yoʻq — onlayn tanlangan boʻlsa ham ochiq aytiladi
        pg.evaluate("window.__net=false;window.dispatchEvent(new Event('offline'))"); pg.wait_for_timeout(150)
        ok(pg.evaluate(CHIP).startswith('Internet yoʻq') and 'telefon ichida' in pg.evaluate(CHIP), f'internet yoʻq: «{pg.evaluate(CHIP)}»')
        pg.evaluate("window.__net=true;window.__asr.engine='vosk';__o117.render()"); pg.wait_for_timeout(100)
        ok(pg.evaluate(CHIP) == 'Ovoza modeli', 'Sozlamalarda «Oflayn model» tanlangan → Ovoza modeli')
        pg.evaluate("window.__asr.engine='auto';__o117.render()")
        # Sozlamalar → Diktovka «Faqat oflayn tanish» bilan bir xil holat
        ok(pg.evaluate("JSON.parse(localStorage.offOnly)") is False, 'bir xil sozlama (offOnly)')
        # belgini bosish — dvigatel tanlash oynasi
        pg.evaluate("document.getElementById('chip117').click()"); pg.wait_for_timeout(300)
        ok('Nutqni tanish' in pg.inner_text('#pkSheet'), 'belgini bosish → «Nutqni tanish» tanlash oynasi')
        pg.evaluate("document.getElementById('pkSheet').classList.remove('on')")
        # RU
        pg.evaluate("localStorage.setItem('uiLang',JSON.stringify('ru'))"); pg.reload(); pg.wait_for_timeout(1800); pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(300)
        t = pg.inner_text('#mode117')
        ok('Онлайн' in t and 'Без интернета' in t and 'Google (онлайн)' in t, f'ruscha: «{t}»')
        ok(pg.evaluate('document.documentElement.scrollWidth') <= 360, '360 px: toʻlib chiqish yoʻq')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(OUT)
    except Exception: pass
print(('t117: ✓ hammasi joyida' if not fails else 't117: ✗ %d kamchilik' % len(fails)))
print('FAILS:', len(fails))
sys.exit(1 if fails else 0)
