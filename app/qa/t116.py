"""11.13 · ext116: texnik xatolar → oddiy oʻzbekcha gap + «Nima qilish kerak» (yoʻriqnoma va bitta yechim tugmasi):
mikrofon ruxsati, internetsiz model yoʻq, xotira toʻla, tanish xizmati band, nutq eshitilmadi, internet; oddiy xabarlar oʻzgarmaydi;
ext91 tarmoq matni saqlanadi; ruscha interfeys; eski APK (sysSettings yoʻq) — matnli yoʻl. Ishga tushirish: python3 qa/t116.py"""
import os, sys, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8916')); OUT = os.path.join(ASSETS, '_t116.html')


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT='ovoza', OUT_HTML=OUT), capture_output=True, text=True)
ok(r.returncode == 0, 'ovoza varianti yigʻildi')
java = open(os.path.join(ROOT, 'src', 'uz', 'ovozxat', 'MainActivity.java'), encoding='utf-8').read()
ok('public boolean sysSettings(final String which)' in java and 'ACTION_APPLICATION_DETAILS_SETTINGS' in java, 'Java: N.sysSettings (ruxsat, internet, xotira sozlamalari)')
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SYS = "setTimeout(()=>{Native.sysSettings=w=>{(window.__calls||[]).push(['sysSettings',w]);return true}},0);"
errs = []
TOAST = "()=>({m:document.getElementById('toast').firstElementChild.textContent,a:document.getElementById('toast').lastElementChild.textContent,vis:getComputedStyle(document.getElementById('toast').lastElementChild).display!=='none'})"


def page(b, extra=''):
    pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script("localStorage.setItem('onb','1');" + extra)
    pg.goto(f'http://127.0.0.1:{PORT}/_t116.html'); pg.wait_for_timeout(1800); pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(200); return pg


def act(pg):
    pg.evaluate("document.getElementById('toast').lastElementChild.click()"); pg.wait_for_timeout(350)
    return pg.eval_on_selector_all('#pkSheet [data-k]', 'e=>e.map(x=>[x.dataset.k,x.innerText])')


