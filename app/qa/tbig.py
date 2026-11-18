import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
PORT=8841; OUT='/home/claude/qa/big'; os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
SC=eval('['+open('tdesign.py').read().split("SC=[",1)[1].split("]\nwith")[0]+']')
JS=r"""()=>{const sc=[...document.querySelectorAll('section.on')];sc.sort((a,b)=>{const za=+getComputedStyle(a).zIndex||0,zb=+getComputedStyle(b).zIndex||0;if(za!==zb)return zb-za;return a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING?1:-1});
 const top=sc[0]||document.body;const W=innerWidth;const bad=[];
 for(const e of top.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;
   const cs=getComputedStyle(e);if(cs.visibility==='hidden'||cs.display==='none')continue;
   let p=e.parentElement,clip=false;while(p&&p!==document.body){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden'){clip=true;break}p=p.parentElement}
   if(clip)continue; if(r.right>W+1){bad.push((e.id||e.className||e.tagName).toString().slice(0,30)+' «'+(e.textContent||'').trim().slice(0,20)+'» →'+Math.round(r.right-W)+'px')}}
 return {top:top.id,doc:document.documentElement.scrollWidth-W,bad:bad.slice(0,6),n:bad.length}}"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':360,'height':760},is_mobile=True,has_touch=True)
    pg=ctx.new_page(); pg.add_init_script(path='mock_native.js'); pg.add_init_script("localStorage.setItem('fontScale','1.3')")
    for name,js in SC:
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1200)
        try: pg.evaluate('()=>{'+js+'}')
        except Exception as e: print(name,'ERR'); continue
        pg.wait_for_timeout(450); r=pg.evaluate(JS)
        pg.screenshot(path=f'{OUT}/{name}.png')
        print(f"{name:7} top={str(r['top']):7} overflow={r['n']:3} docScroll={r['doc']}", r['bad'][:3])
    b.close()
srv.shutdown()
