import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8791),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.goto('http://127.0.0.1:8791/index.html'); pg.wait_for_timeout(2500)
    pg.click('#tabbar button:nth-child(3)'); pg.wait_for_timeout(1500)
    n=pg.eval_on_selector('#ftp','s=>s.options.length'); ok(n>=200,f'mavzular soni: {n-1}')
    pg.dispatch_event('#ftp','mousedown'); pg.wait_for_timeout(500); ok(pg.is_visible('#tpPick .tpg'),'mavzu oynasi (boʻlimlar) ochildi')
    g=pg.eval_on_selector_all('#tpPick .tpc','e=>e.length'); ok(g>=20,f'boʻlimlar: {g}'); pg.screenshot(path=OUT+'/topics1.png')
    pg.click('#tpPick .tpc >> nth=1'); pg.wait_for_timeout(300); pg.screenshot(path=OUT+'/topics2.png')
    v=pg.eval_on_selector('#tpPick .tpr','b=>b.dataset.v'); pg.click('#tpPick .tpr >> nth=0'); pg.wait_for_timeout(600)
    ok(pg.eval_on_selector('#ftp','s=>s.value')==v,f'tanlandi: {v}'); cards=pg.eval_on_selector_all('#libList > *','e=>e.length'); ok(cards>0,f'roʻyxat: {cards}')
    pg.screenshot(path=OUT+'/topics3.png')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
