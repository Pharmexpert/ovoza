"""6-davra: ovozli oʻqish sozlamasi (onlayn/oflayn, ovoz), tarjimalar."""
import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
PORT=int(os.environ.get('QA_PORT','8895')); HERE=os.path.dirname(os.path.abspath(__file__))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{__o20.navTo('hub');document.getElementById('hubSet').click()}"); pg.wait_for_timeout(400)
    print('row:',pg.evaluate("()=>{const r=document.getElementById('sgTts');return r?r.innerText.replace(/\\n/g,' | '):null}"), '| after uz row:', pg.evaluate("()=>{const r=document.getElementById('sgTts');return r&&r.nextElementSibling&&r.nextElementSibling.id}"))
    pg.click('#sgTts'); pg.wait_for_timeout(300)
    print('sheet:',pg.evaluate("()=>document.getElementById('pkSheet').innerText.replace(/\\n+/g,' | ').slice(0,400)"))
    pg.screenshot(path='/home/claude/qa/r5/tts_sheet.png')
    def pick(i):
        pg.evaluate(f"()=>{{const bs=[...document.querySelectorAll('#pkSheet button, #pkSheet [data-k]')].filter(x=>x.offsetParent);bs[{i}].click()}}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const x=[...document.querySelectorAll('#pkSheet [data-k]')];window.__ks=x.map(e=>e.dataset.k)}"); print('keys',pg.evaluate("()=>window.__ks"))
    pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='offline').click()"); pg.wait_for_timeout(300)
    print('after offline: row',pg.evaluate("()=>document.querySelector('#sgTts .val').textContent"),'| calls',pg.evaluate("()=>__calls.filter(c=>/Tts/.test(c[0])).map(c=>c.join(':'))"))
    pg.click('#sgTts'); pg.wait_for_timeout(300); pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='m').click()"); pg.wait_for_timeout(300)
    pg.click('#sgTts'); pg.wait_for_timeout(300); pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='online').click()"); pg.wait_for_timeout(300)
    print('row now',pg.evaluate("()=>document.querySelector('#sgTts .val').textContent"),'| voice',pg.evaluate("()=>Native.ttsVoice()"))
    pg.click('#sgTts'); pg.wait_for_timeout(300); pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='test').click()"); pg.wait_for_timeout(300)
    print('test speak:',pg.evaluate("()=>__calls.filter(c=>/speak/.test(c[0])).pop()"))
    for lang in ['ru','en']:
        pg.evaluate(f"()=>__qa.setLang('{lang}')"); pg.wait_for_timeout(200); pg.click('#sgTts'); pg.wait_for_timeout(300)
        print(lang,'row',pg.evaluate("()=>document.getElementById('sgTts').innerText.replace(/\\n/g,' | ')"),'| sheet',pg.evaluate("()=>document.getElementById('pkSheet').innerText.replace(/\\n+/g,' | ').slice(0,300)"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    b.close()
srv.shutdown(); print('JS errors',len(errs),errs[:5])
# --- kesh va oflayn saqlash
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    srv2=socketserver.TCPServer(('127.0.0.1',PORT+50),H); threading.Thread(target=srv2.serve_forever,daemon=True).start()
    pg.goto(f'http://127.0.0.1:{PORT+50}/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{__o20.navTo('main');const t=document.getElementById('text');t.value='Ушбу Қонуннинг мақсади дори воситалари.';t.dispatchEvent(new Event('input',{bubbles:true}))}")
    pg.evaluate("()=>__qa.ttsSheet()"); pg.wait_for_timeout(300)
    print('cache label:',pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='cache').innerText.split('\\n')[0]"))
    pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='pre').click()"); pg.wait_for_timeout(400)
    print('prefetch call:',pg.evaluate("()=>__calls.filter(c=>c[0]==='ttsPrefetch').pop()"),'| toast:',pg.evaluate("()=>document.getElementById('toast').innerText.replace(/\\n/g,' ')"))
    pg.evaluate("()=>__qa.ttsSheet()"); pg.wait_for_timeout(300); pg.evaluate("()=>[...document.querySelectorAll('#pkSheet [data-k]')].find(e=>e.dataset.k==='cache').click()"); pg.wait_for_timeout(400)
    print('ask:',pg.evaluate("()=>(document.querySelector('.ask.on,#askSheet.on')||{}).innerText||''").replace('\n',' | ')[:150])
    b.close()
print('JS errors (2)',len(errs),errs[:5])
