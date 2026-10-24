import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
ASSETS='/home/claude/app/assets'; PORT=8812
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
    pg.evaluate("()=>{const b=[...document.querySelectorAll('#hub button')].find(b=>/Oʻrganish/.test(b.textContent));b.click()}"); pg.wait_for_timeout(500)
    w0=pg.text_content('#sWord'); print('study word:',w0)
    box=pg.locator('#stCard').bounding_box(); cx,cy=box['x']+box['width']/2, box['y']+box['height']/2
    pg.mouse.move(cx,cy); pg.mouse.down(); 
    for i in range(1,12): pg.mouse.move(cx+i*14, cy+2); pg.wait_for_timeout(16)
    pg.screenshot(path='/home/claude/qa/tsw_drag.png'); pg.mouse.up(); pg.wait_for_timeout(500)
    print('after swipe right word:',pg.text_content('#sWord'),'| stat:',pg.text_content('#stStat')[:60])
    # tap still works (no swipe)
    pg.mouse.click(cx,cy); pg.wait_for_timeout(300)
    # review cards
    pg.evaluate("()=>__o20.navTo('hub')"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const b=[...document.querySelectorAll('#hub button')].find(b=>/Takrorlash/.test(b.textContent));b.click()}"); pg.wait_for_timeout(500)
    print('cards open:',pg.evaluate("()=>document.getElementById('cards').classList.contains('on')"), '| front:',pg.text_content('#cFront')[:30])
    box=pg.locator('#card').bounding_box(); cx,cy=box['x']+box['width']/2, box['y']+box['height']/2
    pg.mouse.move(cx,cy); pg.mouse.down()
    for i in range(1,12): pg.mouse.move(cx-i*14, cy); pg.wait_for_timeout(16)
    pg.mouse.up(); pg.wait_for_timeout(500)
    print('after swipe left front:',pg.text_content('#cFront')[:30],'| info:',pg.text_content('#cInfo')[:50])
    b.close()
srv.shutdown(); print('errors:',errs)
