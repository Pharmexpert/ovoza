"""Librera paneli; eski: Uzun PDF da qoʻlyozma: kanvas oyna kattaligida, aylantirishda chiziq oʻz joyida, qotish yoʻq"""
import os, sys, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); BOOKS=os.path.join(HERE,'books_extra'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path):
        p=path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS,os.path.basename(p))
        return os.path.join(ASSETS,p.lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8807),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{__store[k]=v;return true};N.load=k=>__store[k]||''},0);localStorage.setItem('newsSeen',JSON.stringify('9.0'))")
    pg.goto('http://127.0.0.1:8807/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("__o34.addBooks([{id:'bP',uri:'content://qa/long.pdf',name:'long.pdf',ext:'pdf',size:%d,mod:0}])"%os.path.getsize(os.path.join(BOOKS,'long.pdf')))
    pg.evaluate("__o34.ktOpen();__o34.openBook('bP')"); pg.wait_for_timeout(4000)
    ok(pg.is_visible('.rdtools'),'pastki asboblar qatori koʻrinadi')
    ids=pg.evaluate("[...document.querySelectorAll('.rdtools button')].filter(b=>b.offsetParent).map(b=>b.id)"); print('    tugmalar',ids)
    ok(all(x in ids for x in ['krToc','krBm','krPen48','krNight','krAud','krMore','krZi']),'mundarija, xatchoʻp, qalam, tun, 🎧, yana, masshtab')
    ok(not pg.is_visible('#krPlay'),'audio boshqaruvi odatda yopiq')
    pg.screenshot(path=OUT+'/librera1.png')
    pg.click('#krAud'); pg.wait_for_timeout(200); ok(pg.is_visible('#krPlay'),'🎧 bosilganda audio paneli ochiladi')
    pg.screenshot(path=OUT+'/librera2.png')
    pg.click('#krAud'); pg.wait_for_timeout(200); ok(not pg.is_visible('#krPlay'),'qayta bosilganda yopiladi')
    def blank_tap():
        # markaziy zonada soʻz boʻlmagan nuqta: soʻz kartasi ochilsa yopib, boshqa nuqtani sinaymiz
        w=pg.evaluate("(()=>{const r=document.getElementById('krWrap').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        for fy in (0.72,0.68,0.6,0.5,0.4,0.3):
            for fx in (0.5,0.3,0.7):
                pg.mouse.click(w[0]+w[2]*fx, w[1]+w[3]*fy); pg.wait_for_timeout(250)
                if pg.is_visible('#wcard.on'): pg.evaluate('()=>__o51.cardClose()'); pg.wait_for_timeout(150); continue
                return True
        return False
    blank_tap(); ok(pg.evaluate("document.getElementById('kr').classList.contains('imm')"),'sahifa boʻsh joyiga (soʻz boʻlmagan) bosish panellarni yashiradi')
    blank_tap(); ok(not pg.evaluate("document.getElementById('kr').classList.contains('imm')"),'yana bosish qaytaradi')
    pg.click('#krPen48'); pg.wait_for_timeout(300); ok(pg.evaluate("document.getElementById('kr').classList.contains('inking')"),'qalam tugmasi qoʻlyozma rejimini yoqadi')
    pg.click('#krInkBar [data-a="x"]'); pg.wait_for_timeout(300)
    th0=pg.evaluate("document.getElementById('kr').dataset.th"); pg.click('#krNight'); pg.wait_for_timeout(200); th1=pg.evaluate("document.getElementById('kr').dataset.th"); ok(th0!=th1,'tun/kun: %s → %s'%(th0,th1))
    pg.screenshot(path=OUT+'/librera3.png')
    pg.click('#krMore'); pg.wait_for_timeout(300); pg.screenshot(path=OUT+'/librera4.png'); ok(pg.evaluate("document.body.innerText.includes('Sahifaga oʻtish')"),'«Yana» menyusi ochiladi')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
