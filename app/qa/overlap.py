"""For each main screen: scroll every control of the top screen into view and test whether something else covers it."""
import threading, http.server, socketserver, os, json
from playwright.sync_api import sync_playwright
ASSETS='/home/claude/app/assets'; PORT=8814
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ASSETS,**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
SCREENS={'hub':"__o20.navTo('hub')",'lib':"__o20.navTo('lib')",'main':"__o20.navTo('main')",'au':"__o20.navTo('au')",'pf':"__o20.navTo('pf')",
 'set':"__o20.navTo('hub');document.getElementById('hubSet').click()",'study':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Oʻrganish/.test(b.textContent)).click()",
 'cards':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Takrorlash/.test(b.textContent)).click()",
 'gr':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Grammatika/.test(b.textContent)).click()",
 'rd':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Oʻqish/.test(b.textContent)).click()",
 'ie':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/IELTS/.test(b.textContent)).click()",
 'dic':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Diktant/.test(b.textContent)).click()",
 'ks':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Kurs/.test(b.textContent)).click()",
 'trk':"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Natijalar/.test(b.textContent)).click()",
 'sto':"__o20.navTo('pf');__o16.stoOpen()", 'gw':"__o20.navTo('pf');document.getElementById('pfGw').click()",
 'ap':"__o20.navTo('au');document.querySelector('#auBody .aui').click()"}
JS=r'''() => { const sc=[...document.querySelectorAll('section.on')]; sc.sort((a,b)=>{const za=+getComputedStyle(a).zIndex||0,zb=+getComputedStyle(b).zIndex||0;if(za!==zb)return zb-za;return a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING?1:-1});
 const top=sc[0]; if(!top) return {top:null,bad:[]}; const bad=[];
 const els=[...top.querySelectorAll('button,select,input,[role=button],.tile')].filter(e=>{const r=e.getBoundingClientRect();return r.width>4&&r.height>4&&(!e.checkVisibility||e.checkVisibility({visibilityProperty:true,opacityProperty:true}))});
 for(const e of els){ e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(); if(r.bottom<=0||r.top>=innerHeight) continue;
   const pts=[[r.x+r.width/2,r.y+r.height/2],[r.x+r.width/2,r.y+r.height-3]];
   for(const [x,y] of pts){ if(y<0||y>=innerHeight)continue; const h=document.elementFromPoint(Math.min(innerWidth-1,x),y); if(h&&!(h===e||e.contains(h)||h.contains(e))){
     const cov=h.closest('#tabbar')?'#tabbar':(h.closest('footer,.cbtns,.cbtns2,.playbar,#apBar,.dock')||h); bad.push({el:(e.id||e.className||e.tagName)+' «'+(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,24)+'»', by:(cov.id?'#'+cov.id:cov.tagName+'.'+String(cov.className).split(' ')[0]), y:Math.round(y)}); break } } }
 return {top:top.id,bad}; }'''
out={}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js')
    for name,js in SCREENS.items():
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1600)
        try: pg.evaluate('()=>{'+js+'}'); pg.wait_for_timeout(500)
        except Exception as e: print(name,'OPEN FAIL',str(e)[:80]); continue
        r=pg.evaluate(JS); out[name]=r
        print(f"{name:6} top={str(r['top']):8} covered={len(r['bad'])}", '; '.join(f"{x['el']} ← {x['by']}" for x in r['bad'][:6]))
    b.close()
srv.shutdown(); json.dump(out,open('/home/claude/qa/overlap.json','w'),ensure_ascii=False,indent=1)
