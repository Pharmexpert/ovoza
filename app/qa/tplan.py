import threading, http.server, socketserver
from playwright.sync_api import sync_playwright
PORT=8821
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js'); pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1800)
    n=pg.evaluate("()=>document.querySelectorAll('#hub ul.plan li button').length"); print('plan items',n)
    for i in range(n):
        pg.evaluate("()=>__o20.navTo('hub')"); pg.wait_for_timeout(250)
        t=pg.evaluate(f"()=>document.querySelectorAll('#hub ul.plan li button')[{i}].textContent.trim()")
        pg.evaluate(f"()=>document.querySelectorAll('#hub ul.plan li button')[{i}].click()"); pg.wait_for_timeout(300)
        top=pg.evaluate("""()=>{const sc=[...document.querySelectorAll('section.on')];sc.sort((a,b)=>(+getComputedStyle(b).zIndex||0)-(+getComputedStyle(a).zIndex||0));return sc.map(s=>s.id).join(',')+' | '+((sc[0]&&sc[0].querySelector('h2'))||{}).textContent}""")
        print(f'  {t[:40]:42} → {top}')
    # reading: tap a coloured word → word window
    pg.evaluate("()=>{__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Oʻqish/.test(b.textContent)).click()}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('#rdBody [data-r]').click()"); pg.wait_for_timeout(400)
    w=pg.evaluate("()=>{const x=document.querySelector('#rdBody .xw');if(!x)return null;x.click();return x.textContent}"); pg.wait_for_timeout(400)
    print('reading word tapped:',w,'→ open:',pg.evaluate("()=>[...document.querySelectorAll('section.on')].map(s=>s.id).join(',')"),'| title:',pg.evaluate("()=>(document.querySelector('#rw.on #rwT')||document.querySelector('#exs.on #exT')||{}).textContent"))
    b.close()
srv.shutdown(); print('JS errors',errs)
