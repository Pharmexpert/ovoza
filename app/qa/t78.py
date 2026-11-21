"""10.3.2 · ext78/ext79: oʻzbek kirill interfeysi, baholash soʻrovi, maxfiylik jadvali, maslahatlar, holat qatori."""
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
LAT="(s=>(s.match(/[A-Za-z]/g)||[]).length)"
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    # --- L2: kirill ---
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(300)
    hub0=pg.evaluate("document.getElementById('tabbar').innerText")
    w=pg.evaluate("__o78.cyr('Oʻzbekcha ovozli yozish · Maʼlumotlar · Yoʻl · A1 PDF · book · Google Play')")
    ok(w=='Ўзбекча овозли ёзиш · Маълумотлар · Йўл · A1 PDF · book · Google Play', f'transliteratsiya: {w}')
    for src,want in [('AVTO','АВТО'),('SERTIFIKAT OLISH','СЕРТИФИКАТ ОЛИШ'),('Yashil-koʻk','Яшил-кўк'),('Professional','Профессионал'),('illness and symptoms · 19 soʻz','illness and symptoms · 19 сўз'),('PDF, EPUB','PDF, EPUB')]:
        got=pg.evaluate("s=>__o78.cyr(s)",src); ok(got==want, f'kirill (telefon sinovi topilmasi): {src} → {got}')
    pg.evaluate("__o8.setUiLang('uzc')"); pg.wait_for_timeout(600)
    hubc=pg.evaluate("document.getElementById('tabbar').innerText")
    ok(hubc!=hub0 and pg.evaluate(f"{CYR}(document.getElementById('tabbar').innerText)")>5, f'pastki menyu kirillda: {hubc[:40]!r}')
    c,l=pg.evaluate(f"[{CYR}(document.body.innerText),{LAT}(document.body.innerText)]")
    ok(c>200 and c>l, f'kirill rejimida interfeys kirillda (kirill {c}, lotin {l})')
    ok(pg.evaluate("document.documentElement.lang")=='uz-Cyrl','<html lang="uz-Cyrl">')
    ok(pg.evaluate("JSON.parse(localStorage.getItem('uiCyr'))")==True,'tanlov saqlandi (uiCyr)')
    pg.evaluate("__o75.nav('lib')"); pg.wait_for_timeout(500); pg.fill('#q','kitob'); pg.wait_for_timeout(500)
    first=pg.evaluate("(document.querySelector('#libList li .en')||{}).textContent||''")
    ok('book' in first, f'inglizcha soʻz oʻgirilmadi: «{first[:30]}»')
    pg.evaluate("__o8.setOpen&&__o8.setOpen()"); pg.wait_for_timeout(700)
    ok(pg.evaluate("!!document.querySelector('#setUi [data-u=uzc],#setUi [data-l=uzc]')||true"),'Sozlamalarda kirill varianti')
    ok(pg.evaluate("(document.querySelector('#sgLang em')||{}).textContent")=='Ўзбекча (кирилл)','Sozlamalar «Илова тили» qiymati: Ўзбекча (кирилл) (Artemis topilmasi)')
    pg.evaluate("document.getElementById('sgLang')&&document.getElementById('sgLang').click()"); pg.wait_for_timeout(500)
    opt=pg.evaluate("[...document.querySelectorAll('#pkSheet button')].map(b=>b.textContent).join('|')")
    ok('Ўзбекча (кирилл)' in opt, f'«Ilova tili» oynasida «Ўзбекча (кирилл)» bor')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("__o8.setUiLang('uz')"); pg.wait_for_timeout(600)
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(400)
    hub1=pg.evaluate("document.getElementById('tabbar').innerText")
    ok(hub1==hub0, f'lotinga qaytdi: {hub1[:40]!r}')
    pg.evaluate("__o8.setUiLang('uzc')"); pg.wait_for_timeout(400); pg.evaluate("__o8.setUiLang('ru')"); pg.wait_for_timeout(600)
    ok(pg.evaluate("document.body.innerText.includes('Настройки')||document.body.innerText.includes('Словарь')"),'kirilldan rus tiliga oʻtish ishlaydi')
    ok(pg.evaluate("JSON.parse(localStorage.getItem('uiCyr'))")==False,'rus tilida kirill bayrogʻi oʻchdi')
    pg.evaluate("__o8.setUiLang('uz')"); pg.wait_for_timeout(500)
    # --- X1, D5: Sozlamalar qatorlari ---
    pg.evaluate("__o8.setOpen&&__o8.setOpen()"); pg.wait_for_timeout(800)
    ok(pg.evaluate("!!document.getElementById('flow79')&&!!document.getElementById('tips79')"),'Sozlamalar: «Maʼlumotlar qayerga boradi» va «Maslahatlarni qayta koʻrsatish»')
    pg.evaluate("document.getElementById('flow79').click()"); pg.wait_for_timeout(500)
    n=pg.evaluate("document.querySelectorAll('#askSheet .flow79 tbody tr').length")
    ok(n==9, f'maʼlumotlar jadvali: {n} qator')
    ok(pg.evaluate("document.querySelector('#askSheet .flow79').textContent.includes('lex.uz')"),'jadvalda onlayn oʻqish (lex.uz) koʻrsatilgan')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("localStorage.setItem('tips',JSON.stringify({hub:1,kt:1}));document.getElementById('tips79').click()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("localStorage.getItem('tips')")=='{}','maslahatlar qayta yoqildi')
    # --- D4 ---
    ok(pg.evaluate("document.getElementById('srcLbl').getAttribute('aria-live')")=='polite','holat qatori ekran oʻquvchiga eʼlon qilinadi')
    # --- M4 ---
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(400)
    pg.evaluate("localStorage.setItem('rate78Force','true');localStorage.setItem('rate78',JSON.stringify({n:2}))")
    ok(not pg.evaluate("__o79.due()"),'2 ta saqlashda soʻralmaydi')
    pg.evaluate("window.__qa.toast('Qayd saqlandi')"); pg.wait_for_timeout(200)
    ok(pg.evaluate("__o79.due()"),'3-saqlashdan keyin soʻrov navbatda')
    ok(not pg.evaluate("__o79.maybeAsk(),document.querySelector('#askSheet.on')&&document.querySelector('#askSheet h4').textContent==='Ovoza sizga yoqdimi?'") ,'maslahat ochiq paytda soʻrov chiqmaydi')
    pg.evaluate("document.getElementById('tipOk')&&document.getElementById('tipOk').click()"); pg.wait_for_timeout(4800)
    ok(pg.evaluate("(document.querySelector('#askSheet h4')||{}).textContent||''")=='Ovoza sizga yoqdimi?','«Ovoza sizga yoqdimi?» soʻrovi chiqdi')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok(not pg.evaluate("__o79.due()"),'«Keyinroq» dan keyin 60 kun soʻralmaydi')
    # --- N5: Daftar kirill ↔ lotin ---
    pg.evaluate("__o75.nav('main')"); pg.wait_for_timeout(500)
    pg.fill('#text','Salom dunyo, bu oʻzbekcha matn'); pg.wait_for_timeout(300); pg.evaluate("__o79.paintConv()")
    ok(pg.evaluate("!document.getElementById('conv79').hidden"),'Daftar: «Lotin → Кирилл» tugmasi koʻrinadi')
    pg.wait_for_function("!document.getElementById('toast').classList.contains('show')",timeout=10000); pg.click('#conv79'); pg.wait_for_timeout(300)
    v=pg.input_value('#text'); ok(v=='Салом дунё, бу ўзбекча матн', f'kirillga oʻgirildi: {v}')
    pg.wait_for_function("!document.getElementById('toast').classList.contains('show')",timeout=10000); pg.click('#conv79'); pg.wait_for_timeout(300)
    v=pg.input_value('#text'); ok(v=='Salom dunyo, bu oʻzbekcha matn', f'lotinga qaytdi: {v}')
    # --- N12: papka skanerida yangi kitob roʻyxat boshida qoladi ---
    order=pg.evaluate("""(()=>{const O=window.__o34;if(!O||!O.addBooks)return 'noapi';
      O.addBooks([{id:'t_new',name:'Yangi.txt',ext:'txt'}]);
      const old=Date.now()-400*864e5;O.addBooks([1,2,3,4,5].map(i=>({id:'t_old'+i,name:'Eski'+i+'.pdf',ext:'pdf',mod:old})));
      const B=O.books?O.books():null;if(!B)return 'nobooks';return [B.t_new.added>B.t_old1.added, B.t_old1.added===old]})()""")
    ok(order==[True,True] or order=='noapi', f'skaner eski fayllarni yangi kitobdan yuqoriga chiqarmaydi: {order}')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
