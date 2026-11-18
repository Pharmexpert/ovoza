"""11.9 · Reader: veb-sahifani havola orqali qoʻshish (ext34 urlBook/pageText) va brauzerdan «Ulashish» bilan kelgan havola (ext92).
Sahifadan menyu, reklama va skriptlar olib tashlanadi; sarlavha + matn + manba tahrirlash oynasida koʻrsatiladi.
Ishga tushirish: python3 qa/t99.py"""
import os, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8899'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


HTML = ("<html><head><title>Sayt nomi</title><meta property='og:title' content='Farmakopeya yangiliklari'></head><body>"
        "<nav>Bosh sahifa | Yangiliklar | Aloqa</nav><div class='ad'>REKLAMA</div><article><h1>Farmakopeya yangiliklari</h1>"
        "<p>Davlat farmakopeyasining ikkinchi nashri tayyorlanmoqda. Unda yangi monografiyalar va umumiy maqolalar bor.</p>"
        "<p>Yevropa farmakopeyasi bilan uygʻunlashtirish ishlari davom etmoqda, ekspertlar guruhi muntazam yigʻiladi.</p>"
        "<ul><li>Birinchi band</li><li>Ikkinchi band</li></ul><script>alert(1)</script></article>"
        "<footer>© 2026 Barcha huquqlar himoyalangan</footer></body></html>")
MOCK = ("window.__http=[];Native.libHttp=(u,id)=>{__http.push(u);setTimeout(()=>App.onLibHttp(id,'200',window.__HTML,u),30)};"
        "localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');0")
outs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        out = os.path.join(ASSETS, '_t99.html'); outs.append(out)
        subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT='reader', OUT_HTML=out), capture_output=True)
        pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("window.__HTML=%r;" % HTML); pg.add_init_script(MOCK)
        pg.goto(f'http://127.0.0.1:{PORT}/_t99.html'); pg.wait_for_timeout(2000)
        p_ = pg.evaluate("h=>__webText(h,'https://example.uz/a')", HTML)
        ok(p_['title'] == 'Farmakopeya yangiliklari', f"sarlavha og:title dan: {p_['title']!r}")
        ok('ikkinchi nashri' in p_['text'] and 'Birinchi band' in p_['text'], 'maqola matni va roʻyxat olindi')
        ok('REKLAMA' not in p_['text'] and 'Bosh sahifa' not in p_['text'] and 'alert' not in p_['text'] and 'huquqlar' not in p_['text'], 'menyu, reklama, skript va pastki qism olib tashlandi')
        # brauzerdan «Ulashish» bilan kelgan havola
        pg.evaluate("App.onLibSharedText('https://example.uz/yangilik')"); pg.wait_for_timeout(1200)
        ok(pg.evaluate("__http") == ['https://example.uz/yangilik'], 'ulashilgan havola yuklandi (N.libHttp)')
        sheet = pg.evaluate("[...document.querySelectorAll('textarea')].map(t=>t.value).find(v=>v.includes('Manba:'))||''")
        ok(sheet.strip().startswith('Farmakopeya yangiliklari\n\nDavlat farmakopeyasining') and 'Manba: https://example.uz/yangilik' in sheet, 'tahrirlash oynasida sarlavha, matn va manba')
        pg.screenshot(path='/tmp/t99_sheet.png')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for o in outs:
        try: os.remove(o)
        except Exception: pass
print('t99:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
