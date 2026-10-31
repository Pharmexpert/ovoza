"""10.5 · ext83: meʼyoriy hujjatlar tuzilmasi (S10) — boʻlim/bob/modda sarlavhalarini aniqlash va «Hujjat tuzilmasi» roʻyxati."""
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
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2000)
    yes=['I BOB. UMUMIY QOIDALAR','1-modda. Ushbu Qonunning maqsadi','12 - modda. Davlat nazorati','Статья 5. Основные понятия','ГЛАВА 2. ПРАВА','2-боб. Ваколатлар','5-модда. Мақсад','§ 3. Sinov usullari','Chapter 4. Scope','II boʻlim. Maxsus qism']
    no=['Ushbu modda 2026-yildan kuchga kiradi.','Bob Dylan qoʻshiqlari','5 ta modda oʻzgartirildi va qabul qilindi bugun','Kitob haqida']
    r=pg.evaluate("a=>a.map(t=>__o83.isHead(t))",yes); ok(all(r), f"sarlavhalar aniqlandi: {sum(r)}/{len(yes)} {[y for y,x in zip(yes,r) if not x]}")
    r=pg.evaluate("a=>a.map(t=>__o83.isHead(t))",no); ok(not any(r), f'oddiy gaplar sarlavha emas: {r}')
    L=pg.evaluate("""(()=>{const R=__o34.R;R.b={id:'law1',title:'Qonun'};R.kind='txt';R.data={chapters:[{t:'1',h:'<h2>I BOB. UMUMIY QOIDALAR</h2><p>1-modda. Ushbu Qonunning maqsadi</p><p>Ushbu Qonunning maqsadi dori vositalari sohasidagi munosabatlarni tartibga solishdan iborat.</p><p>2-modda. Asosiy tushunchalar</p><p>Ushbu Qonunda quyidagi asosiy tushunchalar qoʻllaniladi.</p>'},{t:'2',h:'<h2>II BOB. DAVLAT NAZORATI</h2><p>3-modda. Nazorat organlari</p><p>Matn.</p>'}]};
      return __o83.heads().then(l=>l.map(h=>[h.ch,h.lv,h.t.slice(0,20)]))})()""")
    ok(len(L)==5 and L[0][1]==1 and L[1][1]==2 and L[3][0]==1, f'tuzilma: {L}')
    pg.evaluate("__o83.sheet(()=>{window.__orig=1})"); pg.wait_for_timeout(500)
    ttl=pg.evaluate("(document.querySelector('#pkSheet h4')||{}).textContent||''"); n=pg.evaluate("document.querySelectorAll('#pkSheet .pkb button, #pkSheet button[data-k]').length")
    ok('Hujjat tuzilmasi' in ttl, f'«Hujjat tuzilmasi» oynasi: {ttl!r}')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
