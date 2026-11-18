"""11.8 · ext91 sinovi: «Oflayn ishlayapti» belgisi va tushunarli xato xabarlari.
Internet yoʻq → #netBadge (role=status); qaytsa → belgi yoʻqoladi, «Internet qaytdi».
Texnik xatolar (HTTP 500, Failed to fetch, TypeError, 401, timeout) → oʻzbekcha maslahat; oddiy xabarlar oʻzgarmaydi.
Ishga tushirish: python3 ext/build.py && python3 qa/t93.py"""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
PORT = int(os.environ.get('QA_PORT', '8893'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


T = lambda pg, m: pg.evaluate("m=>{__o91.say(m);return document.getElementById('toast').firstElementChild.textContent}", m)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("localStorage.setItem('onb','1');window.__on=true;Native.isOnline=()=>window.__on")
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
        ok(not pg.is_visible('#netBadge'), 'internet bor — belgi yoʻq')
        pg.evaluate("window.__on=false;window.dispatchEvent(new Event('offline'))"); pg.wait_for_timeout(200)
        ok(pg.is_visible('#netBadge') and 'Oflayn ishlayapti' in pg.inner_text('#netBadge') and pg.get_attribute('#netBadge', 'role') == 'status',
           'internet yoʻq — «Oflayn ishlayapti — maʼlumotlar telefonda saqlanadi» (role=status)')
        pg.screenshot(path='/tmp/t93_offline.png')
        ok('Internet yoʻq' in T(pg, 'Sinxronlash: Failed to fetch'), 'oflaynda «Failed to fetch» → «Internet yoʻq — ish telefonda saqlandi»')
        pg.evaluate("window.__on=true;window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(200)
        ok(not pg.is_visible('#netBadge') and 'Internet qaytdi' in pg.inner_text('#toast'), 'internet qaytdi — belgi yoʻqoldi, xabar chiqdi')
        r = T(pg, 'Xato 500')
        ok('Server hozir javob bermayapti' in r and '500' not in r, f'«Xato 500» → {r!r}')
        r = T(pg, 'PDF ni ochib boʻlmadi: TypeError: x is undefined')
        ok(r.startswith('PDF ni ochib boʻlmadi — ') and 'Kutilmagan xato' in r and 'TypeError' not in r, 'boshi saqlanadi, texnik dumi almashtiriladi')
        ok('Hisobni qayta ulash' in T(pg, 'HTTP 401 Unauthorized'), '401 → hisobni qayta ulash')
        ok('sekin' in T(pg, 'AI xatosi: Request timed out'), 'timeout → «Internet juda sekin»')
        for m in ['512 MB joy boʻshaydi. Internetsiz faqat oflayn ovoz qoladi.', 'Onlayn ovozga ulanib boʻlmadi — oflayn ovoz bilan oʻqilmoqda', 'Hisob ulandi']:
            ok(T(pg, m) == m, f'oddiy xabar oʻzgarmadi: {m[:40]}')
        pg.evaluate("localStorage.setItem('uiLang',JSON.stringify('ru'))"); pg.reload(); pg.wait_for_timeout(1500)
        ok('Сервер' in T(pg, 'Xato 503'), 'ruscha: «Сервер сейчас не отвечает…»')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
print('t93:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
