import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8799),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{if(v==='')delete __store[k];else __store[k]=v;return true};N.load=k=>__store[k]||''},0);"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8799/index.html'); pg.wait_for_timeout(3000)
    pg.click('#tabbar [data-t="qd"]'); pg.wait_for_timeout(300)
    for t in ['A','B','C']:
        pg.evaluate("t=>{__o37.edit(null,{title:t});__o37.insHtml('<p>'+t+' telefon1</p>');__o37.dirty();__o37.saveNote();__o37.closeEd()}",t); pg.wait_for_timeout(350)
    remote=json.loads(pg.evaluate("JSON.stringify(__o42.qdPack())"))
    ids={n['title']:n['id'] for n in remote['index']['notes']}
    # telefon2: A ni yangilaydi (keyinroq), D qoʻshadi, C ni butunlay oʻchiradi
    import copy; r=copy.deepcopy(remote); now=pg.evaluate("Date.now()")
    for n in r['index']['notes']:
        if n['title']=='A': n['updated']=now+5000; r['bodies'][n['id']]=json.dumps({'html':'<p>A telefon2</p>','ink':[]})
    r['index']['notes']=[n for n in r['index']['notes'] if n['title']!='C']; r['index']['gone']={ids['C']:now+5000}
    r['index']['notes'].append({'id':'dd1','title':'D','updated':now,'created':now,'prev':''}); r['bodies']['dd1']=json.dumps({'html':'<p>D</p>','ink':[]})
    # telefon1: B ni yangilaydi (eng yangi)
    pg.evaluate("id=>{__o37.edit(id);__o37.insHtml('<p>B yangi</p>');__o37.dirty();__o37.saveNote();__o37.closeEd()}",ids['B']); pg.wait_for_timeout(400)
    for n in r['index']['notes']:
        if n['title']=='B': n['updated']=1
    st=pg.evaluate("r=>__o42.qdMerge(r)",r); print('   ',st); pg.wait_for_timeout(400)
    db=json.loads(pg.evaluate("__store['qd_index.json']")); T={n['title'] for n in db['notes']}
    ok(T=={'A','B','D'},'natija: A,B,D (C oʻchirilgan) — %s'%sorted(T))
    ok('telefon2' in pg.evaluate("id=>__store['qd_n_'+id+'.json']",ids['A']),'A — yangirogʻi (telefon2) olindi')
    ok('B yangi' in pg.evaluate("id=>__store['qd_n_'+id+'.json']",ids['B']),'B — mahalliy yangirogʻi saqlandi')
    ok(pg.evaluate("id=>!__store['qd_n_'+id+'.json']",ids['C']),'C fayli oʻchirildi')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
