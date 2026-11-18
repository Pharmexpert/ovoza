import threading, http.server, socketserver, os, sys
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); PORT=8799
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ASSETS,**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2000)
    pg.click('#tabbar button:nth-child(5)'); pg.wait_for_timeout(500)
    n=pg.locator('#auBody .aui').count(); print('audios:',n)
    # long-press/menu: find the menu button of first audio
    pg.locator('#auBody .aui').first.click(); pg.wait_for_timeout(600)
    print('player open:', pg.evaluate("()=>!!document.querySelector('#ap') && getComputedStyle(document.querySelector('#ap')).display!=='none'"))
    pg.screenshot(path='/home/claude/qa/t22_player.png')
    pg.click('#apRen'); pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/qa/t22_rename.png')
    print('askSheet on:', pg.evaluate("()=>document.querySelector('#askSheet').classList.contains('on')"))
    pg.fill('#askIn','Yangi nom 1'); pg.click('#askOk'); pg.wait_for_timeout(400)
    print('renamed title:', pg.text_content('#apH'), '| calls:', pg.evaluate("()=>window.__calls.filter(c=>c[0]==='auRename').length"))
    pg.click('#apDel'); pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/qa/t22_undo.png')
    print('after delete audios:', pg.locator('#auBody .aui').count(), '| toast:', pg.text_content('#toast'))
    pg.click('#toast button, #toast :last-child'); pg.wait_for_timeout(500)
    print('after undo audios:', pg.locator('#auBody .aui').count(), '| toast:', pg.text_content('#toast'))
    # ask sheet via settings → storage → model delete
    pg.click('#tabbar button:nth-child(6)'); pg.wait_for_timeout(400)
    ok=pg.evaluate("()=>{window.__o16.stoOpen();return 'stoOpen'}")
    print('storage btn:',ok); pg.wait_for_timeout(500)
    d=pg.evaluate("()=>{const b=document.querySelector('[data-del]');if(b){b.click();return b.dataset.del}return null}"); pg.wait_for_timeout(500)
    print('del model:',d,'askSheet on:',pg.evaluate("()=>{const s=document.querySelector('#askSheet');return s&&s.classList.contains('on')}"))
    pg.screenshot(path='/home/claude/qa/t22_ask.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    print('closed by Esc:',pg.evaluate("()=>!document.querySelector('#askSheet').classList.contains('on')"))
    b.close()
srv.shutdown(); print('errors:',errs)
