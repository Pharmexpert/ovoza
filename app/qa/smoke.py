import sys, json, threading, http.server, socketserver, os, time
from playwright.sync_api import sync_playwright
ASSETS='/home/claude/app/assets'; PORT=int(os.environ.get('QA_PORT','8765'))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ASSETS,**k)
    def log_message(s,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); srv.allow_reuse_address=True
threading.Thread(target=srv.serve_forever,daemon=True).start()
errors=[]; consoles=[]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=ctx.new_page()
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.on('console',lambda m: consoles.append(m.text) if m.type in('error','warning') else None)
    pg.add_init_script(path='/home/claude/qa/mock_native.js')
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2500)
    out=sys.argv[1] if len(sys.argv)>1 else '/home/claude/qa/shots'; os.makedirs(out,exist_ok=True)
    pg.screenshot(path=f'{out}/00_start.png')
    tabs=pg.eval_on_selector_all('#tabbar button','els=>els.map(e=>e.textContent.trim())')
    print('tabs:',tabs)
    for i,t in enumerate(tabs):
        pg.click(f'#tabbar button:nth-child({i+1})'); pg.wait_for_timeout(700)
        pg.screenshot(path=f'{out}/{i+1:02d}_{t[:10]}.png')
        cur=pg.eval_on_selector('#tabbar','e=>[...e.querySelectorAll("button")].findIndex(b=>b.getAttribute("aria-current")==="page")')
        vis=pg.evaluate('()=>[...document.querySelectorAll("section,.screen,[data-screen],main>div")].filter(e=>e.offsetParent!==null&&e.id).map(e=>e.id).slice(0,6)')
        print(f'  tab {i+1} {t!r}: current={cur} visible={vis}')
    b.close()
srv.shutdown()
print('pageerrors:',len(errors)); [print('  ',e[:300]) for e in errors[:20]]
print('console errors/warnings:',len(consoles)); [print('  ',c[:200]) for c in consoles[:20]]
