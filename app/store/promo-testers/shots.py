"""11.13 UI skrinshotlari (promo uchun): har ilova uchun 2 ta ekran, 1080x1920 (360x640 @3x)."""
import os, json, subprocess, threading, http.server, socketserver, sys
from playwright.sync_api import sync_playwright
ROOT = '/home/claude/ovoza/app'; ASSETS = os.path.join(ROOT, 'assets'); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots'); PORT = 8873
os.makedirs(OUT, exist_ok=True)
NOTE = "__o37.edit(null,{title:'21-noyabr, shanba',html:'<p>Bugun ertalab loyiha rejasini yakunladim. Tushdan keyin jamoa bilan uchrashuv boʻldi — yangi versiya sinovdan oʻtdi.</p><p>Ertaga: hisobotni yuborish, kitobning 3-bobini oʻqish.</p>'})"
SHOTS = {
    'english': [('hub', None, 'plan'), ('lib', "S=window.__o97;S&&S.bigOpen&&S.bigOpen('remember')", 'big')],
    'diary': [('qd', None, 'cal'), ('qd', NOTE, 'note')],
    'reader': [('lib', "window.__o97&&__o97.bigOpen&&__o97.bigOpen('book')", 'big'), ('kt', None, 'lib')],
    'ovoza': [('hub', None, 'home'), ('main', "window.fmt&&0", 'dict')],
}
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, p): return os.path.join(ASSETS, p.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
built = []
only = sys.argv[1:] or list(SHOTS)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for pid in only:
            page = f'_promo_{pid}.html'; out = os.path.join(ASSETS, page); built.append(out)
            subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=pid, OUT_HTML=out), capture_output=True, check=True)
            for tab, js, name in SHOTS[pid]:
                ctx = b.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3); pg = ctx.new_page()
                for f in ('mock_native.js', 'mock_lib.js', 'mock_cal.js'):
                    pg.add_init_script(path=os.path.join(ROOT, 'qa', f))
                pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'));"
                                   "localStorage.setItem('acctTok',JSON.stringify('x'));localStorage.setItem('acctEmail',JSON.stringify('tester@gmail.com'));localStorage.setItem('newsSeen','11.13');localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}));localStorage.setItem('crSeen','999');localStorage.setItem('tipsKeep','false');if(window.__calDB)window.__calDB.perm=true")
                pg.goto(f'http://127.0.0.1:{PORT}/{page}'); pg.wait_for_timeout(2600)
                pg.evaluate("()=>{document.querySelectorAll('.modal.on,#acctGate,#gt66').forEach(e=>{e.classList.remove('on');e.style.display='none'})}")
                try:
                    pg.evaluate("t=>window.__o75&&__o75.nav?__o75.nav(t):(window.__o20&&__o20.navTo(t))", tab)
                except Exception as e:
                    print('nav', pid, tab, e)
                pg.wait_for_timeout(900)
                if js:
                    try:
                        pg.evaluate(js)
                    except Exception as e:
                        print('js', pid, name, e)
                    pg.wait_for_timeout(1200)
                pg.screenshot(path=os.path.join(OUT, f'{pid}-{name}.png')); ctx.close()
                print('ok', pid, name)
        b.close()
finally:
    srv.shutdown()
    for f in built:
        try: os.remove(f)
        except OSError: pass
