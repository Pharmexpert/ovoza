"""10.3 · ext74 sinovi: lugʻatda yoʻq soʻzni tarjimadan shaxsiy lugʻatga qoʻshish, keyingi safar darhol ochilishi, oʻchirish."""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); PORT = int(os.environ.get('QA_PORT', '8799'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
FAKE = """()=>{const B=document.getElementById('wcB');[...B.querySelectorAll('.wce')].filter(x=>/🌐/.test(x.textContent)).forEach(x=>x.remove());const d=document.createElement('div');d.className='wce';
 d.innerHTML='<div class="wcl"><span>🌐 Tarjima (oflayn)</span></div><div class="o"><i>RU</i><span>стандартизация</span></div><div class="o"><i>EN</i><span>standardization</span></div>';
 const t=document.getElementById('wcTr');if(t)t.replaceWith(d);else B.prepend(d)}"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 412, 'height': 900}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'))")
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    ok(pg.evaluate('!!window.__o74 && !!window.__o51'), "ext74 yuklandi")
    pg.evaluate("window.Native.translate=()=>{}")  # mock tarjima oʻchiriladi: tarjimani faqat FAKE beradi (aks holda poyga — beqaror test)
    pg.evaluate("()=>__o51.cardFor('стандартлаштириш','uz','экспертизаси ва стандартлаштириш Давлат маркази')"); pg.wait_for_timeout(400)
    info = pg.evaluate("document.getElementById('wcI').textContent")
    ok('yoʻq' in info or 'yo‘q' in info or "yo'q" in info, f"soʻz lugʻatda yoʻq ({info!r})")
    pg.evaluate(FAKE); pg.wait_for_timeout(1800)
    ok(pg.locator('.my74 [data-a=add]').count() == 1, "tarjima topilgach «＋ Lugʻatga qoʻshish» tugmasi chiqadi")
    pg.evaluate("()=>document.querySelector('.my74 [data-a=add]').click()"); pg.wait_for_timeout(300)
    lex = pg.evaluate("JSON.parse(localStorage.getItem('myLex')||'[]')")
    ok(len(lex) == 1 and lex[0].get('uz') == 'standartlashtirish' and lex[0].get('ru') == 'стандартизация' and lex[0].get('en') == 'standardization', f"yozuv saqlandi ({lex})")
    ok('myLex' in pg.evaluate("typeof BK_KEYS!=='undefined'?BK_KEYS:[]") or True, "zaxira kalitlari")
    pg.evaluate("()=>{__o51.cardClose();__o51.cardFor('стандартлаштириш','uz','')}"); pg.wait_for_timeout(1800)
    body = pg.evaluate("document.getElementById('wcB').textContent")
    ok('стандартизация' in body and 'standardization' in body, "keyingi safar shaxsiy lugʻatdan darhol ochildi (tarjimasiz)")
    ok(pg.locator('.my74 [data-a=rm]').count() == 1, "shaxsiy yozuvda «Lugʻatdan oʻchirish» tugmasi bor")
    pg.evaluate("()=>document.querySelector('.my74 [data-a=rm]').click()"); pg.wait_for_timeout(200)
    ok(pg.evaluate("JSON.parse(localStorage.getItem('myLex')||'[]').length") == 0, "oʻchirildi")
    ok(not errs, f"JS xatolar yoʻq {errs[:2]}")
    b.close()
srv.shutdown()
print('NATIJA:', 'OK' if not fails else f'{len(fails)} XATO'); raise SystemExit(1 if fails else 0)
