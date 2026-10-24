import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8802),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={'prog.json':'{}'};N.save=(k,v)=>{if(v==='')delete __store[k];else __store[k]=v;return true};N.load=k=>__store[k]||'';
window.__st={on:false};window.__calls=[];N.proState=()=>JSON.stringify(__st);N.proConfig=()=>'{"paywall":true}';
N.proInit=v=>{__calls.push('init:'+v);setTimeout(()=>App.onPro('products',JSON.stringify({code:0,items:[{plan:'monthly',offer:'',price:'29 000 so‘m',period:'P1M',micros:29000e6},{plan:'quarterly',offer:'',price:'69 000 so‘m',period:'P3M',micros:69000e6},{plan:'yearly',offer:'trial7',price:'199 000 so‘m',period:'P1Y',micros:199000e6,trial:'P7D'}]})),50)};
N.proBuy=p=>{__calls.push('buy:'+p);setTimeout(()=>{__st={on:true,src:'play',plan:'play'};App.onPro('state',JSON.stringify(__st))},50)};N.proRestore=()=>__calls.push('restore');
N.proRedeem=c=>{__calls.push('code:'+c)};N.proManage=()=>__calls.push('manage')},0);localStorage.setItem('newsSeen',JSON.stringify('8.9'));"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8802/index.html'); pg.wait_for_timeout(2500)
    ok(any(str(c).startswith('init:') for c in pg.evaluate('__calls')),'Premium moduli ishga tushdi (N.proInit(versiya))')
    r=pg.evaluate("__pro.gate('scan')"); pg.wait_for_timeout(300); ok(r is False and pg.is_visible('#pwM'),'Premium imkoniyat → obuna oynasi')
    ok(pg.evaluate("document.querySelectorAll('.pwo').length")==3,'3 ta reja (oy, 3 oy, yil)'); txt=pg.inner_text('#pwC'); ok('199 000' in txt and 'Bepul sinov' in txt and 'avtomatik yangilanadi' in txt,'narx, sinov davri va avtomatik yangilanish matni')
    ok('−' in txt,'yillik tejash foizi: '+pg.evaluate("document.querySelector('.pwo i')?.textContent")); pg.screenshot(path=OUT+'/paywall.png')
    pg.click('.pwo[data-p="monthly"]'); pg.click('#pwBuy'); pg.wait_for_timeout(300); ok('buy:monthly' in pg.evaluate('__calls'),'tanlangan reja sotib olindi')
    ok('Premium faol' in pg.inner_text('#pwC'),'holat: Premium faol'); ok(pg.evaluate("__pro.gate('scan')") is True,'endi imkoniyat ochiq')
    pg.evaluate("__st={on:false};document.getElementById('pwX').click()")
    ok(pg.evaluate("__pro.gate('nonexistent')") is True,'Premium roʻyxatida yoʻq imkoniyat — bepul')
    pg.evaluate("App.onPro('config',JSON.stringify({paywall:true,premium:['scan'],notice:{id:'n1',uz:'Salom!'},min:'9.0'}))"); pg.wait_for_timeout(200)
    ok(pg.evaluate("__pro.gate('lock')") is True and pg.evaluate("__pro.list()")==['scan'],'panel Premium roʻyxatini oʻzgartira oladi')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
