import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8798),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{if(v==='')delete __store[k];else __store[k]=v;return true};N.load=k=>__store[k]||'';
window.__pin=null;window.__bioOk=1;N.secAvail=()=>1;N.secHas=()=>__pin!=null;N.secStore=p=>{__pin=p};N.secAuth=(id)=>setTimeout(()=>App.onAuth(id,__bioOk?'ok':'cancel',__bioOk?__pin:''),30)},0);"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8798/index.html'); pg.wait_for_timeout(3000)
    pg.click('#tabbar [data-t="qd"]'); pg.wait_for_timeout(300)
    pg.evaluate("__o37.edit(null,{title:'Maxfiy'})"); pg.wait_for_timeout(300)
    pg.evaluate("__o37.insHtml('<p>Parol: 12345 maxfiy matn</p>');__o37.dirty();__o37.saveNote()"); pg.wait_for_timeout(300)
    pg.click('#qeMore'); pg.wait_for_timeout(300); ok(pg.query_selector('#pkSheet [data-k="lock"]') is not None,'⋮ menyuda «Qulflash»'); pg.click('#pkSheet [data-k="lock"]'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#qlPin #qlP2'),'PIN oʻrnatish oynasi (2 maydon)'); pg.fill('#qlP1','4826'); pg.fill('#qlP2','4826'); pg.click('#qlYes'); pg.wait_for_timeout(1500)
    st=pg.evaluate("__store"); nk=[k for k in st if k.startswith('qd_n_')][0]
    ok('"enc"' in st[nk] and 'maxfiy' not in st[nk],'qayd fayli shifrlangan'); ok('maxfiy' not in st['qd_index.json'],'indeksda matn koʻrinmaydi'); ok(pg.evaluate('__pin')=='4826','PIN Keystore ga berildi')
    pg.click('#qeBack'); pg.wait_for_timeout(400); ok(pg.query_selector('.qn .qth.lk') is not None,'kartochkada 🔒')
    pg.evaluate("__qdL.lockNow()"); pg.click('.qn'); pg.wait_for_timeout(1200); ok(pg.is_visible('#qe') and 'maxfiy' in pg.inner_text('#qeB'),'barmoq izi bilan ochildi')
    pg.click('#qeBack'); pg.wait_for_timeout(300); pg.evaluate("__qdL.lockNow();__bioOk=0"); pg.click('.qn'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#qlPin'),'barmoq izi bekor → PIN oynasi'); pg.fill('#qlP1','1111'); pg.click('#qlYes'); pg.wait_for_timeout(1200); ok('notoʻgʻri' in pg.inner_text('#qlErr'),'notoʻgʻri PIN rad etildi')
    pg.fill('#qlP1','4826'); pg.click('#qlYes'); pg.wait_for_timeout(1500); ok(pg.is_visible('#qe') and 'maxfiy' in pg.inner_text('#qeB'),'PIN bilan ochildi')
    pg.evaluate("__o37.insHtml('<p>Qoʻshimcha</p>');__o37.dirty();__o37.saveNote()"); pg.wait_for_timeout(1200); st=pg.evaluate("__store")
    ok('Qoʻshimcha' not in st[nk] and '"enc"' in st[nk],'tahrirdan keyin ham shifrlangan')
    pk=pg.evaluate("JSON.stringify(__o42.qdPack())"); ok('maxfiy' not in pk and '"lock"' in pk,'zaxirada shifrlangan + tuz/tekshiruv')
    pg.click('#qeMore'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="lock"]'); pg.wait_for_timeout(1200); st=pg.evaluate("__store")
    ok('maxfiy' in st[nk] and 'Qoʻshimcha' in st[nk],'qulf olindi — oddiy saqlanadi')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
