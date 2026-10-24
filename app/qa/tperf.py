import threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
PORT=8843
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js')
    pg.add_init_script("""window.__assetT={};(()=>{const N=window.Native,o=N.asset;N.asset=n=>{const t=performance.now();const r=o(n);window.__assetT[n]=(window.__assetT[n]||0)+(performance.now()-t);return r}})()""")
    cdp=pg.context.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
    for run in range(2):
        t0=time.time(); pg.goto(f'http://127.0.0.1:{PORT}/index.html',wait_until='load')
        pg.wait_for_function("()=>document.querySelector('#hub.on') && document.querySelector('#hubTiles .tile')",timeout=60000)
        t1=time.time()
        m=pg.evaluate("()=>({heap:Math.round(performance.memory.usedJSHeapSize/1e6),dcl:Math.round(performance.timing.domContentLoadedEventEnd-performance.timing.navigationStart),assets:window.__assetT})")
        print(f'run {run+1}: hub ready in {t1-t0:.2f}s (CPU ×4) | DOMContentLoaded {m["dcl"]}ms | JS heap {m["heap"]} MB')
        print('   asset read ms (sync XHR in mock):',{k:round(v) for k,v in sorted(m['assets'].items(),key=lambda x:-x[1])[:8]})
    # heavy screens timings
    for name,js,ready in [('Lugʻat (15 697)',"__o20.navTo('lib')","document.querySelector('#lib.on')"),('Soʻz oynasi',"__qa.exOpen('take')","document.querySelector('#exs.on #exList li')"),('Kurs A1',"__qa.ksOpen('A1')","document.querySelector('#ks.on')")]:
        t0=time.time(); pg.evaluate('()=>{'+js+'}'); pg.wait_for_function('()=>!!('+ready+')',timeout=60000); print(f'   {name}: {time.time()-t0:.2f}s')
    m=pg.evaluate("()=>Math.round(performance.memory.usedJSHeapSize/1e6)"); print('   heap after',m,'MB')
    b.close()
srv.shutdown()
