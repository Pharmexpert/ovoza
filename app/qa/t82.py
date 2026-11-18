"""10.5 · ext82: yigʻilish yordamchisi (S3) — Daftar matnidan bayonnoma, topshiriqlar va muddatlar, Qaydlarga yozish."""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
PORT=int(os.environ.get('QA_PORT','8810')); PAGE=os.environ.get('PAGE','index.html')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: fails.append(m)
CYR="(s=>(s.match(/[\\u0400-\\u04FF]/g)||[]).length)"
MEET=("Assalomu alaykum, bugun choraklik hisobotni muhokama qilamiz. Birinchi masala farmakopeya maqolalari tarjimasi. "
 "Tarjima sifati yaxshilangan, lekin terminlar lugʻati hali toʻliq emas. Ikkinchi masala xalqaro hamkorlik boʻyicha. "
 "Hindiston farmakopeya komissiyasi bilan uchrashuv rejalashtirilgan. Akmal Zaynidinov 15.11.2026 gacha hisobotni tayyorlashi kerak. "
 "Terminlar lugʻatini 20-noyabrgacha toʻldirish lozim. Kotibiyat bayonnomani barcha ishtirokchilarga yuborsin. "
 "Keyingi yigʻilish dekabr oyida boʻladi. Qoʻshimcha savollar boʻlmasa, yigʻilish yopiladi.")
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    pg.evaluate("__o75.nav('main')"); pg.wait_for_timeout(400)
    pg.fill('#text','Qisqa matn'); pg.wait_for_timeout(200); pg.evaluate("__o82.paint()")
    ok(pg.evaluate("document.getElementById('bay82').hidden"),'qisqa matnda «Bayonnoma» yashirin')
    pg.fill('#text',MEET); pg.wait_for_timeout(200); pg.evaluate("__o82.paint()")
    ok(pg.evaluate("!document.getElementById('bay82').hidden"),'yigʻilish matnida «📋 Bayonnoma» tugmasi')
    P=pg.evaluate("(()=>{const P=__o82.offline(document.getElementById('text').value,'Choraklik hisobot','A, B',new Date(2026,9,31,11,0));return {k:P.key.length,t:P.tasks.map(x=>[x.t.slice(0,25),x.d?x.d.toISOString().slice(0,10):null])}})()")
    print('   ',P)
    ok(len(P['t'])>=3, f"topshiriqlar ajratildi ({len(P['t'])})")
    ds=[d for _,d in P['t'] if d]
    ok('2026-11-15' in ds and '2026-11-20' in ds, f'muddatlar: {ds}')
    ok(P['k']>=2, f"asosiy fikrlar: {P['k']}")
    pg.evaluate("window.Native.noteRemind=(...a)=>__calls.push(['noteRemind',...a])")
    pg.click('#bay82'); pg.wait_for_timeout(500)
    def fill_sheet(v):
        pg.evaluate("v=>{const t=document.querySelector('.pksh.on input,.pksh.on textarea,#askSheet input,#askSheet textarea');t.value=v;t.dispatchEvent(new Event('input'))}",v); pg.wait_for_timeout(150)
        pg.evaluate("(()=>{const b=[...document.querySelectorAll('.pksh.on button,#askSheet button')].filter(b=>b.offsetParent).pop();b&&b.click()})()"); pg.wait_for_timeout(500)
    fill_sheet('Choraklik hisobot'); fill_sheet('Akmal Zaynidinov, Kotib')
    pg.wait_for_timeout(500)
    h=pg.evaluate("(document.getElementById('qeB')||{}).innerHTML||''")
    ok('Bayonnoma' in h and 'Choraklik hisobot' in h and '15.11.2026' in h and '<table' in h, 'bayonnoma Qaydlar muharririda: sarlavha, mavzu, topshiriqlar jadvali, muddat')
    pg.wait_for_timeout(900)
    ok('eslatma' in pg.evaluate("(document.querySelector('#askSheet h4')||{}).textContent||''"),'muddatlar uchun eslatma taklif qilindi')
    pg.evaluate("(()=>{const b=[...document.querySelectorAll('#askSheet button')].filter(b=>b.offsetParent).pop();b&&b.click()})()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("__calls.filter(c=>c[0]==='noteRemind').length")>=2, 'eslatmalar qoʻyildi (2 ta muddat)')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
