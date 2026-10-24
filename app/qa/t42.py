import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8796),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{__store[k]=v;return true};N.load=k=>__store[k]||'';
window.__rem={};N.noteRemind=(id,t,b,w)=>{if(w>0)__rem[id]={t:w,title:t,body:b};else delete __rem[id]};N.noteReminders=()=>JSON.stringify(__rem);
window.__lex='';N.uzLexGet=()=>__lex;N.uzLexSet=v=>{__lex=v};window.__exp=null;N.exportFile=(n,t)=>{__exp=[n,t]}},0);"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8796/index.html'); pg.wait_for_timeout(2500)
    pg.click('#tabbar [data-t="qd"]'); pg.wait_for_timeout(400)
    pg.click('#qdMore'); pg.wait_for_timeout(300); ok(pg.query_selector('#pkSheet [data-k="tpl"]') is not None,'⋮ menyuda «Shablondan yaratish»'); pg.click('#pkSheet [data-k="tpl"]'); pg.wait_for_timeout(300)
    it=pg.eval_on_selector_all('#pkSheet [data-k]','e=>e.map(x=>x.dataset.k)'); ok(len(it)==7,f'shablonlar: {it}'); pg.click('#pkSheet [data-k="mono"]'); pg.wait_for_timeout(400)
    ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector("table.qtbl")&&!!b.querySelector("ul.qchk")'),'monografiya varagʻi shabloni'); pg.screenshot(path=OUT+'/tpl.png')
    pg.click('#qeB'); pg.keyboard.press('Control+End'); pg.keyboard.type(" Субстанция растворяют в 10mg воды  , \u0070Н 7.5 и 7,4 (раствор. Ph. Eur. o'zgarish.")
    pg.evaluate("""()=>{const b=document.getElementById('qeB');b.insertAdjacentHTML('beforeend','<p>Масса сухого остатка: 5 мг. Цитрат натрия вводят вводят.</p>')}""")
    I=pg.evaluate("__o42.pharmIssues(document.getElementById('qeB').innerText)"); types=sorted(set(x['type'] for x in I)); print('   ',types)
    ok(any('Gomoglif' in t for t in types),'gomoglif (рН lotin p)'); ok(any('boʻshliq yoʻq' in t for t in types),'10mg'); ok(any('aralash' in t for t in types),'oʻnli ajratkich'); ok(any('Qavs' in t for t in types),'qavslar'); ok(any('Takroriy' in t for t in types),'takroriy soʻz')
    pg.click('#qeMore'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="pharm"]'); pg.wait_for_timeout(300); ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector(".qph")'),'tekshiruv hisoboti qaydga')
    print('   toast:',pg.evaluate("document.getElementById('toast').textContent")); pg.evaluate("document.getElementById('toast').lastElementChild.click()"); pg.wait_for_timeout(300)
    txt=pg.eval_on_selector('#qeB','b=>b.innerText'); print('   ',repr(txt[-200:])); ok('10 mg' in txt and 'рН' in txt,'avto-tuzatish: 10 mg, рН (kirill)')
    pg.click('#qeMore'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="rem"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="tm9"]'); pg.wait_for_timeout(200)
    r=pg.evaluate('__rem'); ok(len(r)==1,'eslatma qoʻyildi (ertaga 09:00)')
    pg.click('#qeBack'); pg.wait_for_timeout(500); ok('🔔' in pg.eval_on_selector('.qn .qnd','e=>e.textContent'),'kartochkada 🔔')
    nid=list(r.keys())[0]; pg.evaluate("App.onOpen('note:%s')"%nid); pg.wait_for_timeout(500); ok(pg.is_visible('#qe'),'bildirishnomadan qayd ochildi'); pg.click('#qeBack'); pg.wait_for_timeout(300)
    full=pg.evaluate("window.__bkFull=1;bkData?1:0") if False else None
    d=json.loads(pg.evaluate("(()=>{const r=__o42.qdPack();return JSON.stringify(r)})()")); ok(d and len(d['bodies'])==1,'zaxira paketida qayd matni')
    pg.evaluate("__o42.addPharmLex()"); ok('HPLC' in pg.evaluate('__lex'),'farmakopeya terminlari lugʻatga')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
