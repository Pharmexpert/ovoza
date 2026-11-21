"""11.8 · bosh ekranlar: Ovoza — 3 katta tugma + «Barchasi»; English — «Bugungi dars (10 daqiqa)» (5 soʻz → takrorlash → 1 mashq);
Diary — ochilishi bilan yozish ekrani. Ishga tushirish: python3 qa/t94.py"""
import os, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8894'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


def build(prod):
    out = os.path.join(ASSETS, f'_t94_{prod}.html'); env = dict(os.environ, OUT_HTML=out)
    if prod != 'ovoza': env['PRODUCT'] = prod
    subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=env, capture_output=True)
    return out


outs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []

        def page(prod):
            outs.append(build(prod))
            pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
            pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]')")
            pg.goto(f'http://127.0.0.1:{PORT}/_t94_{prod}.html'); pg.wait_for_timeout(2000)
            return pg

        pg = page('ovoza'); pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(500)
        bigs = pg.eval_on_selector_all('.hbig button span', 'e=>e.map(x=>x.textContent)')
        ok(bigs == ['Gapirib yozish', 'Oʻqib berish', 'Oʻrganish'], f'Ovoza: uchta katta tugma {bigs}')
        ok(pg.is_visible('#hubMore') and 'Barchasi' in pg.inner_text('#hubMore') and not pg.is_visible('#hubTiles'), 'qolgan boʻlimlar «Barchasi» ostida yigʻilgan')
        pg.evaluate("document.getElementById('hubMore').click()"); pg.wait_for_timeout(200); ok(pg.is_visible('#hubTiles'), '«Barchasi» ochiladi')
        pg.evaluate("document.querySelector('.hbig button').click()"); pg.wait_for_timeout(400)
        ok(not pg.is_visible('#hub'), '«Gapirib yozish» → yozish ekrani'); pg.close()

        pg = page('english'); pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(500)
        # 11.13: eski «Bugungi dars» (#hubLesson) oʻrniga ext123 «Bugungi reja · 10 daqiqa» (#pl123) — 5 soʻz, talaffuz, tinglash
        ok(pg.is_visible('#pl123') and '10 daqiqa' in pg.inner_text('#pl123') and not pg.is_visible('#hubLesson'), 'English: «Bugungi reja · 10 daqiqa»')
        ok(pg.evaluate("document.querySelectorAll('#pl123 .pl123i').length") == 3 and pg.locator('.hbig').count() == 0, '3 band (5 soʻz, talaffuz, tinglash), boshqa katta tugma yoʻq')
        pg.screenshot(path='/tmp/t94_english.png')
        pg.evaluate("document.querySelector('#pl123 [data-i=\"0\"]').click()"); pg.wait_for_timeout(500)
        ok(pg.is_visible('#study'), 'bosilganda birinchi bosqich — yangi soʻzlar ochildi'); pg.close()

        pg = page('diary')
        on = pg.evaluate("[...document.querySelectorAll('section.on')].map(s=>s.id)")
        ok(not on and pg.is_visible('#mic'), f'Diary: ochilishi bilan yozish ekrani, mikrofon tayyor ({on})'); pg.close()
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for o in outs:
        try: os.remove(o)
        except Exception: pass
print('t94:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
