"""3-davra: a11y nomlari, kontrast (yorugʻ/qorongʻi), xato jurnali→hisobot, insholar va maʼno guruhlari (RU/EN)."""
import threading, http.server, socketserver, os, json, urllib.parse
from playwright.sync_api import sync_playwright
PORT=int(os.environ.get('QA_PORT','8840'))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
HERE=os.path.dirname(os.path.abspath(__file__))
SC=[('hub',"__o20.navTo('hub')"),('lib',"__o20.navTo('lib')"),('main',"__o20.navTo('main')"),('au',"__o20.navTo('au')"),('pf',"__o20.navTo('pf')"),
 ('set',"__o20.navTo('hub');document.getElementById('hubSet').click()"),
 ('ks',"__qa.ksOpen('A1');__qa.ksUnit(1)"),('lesson',"__qa.ksOpen('A1');__qa.ksLesson(1,'1A')"),
 ('word',"__qa.exOpen('fire')"),('ie',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/IELTS/.test(b.textContent)).click()"),
 ('iew',"__qa.ieWriting(3)"),('dic',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Diktant/.test(b.textContent)).click()"),
 ('trk',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Natijalar/.test(b.textContent)).click()"),
 ('dg',"__o21.dgOpen()"),('ap',"__o20.navTo('au');document.querySelector('#auBody .aui').click()")]
A11Y=r'''()=>{const vis=e=>{const r=e.getBoundingClientRect();return r.width>2&&r.height>2&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})};
 return [...document.querySelectorAll('button,[role=button],a[href],input:not([type=hidden]),select,textarea')].filter(vis).filter(e=>{
  const n=(e.getAttribute('aria-label')||e.getAttribute('title')||e.textContent||e.placeholder||e.value||'').trim();
  const lab=e.id&&document.querySelector('label[for="'+e.id+'"]');return !n&&!lab&&!e.closest('label')}).map(e=>e.tagName+(e.id?'#'+e.id:'')+'.'+String(e.className).split(' ')[0]+' in '+(e.closest('section')||{}).id)}'''
CON=r'''()=>{const P=c=>{const m=c.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
 const L=([r,g,b])=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
 const bgOf=e=>{let n=e;while(n){const cs=getComputedStyle(n);if(cs.backgroundImage&&cs.backgroundImage!=='none')return null;const c=P(cs.backgroundColor);if(c.length<4||c[3]>.9)return c.slice(0,3);n=n.parentElement}return [255,255,255]};
 const out=[];const seen=new Set();
 for(const e of document.querySelectorAll('body *')){if(!e.childNodes.length)continue;
  const t=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();if(!t)continue;
  const r=e.getBoundingClientRect();if(r.width<2||r.height<2||r.bottom<0||r.top>innerHeight)continue;
  if(!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;
  const cs=getComputedStyle(e);if(e.closest('[disabled],.dis,.off'))continue;
  const fg=P(cs.color);if(fg.length>3&&fg[3]<.5)continue;const bg=bgOf(e);if(!bg)continue;
  const a=L(fg.slice(0,3)),b=L(bg);const cr=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  const big=parseFloat(cs.fontSize)>=18.6||(parseFloat(cs.fontSize)>=14&&+cs.fontWeight>=700);const need=big?3:4.5;
  if(cr<need){const k=e.tagName+'.'+String(e.className).split(' ')[0]+'|'+t.slice(0,24);if(seen.has(k))continue;seen.add(k);
   out.push([+cr.toFixed(2),need,k,cs.color,'rgb('+bg+')'])}}
 return out.sort((x,y)=>x[0]-y[0]).slice(0,12)}'''
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for theme in ['light','dark']:
        ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,color_scheme=theme)
        pg=ctx.new_page(); pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
        if theme=='dark': pg.evaluate("()=>{document.documentElement.dataset.theme='dark'}")
        print('=====',theme)
        for name,js in SC:
            try: pg.evaluate("()=>{document.querySelectorAll('section.on').forEach(s=>{});"+js+"}")
            except Exception as e: print(name,'ERR',str(e)[:100]); continue
            pg.wait_for_timeout(600)
            c=pg.evaluate(CON)
            if theme=='light':
                a=pg.evaluate(A11Y)
                if a: print(f'  {name:7} a11y-unnamed {len(a)}: {a[:6]}')
            if c: print(f'  {name:7} contrast {len(c)}: '+'; '.join(f'{x[0]}<{x[1]} {x[2]} {x[3]} on {x[4]}' for x in c[:5]))
            pg.evaluate("()=>{for(let i=0;i<6;i++)try{history.back&&0;document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))}catch(e){}}")
        ctx.close()
    # xato jurnali → hisobot qoralamasi
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    pg=ctx.new_page(); pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{setTimeout(()=>{throw new Error('qa-test-xato')},0);setTimeout(()=>{throw new Error('qa-test-xato')},5);Promise.reject(new Error('qa-promise'))}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>__o21.dgOpen()"); pg.wait_for_timeout(500)
    print('dgErr:',pg.evaluate("()=>{const d=document.getElementById('dgErr');return d&&d.innerText.replace(/\\s+/g,' ').slice(0,220)}"))
    pg.click('#dgMail'); pg.wait_for_timeout(200)
    url=pg.evaluate("()=>(__calls.filter(c=>c[0]==='openUrl').pop()||[])[1]")
    print('mailto len',len(url or ''),'| to ok',(url or '').startswith('mailto:texnopharm@gmail.com?'))
    body=urllib.parse.unquote((url or '').split('body=')[-1]); print('body:',body.replace('\n',' ⏎ ')[:400])
    pg.click('#dgClr'); pg.wait_for_timeout(300)
    print('after clear:',pg.evaluate("()=>document.getElementById('dgErr').innerText.split('\\n').slice(0,2).join(' | ')"),'| toast:',pg.evaluate("()=>document.getElementById('toast').innerText"))
    # insholar va maʼno guruhlari RU/EN
    for lang in ['ru','en','uz']:
        pg.evaluate(f"()=>{{localStorage.setItem('uiLang',JSON.stringify('{lang}'))}}")
        pg.evaluate(f"()=>__qa.setLang('{lang}')"); pg.wait_for_timeout(300)
        n=pg.evaluate("()=>__qa.ieN()")
        bad=[]
        for i in range(n):
            pg.evaluate(f"()=>__qa.ieWriting({i})"); pg.wait_for_timeout(60)
            ok=pg.evaluate("()=>{const b=[...document.querySelectorAll('#ie button')].find(x=>/insho|эссе|essay/i.test(x.textContent));return b?b.textContent.trim():''}")
            if not ok: bad.append(i)
        print(lang,'essay buttons missing in',bad[:10],'of',n)
        pg.evaluate("()=>__qa.exOpen('fire')"); pg.wait_for_timeout(400)
        print(lang,'fire groups:',pg.evaluate("()=>[...document.querySelectorAll('#exList .sagh')].map(e=>e.innerText.trim()).slice(0,6)"),
              pg.evaluate("()=>[...document.querySelectorAll('#exList .sah small')].map(e=>e.innerText)"))
    ctx.close(); b.close()
srv.shutdown()
print('JS errors',len(errs),errs[:5])
