import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
ASSETS='/home/claude/app/assets'; PORT=8813
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ASSETS,**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2,is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js'); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2000)
    pg.click('#tabbar button:nth-child(4)'); pg.wait_for_timeout(400)
    pg.click('#mic'); pg.wait_for_timeout(2600); pg.screenshot(path='/home/claude/qa/trec_1.png')
    pg.wait_for_timeout(2000); pg.screenshot(path='/home/claude/qa/trec_2.png')
    pg.click('#mic'); pg.wait_for_timeout(600); pg.screenshot(path='/home/claude/qa/trec_3.png')
    print('text:',pg.input_value('#text')[:120] if pg.locator('#text').count() else pg.evaluate("()=>document.querySelector('textarea')&&document.querySelector('textarea').value"))
    b.close()
srv.shutdown(); print('errors:',errs)
