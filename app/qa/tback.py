# Back-button chain test: App.back() must close the topmost layer first and return true; at hub returns false.
import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
ASSETS='/home/claude/app/assets'; PORT=8797
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ASSETS,**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js'); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2000)
    back=lambda: pg.evaluate("()=>App.back()")
    sig=lambda: pg.evaluate("()=>[...document.querySelectorAll('section.screen.on, .pksh.on, .modal.on, #bk.on')].map(e=>e.id||e.className).join(',')")
    print('start:',sig(),'| back at hub →',back())
    pg.click('#tabbar button:nth-child(5)'); pg.wait_for_timeout(400); print('qd:',sig()); pg.click('.qdq [data-a="au"]'); pg.wait_for_timeout(400); print('au:',sig())
    pg.locator('#auBody .aui').first.click(); pg.wait_for_timeout(500); print('player:',sig())
    pg.click('#apRen'); pg.wait_for_timeout(400); print('askInput:',sig())
    print('back →',back()); pg.wait_for_timeout(300); print('  after:',sig())
    print('back →',back()); pg.wait_for_timeout(300); print('  after:',sig())
    print('back →',back()); pg.wait_for_timeout(300); print('  after:',sig())
    print('back →',back()); pg.wait_for_timeout(300); print('  after:',sig())
    # settings → storage → ask
    pg.click('#tabbar button:nth-child(6)'); pg.wait_for_timeout(300); pg.evaluate("()=>window.__o16.stoOpen()"); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('[data-del]').click()"); pg.wait_for_timeout(300); print('sto+ask:',sig())
    for i in range(4): print('back →',back(),end=' '); pg.wait_for_timeout(250); print('|',sig())
    b.close()
srv.shutdown(); print('errors:',errs)
