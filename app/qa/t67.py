"""10.1.5 · ext67 sinovi: UZ/RU tarjimalaridagi kross-havolalar, tarjimani oʻz tilida oʻqish, UZ/RU/🎨 tugmalari alohida."""
import os, sys, threading, http.server, socketserver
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
MOCK = """window.__sp=[];const _w=setInterval(()=>{if(window.Native){clearInterval(_w);const o=Native.speak;Native.speak=(t,l)=>{__sp.push([t,l]);try{return o&&o(t,l)}catch(e){}}}},5);"""
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 900})
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('posOn','true')")
    pg.add_init_script(MOCK)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    ok(pg.evaluate('!!window.__o67'), "ext67 yuklandi")
    pg.evaluate("()=>window.__o8.exOpen('house')"); pg.wait_for_timeout(800)
    n_ru = pg.evaluate("document.querySelectorAll('#exList .xl[data-l=ru]').length"); n_uz = pg.evaluate("document.querySelectorAll('#exList .xl[data-l=uz]').length")
    ok(n_ru > 20 and n_uz > 20, f"tarjimalardagi soʻzlar havolaga aylandi (ru {n_ru}, uz {n_uz})")
    ok(pg.locator('#exXr').count() == 1 and pg.locator('#exPos').count() == 1, "sarlavhada RU va 🎨 tugmalari bor")
    pg.evaluate("()=>{__calls.length=0;const x=document.querySelector('#exList .xt.xr');x.click()}"); pg.wait_for_timeout(300)
    sp = pg.evaluate("__calls.filter(c=>/^speak/.test(c[0])).map(c=>[c[1],c[2]])"); ok(sp and sp[-1][1] == 'ru' and not sp[-1][0].isascii(), f"ruscha tarjima bosilsa — ruscha oʻqiladi ({sp[-1] if sp else None})")
    pg.evaluate("()=>{const a=document.querySelector('#exList .xl[data-l=uz]');window.__w=a.textContent;a.click()}"); pg.wait_for_timeout(500)
    ok(pg.evaluate("document.getElementById('wcard').classList.contains('on')") and pg.evaluate("document.getElementById('wcW').textContent==window.__w"), "oʻzbekcha soʻz bosilsa — soʻz kartasi ochildi")
    pg.evaluate("()=>window.__o51.cardClose()"); pg.wait_for_timeout(300)
    pg.click('#exXr'); pg.wait_for_timeout(200)
    vis = pg.evaluate("[...document.querySelectorAll('#exList .xt.xr')].some(x=>x.offsetParent)"); visu = pg.evaluate("[...document.querySelectorAll('#exList .xt.xu')].some(x=>x.offsetParent)")
    ok(not vis and visu, "RU oʻchirildi: ruscha yashirin, oʻzbekcha koʻrinadi")
    pg.click('#exXt'); pg.wait_for_timeout(200)
    ok(not pg.evaluate("[...document.querySelectorAll('#exList .xt.xu')].some(x=>x.offsetParent)"), "UZ ham oʻchirildi")
    ok(pg.evaluate("localStorage.getItem('xtUz')") == 'false' and pg.evaluate("localStorage.getItem('xtRu')") == 'false', "tanlov saqlandi")
    pg.click('#exXt'); pg.click('#exXr'); pg.wait_for_timeout(200)
    before = pg.evaluate("document.querySelectorAll('#exList .pos').length"); pg.click('#exPos'); pg.wait_for_timeout(600)
    after = pg.evaluate("document.querySelectorAll('#exList .pos').length")
    ok(before > 0 and after == 0, f"🎨 — gap boʻlaklari ranglari oʻchdi ({before} → {after})")
    pg.click('#exPos'); pg.wait_for_timeout(600)
    ok(pg.evaluate("document.querySelectorAll('#exList .pos').length") > 0, "🎨 — qayta yoqildi")
    ok(not errs, "JS xatosi yoʻq " + ('; '.join(errs[:3])))
    b.close()
print('FAILS:', len(fails)); srv.shutdown()
