import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); BOOKS=os.path.join(HERE,'books'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path):
        p=path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS,os.path.basename(p))
        return os.path.join(ASSETS,p.lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8794),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("setTimeout(()=>{window.__store={};Native.save=(k,v)=>{__store[k]=v;return true};Native.load=k=>__store[k]||''},0)")
    pg.goto('http://127.0.0.1:8794/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("__o34.addBooks([{id:'bL',uri:'content://qa/long.epub',name:'long.epub',ext:'epub',size:1,mod:0}])")
    pg.evaluate("__o34.openBook('bL')"); pg.wait_for_timeout(2500)
    ok(pg.is_visible('#krPen48'),'oʻquvchida qalam tugmasi'); pg.click('#krPen48'); pg.wait_for_timeout(300); ok(pg.is_visible('#krInkBar'),'qalam paneli')
    r=pg.eval_on_selector('.krink','c=>{const r=c.getBoundingClientRect();return [r.left,r.top]}')
    pg.mouse.move(r[0]+40,r[1]+200); pg.mouse.down(); pg.mouse.move(r[0]+300,r[1]+205,steps=8); pg.mouse.up()
    pg.click('#krInkBar [data-t="pen"]'); pg.mouse.move(r[0]+50,r[1]+260); pg.mouse.down(); pg.mouse.move(r[0]+200,r[1]+300,steps=8); pg.mouse.up()
    ink=pg.evaluate('__o39.INK()'); n=sum(len(v) for v in ink.values()); ok(n==2,f'2 ta chiziq saqlandi ({n})'); ok(any(k.startswith('ink_') for k in pg.evaluate('Object.keys(__store)')),'faylga yozildi')
    pg.screenshot(path=OUT+'/ink1.png'); pg.click('#krInkBar [data-a="x"]'); pg.wait_for_timeout(200)
    pg.evaluate("""()=>{const t=document.querySelector('#krText .snt');const r=document.createRange();r.selectNodeContents(t);const s=getSelection();s.removeAllRanges();s.addRange(r);document.getElementById('selBar').classList.add('on')}""")
    pg.click('#selBar [data-q]'); pg.wait_for_timeout(400)
    db=json.loads(pg.evaluate('__store["qd_index.json"]||"{}"') or '{}'); ok(any(x.get('book')=='bL' for x in db.get('notes',[])),'kitob qaydi yaratildi (Qaydlar → Kutubxona)')
    pg.wait_for_timeout(300); ok(pg.is_visible('#krAi'),'oʻquvchida ✨ AI tugmasi'); pg.evaluate("document.querySelectorAll('.modal.on,#pkSheet.on').forEach(x=>x.classList.remove('on'));if(document.getElementById('qe'))document.getElementById('qe').classList.remove('on')")
    pg.click('#krAi'); pg.wait_for_timeout(300); it=pg.eval_on_selector_all('#pkSheet [data-k]','e=>e.map(x=>x.dataset.k)'); ok('notes' in it and 'sum' in it,f'AI menyusi: {it}')
    pg.click('#pkSheet [data-k="sum"]'); pg.wait_for_timeout(600); db=json.loads(pg.evaluate('__store["qd_index.json"]')); n=[x for x in db['notes'] if x.get('book')=='bL'][0]
    ok('Xulosa' in pg.evaluate('__store["qd_n_'+n['id']+'.json"]'),'bob xulosasi (qurilmada) kitob qaydiga yozildi')
    pg.evaluate("document.querySelectorAll('#pkSheet.on').forEach(x=>x.classList.remove('on'))"); pg.click('#krAi'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="notes"]'); pg.wait_for_timeout(300)
    it=pg.eval_on_selector_all('#pkSheet [data-k]','e=>e.map(x=>x.dataset.k)'); ok('sum' in it and 'txt' in it,f'kitob qaydlari oynasi: {it[:4]}')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
