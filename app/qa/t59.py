"""v10.1.2 · ext59 sinovi: Sozlamalar → «Hisob» boʻlimi, hisobni ilova ichidan oʻchirish (Google Play talabi).
Ishga tushirish: python3 ext/build.py && python3 qa/t59.py"""
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
PORT = int(os.environ.get('QA_PORT', '8795'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
MOCK = r"""(function(){window.__api=[];window.__urls=[];Object.assign(window.Native,{apiDevice:()=>'dev-test',appChannel:()=>'side',appCode:()=>1000,
 openUrl(u){window.__urls.push(u)},
 api(id,path,body){window.__api.push([path,JSON.parse(body||'{}')]);const r=path==='/account/delete'?(window.__delResp||{ok:true,deleted:{tickets:1,stats:2}}):{ok:true};
   setTimeout(()=>App.onApi(id,JSON.stringify(r)),30)}});})();"""
def page(ctx, acct=True):
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(MOCK)
    init = "localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));"
    if acct: init += "localStorage.setItem('acct',JSON.stringify({email:'test@example.com',token:'TOK'}));"
    pg.add_init_script(init)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{document.querySelectorAll('#nwM,.qlpin').forEach(x=>x.remove());__o20.navTo('hub');document.getElementById('hubSet').click()}"); pg.wait_for_timeout(500)
    return pg
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 900})
    pg = page(ctx)
    ok(pg.locator('#accSec').count() == 1, "Sozlamalarda «Hisob» boʻlimi bor")
    ok('test@example.com' in pg.locator('#accSec').inner_text(), "ulangan email koʻrinadi")
    ok(pg.locator('#accDel').count() == 1, "«Hisobni oʻchirish» tugmasi bor")
    pg.click('#accDel'); pg.wait_for_timeout(500)
    ok(pg.locator('#askOk').count() == 1 and 'dng' in (pg.get_attribute('#askOk', 'class') or ''), "tasdiqlash oynasi (xavfli tugma)")
    pg.click('#askNo'); pg.wait_for_timeout(400)
    ok(not any(a[0] == '/account/delete' for a in pg.evaluate('window.__api')), "bekor qilinsa server chaqirilmaydi")
    pg.click('#accDel'); pg.wait_for_timeout(400); pg.click('#askOk'); pg.wait_for_timeout(700)
    calls = [a for a in pg.evaluate('window.__api') if a[0] == '/account/delete']
    ok(len(calls) == 1 and calls[0][1].get('token') == 'TOK' and calls[0][1].get('dev'), "server /account/delete token va dev bilan chaqirildi")
    ok(pg.evaluate("localStorage.getItem('acct')") in (None, 'null'), "hisob ilovadan olib tashlandi")
    ok(pg.evaluate("localStorage.getItem('profile')") not in ('null',), "telefondagi oʻqish profili saqlanib qoldi")
    ok(pg.locator('#accDel').count() == 0 and 'ulanmagan' in pg.locator('#accSec').inner_text(), "boʻlim «Hisob ulanmagan» holatiga oʻtdi")
    pg.click('#accInfo'); pg.wait_for_timeout(200)
    ok('https://ovoza.cloud/delete-account' in pg.evaluate('window.__urls'), "oʻchirish tartibi sahifasi ochiladi")
    pg2 = page(ctx, acct=False)
    ok(pg2.locator('#accSec').count() == 1 and pg2.locator('#accDel').count() == 0, "hisobsiz: faqat maʼlumot va havola")
    pg3 = page(ctx); pg3.evaluate("window.__delResp={ok:false,err:'auth'}")
    pg3.click('#accDel'); pg3.wait_for_timeout(400); pg3.click('#askOk'); pg3.wait_for_timeout(700)
    ok(pg3.evaluate("localStorage.getItem('acct')") in (None, 'null'), "serverda topilmasa ham chiqariladi")
    pg4 = page(ctx); pg4.evaluate("()=>{localStorage.setItem('uiLang',JSON.stringify('en'))}")
    ok(len([e for e in errs if 'ext59' in e or 'accSec' in e]) == 0, "JS xatolari yoʻq: " + '; '.join(errs[:3]))
    b.close()
print("FAILS:", len(fails)); srv.shutdown(); sys.exit(1 if fails else 0)
