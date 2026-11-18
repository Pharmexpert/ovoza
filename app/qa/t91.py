"""11.8 · Play Asset Delivery sinovi (ext90 + Pad.java koʻprigi): Reader Play'dan oʻrnatilganda katta lugʻat
«lexpack» paketida boʻladi. Lugʻat birinchi marta kerak boʻlganda paket avtomatik yuklanadi (N.padFetch),
jarayon #padBar da foizi bilan koʻrinadi, Wi-Fi kutish va xato holatlari tushunarli matn bilan, tayyor boʻlgach
qidiruv oʻzi qayta ishlaydi. APK (paket yoʻq, N.padState → na) — hech narsa yuklanmaydi.
Ishga tushirish: python3 qa/t91.py"""
import os, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8891'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


out = os.path.join(ASSETS, '_t91.html')
r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')],
                   env=dict(os.environ, PRODUCT='reader', OUT_HTML=out), capture_output=True, text=True)
ok(r.returncode == 0, 'reader varianti yigʻildi')

# paket yuklanmagan qurilma: lugʻat fayllari yoʻq; padFetch chaqiruvi yoziladi
PAD = r"""(function(){const real=Native.asset;window.__pad={st:'none',calls:0};
Native.asset=n=>(/^(lx|lxe|lf|lv|lr|lt)_|^lz\.json$|^li_idx\.json$/.test(n)&&__pad.st!=='ready')?'':real(n);
Native.padState=p=>JSON.stringify({s:__pad.st,p:0});Native.padFetch=p=>{__pad.calls++};})();"""
NA = r"""(function(){Native.padState=p=>JSON.stringify({s:'na',p:0});Native.padFetch=p=>{window.__padCalls=(window.__padCalls||0)+1};})();"""

try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        errs = []

        def page(extra):
            pg = b.new_context(viewport={'width': 412, 'height': 900}).new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(path=os.path.join(HERE, 'mock_native.js'))
            pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
            pg.add_init_script(extra)
            pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('lang',JSON.stringify('uz'))")
            pg.goto(f'http://127.0.0.1:{PORT}/_t91.html'); pg.wait_for_timeout(2200)
            return pg

        pg = page(PAD)
        ok(pg.evaluate("__pad.calls") == 0, 'ishga tushganda paket yuklanmaydi (kerak boʻlganda)')
        ok(pg.evaluate("__o90.lookup('photosynthesis',3).length") == 0, 'paketsiz: lugʻat boʻsh, xato yoʻq')
        ok(pg.evaluate("__pad.calls") == 1, 'birinchi qidiruvda paket yuklash boshlandi (N.padFetch)')
        pg.evaluate("__o90.lookup('water',3)")
        ok(pg.evaluate("__pad.calls") == 1, 'qayta qidiruv yuklashni takrorlamaydi')
        ok(pg.is_visible('#padBar') and '0%' in pg.inner_text('#padBar'), 'jarayon paneli chiqdi')
        pg.evaluate("App.onPad('lexpack','dl','42')"); pg.wait_for_timeout(100)
        ok('42%' in pg.inner_text('#padBar') and pg.get_attribute('#padBar', 'role') == 'status', 'foiz yangilandi (role=status)')
        pg.evaluate("App.onPad('lexpack','wait','42')"); pg.wait_for_timeout(100)
        ok('Wi-Fi' in pg.inner_text('#padBar'), 'Wi-Fi kutish holati tushunarli')
        pg.evaluate("App.onPad('lexpack','err','0')"); pg.wait_for_timeout(100)
        ok('internetni tekshiring' in pg.inner_text('#padBar'), 'xato: «Internetni tekshiring» xabari')
        pg.click('#padBar'); pg.wait_for_timeout(100)
        ok(pg.evaluate("__pad.calls") == 2, 'xato panelini bosish — qayta urinish')
        pg.evaluate("()=>document.getElementById('openLib').click()"); pg.wait_for_timeout(400)
        pg.fill('#q', 'photosynthesis'); pg.wait_for_timeout(500)
        pg.evaluate("__pad.st='ready';App.onPad('lexpack','ready','100')"); pg.wait_for_timeout(900)
        ok(not pg.is_visible('#padBar'), 'tayyor: panel yopildi')
        ok(pg.locator('li.lx90').count() > 0, 'tayyor boʻlgach qidiruv oʻzi qayta ishladi — kartochka chiqdi')
        pg.close()

        pg = page(NA)
        n = pg.evaluate("__o90.lookup('photosynthesis',3).length")
        ok(n > 0 and not pg.evaluate("window.__padCalls||0") and not pg.is_visible('#padBar'),
           'APK (paket tizimi yoʻq): lugʻat APK ichidan, yuklash yoʻq')
        pg.close()

        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(out)
    except Exception: pass

print(('t91: ✓ hammasi joyida' if not fails else 't91: ✗ %d kamchilik: %s' % (len(fails), fails)))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
