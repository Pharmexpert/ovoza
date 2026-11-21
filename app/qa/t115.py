"""11.13 · ext115: kirish oynasi (#gate) soddalashtirildi — birinchi Google, soʻng email + 6 xonali kod (parolsiz, /auth/email/start + /verify),
oddiy tilda xatolar (notoʻgʻri email, juda koʻp urinish, internet yoʻq, notoʻgʻri kod), «Parol bilan kirish» — eski shakl,
majburiy kirish (Orqaga yopmaydi), uxLegacy — oʻzgartirilmaydi. Ishga tushirish: python3 qa/t115.py"""
import os, sys, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8915')); OUT = os.path.join(ASSETS, '_t115.html')


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT='ovoza', OUT_HTML=OUT), capture_output=True, text=True)
ok(r.returncode == 0, 'ovoza varianti yigʻildi')
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
MOCK = """window.__api=[];setTimeout(()=>{const N=window.Native;N.apiDevice=()=>'dev-qa';
N.api=(id,path,body)=>{let b={};try{b=body?JSON.parse(body):{}}catch(e){}window.__api.push([path,b]);let r={ok:true};const p=path.split('?')[0];
  if(p==='/auth/email/start')r=b.email==='rate@example.com'?{ok:false,err:'rate'}:b.email==='smtp@example.com'?{ok:false,err:'smtp'}:{ok:true};
  else if(p==='/auth/email/verify')r=b.code==='123456'?{ok:true,token:'tok-email',email:b.email}:{ok:false,err:'code'};
  else if(p==='/auth/email/login')r={ok:false,err:'pw'};else if(p==='/profile')r={ok:true,profile:null};
  setTimeout(()=>App.onApi(id,JSON.stringify(r)),30)};
N.googleSignIn=id=>{(window.__calls||[]).push(['googleSignIn',id]);setTimeout(()=>App.onApi(id,JSON.stringify({ok:false,err:'nocred'})),30)};N.googleClient=()=>{}},0);"""
errs = []


def page(b, extra=''):
    pg = b.new_context(viewport={'width': 360, 'height': 760}, is_mobile=True, has_touch=True).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js'))
    pg.add_init_script("localStorage.removeItem('uxLegacy');localStorage.setItem('gateForce','1');localStorage.setItem('onb','1');" + extra); pg.add_init_script(MOCK)
    pg.goto(f'http://127.0.0.1:{PORT}/_t115.html'); pg.wait_for_timeout(1800); return pg