try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = page(b, SYS)
        # mikrofon ruxsati (asosiy ekran onState 'denied')
        pg.evaluate("App.onState('denied','')"); pg.wait_for_timeout(100)
        t = pg.evaluate(TOAST)
        ok(t['m'] == 'Mikrofonga ruxsat berilmagan — ilova sizni eshita olmaydi' and t['a'] == 'Nima qilish kerak' and t['vis'], f'ruxsat yoʻq: oddiy gap + «Nima qilish kerak» ({t})')
        rows = act(pg)
        ok(rows and rows[0][0] == 'do' and 'Ruxsat berish' in rows[0][1] and '1.' in rows[0][1] and 'Mikrofon' in rows[0][1], 'yoʻriqnoma: qadamlar va «Ruxsat berish»')
        pg.evaluate("document.querySelector('#pkSheet [data-k=\"do\"]').click()"); pg.wait_for_timeout(200)
        ok(['sysSettings', 'app'] in pg.evaluate('__calls'), '«Ruxsat berish» → tizim sozlamasi (ilova ruxsatlari)')
        # model yoʻq
        pg.evaluate("App.onState('nomodel','uz')"); pg.wait_for_timeout(100)
        t = pg.evaluate(TOAST); ok('til modeli yuklanmagan' in t['m'] and t['vis'], f'model yoʻq: «{t["m"]}»')
        rows = act(pg); pg.evaluate("document.querySelector('#pkSheet [data-k=\"do\"]').click()"); pg.wait_for_timeout(200)
        ok('Yuklab olish' in rows[0][1] and any(c[0] == 'download' and c[1] == 'uz' for c in pg.evaluate('__calls')), '«Yuklab olish» → N.download(uz)')
        # tanish xizmati band (kod 8), nutq eshitilmadi (kod 7), onlayn tanish xatosi (kod 2)
        pg.evaluate("App.onState('error','Onlayn aniqlash ishlamadi (kod 8). Oflayn modelni yuklab oling.')"); pg.wait_for_timeout(100)
        ok('tanish xizmati band' in pg.evaluate(TOAST)['m'], 'kod 8 → «tanish xizmati band»')
        pg.evaluate("App.onState('error','Onlayn aniqlash ishlamadi (kod 7). Oflayn modelni yuklab oling.')"); pg.wait_for_timeout(100)
        ok('Nutq eshitilmadi' in pg.evaluate(TOAST)['m'], 'kod 7 → «Nutq eshitilmadi»')
        pg.evaluate("App.onState('error','Onlayn aniqlash ishlamadi (kod 2). Oflayn modelni yuklab oling.')"); pg.wait_for_timeout(100)
        ok('internet yetarli emas' in pg.evaluate(TOAST)['m'], 'kod 2 → «internet yetarli emas»')
        rows = act(pg); pg.evaluate("document.querySelector('#pkSheet [data-k=\"do\"]').click()"); pg.wait_for_timeout(400)
        ok('Internetsiz yozish' in rows[0][1] and pg.evaluate("JSON.parse(localStorage.offOnly)") is True, '«Internetsiz yozish» → rejim almashdi (offOnly)')
        pg.evaluate("localStorage.setItem('offOnly','false')")
        # xotira toʻla
        pg.evaluate("__o91.say('Saqlab boʻlmadi: QuotaExceededError: the quota has been exceeded')"); pg.wait_for_timeout(100)
        ok('boʻsh joy qolmadi' in pg.evaluate(TOAST)['m'], 'QuotaExceeded → «boʻsh joy qolmadi»')
        rows = act(pg); pg.evaluate("document.querySelector('#pkSheet [data-k=\"do\"]').click()"); pg.wait_for_timeout(200)
        ok(['sysSettings', 'storage'] in pg.evaluate('__calls'), '«Joy boʻshatish» → xotira sozlamasi')
        # tarmoq: ext91 matni saqlanadi, tugma qoʻshiladi
        t = pg.evaluate("m=>{__o91.say(m);return [document.getElementById('toast').firstElementChild.textContent,document.getElementById('toast').lastElementChild.textContent]}", 'PDF ni ochib boʻlmadi: TypeError: Failed to fetch')
        h = pg.evaluate("m=>__o91.human(m)", 'PDF ni ochib boʻlmadi: TypeError: Failed to fetch')
        ok(t[0] == h and t[1] == 'Nima qilish kerak', f'tarmoq: ext91 matni oʻzgarmadi («{t[0][:50]}») + tugma')
        # oddiy xabar — oʻzgarmaydi
        pg.evaluate("__o91.say('Saqlandi')"); pg.wait_for_timeout(50); t = pg.evaluate(TOAST)
        ok(t['m'] == 'Saqlandi' and not t['vis'], 'oddiy xabar oʻzgarmaydi, tugmasiz')
        pg.evaluate("__o91.say('Bildirishnomaga ruxsat berilmadi: Sozlamalar → Ilovalar → Ovoza → Bildirishnomalar')"); pg.wait_for_timeout(50)
        ok('Bildirishnoma' in pg.evaluate(TOAST)['m'], 'bildirishnoma ruxsati — mikrofon deb adashtirilmaydi')
        pg.evaluate("__o91.say('Avval tarjima modelini yuklab oling')"); pg.wait_for_timeout(50)
        ok(pg.evaluate(TOAST)['m'] == 'Avval tarjima modelini yuklab oling', 'tarjima modeli xabari — nutq modeli deb adashtirilmaydi')
        ok(pg.evaluate("__o116.classify('Internetsiz yozish uchun avval modelni yuklab oling')") == 'model' and pg.evaluate("__o116.classify('Mikrofonni ishga tushirib boʻlmadi')") == 'audio', 'asosiy ekran xabarlari sinflandi')
        pg.close()
        # eski APK: sysSettings yoʻq — matnli yoʻl
        pg = page(b)
        pg.evaluate("App.onState('denied','')"); act(pg); pg.evaluate("document.querySelector('#pkSheet [data-k=\"do\"]').click()"); pg.wait_for_timeout(200)
        ok('Ruxsatlar → Mikrofon' in pg.evaluate(TOAST)['m'], 'eski APK: qayerdan yoqish matn bilan aytiladi')
        pg.close()
        # RU
        pg = page(b, SYS + "localStorage.setItem('uiLang',JSON.stringify('ru'));")
        pg.evaluate("App.onState('denied','')"); pg.wait_for_timeout(100); t = pg.evaluate(TOAST)
        ok('Нет доступа к микрофону' in t['m'] and t['a'] == 'Что делать', f'ruscha: «{t["m"]}» / «{t["a"]}»')
        rows = act(pg); ok('Разрешить' in rows[0][1], 'ruscha yoʻriqnoma')
        pg.close()
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(OUT)
    except Exception: pass
print(('t116: ✓ hammasi joyida' if not fails else 't116: ✗ %d kamchilik' % len(fails)))
print('FAILS:', len(fails))
sys.exit(1 if fails else 0)
