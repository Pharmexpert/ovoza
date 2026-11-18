import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8790),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915},device_scale_factor=1)
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.goto('http://127.0.0.1:8790/index.html'); pg.wait_for_timeout(2500)
    n=pg.eval_on_selector_all('#tabbar button','e=>e.length')
    for i in range(1,n+1):
        pg.click(f'#tabbar button:nth-child({i})'); pg.wait_for_timeout(700); pg.screenshot(path=f'{OUT}/tab{i}.png')
    b.close()
