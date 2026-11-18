"""10.6 · ext84: shaxsiy kunlik reja va seriya, bosh ekran va Profilni unifikatsiya; Daftar tugmasi menyu ichida."""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
PORT=int(os.environ.get('QA_PORT','8810')); PAGE=os.environ.get('PAGE','index.html')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: fails.append(m)
CYR="(s=>(s.match(/[\\u0400-\\u04FF]/g)||[]).length)"
PW=sync_playwright().start()
def run(purp, act):
    b=PW.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}));"
      +"localStorage.setItem('profile',JSON.stringify({name:'Akmal',purposes:"+purp+"}));localStorage.setItem('act84',JSON.stringify("+act+"))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    return b,pg,errs
try:
  # 1) diktovka/kitob foydalanuvchisi (oʻrganmaydi), 3 kun ketma-ket diktovka
  d=lambda i:"new Date(Date.now()-%d*864e5)"%i
  act="(()=>{const o={};for(let i=0;i<3;i++){const x=new Date(Date.now()-i*864e5);o[x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')]={dict:1}}return o})()"
  b,pg,errs=run("['dict','read']",act)
  ok(not pg.evaluate("__o84.learner()"),'diktovka/kitob foydalanuvchisi — oʻrganuvchi emas')
  ok(pg.evaluate("__o84.streak()")==3, f"seriya diktovka kunlarini hisoblaydi: {pg.evaluate('__o84.streak()')}")
  ids=pg.evaluate("__o84.plan().map(x=>x.id)"); ok(ids==['u_dict','u_read'], f'kunlik reja maqsadlarga mos: {ids}')
  pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(500)
  ok(pg.evaluate("!document.querySelector('#hubTop .hbig')||!document.querySelector('#hubTop .hbig').offsetParent"),'bosh ekranda takror katta plitkalar yoʻq')
  ok(pg.evaluate("!document.getElementById('hubKnow').offsetParent"),'oʻrganmaydigan foydalanuvchida «Bilim indeksi» yoʻq')
  pg.evaluate("(()=>{const m=document.getElementById('hubMore');if(m&&m.getAttribute('aria-expanded')!=='true')m.click()})()"); pg.wait_for_timeout(200)  # 11.8: plitkalar «Barchasi» ostida
  vt=pg.evaluate("[...document.querySelectorAll('#hubTiles .tile')].filter(t=>t.offsetParent).map(t=>t.dataset.k84)")
  ok('Kutubxona' not in vt and 'Grammatika' not in vt and 'Oʻrganish' in vt and 'Audiolar' in vt, f'plitkalar: takror va oʻquv plitkalari yashirin: {vt}')
  t=pg.evaluate("document.getElementById('hubSum').innerText"); ok('3 kunlik' in t and '/2' in t, f'seriya kartasi: {t[:60]!r}')
  pg.evaluate("__o75.nav('pf')"); pg.wait_for_timeout(900)
  vis=pg.evaluate("[...document.querySelectorAll('#pf .card2,#pf .pfg,#pf .certbtn')].filter(c=>c.offsetParent).map(c=>(c.innerText||'').trim().split('\\n')[0]).join(' | ')")
  ok('Marralar' not in vis and 'SERTIFIKAT' not in vis and 'Kurslarim' not in vis and 'Mening ishlarim' in vis, f'Profil tozalandi: {vis[:160]}')
  r=pg.evaluate("(()=>{const r=document.querySelector('#tabbar .fab80 .tbi').getBoundingClientRect(),t=document.getElementById('tabbar').getBoundingClientRect();return [r.top>=t.top-0.5,r.bottom<=t.bottom+0.5]})()")
  ok(r==[True,True], f'Daftar tugmasi menyu ichida (kesilmaydi): {r}')
  ok(not errs, f'JS xatolar yoʻq {errs[:2]}'); b.close()
  # 2) ingliz tili oʻrganuvchi
  b,pg,errs=run("['en','vocab']","{}")
  ok(pg.evaluate("__o84.learner()"),'ingliz tili — oʻrganuvchi')
  ids=pg.evaluate("__o84.plan().map(x=>x.id)"); ok('new' in ids and 'gr' not in ids and 'pr' not in ids and len(ids)<=6, f'oʻquv reja qisqardi: {ids}')
  pg.evaluate("__o75.nav('pf')"); pg.wait_for_timeout(900)
  ok(pg.evaluate("!!document.getElementById('lrnH84')&&!!document.getElementById('lrnH84').offsetParent"),'Profil: «Oʻrganish» boʻlimi')
  ok(not errs, f'JS xatolar yoʻq {errs[:2]}'); b.close()
finally: srv.shutdown(); PW.stop()
print('FAILS:',len(fails))
