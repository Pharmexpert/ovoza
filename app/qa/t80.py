"""10.4 · ext80: bosh ekran orbi, salomlashuv, koʻtarilgan Daftar tugmasi, lojuvard rang."""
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
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('profile',JSON.stringify({name:'Akmal Zaynidinov',purposes:['en','dict']}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(400)
    ok(pg.evaluate("!!document.getElementById('hero80')&&!!document.getElementById('orb80').offsetParent"),'bosh ekranda ovoz orbi')
    g=pg.evaluate("document.querySelector('#hero80 .h80g').textContent")
    ok(g.endswith(', Akmal') and g.split(',')[0] in ('Xayrli tong','Xayrli kun','Xayrli kech','Xayrli tun'), f'salomlashuv: {g}')
    top=pg.evaluate("document.getElementById('hero80').getBoundingClientRect().top<200")
    ok(top,'orb ekranning yuqori qismida (birinchi koʻrinadi)')
    r=pg.evaluate("(()=>{const r=document.getElementById('orb80').getBoundingClientRect();return [r.width,r.height]})()")
    ok(r[0]>=160 and r[1]>=160, f'orb katta bosish maydoni {r}')
    ok(pg.evaluate("!!document.querySelector('#tabbar button[data-t=main].fab80')"),'pastki menyuda Daftar — koʻtarilgan mikrofon')
    ok(pg.evaluate("document.documentElement.dataset.accent")=='lapis','odatiy rang: Lojuvard')
    pg.click('#orb80'); pg.wait_for_timeout(900)
    ok(pg.evaluate("document.body.classList.contains('scr-main')||!document.querySelector('section.screen.on')||[...document.querySelectorAll('section.screen.on')].every(s=>s.id==='main')"),'orb Daftarni ochdi')
    st=pg.evaluate("document.getElementById('mic').className")
    ok(st in ('listening','loading') or 'listening' in st or 'loading' in st, f'orb yozishni boshladi (mic: {st!r})')
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(400)
    pg.click('#q80learn'); pg.wait_for_timeout(600)
    ok(pg.evaluate("document.getElementById('study').classList.contains('on')"),'«Soʻz oʻrganish» Oʻrganish ekranini ochdi')
    pg.evaluate("__o8.setUiLang('uzc')"); pg.wait_for_timeout(500); pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(400)
    ok('Хайрли' in pg.evaluate("document.querySelector('#hero80 .h80g').textContent"),'kirill rejimida salomlashuv kirillda')
    pg.evaluate("__o8.setUiLang('uz')"); pg.wait_for_timeout(300)
    ok('Xayrli' in pg.evaluate("document.querySelector('#hero80 .h80g').textContent"),'lotinga qaytganda salomlashuv ham lotinda (Artemis D2)')
    # S2: kameradan oʻqish (mock: kamera surati → OCR → tahrir oynasi)
    pg.wait_for_timeout(300); pg.evaluate("window.Native.qPick=(k,r)=>setTimeout(()=>App.onQPick(r,'ok','data:image/jpeg;base64,AAAA'),20)")
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(300); pg.click('#q80read'); pg.wait_for_timeout(900)
    first=pg.evaluate("(document.querySelector('#pkSheet button')||{}).textContent||''")
    ok('Kameradan' in first, f'«Ovozli oʻqish» menyusida birinchi — «Kameradan oʻqish» ({first[:40]})')
    pg.evaluate("document.querySelector('#pkSheet button').click()"); pg.wait_for_timeout(900)
    v=pg.evaluate("(()=>{const t=document.querySelector('#askSheet textarea,#askSheet .askin,#inSheet textarea, .pksh.on textarea');return t?t.value:''})()")
    ok('Mock OCR matni' in v, f'surat matni tahrir oynasida: {v[:40]!r}')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
