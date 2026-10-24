import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8797),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{if(v==='')delete __store[k];else __store[k]=v;return true};N.load=k=>__store[k]||''},0);"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8797/index.html'); pg.wait_for_timeout(3000)
    pg.click('#tabbar [data-t="qd"]'); pg.wait_for_timeout(300)
    pg.evaluate("__o37.edit(null,{title:'Rasmli'})"); pg.wait_for_timeout(300)
    img=pg.evaluate("""(()=>{const c=document.createElement('canvas');c.width=400;c.height=300;const g=c.getContext('2d');for(let i=0;i<300;i++){g.fillStyle='hsl('+i+',80%,50%)';g.fillRect(Math.random()*400,Math.random()*300,30,30)}return c.toDataURL('image/jpeg',.9)})()""")
    pg.evaluate("d=>{__o37.insHtml('<p>Salom</p><img src=\"'+d+'\">');__o37.dirty()}",img); pg.wait_for_timeout(300); pg.evaluate("__o37.saveNote()"); pg.wait_for_timeout(400)
    st=pg.evaluate("__store"); nk=[k for k in st if k.startswith('qd_n_')]; mk=[k for k in st if k.startswith('qdm_')]
    ok(len(nk)==1 and 'data:image' not in st[nk[0]],'qayd JSON ichida rasm yoʻq (%d bayt)'%len(st[nk[0]]))
    ok(len(mk)==2,'media fayllar: rasm + eskiz (%d)'%len(mk)); ok('data:' not in st['qd_index.json'],'indeksda ichki rasm yoʻq (%d bayt)'%len(st['qd_index.json']))
    pg.click('#qeBack'); pg.wait_for_timeout(400); ok(pg.evaluate("getComputedStyle(document.querySelector('.qth.img')).backgroundImage.startsWith('url(\"data:')"),'kartochkada eskiz koʻrinadi')
    nid=nk[0][5:-5]; pg.evaluate("id=>__o37.edit(id)",nid); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.querySelector('#qeB img').src.startsWith('data:image')"),'qayta ochilganda rasm tiklandi')
    pk=json.loads(pg.evaluate("JSON.stringify(__o42.qdPack())")); ok(len(pk.get('media',{}))==2,'zaxira paketida media bor')
    pg.evaluate("document.querySelector('#qeB img').remove();__o37.dirty();__o37.saveNote()"); pg.wait_for_timeout(400)
    mk2=[k for k in pg.evaluate("Object.keys(__store)") if k.startswith('qdm_')]; ok(len(mk2)==0,'rasm oʻchirilganda media fayllar tozalandi (%d)'%len(mk2))
    # eski format koʻchirish
    pg.evaluate("""d=>{const db=JSON.parse(__store['qd_index.json']);db.notes.push({id:'old1',title:'Eski',updated:1,created:1,prev:'',thumb:d});__store['qd_index.json']=JSON.stringify(db);__store['qd_n_old1.json']=JSON.stringify({html:'<img src="'+d+'">',ink:[]});localStorage.removeItem('qdMig')}""",img)
    pg.evaluate("__o37.load();__o37.migrate()"); pg.wait_for_timeout(500); st=pg.evaluate("__store")
    ok('data:' not in st['qd_n_old1.json'] and 'data:' not in st['qd_index.json'],'eski qaydlar yangi formatga koʻchirildi')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
