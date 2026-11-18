"""11.8 · ext92 sinovi: ilovalar oʻrtasida «Ulashish».
Qabul: English — qisqa soʻz lugʻatda qidiriladi; Diary — matn yangi kundalik yozuviga; Reader — uzun matn kitob sifatida
(avvalgidek), qisqa soʻz lugʻatda. Yuborish: Reader lugʻat kartasida «EN» → N.shareToApp('uz.ovoza.english', soʻz);
Diary muharririda «Reader’da tinglash» → N.shareToApp('uz.ovoza.reader', matn). Ishga tushirish: python3 qa/t96.py"""
import os, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8896'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []; outs = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


SEND = "window.__sent=[];Native.shareToApp=(p,t)=>{__sent.push([p,t]);return true};"
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []

        def page(prod):
            out = os.path.join(ASSETS, f'_t96_{prod}.html'); outs.append(out)
            subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=prod, OUT_HTML=out), capture_output=True)
            pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
            pg.add_init_script(SEND + "localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]')")
            pg.goto(f'http://127.0.0.1:{PORT}/_t96_{prod}.html'); pg.wait_for_timeout(2000)
            return pg

        pg = page('english')
        pg.evaluate("App.onLibSharedText('serendipity')"); pg.wait_for_timeout(900)
        ok(pg.is_visible('#lib') and pg.input_value('#q') == 'serendipity', 'English: ulashilgan soʻz lugʻatda qidirildi')
        pg.close()

        pg = page('diary')
        pg.evaluate("App.onLibSharedText('Bugun ajoyib kun boʻldi\\nErtalab sport bilan shugʻullandim')"); pg.wait_for_timeout(700)
        ok(pg.is_visible('#qe') and pg.input_value('#qeT') == 'Bugun ajoyib kun boʻldi' and 'Ertalab' in pg.inner_text('#qeB'), 'Diary: ulashilgan matn yangi kundalik yozuviga tushdi')
        ok(pg.is_visible('#qeRd92'), 'Diary muharririda «Reader’da tinglash» tugmasi')
        pg.click('#qeRd92'); pg.wait_for_timeout(200)
        s = pg.evaluate('__sent')
        ok(s and s[-1][0] == 'uz.ovoza.reader' and 'Ertalab sport' in s[-1][1], 'Diary → Reader: N.shareToApp(uz.ovoza.reader, matn)')
        pg.close()

        pg = page('reader')
        pg.evaluate("window.__tb=0;"); pg.evaluate("App.onLibSharedText('photosynthesis')"); pg.wait_for_timeout(1000)
        ok(pg.is_visible('#lib') and pg.input_value('#q') == 'photosynthesis', 'Reader: qisqa soʻz lugʻatda qidirildi')
        pg.wait_for_timeout(500)
        ok(pg.locator('li.lx90 .e92en').count() > 0, 'Reader lugʻat kartasida «EN» (English’ga yuborish) tugmasi')
        if pg.locator('li.lx90 .e92en').count():
            pg.evaluate("document.querySelector('li.lx90 .e92en').click()"); pg.wait_for_timeout(200)
            s = pg.evaluate('__sent')
            ok(s and s[-1][0] == 'uz.ovoza.english' and s[-1][1].lower() == 'photosynthesis', 'Reader → English: N.shareToApp(uz.ovoza.english, soʻz)')
        pg.evaluate("App.onLibSharedText('Bu uzun matn. U kitob sifatida ochilishi va ovoz bilan oʻqilishi kerak, chunki u qisqa soʻz emas.')"); pg.wait_for_timeout(900)
        ok(not pg.is_visible('#lib') or pg.input_value('#q') != 'Bu uzun matn.', 'Reader: uzun matn lugʻatga emas, kitob sifatida ochildi')
        pg.close()
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for o in outs:
        try: os.remove(o)
        except Exception: pass
print('t96:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