try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        # majburiy kirish — kirish oynasi oʻzi chiqadi
        pg = page(b, "localStorage.removeItem('authOpt');")
        pg.wait_for_timeout(600)
        ok(pg.is_visible('#gate') and pg.is_visible('#gate .p115w'), 'kirish oynasi: parolsiz shakl')
        ok(not pg.is_visible('#gtPw') and not pg.is_visible('#gate .gtseg'), 'parol maydoni va «Kirish | Roʻyxatdan oʻtish» yashirin')
        order = pg.evaluate("(()=>{const g=document.getElementById('onbG'),e=document.getElementById('gt115Em');return !!(g&&e&&(g.compareDocumentPosition(e)&Node.DOCUMENT_POSITION_FOLLOWING))})()")
        ok(pg.is_visible('#onbG') and order, 'Google tugmasi birinchi, email undan keyin')
        small = pg.evaluate("""[...document.querySelectorAll('#gate button')].filter(x=>x.offsetParent&&getComputedStyle(x).visibility!=='hidden').map(x=>{const r=x.getBoundingClientRect();return [x.id||x.textContent.trim().slice(0,18),Math.round(r.width),Math.round(r.height)]}).filter(([i,w,h])=>h<44)""")
        ok(not small, f'tugmalar balandligi yetarli ({small[:4]})')
        # Google: hisob topilmadi — tushunarli
        pg.click('#onbG'); pg.wait_for_timeout(400)
        ge = pg.inner_text('#gt115Err'); ok('email orqali kiring' in ge and 'parol' not in ge, f'Google: hisob yoʻq — «{ge[:60]}»')
        # xatolar
        pg.fill('#gt115Em', 'akmal@example'); pg.click('#gt115Go'); pg.wait_for_timeout(200)
        ok('Email manzili notoʻgʻri — masalan' in pg.inner_text('#gt115Err'), 'notoʻgʻri email: misol bilan')
        pg.fill('#gt115Em', 'rate@example.com'); pg.click('#gt115Go'); pg.wait_for_timeout(400)
        ok('15 daqiqadan soʻng' in pg.inner_text('#gt115Err'), 'juda koʻp urinish: qachon qayta urinish aytiladi')
        pg.fill('#gt115Em', 'smtp@example.com'); pg.click('#gt115Go'); pg.wait_for_timeout(400)
        ok('Google bilan kiring' in pg.inner_text('#gt115Err'), 'kod yuborilmadi: muqobil yoʻl taklif qilinadi')
        pg.evaluate("Native.isOnline=()=>false"); pg.fill('#gt115Em', 'akmal@example.com'); pg.click('#gt115Go'); pg.wait_for_timeout(300)
        ok('Internet yoʻq' in pg.inner_text('#gt115Err'), 'internet yoʻq: aniq aytiladi')
        pg.evaluate("Native.isOnline=()=>true")
        n0 = len(pg.evaluate('__api'))
        pg.click('#gt115Go'); pg.wait_for_timeout(400)
        st = [a for a in pg.evaluate('__api')[n0:] if a[0] == '/auth/email/start']
        ok(st and st[-1][1]['email'] == 'akmal@example.com' and st[-1][1].get('lang') == 'uz' and 'password' not in st[-1][1], 'kod soʻrovi: /auth/email/start {email, lang} — parolsiz')
        ok(pg.is_visible('#gt115Code') and 'akmal@example.com' in pg.inner_text('#gate .p115h'), 'kod qadami: email koʻrsatilgan')
        ok(pg.is_disabled('#gt115Re') and '(' in pg.inner_text('#gt115Re'), 'qayta yuborish 60 s dan keyin')
        pg.fill('#gt115Code', '12'); pg.click('#gt115Go'); pg.wait_for_timeout(200)
        ok('6 xonali kodni' in pg.inner_text('#gt115Err'), 'kod toʻliq emas — tushunarli')
        pg.evaluate("App.back()"); pg.wait_for_timeout(200)
        ok(pg.is_visible('#gate'), 'majburiy: «Orqaga» kirish oynasini yopmaydi')
        pg.fill('#gt115Code', '123456'); pg.wait_for_timeout(700)
        ver = [a for a in pg.evaluate('__api') if a[0] == '/auth/email/verify']
        ok(ver and ver[-1][1] == {'email': 'akmal@example.com', 'code': '123456', 'dev': 'dev-qa'}, '/auth/email/verify {email, code, dev}')
        ok(pg.evaluate("JSON.parse(localStorage.acct||'null')") == {'email': 'akmal@example.com', 'token': 'tok-email'} and pg.evaluate("JSON.parse(localStorage.acctM)") == 'email', 'hisob saqlandi (acct, acctM=email)')
        pg.wait_for_timeout(300); ok(not pg.is_visible('#gate'), 'kirish oynasi yopildi')
        pg.close()
        # «Parol bilan kirish» — eski shakl
        pg = page(b)
        pg.evaluate("__o66.show({force:true})"); pg.wait_for_timeout(400)
        pg.fill('#gt115Em', 'old@example.com'); pg.click('#gtPwd115'); pg.wait_for_timeout(300)
        ok(pg.is_visible('#gtPw') and pg.is_visible('#gate .gtseg') and not pg.is_visible('#gate .p115w') and pg.input_value('#gtEm') == 'old@example.com', '«Parol bilan kirish» — eski shakl, email koʻchirildi')
        pg.close()
        # uxLegacy — oʻzgartirilmaydi
        pg = page(b, "localStorage.setItem('uxLegacy','1');")
        pg.evaluate("__o66.show({force:true})"); pg.wait_for_timeout(400)
        ok(pg.is_visible('#gtPw') and pg.locator('#gate .p115w').count() == 0, 'uxLegacy: eski kirish oynasi (eski sinovlar uchun)')
        pg.close()
        # RU
        pg = page(b, "localStorage.setItem('uiLang',JSON.stringify('ru'));")
        pg.evaluate("__o66.show({force:true})"); pg.wait_for_timeout(400)
        t = pg.inner_text('#gate .p115host')
        ok('Отправить код на email' in t and 'Пароль не нужен' in t and 'Войти с паролем' in t, f'ruscha: «{t[:80]}»')
        pg.close()
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(OUT)
    except Exception: pass
print(('t115: ✓ hammasi joyida' if not fails else 't115: ✗ %d kamchilik' % len(fails)))
print('FAILS:', len(fails))
sys.exit(1 if fails else 0)
