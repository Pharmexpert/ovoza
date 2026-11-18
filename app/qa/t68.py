"""10.2.1 · ext68 sinovi: diktovkada raqamlar raqam bilan (ITN), grammatik tinish belgilari, sozlama."""
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); PORT = int(os.environ.get('QA_PORT', '8799'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
# 11.8: ITN birlik sinovlari (qa/t68_itn.js — soat, telefon, oraliq, oʻchirish buyrugʻi …)
import subprocess as _sp
_r = _sp.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 't68_itn.js')], capture_output=True, text=True)
ok(_r.returncode == 0, 'ITN birlik sinovlari: ' + (_r.stdout.strip().splitlines() or ['?'])[-1])
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 412, 'height': 900}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'))")
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    ok(pg.evaluate('!!window.__uzPost'), "ext68 yuklandi")
    pg.evaluate("()=>{document.getElementById('text').value='';App.onResult(JSON.stringify({text:\"ikki ming yigirma oltinchi yil o'n to'qqizinchi dekabr kuni besh milligramm taqsim millilitr\"}))}"); pg.wait_for_timeout(200)
    v = pg.evaluate("document.getElementById('text').value")
    ok("2026-yil 19-dekabr kuni 5 mg/ml." in v, f"diktovka: raqamlar va birliklar ({v!r})")
    pg.evaluate("()=>App.onResult(JSON.stringify({text:\"ertaga yomg'ir yog'adimi\"}))"); pg.wait_for_timeout(200)
    v = pg.evaluate("document.getElementById('text').value"); ok(v.rstrip().endswith("Ertaga yomg'ir yog'adimi?"), "savol gapi «?» bilan")
    pg.evaluate("()=>localStorage.setItem('itn','false')"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{document.getElementById('text').value='';App.onResult(JSON.stringify({text:'besh foiz'}))}"); pg.wait_for_timeout(200)
    v = pg.evaluate("document.getElementById('text').value"); ok(v.rstrip().endswith('Besh foiz.'), f"sozlama oʻchirilsa — soʻz bilan qoladi ({v!r})")
    pg.evaluate("()=>App.onResult(JSON.stringify({text:'bugun havo salqin',result:[{word:'bugun',conf:0.98},{word:'havo',conf:0.4},{word:'salqin',conf:0.5}]}))"); pg.wait_for_timeout(300)
    chips = pg.evaluate("[...document.querySelectorAll('#uncBar .uc')].map(x=>x.textContent)")
    ok(chips == ['havo', 'salqin'], f"noaniq soʻzlar chip sifatida chiqdi ({chips})")
    pg.evaluate("()=>document.querySelector('#uncBar .uc').click()"); pg.wait_for_timeout(200)
    sel = pg.evaluate("(()=>{const t=document.getElementById('text');return t.value.slice(t.selectionStart,t.selectionEnd)})()")
    ok(sel.lower() == 'havo', f"chip bosilsa soʻz matnda belgilanadi ({sel!r})")
    # ext71: «Aniqlashtirish»
    pg.evaluate("()=>{Native.sttRefine=(id,dev,l)=>__calls.push(['sttRefine',id,dev,l]);App.onAuSaved('dict_77','dict')}")
    pg.wait_for_timeout(1500)
    ok(pg.locator('#sttRef').count() == 0, "server oʻchiq: «Aniqlashtirish» tugmasi yashirin")
    pg.evaluate("async()=>{const o=__o49,a=o.api;o.api=(p,b)=>p==='/stt_refine_on'?Promise.resolve({ok:true,on:true}):a(p,b);await __o71.gate()}"); pg.wait_for_timeout(300)
    ok(pg.locator('#sttRef').count() == 1, "server yoqilgach «Aniqlashtirish» tugmasi chiqadi")
    pg.evaluate("()=>document.getElementById('sttRef').click()"); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('#pkSheet [data-k=go]').click()"); pg.wait_for_timeout(200)
    c = pg.evaluate("__calls.filter(c=>c[0]==='sttRefine')"); ok(c and c[-1][1] == 'dict_77' and c[-1][3] == 'uz', f"rozilikdan soʻng oxirgi diktovka yuborildi ({c[-1] if c else None})")
    pg.evaluate("()=>localStorage.setItem('itn','true')"); pg.evaluate("()=>App.onRefine('done',\"ikki ming yigirma oltinchi yil o'n to'qqizinchi dekabr\")"); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.querySelector('#pkSheet [data-k=rep]').click()"); pg.wait_for_timeout(200)
    vv = pg.evaluate("document.getElementById('text').value"); ok(vv == '2026-yil 19-dekabr.', f"aniqlashtirilgan matn qayta ishlanib almashtirildi ({vv!r})")
    ok(not [e for e in errs if 'ext68' in e or 'uzPost' in e], f"JS xatolari yoʻq {errs[:2]}")
    b.close()
print('FAILS:', len(fails)); sys.exit(1 if fails else 0)
