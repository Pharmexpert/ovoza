"""10.1.3 · ext61 sinovi: oʻzbekcha ovozning yangi versiyasi taklifi (Native.uzUpdCheck → App.onUzUpd), «Keyinroq» eslab qolinadi, «Yangilash» → uzDownload."""
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); PORT = int(os.environ.get('QA_PORT', '8798'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
MOCK = """window.__dl=0;window.__chk=0;
const _w=setInterval(()=>{if(window.Native){clearInterval(_w);Native.uzUpdCheck=()=>{__chk++;setTimeout(()=>App.onUzUpd('1','27'),50)};Native.uzDownload=()=>{__dl++;setTimeout(()=>App.onUzDl('done'),100)}}},5);"""
def page(ctx, later=False):
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));" + ("" if later else "localStorage.removeItem('uzUpdLater');"))
    pg.add_init_script(MOCK)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500); return pg
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 900})
    pg = page(ctx)
    ok(pg.evaluate('!!window.__o61'), "ext61 yuklandi")
    pg.wait_for_timeout(10500)
    ok(pg.evaluate('__chk') >= 1, "ishga tushgach yangilanish tekshirildi")
    ok(pg.evaluate("__o61.state().upd") and pg.evaluate("__o61.state().mb") == 27, "yangi versiya bor (27 MB)")
    vis = pg.locator('#askSheet.on').count() == 1
    ok(vis and 'yangilandi' in pg.inner_text('#askSheet h4'), "taklif oynasi chiqdi")
    ok('27 MB' in pg.inner_text('#askSheet .askm'), "hajm koʻrsatildi")
    pg.click('#askNo'); pg.wait_for_timeout(400)
    ok(float(pg.evaluate("localStorage.getItem('uzUpdLater')") or 0) > 0, "«Keyinroq» — 3 kun eslab qolindi")
    ok(pg.evaluate('__dl') == 0, "rad etilganda yuklanmadi")
    pg.evaluate("()=>{__o61.offer(true)}"); pg.wait_for_timeout(500)
    ok(pg.locator('#askSheet.on').count() == 1, "sozlamalardan qayta taklif qilish mumkin")
    pg.click('#askOk'); pg.wait_for_timeout(600)
    ok(pg.evaluate('__dl') == 1, "«Yangilash» — uzDownload chaqirildi")
    ok(not pg.evaluate("__o61.state().upd"), "yuklangach «yangilanish bor» holati oʻchdi")
    pg2 = page(ctx, later=True); pg2.evaluate("localStorage.setItem('uzUpdLater',String(Date.now()+864e5))"); pg2.wait_for_timeout(10500)
    ok(pg2.locator('#askSheet.on').count() == 0, "«Keyinroq» muddati ichida oyna chiqmaydi")
    b.close()
ok(not errs, "JS xatolari yoʻq" + ('' if not errs else ': ' + '; '.join(errs[:3])))
print('t61:', 'OK' if not fails else f'{len(fails)} FAIL'); srv.shutdown(); sys.exit(1 if fails else 0)
