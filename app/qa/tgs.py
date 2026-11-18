import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8800),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{if(v==='')delete __store[k];else __store[k]=v;return true};N.load=k=>__store[k]||'';__store['prog.json']='{}';
N.auList=()=>JSON.stringify([{id:'a1',title:'Farmakopeya maʼruzasi',text:'Yevropa farmakopeyasi haqida',created:1,dur:60}])},0);"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8800/index.html'); pg.wait_for_timeout(3000)
    ok(pg.is_visible('#nwM'),'«Nima yangi?» birinchi ochilishda'); pg.screenshot(path=OUT+'/news.png'); pg.click('#nwOk'); pg.wait_for_timeout(200)
    pg.reload(); pg.wait_for_timeout(3000); ok(not pg.is_visible('#nwM'),'qayta koʻrsatilmaydi')
    pg.evaluate("__o37.load();__o37.edit(null,{title:'Farmakopeya rejasi'});__o37.insHtml('<p>Ph. Eur. monografiyasi</p>');__o37.dirty();__o37.saveNote();__o37.closeEd()"); pg.wait_for_timeout(300)
    pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(300); ok(pg.is_visible('#hubGs'),'Menyuda 🔍'); pg.click('#hubGs'); pg.wait_for_timeout(300)
    pg.fill('#gsQ','farmak'); pg.wait_for_timeout(500); G=pg.eval_on_selector_all('.gsg','e=>e.map(x=>x.textContent)'); print('   ',G)
    ok(any('Qaydlar' in g for g in G) and any('Audio' in g for g in G),'qaydlar va audio topildi')
    pg.fill('#gsQ','apple'); pg.wait_for_timeout(500); G=pg.eval_on_selector_all('.gsg','e=>e.map(x=>x.textContent)'); ok(any('Lugʻat' in g for g in G),'lugʻatdan soʻz: %s'%G)
    pg.screenshot(path=OUT+'/gs.png')
    pg.click('.gsi'); pg.wait_for_timeout(500); ok(pg.is_visible('#lib') and pg.input_value('#q')!='','lugʻatda ochildi: '+pg.input_value('#q'))
    pg.evaluate("__o20.navTo('hub')"); pg.click('#hubGs'); pg.fill('#gsQ','rejasi'); pg.wait_for_timeout(400); pg.click('.gsi'); pg.wait_for_timeout(500); ok(pg.is_visible('#qe'),'qayd ochildi')
    pg.evaluate("__o37.closeEd();__o44.gsOpen('x')"); pg.wait_for_timeout(200); r=pg.evaluate("App.back()"); pg.wait_for_timeout(200); ok(not pg.is_visible('#gs'),'orqaga tugmasi qidiruvni yopadi')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
