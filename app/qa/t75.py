"""10.4 · ext75 sinovi: Ovoza ilovalar oilasi — har bir mahsulot varianti (products/*.json) oʻz pastki paneli,
boshlangʻich boʻlimi, bosh ekran plitkalari va «Ovoza oilasi» sahifasi bilan ochiladi; JS xatosiz."""
import os, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8807'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
PRODUCTS = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'products')) if f.endswith('.json'))
built = []
for pid in PRODUCTS:
    out = os.path.join(ASSETS, f'_t75_{pid}.html'); built.append(out)
    r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=pid, OUT_HTML=out), capture_output=True, text=True)
    ok(r.returncode == 0, f"{pid}: yigʻildi")
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for pid in PRODUCTS:
            P = json.load(open(os.path.join(ROOT, 'products', pid + '.json'), encoding='utf-8'))
            errs = []
            pg = b.new_context(viewport={'width': 412, 'height': 900}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
            pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'))")
            pg.goto(f'http://127.0.0.1:{PORT}/_t75_{pid}.html'); pg.wait_for_timeout(2200)
            print(f'— {pid} ({P["label"]})')
            ok(pg.evaluate("document.documentElement.dataset.product") == pid, "data-product belgisi")
            tabs = pg.evaluate("[...document.querySelectorAll('#tabbar button')].map(b=>b.dataset.t)")
            if P.get('tabs'):
                want = [t[0] for t in P['tabs']]
                # ext37 «au» → «qd» almashtiradi; mahsulot panelida «au» yoʻq
                ok(tabs == want, f"pastki panel {tabs} = {want}")
            else:
                ok(len(tabs) >= 4, f"kompleks panel saqlangan {tabs}")
            if P.get('start'):
                on = pg.evaluate("[...document.querySelectorAll('section.on')].map(s=>s.id)")
                st = P['start']
                ok((st == 'main' and not on) or st in on, f"boshlangʻich boʻlim «{st}» ochildi ({on})")
            if P.get('hub'):
                names = pg.evaluate("__o75.hub()")
                ok(names is not None and all(n in P['hub'] for n in names), f"bosh ekran plitkalari faqat mahsulotniki ({names})")
            pg.evaluate("()=>__o75.nav('pf')"); pg.wait_for_timeout(500)
            ok(pg.locator('#pfFam75').count() == 1, "Profil → «Ovoza oilasi» tugmasi")
            pg.evaluate("()=>document.getElementById('pfFam75')&&document.getElementById('pfFam75').click()"); pg.wait_for_timeout(300)
            sheet = pg.evaluate("(document.getElementById('pkSheet')||{}).textContent||''")
            ok(P['label'] not in sheet.replace('Ovoza oilasi', '') or pid == 'ovoza', "oila roʻyxatida ilovaning oʻzi yoʻq")
            # 11.1: mahsulot sayqali — tab nomlari, «Nima yangi?», oʻquv hero, Profil plitkalari
            if P.get('tabs'):
                pg.evaluate("()=>{const s=document.getElementById('pkSheet');if(s)s.classList.remove('on');document.querySelectorAll('.pkbg,.modal.on').forEach(e=>e.classList.remove('on'))}")
                labs = pg.evaluate("[...document.querySelectorAll('#tabbar button .tbl')].map(e=>e.textContent)")
                ok(labs == [t[2] for t in P['tabs']], f"tab nomlari mahsulotniki, «undefined» yoʻq ({labs})")
                ok(pg.evaluate("[...document.querySelectorAll('#tabbar .tbi svg')].every(s=>s.children.length>0)"), "har bir tabda nishon bor")
                pg.wait_for_timeout(1200)
                ok(pg.locator('#nwM').count() == 0, "«Nima yangi?» (toʻliq Ovoza tarixi) chiqmadi")
            if P.get('works'):
                ws = pg.evaluate("[...document.querySelectorAll('#pf .pfws [data-w]')].map(b=>b.dataset.w)")
                ok(ws and all(w in P['works'] for w in ws), f"Profil plitkalari faqat mahsulotniki ({ws})")
            if (P.get('hero') or {}).get('mode') == 'learn':
                pg.evaluate("()=>__o75.nav('hub')"); pg.wait_for_timeout(600)
                ok(pg.locator('#hero80 [data-q80]').count() == len(P['hero']['quick']), "oʻquv hero: tezkor tugmalar")
                pg.click('#orb80'); pg.wait_for_timeout(700)
                ok(pg.evaluate("[...document.querySelectorAll('[id].on')].some(e=>['study','cards','ks','pr','dc','gr','rd'].includes(e.id))"), "oʻquv hero: orb darsni ochdi")
            ok(not errs, f"JS xatolar yoʻq {errs[:2]}")
            pg.context.close()
        b.close()
finally:
    for f in built:
        try: os.remove(f)
        except OSError: pass
    srv.shutdown()
print('FAILS:', len(fails))
