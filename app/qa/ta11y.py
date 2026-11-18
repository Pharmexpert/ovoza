"""TalkBack / kontrast / tegish maydoni / katta shrift auditi. python3 ta11y.py [out]"""
import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8801),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={'prog.json':'{}'};N.save=(k,v)=>{if(v==='')delete __store[k];else __store[k]=v;return true};N.load=k=>__store[k]||''},0);localStorage.setItem('newsSeen',JSON.stringify('8.9'));"""
AUD=r"""()=>{
 const lum=c=>{let m=c.match(/[\d.]+/g);if(!m)return null;if(c.startsWith('color(srgb'))m=m.map((v,i)=>i<3?v*255:v);const a=m.length>3?+m[3]:1;const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return {L:.2126*f(+m[0])+.7152*f(+m[1])+.0722*f(+m[2]),a,rgb:m.slice(0,3).map(Number)}};
 const bgOf=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;const l=lum(c);if(l&&l.a>.9)return l;if(getComputedStyle(n).backgroundImage!=='none')return null}return lum(getComputedStyle(document.body).backgroundColor)};
 const vis=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2||r.bottom<0||r.top>innerHeight)return false;return e.checkVisibility?e.checkVisibility({opacityProperty:true,visibilityProperty:true}):true};
 const name=e=>(e.getAttribute('aria-label')||e.getAttribute('title')||e.innerText||e.value||e.getAttribute('placeholder')||'').trim();
 const key=e=>{let p=[],n=e;while(n&&n!==document.body&&p.length<3){p.unshift(n.tagName.toLowerCase()+(n.id?'#'+n.id:'')+(typeof n.className==='string'&&n.className?'.'+n.className.split(' ')[0]:''));n=n.parentElement}return p.join('>')};
 const R={noname:[],small:[],contrast:[],overflow:document.documentElement.scrollWidth>innerWidth+2};
 document.querySelectorAll('button,[role=button],a[href],input,select,textarea,[tabindex="0"]').forEach(e=>{if(!vis(e)||e.closest('[aria-hidden=true]'))return;
   if(!name(e))R.noname.push(key(e));const r=e.getBoundingClientRect();if((r.width<40||r.height<40)&&!e.closest('p,li,.qeb,#tabbar')&&e.tagName!=='INPUT')R.small.push(key(e)+' '+Math.round(r.width)+'×'+Math.round(r.height))});
 const seen=new Set();document.querySelectorAll('body *').forEach(e=>{if(!vis(e))return;const t=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(!t)return;
   const cs=getComputedStyle(e),fg=lum(cs.color),bg=bgOf(e);if(!fg||!bg||fg.a<.5)return;const hi=Math.max(fg.L,bg.L),lo=Math.min(fg.L,bg.L),cr=(hi+.05)/(lo+.05);
   const big=parseFloat(cs.fontSize)>=18.5||(parseFloat(cs.fontSize)>=14&&+cs.fontWeight>=700);if(cr<(big?3:4.5)){const k=key(e);if(!seen.has(k)){seen.add(k);R.contrast.push(k+' '+cr.toFixed(2)+' «'+e.textContent.trim().slice(0,20)+'»')}}});
 return R}"""
SCREENS=[('hub',"__o20.navTo('hub')"),('lugat',"__o20.navTo('lib')"),('kutubxona',"__o20.navTo('kt')"),('daftar',"__o20.navTo('main')"),('qaydlar',"__o37.qdOpen()"),('editor',"__o37.edit(null,{title:'A'})"),('profil',"__o20.navTo('pf')"),('qidiruv',"__o44.gsOpen('ap')")]
res={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for theme in ['light','dark']:
      for zoom in [1.0,1.3]:
        pg=b.new_page(viewport={'width':int(412/zoom),'height':int(915/zoom)},device_scale_factor=zoom)
        pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
        pg.add_init_script("localStorage.setItem('theme',JSON.stringify('%s'))"%theme)
        pg.goto('http://127.0.0.1:8801/index.html'); pg.wait_for_timeout(2500)
        pg.evaluate("document.documentElement.dataset.theme='%s'"%theme)
        for nm,js in SCREENS:
            try:
                pg.evaluate("document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'))"); pg.evaluate(js); pg.wait_for_timeout(450)
                r=pg.evaluate(AUD); res[f'{theme}/{zoom}/{nm}']=r
                if zoom==1.3: pg.screenshot(path=f'{OUT}/a11y_{theme}_{nm}.png')
            except Exception as e: res[f'{theme}/{zoom}/{nm}']={'err':str(e)[:200]}
        pg.close()
json.dump(res,open(OUT+'/a11y.json','w'),ensure_ascii=False,indent=1)
tot={'noname':set(),'small':set(),'contrast':set(),'overflow':[]}
for k,r in res.items():
    if 'err' in r: print('ERR',k,r['err']);continue
    for f in ['noname','small','contrast']: tot[f].update(r[f])
    if r['overflow']: tot['overflow'].append(k)
for f in ['noname','small','contrast']:
    print(f'== {f}: {len(tot[f])}'); [print('   ',x) for x in sorted(tot[f])[:60]]
print('== overflow:',tot['overflow'])
