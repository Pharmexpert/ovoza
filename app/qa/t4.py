"""4-davra: (A) planshet/landshaft va RU+katta shrift, (B) oflayn va modelsiz holat, (C) uzun matnlar, (D) 200 qadamli tasodifiy navigatsiya (xato, xotira)."""
import threading, http.server, socketserver, os, json, random, time
from playwright.sync_api import sync_playwright
PORT=int(os.environ.get('QA_PORT','8870')); HERE=os.path.dirname(os.path.abspath(__file__)); OUT='/home/claude/qa/r4'; os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
SC=eval('['+open(os.path.join(HERE,'tdesign.py')).read().split("SC=[",1)[1].split("]\nwith")[0]+']')
OVF=open(os.path.join(HERE,'tbig.py')).read().split('JS=r"""',1)[1].split('"""',1)[0]
errs=[]
def page(b,vw,vh,init=None,mobile=True):
    ctx=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mobile,has_touch=True)
    pg=ctx.new_page(); pg.add_init_script(path=os.path.join(HERE,'mock_native.js'))
    if init: pg.add_init_script(init)
    pg.on('pageerror',lambda e:errs.append(str(e)[:200])); return ctx,pg
with sync_playwright() as p:
    b=p.chromium.launch()
    # A) oʻlchamlar va til
    for tag,vw,vh,init,lang in [('tablet',800,1280,None,'uz'),('landscape',915,412,None,'uz'),('ru-big',360,760,"localStorage.setItem('fontScale','1.3')",'ru'),('en-small',320,640,None,'en')]:
        ctx,pg=page(b,vw,vh,init); bad=[]
        for name,js in SC:
            pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1100)
            try: pg.evaluate('()=>{'+js+'}')
            except Exception as e: bad.append((name,'ERR '+str(e)[:60])); continue
            if lang!='uz': pg.evaluate(f"()=>__qa.setLang('{lang}')")
            pg.wait_for_timeout(400); r=pg.evaluate(OVF)
            if r['n'] or r['doc']>0: bad.append((name,r['n'],r['doc'],r['bad'][:2]))
            if name in ('hub','word','lesson','au','main','pf','gw','rd'): pg.screenshot(path=f'{OUT}/{tag}_{name}.png')
        print(f'A {tag:9} {vw}x{vh} lang={lang}: overflow screens {len(bad)}', bad[:5]); ctx.close()
    # B) oflayn, modellar yoʻq
    init="""(()=>{const N=window.Native;N.isOnline=()=>false;N.hasModel=()=>false;N.hasMt=()=>false;N.uzTtsReady=()=>false;N.ttsHas=()=>false;N.download=function(){(window.__calls=window.__calls||[]).push(['download',...arguments])};})()"""
    ctx,pg=page(b,390,844,init); pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    def st(): return pg.evaluate("()=>({toast:document.getElementById('toast').classList.contains('show')?document.getElementById('toast').innerText.replace(/\\n/g,' '):'',top:[...document.querySelectorAll('section.on')].map(s=>s.id).join('>'),sheet:!!document.querySelector('.pksh.on,.modal.on,#askSheet.on,.ask.on'),sheetTxt:(document.querySelector('.pksh.on,.modal.on,.ask.on')||{}).innerText||''})")
    pg.evaluate("()=>__o20.navTo('main')"); pg.wait_for_timeout(300)
    pg.click('#mic'); pg.wait_for_timeout(600); print('B mic offline/no model:',st(),'| calls',pg.evaluate("()=>__calls.map(c=>c[0]).slice(-4)"))
    pg.evaluate("()=>{document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))}"); pg.wait_for_timeout(200)
    pg.evaluate("()=>__qa.exOpen('take')"); pg.wait_for_timeout(500)
    pg.evaluate("()=>document.getElementById('toast').classList.remove('show')")
    sp=pg.evaluate("()=>{const b=document.querySelector('#exs.on [data-say],#exs.on .say,#exs.on button[aria-label*=\"Tingla\"],#exs.on #exSay');if(b){b.click();return b.id||b.className}return ''}"); pg.wait_for_timeout(400)
    print('B speak w/o TTS:',sp,st())
    pg.evaluate("()=>{document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))}"); pg.wait_for_timeout(200)
    pg.evaluate("()=>document.getElementById('toast').classList.remove('show')")
    trb=pg.evaluate("()=>{__o20.navTo('main');const b=document.querySelector('#trBtn,[data-act=tr],#tr,button[aria-label*=\"Tarjima\"]');if(b){b.click();return b.id||b.getAttribute('aria-label')}return ''}"); pg.wait_for_timeout(500)
    print('B translate w/o model:',trb,st())
    pg.evaluate("()=>document.getElementById('toast').classList.remove('show')")
    pg.evaluate("()=>{const t=document.querySelector('#text');t.value='Salom dunyo. Bugun havo yaxshi.';t.dispatchEvent(new Event('input',{bubbles:true}))}"); pg.wait_for_timeout(1500)
    print('B after typing in translate mode:',st(),'| tr out:',pg.evaluate("()=>(document.querySelector('#trOut,#tr,.trout')||{}).innerText||''")[:120],'| calls',pg.evaluate("()=>__calls.map(c=>c[0]).slice(-5)"))
    ctx.close()
    # C) uzun matnlar
    ctx,pg=page(b,390,844); pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{window.__audios.push({id:'long',title:'Juda '.repeat(40)+'uzun nom',src:'dict',created:Date.now(),dur:1000,text:'x',lang:'uz',size:1})}")
    pg.evaluate("()=>__o20.navTo('au')"); pg.wait_for_timeout(500); r=pg.evaluate(OVF); print('C long audio title overflow',r['n'],r['doc'],r['bad'][:2]); pg.screenshot(path=f'{OUT}/long_title.png')
    pg.evaluate("()=>__o20.navTo('main')"); pg.wait_for_timeout(300)
    t0=time.time(); ok=pg.evaluate("()=>{const t=document.querySelector('#txt,#text,textarea,[contenteditable=true]');if(!t)return 'no editor';const s='Bu juda uzun matn sinovi. '.repeat(2000);if(t.value!==undefined){t.value=s;t.dispatchEvent(new Event('input',{bubbles:true}))}else{t.textContent=s;t.dispatchEvent(new Event('input',{bubbles:true}))}return (t.id||t.tagName)+' '+s.length}")
    pg.wait_for_timeout(500); print('C 52k-char text:',ok,f'{time.time()-t0:.2f}s', 'count:',pg.evaluate("()=>(document.querySelector('#wc,.wc,#words')||{}).innerText||''"))
    r=pg.evaluate(OVF); print('C overflow after long text',r['n'],r['doc']); ctx.close()
    # D) tasodifiy navigatsiya
    ctx,pg=page(b,390,844); pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2500)
    random.seed(7); acts=["__o20.navTo('hub')","__o20.navTo('lib')","__o20.navTo('main')","__o20.navTo('au')","__o20.navTo('pf')","__qa.exOpen('take')","__qa.exOpen('run')","__qa.ksOpen('B1')","__qa.ksLesson(2,'2B')","__qa.ieWriting(5)","__o21.dgOpen()",
          "document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))"]
    h0=pg.evaluate("()=>performance.memory.usedJSHeapSize/1e6"); n0=pg.evaluate("()=>document.getElementsByTagName('*').length")
    for i in range(200):
        a=random.choice(acts)
        try: pg.evaluate('()=>{'+a+'}')
        except Exception as e: errs.append('act '+a+': '+str(e)[:100])
        pg.wait_for_timeout(40)
    pg.wait_for_timeout(800)
    for a in ["__o20.navTo('hub')"]: pg.evaluate('()=>{'+a+'}')
    pg.wait_for_timeout(500)
    cdp=pg.context.new_cdp_session(pg); cdp.send('HeapProfiler.collectGarbage')
    h1=pg.evaluate("()=>performance.memory.usedJSHeapSize/1e6"); n1=pg.evaluate("()=>document.getElementsByTagName('*').length")
    print(f'D 200 random steps: heap {h0:.0f}→{h1:.0f} MB, DOM nodes {n0}→{n1}, screens on: {pg.evaluate("()=>[...document.querySelectorAll(\'section.on\')].map(s=>s.id)")}')
    ctx.close(); b.close()
srv.shutdown(); print('JS errors',len(errs),errs[:8])
