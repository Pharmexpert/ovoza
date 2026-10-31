"""10.5 · ext81: jonli suhbat tarjimoni (S1) — ikki yarim ekran, navbat bilan gapirish, tarjima, ovozda oʻqish, Qaydlarga saqlash."""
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
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(300)
    ok(pg.evaluate("!!document.getElementById('q80conv')"),'bosh ekranda «Suhbat tarjimoni» tugmasi')
    pg.click('#q80conv'); pg.wait_for_timeout(500)
    ok(pg.evaluate("document.getElementById('cv81').classList.contains('on')"),'suhbat ekrani ochildi')
    ok(pg.evaluate("getComputedStyle(document.querySelector('#cv81 .cvb')).transform")!='none','suhbatdosh yarmi 180° burilgan')
    labs=pg.evaluate("[...document.querySelectorAll('#cv81 .cvl')].map(b=>b.textContent)")
    ok('Oʻzbekcha ▾' in labs and 'Русский ▾' in labs, f'tillar: {labs}')
    mb=pg.evaluate("document.querySelector('#cv81 .cvb .cvml').textContent")
    ok(mb=='Нажмите, чтобы говорить', f'suhbatdosh tomonidagi yozuv uning tilida: {mb}')
    daf0=pg.evaluate("document.getElementById('text').value")
    pg.click('#cv81 .cva .cvm'); pg.wait_for_timeout(3600)
    st=pg.evaluate("__o81.state()")
    ok(not st['on'] and len(st['log'])==1, f'gap tanildi va yozuv toʻxtadi ({len(st["log"])} ta)')
    tt=pg.evaluate("document.querySelector('#cv81 .cvb .cvt').textContent")
    ok(tt.startswith('[ru]') and 'salom bugun' in tt, f'tarjima suhbatdosh tomonida: {tt}')
    ok(pg.evaluate("__calls.some(c=>c[0]==='speak'&&c[2]==='ru')"),'tarjima ruscha ovozda oʻqildi')
    pg.wait_for_timeout(600)
    daf1=pg.evaluate("document.getElementById('text').value"); ok(daf1==daf0,f'Daftar matniga hech narsa tushmadi ({daf0!r} → {daf1!r})')
    pg.click('#cv81 .cvb .cvm'); pg.wait_for_timeout(3600)
    st=pg.evaluate("__o81.state()"); ok(len(st['log'])==2 and st['log'][1]['src']=='ru' and st['log'][1]['dst']=='uz', 'suhbatdosh javobi oʻzbekchaga tarjima qilindi')
    pg.click('#cv81sw'); pg.wait_for_timeout(200)
    labs=pg.evaluate("[...document.querySelectorAll('#cv81 .cvl')].map(b=>b.textContent)"); ok(labs[1]=='Русский ▾' and labs[0]=='Oʻzbekcha ▾', f'tillar almashtirildi: {labs}')
    pg.click('#cv81sw'); pg.wait_for_timeout(200)
    pg.click('#cv81sv'); pg.wait_for_timeout(900)
    ok(pg.evaluate("document.getElementById('qe')&&document.getElementById('qe').classList.contains('on')&&document.getElementById('qeB').textContent.includes('salom bugun')"),'suhbat Qaydlarga yozildi (muharrirda ochildi)')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
