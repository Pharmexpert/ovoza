import threading, http.server, socketserver, os, json
from playwright.sync_api import sync_playwright
PORT=int(os.environ.get('QA_PORT','8860'))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
err=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':390,'height':844}).new_page(); pg.on('pageerror',lambda e:err.append(str(e)))
    pg.add_init_script(path='mock_native.js'); pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    tw=pg.evaluate("()=>__qa.twins()"); print('groups',len(tw),tw[:3])
    a,b2=tw[0][0],tw[0][1]
    pg.evaluate(f"()=>__qa.setP('{a}',1,2,Date.now()+864e5)"); print('after setP',a,pg.evaluate(f"()=>__qa.prog('{a}')"),b2,pg.evaluate(f"()=>__qa.prog('{b2}')"))
    # old progress on one twin only -> sync on next start
    c,d=tw[5][0],tw[5][1]
    pg.evaluate(f"()=>{{__qa.setP('{a}',0,0,0);}}")
    pg.wait_for_timeout(1000)
    store=pg.evaluate("()=>{const s={};for(const k of ['prog','prog.json']){try{s[k]=Native.load(k)}catch(e){}}return s}")
    print('store keys with data',[k for k,v in store.items() if v])
    pk=[k for k,v in store.items() if v][0]; pr=json.loads(store[pk]); pr[c]=[2,5,0]; pr.pop(d,None)
    pg.evaluate("(x)=>{window.__keep=x}",json.dumps(pr))
    ctx2=b.new_context(viewport={'width':390,'height':844}); pg2=ctx2.new_page(); pg2.on('pageerror',lambda e:err.append(str(e)))
    pg2.add_init_script(path='mock_native.js'); pg2.add_init_script(f"(()=>{{const o=Native.load;Native.load=k=>k==={json.dumps(pk)}?{json.dumps(json.dumps(pr))}:o(k)}})()")
    pg2.goto(f'http://127.0.0.1:{PORT}/index.html'); pg2.wait_for_timeout(4000)
    print('synced',pg2.evaluate("()=>window.__twSync"),c,pg2.evaluate(f"()=>__qa.prog('{c}')"),d,pg2.evaluate(f"()=>__qa.prog('{d}')"))
    b.close()
srv.shutdown(); print('err',err)
