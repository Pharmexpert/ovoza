"""10.7 · ext85+ext86: yagona dizayn tili (Daftar, Kutubxona) va «Jonli subtitr»."""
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
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('profile',JSON.stringify({name:'Akmal',purposes:['dict','read']}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    # ext85
    pg.evaluate("__o75.nav('main')"); pg.wait_for_timeout(500)
    ok(pg.evaluate("document.getElementById('sttFix').parentElement.classList.contains('tools')"),'«Xatoni belgilash» matn asboblarida')
    ok(pg.evaluate("!document.getElementById('mainNtc')||!document.getElementById('mainNtc').offsetParent"),'Daftar sarlavhasida qoʻngʻiroqcha yoʻq')
    pos=pg.evaluate("['save','mic','punct'].map(i=>Math.round(document.getElementById(i).getBoundingClientRect().top+document.getElementById(i).getBoundingClientRect().height/2))")
    ok(max(pos)-min(pos)<=4, f'pastki qator bir chiziqda: {pos}')
    pg.evaluate("__o75.nav('kt')"); pg.wait_for_timeout(700)
    ok(pg.evaluate("!document.getElementById('e51Add')||!document.getElementById('e51Add').offsetParent"),'Kutubxona: takror «Birinchi kitobni qoʻshing» yoʻq')
    ok(pg.evaluate("[...document.querySelectorAll('#ktBody .tb.pri')].filter(b=>b.offsetParent).length")==1,'Kutubxona: bitta asosiy tugma')
    # ext86
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(400)
    ok(pg.evaluate("!!document.getElementById('q80cap')"),'bosh ekranda «Jonli subtitr» (oʻrganmaydigan foydalanuvchi)')
    pg.click('#q80cap'); pg.wait_for_timeout(3400)
    st=pg.evaluate("__o86.state()")
    ok(pg.evaluate("document.getElementById('cap86').classList.contains('on')") and st['want'], 'subtitr ekrani ochildi va tinglayapti')
    ok(len(st['lines'])>=1 and 'salom bugun' in ' '.join(st['lines']), f"nutq ekranda: {st['lines'][:2]}")
    fs=pg.evaluate("parseFloat(getComputedStyle(document.getElementById('c86t')).fontSize)"); ok(fs>=36, f'katta shrift: {fs}px')
    pg.click('#c86p'); pg.wait_for_timeout(100); ok(pg.evaluate("parseFloat(getComputedStyle(document.getElementById('c86t')).fontSize)")>fs,'A+ shriftni kattalashtiradi')
    daf=pg.evaluate("document.getElementById('text').value")
    pg.click('#c86go'); pg.wait_for_timeout(600); ok(not pg.evaluate("__o86.state().want"),'toʻxtatish ishlaydi')
    ok(pg.evaluate("document.getElementById('text').value")==daf,'Daftar matniga tegilmadi')
    pg.click('#c86s'); pg.wait_for_timeout(900)
    ok(pg.evaluate("document.getElementById('qe').classList.contains('on')&&document.getElementById('qeB').textContent.includes('salom')"),'subtitr Qaydlarga saqlandi')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
