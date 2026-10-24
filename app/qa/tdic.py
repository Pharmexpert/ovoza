import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8803),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script("localStorage.setItem('newsSeen',JSON.stringify('9.0'))")
    pg.goto('http://127.0.0.1:8803/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('openLib').click()"); pg.wait_for_timeout(800)
    allc=pg.inner_text('#flt button'); print('   ',allc); ok('15406' in allc.replace(' ',''),'reestr soni dublikatlarsiz: '+allc)
    pg.fill('#q','because'); pg.wait_for_timeout(500)
    t=pg.inner_text('#libList'); ok('Sinonimlar roʻyxatidan' not in t,'alohida sinonim-dublikat kartochka yoʻq')
    ok(pg.evaluate("document.querySelectorAll('#libList .xrl').length")>0,'kartochkada SIN havolalari')
    pg.screenshot(path=OUT+'/dic.png')
    pg.evaluate("document.querySelector('#libList .xrl').click()"); pg.wait_for_timeout(400); ok(pg.input_value('#q')!='because','havola bosilsa shu soʻz qidiriladi: '+pg.input_value('#q'))
    pg.fill('#q','Таҳририят'); pg.wait_for_timeout(400); ok(pg.input_value('#q')=='Tahririyat','oʻzbek kirill qidiruv lotinga oʻgirildi: '+pg.input_value('#q'))
    pg.fill('#q','книга'); pg.wait_for_timeout(300); ok(pg.input_value('#q')=='книга','rus soʻzi oʻzgarmaydi')
    pg.fill('#q','vulnarable'); pg.wait_for_timeout(400); ok('vulnerable' in pg.inner_text('#libList').lower(),'xato yozuv (alias) toʻgʻri soʻzga olib boradi')
    pg.fill('#q','a stone'); pg.wait_for_timeout(400); n=pg.evaluate("[...document.querySelectorAll('#libList li .en')].filter(x=>x.textContent.includes(\"a stone's throw\")).length"); ok(n==1,"«a stone's throw» bitta kartochka (%d)"%n)
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
