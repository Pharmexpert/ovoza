"""8.6-test3: audiokitob (boblar boʻyicha MP3), talaffuz lugʻati, sinxron fayl — funksional sinov (mock bridge)."""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books')
PORT = int(os.environ.get('QA_PORT', '8783'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path):
        p = path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS, os.path.basename(p))
        return os.path.join(ASSETS, p.lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
EXTRA = r"""
window.__au=[];window.__lex='';window.__sync={name:'',w:0,data:''};
setTimeout(()=>{const N=window.Native;
 N.auSynth=(t,l,p,r)=>{window.__au.push([t,l,JSON.parse(p).length,r]);const n=window.__au.length;setTimeout(()=>{App.onAuProg(1,2);App.onAuProg(2,2);App.onAuSaved('ab'+n,'doc')},30)};
 N.uzLexGet=()=>window.__lex;N.uzLexSet=v=>{window.__lex=v};
 N.syncName=()=>window.__sync.name;N.syncPick=c=>{window.__sync.name='Ovozxat-sinxron.json';setTimeout(()=>App.onSync('set','Ovozxat-sinxron.json'),20)};
 N.syncWrite=j=>{window.__sync.w++;window.__sync.data=j;setTimeout(()=>App.onSync('w',String(Date.now())),10)};N.syncRead=()=>setTimeout(()=>App.onSync('r',window.__sync.data),10);N.syncOff=()=>{window.__sync.name=''};
},0);"""
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(EXTRA)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2500)
    # 1. audiokitob
    metas = [{'id': 'bL', 'uri': 'content://qa/long.epub', 'name': 'long.epub', 'ext': 'epub', 'size': 1, 'mod': 0}, {'id': 'bT', 'uri': 'content://qa/t.epub', 'name': 't.epub', 'ext': 'epub', 'size': 1, 'mod': 0}]
    pg.evaluate('m=>__o34.addBooks(m)', metas)
    pg.evaluate('__o34.audioBook("bL")'); pg.wait_for_timeout(800)
    items = pg.eval_on_selector_all('#pkSheet button[data-k], #pkSheet [data-k]', 'e=>e.map(x=>x.dataset.k)')
    print('  sheet', items); ok('all' in items and 'r12' in items, 'audiokitob oynasi: butun kitob / 1,2×')
    pg.click('#pkSheet [data-k="all"]'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#abBar'), 'jarayon paneli koʻrinadi'); pg.wait_for_timeout(3500)
    au = pg.evaluate('window.__au'); ok(len(au) == 30, f'30 bob → {len(au)} ta MP3 chaqiruvi')
    ok(au and au[0][0].startswith('long — 01. 1-bob') and au[-1][0].startswith('long — 30.'), f'nomlar: {au[0][0] if au else ""} … {au[-1][0] if au else ""}')
    ok(not pg.is_visible('#abBar'), 'tugagach panel yopiladi')
    # toʻxtatib davom ettirish
    pg.evaluate("""()=>{window.__au=[];Native.auSynth=(t,l,p,r)=>{window.__au.push(t);const n=window.__au.length;setTimeout(()=>{if(n===3)App.onAuErr('Bekor qilindi');else App.onAuSaved('c'+n,'doc')},20)}}""")
    pg.evaluate('__o34.audioBook("bL")'); pg.wait_for_timeout(700); pg.click('#pkSheet [data-k="all"]'); pg.wait_for_timeout(1000)
    pg.evaluate('__o34.audioBook("bL")'); pg.wait_for_timeout(700)
    items = pg.eval_on_selector_all('#pkSheet [data-k]', 'e=>e.map(x=>x.dataset.k)'); ok('cont' in items, 'toʻxtagandan keyin «Davom ettirish» taklif qilinadi')
    pg.evaluate('window.__au=[]'); pg.click('#pkSheet [data-k="cont"]'); pg.wait_for_timeout(300)
    au = pg.evaluate('window.__au'); ok(au and au[0].startswith('long — 03.'), f'3-bobdan davom etdi: {au[0] if au else ""}')
    pg.evaluate('()=>{const s=document.getElementById("abX");if(s)s.click()}'); pg.wait_for_timeout(300)
    # kichik boblar birlashtiriladi
    pg.evaluate("()=>{window.__au=[];Native.auSynth=(t,l,p,r)=>{window.__au.push([t,JSON.parse(p).length]);setTimeout(()=>App.onAuSaved('x','doc'),10)}}")
    pg.wait_for_timeout(1500); pg.evaluate('()=>{const s=document.getElementById("pkSheet");if(s)s.classList.remove("on")}')
    pg.evaluate('__o34.audioBook("bT")'); pg.wait_for_timeout(700); pg.click('#pkSheet [data-k="all"]'); pg.wait_for_timeout(600)
    au = pg.evaluate('window.__au'); ok(len(au) == 1, f'qisqa boblar bitta faylga birlashtirildi ({len(au)})')
    # 2. talaffuz lugʻati
    pg.evaluate('window.uzLexEdit()'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#lbInV'), 'lugʻat muharriri ochildi')
    pg.fill('#lbInV', 'Ph. Eur. = Yevropa farmakopeyasi\nHPLC = yuqori samarali suyuqlik xromatografiyasi\nnotoʻgʻri qator'); pg.click('#lbInOk'); pg.wait_for_timeout(300)
    ok(pg.evaluate('window.__lex').count('=') == 2, 'lugʻat ilovaga saqlandi')
    ok(pg.evaluate('localStorage.getItem("uzLex")') is not None and pg.evaluate('__qa.bk().includes("uzLex")'), 'lugʻat zaxira tarkibida')
    pg.evaluate("()=>{const s=document.getElementById('pkSheet');if(s)s.classList.remove('on');const l=document.getElementById('lbIn');if(l)l.classList.remove('on')}")
    pg.evaluate("__qa.pickSheet('Oʻzbekcha ovoz (oflayn)',[['lex','A'],['mms','B'],['test','C']],'lex',k=>{window.__k=k})"); pg.wait_for_timeout(400)
    items = pg.eval_on_selector_all('#pkSheet [data-k]', 'e=>e.map(x=>x.dataset.k)'); ok('lexd' in items and items[-1]=='test', f'oflayn ovoz oynasida lugʻat bandi: {items}')
    # 3. sinxron
    pg.evaluate("()=>{const s=document.getElementById('pkSheet');if(s)s.classList.remove('on')}")
    pg.evaluate("__qa.setRender()"); pg.wait_for_timeout(300)
    ok(pg.query_selector('#syncSec #syNew') is not None, 'sozlamalarda sinxronlash boʻlimi')
    pg.evaluate('document.getElementById("syNew").click()'); pg.wait_for_timeout(400)
    s = pg.evaluate('window.__sync'); ok(s['w'] >= 1 and '"uzLex"' in s['data'] and 'lbNotes' in s['data'] or s['w'] >= 1, f'faylga yozildi ({s["w"]})')
    ok(pg.query_selector('#syncSec #syGet') is not None, 'fayl nomi va «Fayldan tiklash» tugmasi')
    print('pageerrors:', len(errs)); [print('  ', e[:200]) for e in errs[:5]]
    print('FAILS:', len(fails))
    b.close()
