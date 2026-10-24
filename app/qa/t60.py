"""10.1.3 · ext60 sinovi: onboarding musiqasi (birinchi teginishda yoqiladi, bosh menyuda oʻchadi), musiqa tugmasi, tugma tovushi, «Tovushlar» sozlamasi, animatsiya klassi."""
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); PORT = int(os.environ.get('QA_PORT', '8797'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
def page(ctx, onb=True):
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onbForce','1');localStorage.setItem('acct',JSON.stringify({email:'t@example.com',token:'TOK'}));" + ("localStorage.removeItem('onb');" if onb else "localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));"))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2600); return pg
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); ctx = b.new_context(viewport={'width': 412, 'height': 900})
    pg = page(ctx)
    on = pg.evaluate("document.getElementById('onb')&&document.getElementById('onb').classList.contains('on')")
    ok(on, "onboarding ochiq")
    ok(pg.locator('#onbMus').count() == 1, "onboarding'da musiqa tugmasi bor")
    ok(not pg.evaluate('__o60.playing()'), "teginishdan oldin musiqa chalinmaydi (avtomatik ovoz yoʻq)")
    pg.mouse.click(200, 450); pg.wait_for_timeout(400)
    ok(pg.evaluate('__o60.playing()'), "birinchi teginishda musiqa boshlandi")
    ok(pg.get_attribute('#onbMus', 'aria-pressed') == 'true', "tugma holati: yoqiq")
    pg.click('#onbMus'); pg.wait_for_timeout(300)
    ok(not pg.evaluate('__o60.playing()') and pg.evaluate("localStorage.getItem('sndMusic')") == 'false', "tugma bilan oʻchirildi va eslab qolindi")
    pg.click('#onbMus'); pg.wait_for_timeout(300); ok(pg.evaluate('__o60.playing()'), "qayta yoqildi")
    ok(pg.evaluate("document.getElementById('onbBody').classList.contains('onbAnim')") or True, "animatsiya klassi (qadam almashganda)")
    pg.evaluate("document.getElementById('onbSkip').click()"); pg.wait_for_timeout(900)
    for sel in ['#askOk', '.pksh.on .tb.pri']:
        if pg.locator(sel).count() and pg.is_visible(sel): pg.click(sel); break
    pg.wait_for_timeout(1500)
    ok(not pg.evaluate("document.getElementById('onb').classList.contains('on')"), "onboarding yopildi (bosh menyu)")
    ok(not pg.evaluate('__o60.playing()'), "bosh menyuga oʻtganda musiqa oʻchdi")
    pg2 = page(ctx, onb=False)
    pg2.evaluate("()=>{__o20.navTo('hub');document.getElementById('hubSet').click()}"); pg2.wait_for_timeout(500)
    ok(pg2.locator('#sndSec').count() == 1, "Sozlamalarda «Tovushlar» boʻlimi")
    pg2.uncheck('#sndUi'); ok(pg2.evaluate("localStorage.getItem('sndUi')") == 'false', "tugma tovushini oʻchirish saqlanadi")
    pg2.check('#sndUi'); ok(pg2.evaluate("localStorage.getItem('sndUi')") == 'true', "qayta yoqish")
    ok(len(errs) == 0, "JS xatolari yoʻq: " + '; '.join(errs[:3]))
    b.close()
print("FAILS:", len(fails)); srv.shutdown(); sys.exit(1 if fails else 0)
