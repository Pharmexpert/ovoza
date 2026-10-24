"""5-davra: xotirani boʻshatish va qayta chizish, TTS «Sozlash» tugmasi, planshet ikki ustuni."""
import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
PORT=int(os.environ.get('QA_PORT','8881')); HERE=os.path.dirname(os.path.abspath(__file__)); OUT='/home/claude/qa/r5'; os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
N=lambda pg,sel: pg.evaluate(f"()=>{{const l=document.querySelector('{sel}');return l?l.childElementCount:-1}}")
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=ctx.new_page()
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    # A) soʻz oynasi: yopish → boʻshatish → qayta ochish
    pg.evaluate("()=>__qa.exOpen('take')"); pg.wait_for_timeout(400); n0=N(pg,'#exList')
    pg.evaluate("()=>__qa.exOpen('run')"); pg.wait_for_timeout(300)
    pg.evaluate("()=>__qa.exBack()"); pg.wait_for_timeout(300); print('A back inside stack →',pg.evaluate("()=>document.getElementById('exT').textContent"),N(pg,'#exList'))
    pg.evaluate("()=>{document.getElementById('exs').classList.remove('on')}"); pg.evaluate("()=>__free.exs.clear()")
    print('A cleared:',N(pg,'#exList'),'(was',n0,')')
    pg.evaluate("()=>{document.getElementById('exs').classList.add('on')}"); pg.wait_for_timeout(300)
    print('A re-shown without exOpen → items',N(pg,'#exList'),'title',pg.evaluate("()=>document.getElementById('exT').textContent"))
    pg.evaluate("()=>{document.getElementById('exs').classList.remove('on')}"); pg.evaluate("()=>__free.exs.clear()")
    pg.evaluate("()=>__qa.exOpen('big')"); pg.wait_for_timeout(400); print('A normal reopen big → items',N(pg,'#exList'),pg.evaluate("()=>document.getElementById('exT').textContent"))
    # lugʻat
    pg.evaluate("()=>__o20.navTo('lib')"); pg.wait_for_timeout(500); l0=N(pg,'#libList')
    pg.evaluate("()=>__o20.navTo('hub')"); pg.wait_for_timeout(200); pg.evaluate("()=>__free.lib.clear()"); l1=N(pg,'#libList')
    pg.evaluate("()=>__o20.navTo('lib')"); pg.wait_for_timeout(500); print('A lib items',l0,'→ cleared',l1,'→ reopened',N(pg,'#libList'))
    # B) TTS
    for lang in ['uz','ru']:
        pg.evaluate(f"()=>__qa.setLang('{lang}')")
        pg.evaluate("()=>App.onTts('nolang','en')"); pg.wait_for_timeout(200)
        t=pg.evaluate("()=>document.getElementById('toast').innerText.replace(/\\n/g,' | ')")
        pg.evaluate("()=>{const b=document.querySelector('#toast button');b&&b.click()}"); pg.wait_for_timeout(100)
        print('B',lang,'toast:',t,'| calls:',pg.evaluate("()=>__calls.map(c=>c[0]).filter(x=>/Tts|openTts/.test(x)).slice(-2)"))
    pg.evaluate("()=>__qa.setLang('uz')"); pg.evaluate("()=>App.onTts('nolang','uz')"); pg.wait_for_timeout(300)
    print('B uz nolang → sheet:',pg.evaluate("()=>(document.querySelector('.ask.on,#askSheet.on,.pksh.on')||{}).innerText||''").replace('\n',' | ')[:120])
    ctx.close()
    # C) planshet
    for w,h in [(1280,800),(1000,1400),(800,1280)]:
        ctx=b.new_context(viewport={'width':w,'height':h}); pg=ctx.new_page(); pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
        for wd in ['big','take','apple']:
            pg.evaluate(f"()=>__qa.exOpen('{wd}')"); pg.wait_for_timeout(400)
            r=pg.evaluate("()=>{const L=document.getElementById('exList'),sa=L.querySelector('li.sa'),f=[...L.children].find(x=>!x.classList.contains('sa'));const rb=e=>e?Math.round(e.getBoundingClientRect().left)+'..'+Math.round(e.getBoundingClientRect().right):'-';return {disp:getComputedStyle(L).display,sa:rb(sa),first:rb(f),docW:document.documentElement.scrollWidth}}")
            print(f'C {w}x{h} {wd}:',r)
            pg.screenshot(path=f'{OUT}/tab_{w}_{wd}.png')
        pg.evaluate("()=>{document.getElementById('exList').scrollTop=1500}"); pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/tab_{w}_scrolled.png')
        ctx.close()
    b.close()
srv.shutdown(); print('JS errors',len(errs),errs[:5])
