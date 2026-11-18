"""Murojaat/yangilanish; eski: Uzun PDF da qoʻlyozma: kanvas oyna kattaligida, aylantirishda chiziq oʻz joyida, qotish yoʻq"""
import os, sys, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); BOOKS=os.path.join(HERE,'books_extra'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path):
        p=path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS,os.path.basename(p))
        return os.path.join(ASSETS,p.lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8808),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{__store[k]=v;return true};N.load=k=>__store[k]||''},0);localStorage.setItem('newsSeen',JSON.stringify('9.0'))")
    pg.add_init_script("""setTimeout(()=>{const N=window.Native;window.__calls=[];N.apiDevice=()=>'11111111-2222-3333-4444-555555555555';N.appChannel=()=>'test';N.appCode=()=>115;N.appVersion=()=>'9.0-test1';N.openUrl=u=>{window.__opened=u};
  N.api=(id,path,body)=>{__calls.push([path,body]);let r={ok:true};if(path==='/ping')r={ok:true,support_unread:1};else if(path.startsWith('/update'))r={ok:true,update:true,ver:'9.0-test2',code:117,size:9e7,url:'https://ovoza.cloud/api/apk/abc.apk',notes:{uz:'Tuzatishlar'}};
  else if(path==='/support'){const b=JSON.parse(body);r=b.op==='list'?{ok:true,tickets:[{id:7,text:'Qalam ishlamayapti',at:1760000000,status:'answered',replies:[{at:1760001000,text:'Tuzatildi'}]}]}:{ok:true,id:7}}
  setTimeout(()=>App.onApi(id,JSON.stringify(r)),50)}},0)""")
    pg.goto('http://127.0.0.1:8808/index.html'); pg.wait_for_timeout(2500)
    pg.wait_for_timeout(7000)
    paths=[c[0] for c in pg.evaluate("__calls")]; print('    chaqiruvlar',paths); ok('/ping' in paths,'faollik belgisi yuborildi'); ok(any(p.startswith('/update?ch=test&code=115') for p in paths),'yangilanish tekshirildi')
    ok(pg.evaluate("document.body.innerText.includes('9.0-test2')"),'yangi versiya taklif oynasi'); pg.screenshot(path=OUT+'/sup0.png')
    pg.evaluate("document.querySelectorAll('.pksh.on').forEach(x=>x.classList.remove('on'))")
    pg.evaluate("__o49.supOpen()"); pg.wait_for_timeout(500); pg.fill('#supTx','Kitobda qalam ishlamayapti'); pg.screenshot(path=OUT+'/sup1.png')
    pg.click('#supSend'); pg.wait_for_timeout(800)
    b=[c for c in pg.evaluate("__calls") if c[0]=='/support'][0][1]; import json; j=json.loads(b); ok(j['text'].startswith('Kitobda') and j['diag'] and j['ch']=='test','murojaat diagnostika bilan yuborildi')
    ok(pg.evaluate("document.body.innerText.includes('Tuzatildi')"),'«Mening murojaatlarim»da javob koʻrinadi'); pg.screenshot(path=OUT+'/sup2.png')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
