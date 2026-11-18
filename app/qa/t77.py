"""10.4 · ext77 + libRender: dizayn/ergonomika — Kurs darajalari bitta qatorda, gorizontal qatorlarda chet belgisi,
plitkalarda ikonkalar takrorlanmaydi, qidiruv natijalari moslik bo'yicha, qidiruv so'zi saqlanadi, bosish maydoni ≥ 44 px."""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
PORT=int(os.environ.get('QA_PORT','8809'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: fails.append(m)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'))")
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2200)
    icons=pg.evaluate("[...document.querySelectorAll('#hubTiles .tile')].map(t=>(t.querySelector('svg')||{}).innerHTML||'')")
    dup=len(icons)-len(set(icons))
    ok(dup<=3, f'bosh ekran plitkalarida takrorlangan ikonkalar kamaydi (takror: {dup})')
    ok(not pg.evaluate("[...document.querySelectorAll('#hubTiles .tile')].some(t=>t.textContent.includes('📅'))"),'«📅» ortiqcha belgisi yoʻq')
    pg.evaluate("document.getElementById('tipC').classList.add('on')"); tip0=pg.evaluate("document.getElementById('tipC').textContent")
    pg.evaluate("[...document.querySelectorAll('#hubTiles .tile')].find(b=>b.textContent.includes('Kurs'))?.click()"); pg.wait_for_timeout(900)
    t=pg.evaluate("[document.getElementById('tipC').classList.contains('on'),document.getElementById('tipC').textContent]")
    ok((not t[0]) or t[1]!=tip0, 'Bosh menyu maslahati Kurs ekranida qolmadi')
    rows=pg.evaluate("(()=>{const b=[...document.querySelectorAll('#ksLv>*')].filter(x=>x.offsetParent);return new Set(b.map(x=>Math.round(x.getBoundingClientRect().top))).size})()")
    ok(rows==1, f'Kurs darajalari bitta qatorda ({rows} qator)')
    ok(pg.evaluate("document.getElementById('ksLv').classList.contains('r77')"),'Kurs darajalari: oʻngda yana borligi belgisi')
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(500)
    pg.evaluate("[...document.querySelectorAll('#hubTiles .tile')].find(b=>b.textContent.includes('Takrorlash'))?.click()"); pg.wait_for_timeout(800)
    ok(pg.evaluate("document.getElementById('cards').classList.contains('empty77')&&!!document.getElementById('cGo77').offsetParent&&!document.getElementById('cNo').offsetParent"),'Takrorlash boʻsh: «Oʻrganishni boshlash», oʻchiq tugmalar yashirin')
    pg.click('#cGo77'); pg.wait_for_timeout(500); ok(pg.evaluate("document.getElementById('study').classList.contains('on')"),'«Oʻrganishni boshlash» Oʻrganish ekranini ochdi')
    pg.evaluate("__o75.nav('lib')"); pg.wait_for_timeout(600)
    pg.fill('#q','kitob'); pg.wait_for_timeout(500)
    first=pg.evaluate("(document.querySelector('#libList li .en')||{}).textContent||''")
    ok('book' in first, f'«kitob» qidiruvi: birinchi natija «book» ({first[:30]})')
    pg.click('#tabbar button[data-t=hub]'); pg.wait_for_timeout(400); pg.click('#tabbar button[data-t=lib]'); pg.wait_for_timeout(400)
    ok(pg.input_value('#q')=='kitob','boʻlimdan chiqib qaytganda qidiruv soʻzi saqlandi')
    small=pg.evaluate("[...document.querySelectorAll('#lib button.ib,#lib .tb.sm')].filter(b=>b.offsetParent).map(b=>{const r=b.getBoundingClientRect();return Math.min(r.width,r.height)}).filter(v=>v<44).length")
    ok(small==0, f'Lugʻat: 44 px dan kichik tugma yoʻq ({small})')
    pg.focus('#q'); pg.set_viewport_size({'width':412,'height':520}); pg.wait_for_timeout(500)
    ok(pg.evaluate("!document.getElementById('libCards').offsetParent"),'klaviatura ochiq: «Oʻrganish/Takrorlash» paneli yashirildi')
    pg.set_viewport_size({'width':412,'height':915}); pg.wait_for_timeout(400)
    ok(pg.evaluate("!!document.getElementById('libCards').offsetParent"),'klaviatura yopilgach panel qaytdi')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
