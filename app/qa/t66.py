"""11.8 · ext66 sinovi: kirish ixtiyoriy (Google yoki email + parol). Hisobsiz — kirish ekrani bir marta, «Keyinroq»/«Orqaga» bilan yopiladi va qayta chiqmaydi; Google; roʻyxatdan oʻtish → kod → token;
notoʻgʻri parol; nopw → parol oʻrnatish; parolni tiklash; bloklangan; 401 → hisob olib tashlanadi; internetsiz + hisob bor → ekran yoʻq;
Sozlamalar → Hisob: kirish usuli, «Parolni oʻzgartirish», «Chiqish» → ekran.
Ishga tushirish: python3 ext/build.py && timeout 300 python3 qa/t66.py /tmp"""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); PORT = int(os.environ.get('QA_PORT', '8800'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
# server mock: window.__R[path] — javobni almashtirish mumkin (masalan {ok:false,err:'pw'})
MOCK = r"""(function(){window.__api=[];window.__R={};
const D={'/auth/email/login':b=>b.password==='Parol123'?{ok:true,email:b.email,token:'tok-login'}:{ok:false,err:'pw'},
 '/auth/email/register':b=>({ok:true}),'/auth/email/register/verify':b=>b.code==='123456'?{ok:true,email:b.email,token:'tok-reg'}:{ok:false,err:'code'},
 '/auth/email/reset':b=>({ok:true}),'/auth/email/reset/verify':b=>b.code==='654321'?{ok:true,email:b.email,token:'tok-reset'}:{ok:false,err:'code'},
 '/auth/google':b=>({ok:true,email:'g@example.com',token:'tok-g',name:'Google User'}),'/profile':b=>({ok:true,profile:{name:'Server Name'}})};
Object.assign(window.Native,{apiDevice:()=>'dev-qa',
 googleSignIn(id){__calls.push(['googleSignIn',id]);setTimeout(()=>App.onApi(id,JSON.stringify(window.__G||{ok:true,idToken:'idt',email:'g@example.com',name:'G'})),30)},
 api(id,path,body){const b=JSON.parse(body||'{}');window.__api.push([path,b]);const k=path.split('?')[0];const r=window.__R[k]!==undefined?window.__R[k]:(D[k]?D[k](b):{ok:true});
  setTimeout(()=>App.onApi(id,typeof r==='string'?r:JSON.stringify(r)),30)}});})();"""
def page(ctx, acct=None, pre='', force=True):
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(MOCK)
    init = "localStorage.clear();localStorage.setItem('set97flat','1');localStorage.setItem('authOpt','1');localStorage.setItem('uxLegacy','1');localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');"
    if force: init += "localStorage.setItem('gateForce','1');"
    if acct: init += "localStorage.setItem('acct',%s);" % json.dumps(json.dumps(acct))
    pg.add_init_script("if(!sessionStorage.getItem('i66')){sessionStorage.setItem('i66','1');" + init + "}" + pre)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1600)
    return pg
api = lambda pg, p: [a[1] for a in pg.evaluate('__api') if a[0] == p]
acct = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('acct')||'null')")
err = lambda pg: pg.inner_text('#gtErr') if pg.is_visible('#gtErr') else ''
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 900})
    # ---------- 1. Ekran chiqadi, oʻtkazib boʻlmaydi ----------
    pg = page(ctx)
    ok(pg.is_visible('#gate') and pg.is_visible('#onbG') and pg.is_visible('#gtTabIn') and pg.is_visible('#gtEm') and pg.is_visible('#gtPw'), "hisobsiz: kirish ekrani (Google, Kirish|Roʻyxatdan oʻtish, email, parol)")
    ok(pg.is_visible('#gtTerms') and pg.is_visible('#gtPriv') and pg.is_visible('#gtForgot'), "shartlar, maxfiylik, «Parolni unutdingizmi?»")
    pg.screenshot(path=f'{OUT}/t66_gate.png')
    ok(pg.is_visible('#gtLater'), "«Keyinroq» tugmasi bor")
    pg.click('#gtTerms'); pg.click('#gtPriv'); pg.wait_for_timeout(100)
    urls = [c[1] for c in pg.evaluate("__calls.filter(c=>c[0]==='openUrl')")]
    ok('https://ovoza.cloud/terms' in urls and 'https://ovoza.cloud/privacy' in urls, "shartlar va maxfiylik havolalari")
    # ---------- 2. Kirish: notoʻgʻri parol, nouser, bloklangan, muvaffaqiyat ----------
    pg.fill('#gtEm', 'bad'); pg.fill('#gtPw', 'x'); pg.press('#gtPw', 'Enter'); pg.wait_for_timeout(150)
    ok('Email' in err(pg) and not api(pg, '/auth/email/login'), "notoʻgʻri email — serverga yuborilmaydi")
    pg.fill('#gtEm', 'a@example.com'); pg.fill('#gtPw', 'wrongpass1'); pg.press('#gtPw', 'Enter'); pg.wait_for_timeout(300)
    l = api(pg, '/auth/email/login')
    ok(l and l[-1] == {'email': 'a@example.com', 'password': 'wrongpass1', 'dev': 'dev-qa'}, "/auth/email/login {email,password,dev}")
    ok('Parol notoʻgʻri' in err(pg), "notoʻgʻri parol: «Parol notoʻgʻri»")
    pg.evaluate("__R['/auth/email/login']={ok:false,err:'nouser'}"); pg.click('#gtGo')
    try: pg.wait_for_selector('#gtToReg', timeout=3000)
    except Exception: pass
    ok('topilmadi' in err(pg) and pg.is_visible('#gtToReg'), "nouser: xabar va «Roʻyxatdan oʻtish» taklifi")
    pg.evaluate("__R['/auth/email/login']={ok:false,err:'blocked'}"); pg.click('#gtGo'); pg.wait_for_timeout(300)
    ok('bloklangan' in err(pg), "bloklangan: «Hisobingiz bloklangan — qoʻllab-quvvatlash bilan bogʻlaning»")
    pg.evaluate("__R['/auth/email/login']={ok:false,err:'rate'}"); pg.click('#gtGo'); pg.wait_for_timeout(300)
    ok('Juda koʻp' in err(pg), "rate: koʻp urinish")
    pg.evaluate("__R['/auth/email/login']=undefined"); pg.fill('#gtPw', 'Parol123')
    pg.click('#gtEye'); ok(pg.get_attribute('#gtPw', 'type') == 'text' and pg.input_value('#gtPw') == 'Parol123', "parolni koʻrsatish tugmasi")
    pg.press('#gtPw', 'Enter'); pg.wait_for_timeout(500)
    ok(acct(pg) == {'email': 'a@example.com', 'token': 'tok-login'} and not pg.is_visible('#gate'), "kirildi: acct {email, token}, ekran yopildi")
    ok(any(x.get('op') == 'get' and x.get('token') == 'tok-login' for x in api(pg, '/profile')), "profil serverdan olindi")
    pg.close()
    # ---------- 1b. «Keyinroq» / «Orqaga» — ilova hisobsiz, ekran qayta chiqmaydi ----------
    # alohida kontekst: localStorage (acctLater) 2-boʻlimdagi ochiq sahifaga taʼsir qilmasin
    ctx2 = b.new_context(viewport={'width': 412, 'height': 900})
    p2 = page(ctx2)
    p2.click('#gtLater'); p2.wait_for_timeout(300)
    ok(not p2.is_visible('#gate') and p2.evaluate("!!JSON.parse(localStorage.getItem('acctLater')||'0')"), "«Keyinroq» → ekran yopildi, acctLater saqlandi")
    p2.evaluate("__o20.navTo('hub')"); p2.wait_for_timeout(4800)
    ok(not p2.is_visible('#gate'), "4 s tekshiruvidan keyin ham ekran qayta chiqmadi")
    p2.close()
    p2 = page(ctx2)
    ok(p2.evaluate("App.back()") is True and not p2.is_visible('#gate'), "«Orqaga» ekranni yopadi (Keyinroq kabi)")
    p2.close()
    # ---------- 3. Roʻyxatdan oʻtish → kod → token ----------
    pg = page(ctx)
    pg.click('#gtTabReg'); pg.wait_for_timeout(100)
    ok(pg.get_attribute('#gtTabReg', 'aria-selected') == 'true' and pg.is_visible('#gtStr'), "«Roʻyxatdan oʻtish» tanlandi, parol kuchi koʻrsatkichi")
    pg.fill('#gtEm', 'new@example.com'); pg.fill('#gtPw', 'abc'); pg.wait_for_timeout(50)
    ok('oddiy' in pg.inner_text('#gtStr'), "kuchsiz parol ogohlantirishi")
    pg.click('#gtGo'); pg.wait_for_timeout(200)
    ok('8 belgi' in err(pg) and not api(pg, '/auth/email/register'), "kuchsiz parol — serverga yuborilmaydi")
    pg.evaluate("__R['/auth/email/register']={ok:false,err:'exists'}"); pg.fill('#gtPw', 'Yangi1234'); pg.click('#gtGo'); pg.wait_for_timeout(300)
    ok(pg.get_attribute('#gtTabIn', 'aria-selected') == 'true' and 'hisob bor' in err(pg), "exists → Kirish rejimiga oʻtdi")
    pg.evaluate("__R['/auth/email/register']={ok:false,err:'smtp'}"); pg.click('#gtTabReg'); pg.fill('#gtPw', 'Yangi1234'); pg.click('#gtGo'); pg.wait_for_timeout(300)
    ok('Kod yuborib' in err(pg), "smtp: kod yuborilmadi xabari")
    pg.evaluate("__R['/auth/email/register']=undefined"); pg.click('#gtGo'); pg.wait_for_timeout(400)
    r = api(pg, '/auth/email/register')
    ok(r[-1] == {'email': 'new@example.com', 'password': 'Yangi1234', 'lang': 'uz'}, "/auth/email/register {email,password,lang}")
    ok(pg.is_visible('#gtCode') and pg.is_disabled('#gtResend') and '(' in pg.inner_text('#gtResend'), "kod qadami, «qayta yuborish» 60 s taymer")
    pg.screenshot(path=f'{OUT}/t66_code.png')
    pg.fill('#gtCode', '111111'); pg.wait_for_timeout(400)
    ok('Kod notoʻgʻri' in err(pg), "notoʻgʻri kod xabari (6 raqamda avtomatik yuboriladi)")
    pg.fill('#gtCode', '123456'); pg.wait_for_timeout(500)
    v = api(pg, '/auth/email/register/verify')
    ok(v[-1] == {'email': 'new@example.com', 'password': 'Yangi1234', 'code': '123456', 'dev': 'dev-qa'}, "/auth/email/register/verify {email,password,code,dev}")
    ok(acct(pg) == {'email': 'new@example.com', 'token': 'tok-reg'} and not pg.is_visible('#gate'), "roʻyxatdan oʻtildi — token saqlandi")
    pg.close()
    # ---------- 4. nopw → parol oʻrnatish ----------
    pg = page(ctx)
    pg.evaluate("__R['/auth/email/login']={ok:false,err:'nopw'}"); pg.fill('#gtEm', 'old@example.com'); pg.fill('#gtPw', 'Eski12345'); pg.click('#gtGo'); pg.wait_for_timeout(300)
    ok('parol yoʻq' in err(pg) and pg.is_visible('#gtSetPw'), "nopw: «Parol oʻrnatish» taklifi")
    pg.click('#gtSetPw'); pg.wait_for_timeout(400)
    ok(api(pg, '/auth/email/register')[-1].get('email') == 'old@example.com' and pg.is_visible('#gtCode'), "parol oʻrnatish: register oqimi → kod")
    pg.fill('#gtCode', '123456'); pg.wait_for_timeout(500)
    ok(acct(pg) and acct(pg)['token'] == 'tok-reg', "eski hisobga parol oʻrnatildi")
    pg.close()
    # ---------- 5. Parolni tiklash ----------
    pg = page(ctx)
    pg.fill('#gtEm', 'r@example.com'); pg.click('#gtForgot'); pg.wait_for_timeout(150)
    ok(pg.input_value('#gtEm') == 'r@example.com' and pg.inner_text('#gtGo') == 'Kod yuborish', "tiklash: email saqlandi")
    pg.click('#gtGo'); pg.wait_for_timeout(400)
    ok(api(pg, '/auth/email/reset')[-1] == {'email': 'r@example.com', 'lang': 'uz'} and pg.is_visible('#gtCode') and pg.is_visible('#gtPw'), "/auth/email/reset → kod va yangi parol")
    pg.fill('#gtCode', '654321'); pg.fill('#gtPw', 'short'); pg.click('#gtGo'); pg.wait_for_timeout(200)
    ok('8 belgi' in err(pg), "yangi parol ham tekshiriladi")
    pg.fill('#gtPw', 'Yangi4321'); pg.click('#gtGo'); pg.wait_for_timeout(500)
    ok(api(pg, '/auth/email/reset/verify')[-1] == {'email': 'r@example.com', 'code': '654321', 'password': 'Yangi4321', 'dev': 'dev-qa'} and acct(pg)['token'] == 'tok-reset', "/auth/email/reset/verify → token")
    pg.close()
    # ---------- 6. Google ----------
    pg = page(ctx)
    pg.evaluate("__R['/auth/google']={ok:false,err:'blocked'}"); pg.click('#onbG'); pg.wait_for_timeout(400)
    ok('bloklangan' in err(pg) and not acct(pg), "Google: bloklangan xabari")
    pg.evaluate("__G={ok:false,err:'cancelled'}"); pg.click('#onbG'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#gate'), "Google bekor qilinsa ekran qoladi")
    pg.evaluate("__G=null;__R['/auth/google']=undefined"); pg.click('#onbG'); pg.wait_for_timeout(500)
    ok(acct(pg) == {'email': 'g@example.com', 'token': 'tok-g'} and pg.evaluate("JSON.parse(localStorage.getItem('acctM'))") == 'google' and not pg.is_visible('#gate'), "Google bilan kirildi")
    # ---------- 7. Sozlamalar → Hisob ----------
    pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(500)
    ok('Google' in pg.inner_text('#accSec') and pg.is_visible('#accPw') and pg.is_visible('#accOut') and pg.is_visible('#accDel'), "Hisob: usul (Google), «Parolni oʻzgartirish», «Chiqish», «Hisobni oʻchirish»")
    pg.click('#accPw'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#gate') and pg.input_value('#gtEm') == 'g@example.com' and pg.is_visible('#gtClose'), "«Parolni oʻzgartirish» — joriy email bilan tiklash oqimi")
    pg.click('#gtClose'); pg.wait_for_timeout(200)
    ok(not pg.is_visible('#gate') and acct(pg) is not None, "yopilsa hisob saqlanadi")
    pg.click('#accOut'); pg.wait_for_timeout(600)
    pg.wait_for_timeout(4500)
    ok(acct(pg) is None and not pg.is_visible('#gate'), "«Chiqish» → hisob uzildi, kirish ekrani majburan chiqmaydi")
    pg.close()
    # ---------- 8. 401 / auth → hisob olib tashlanadi ----------
    pg = page(ctx, acct={'email': 'x@example.com', 'token': 'TOK'})
    ok(not pg.is_visible('#gate'), "hisob bor — ekran yoʻq")
    pg.evaluate("__R['/profile']={ok:false,err:'auth'};__o49.api('/profile',{dev:'d',token:'TOK',op:'get'})"); pg.wait_for_timeout(500)
    ok(acct(pg) is not None and not pg.is_visible('#gate') and pg.evaluate("!!JSON.parse(localStorage.getItem('acctStale')||'0')"), "err:'auth' (401) → hisob saqlandi, faqat «qayta ulash» belgisi")
    pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(500)
    ok(pg.is_visible('#accRe'), "Sozlamalar → Hisob: «Qayta ulash» tugmasi")
    pg.evaluate("__R['/profile']=undefined"); pg.click('#accRe'); pg.wait_for_timeout(300); pg.click('#onbG'); pg.wait_for_timeout(600)
    ok(acct(pg) == {'email': 'g@example.com', 'token': 'tok-g'} and not pg.evaluate("localStorage.getItem('acctStale')"), "qayta ulandi — belgi olib tashlandi")
    pg.close()
    pg = page(ctx, acct={'email': 'x@example.com', 'token': 'TOK'})
    pg.evaluate("__R['/profile']={ok:false,err:'blocked'};__o49.api('/profile',{dev:'d',token:'TOK',op:'get'})"); pg.wait_for_timeout(800)
    ok(acct(pg) is None and not pg.is_visible('#gate'), "bloklangan → hisob olib tashlandi, ilova yopilmadi")
    pg.close()
    pg = page(ctx, acct={'email': 'x@example.com', 'token': 'TOK'}, pre="__R['/support']={detail:'Not authenticated'};")
    pg.evaluate("__o49.api('/support',{dev:'d',token:'TOK',op:'list'})"); pg.wait_for_timeout(500)
    ok(acct(pg) is not None, "HTTP 401 {detail} — hisob saqlanadi")
    pg.close()
    # ---------- 9. Internetsiz ----------
    pg = page(ctx, acct={'email': 'x@example.com', 'token': 'TOK'}, pre="Native.isOnline=()=>false;")
    pg.wait_for_timeout(1500)
    ok(not pg.is_visible('#gate') and acct(pg) is not None, "internetsiz + hisob bor — ilova odatdagidek")
    pg.close()
    pg = page(ctx, pre="Native.isOnline=()=>window.__on===true;")
    ok(pg.is_visible('#gtOff') and 'Internetga ulaning' in pg.inner_text('#gtOff'), "internetsiz + hisob yoʻq — doʻstona xabar")
    pg.evaluate("window.__on=true"); pg.click('#gtRetry'); pg.wait_for_timeout(200)
    ok(not pg.is_visible('#gtOff'), "«Qayta urinish» — internet bor boʻlsa xabar yoʻqoladi")
    pg.close()
    # ---------- 10. Onboarding: hisob qadamini oʻtkazib boʻlmaydi ----------
    pg = page(ctx, pre="localStorage.removeItem('onb');localStorage.setItem('onbForce','1');")
    pg.wait_for_timeout(600)
    ok(pg.evaluate("__o50.state()&&__o50.state().step") == 'intro' and not pg.is_visible('#gate'), "onboarding tanishtiruvida ekran chiqmaydi")
    pg.click('#onbSkip'); pg.wait_for_timeout(500)
    ok(pg.evaluate("__o50.state().step") == 'acct' and not pg.is_visible('#gate') and pg.is_visible('#onbLater'), "«Keyinroq» → hisob qadami (11.10: kirish ekrani oʻzi ochilmaydi)")
    pg.click('#onbNext'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#gate'), "«Kirish» → kirish ekrani")
    ok(pg.evaluate("localStorage.getItem('onb')") is None, "onboarding tugallanmadi")
    pg.fill('#gtEm', 'o@example.com'); pg.fill('#gtPw', 'Parol123'); pg.click('#gtGo'); pg.wait_for_timeout(700)
    ok(acct(pg) and not pg.is_visible('#gate') and pg.is_visible('#onbName') and pg.is_visible('#onbYear'), "kirgach: ism va tugʻilgan yil (13 yosh qoidasi uchun)")
    pg.fill('#onbName', 'Ali'); pg.click('#onbNext'); pg.wait_for_timeout(300)
    ok(pg.evaluate("__o50.state().step") == 'purpose' and pg.evaluate("__o50.state().name") == 'Ali', "onboarding keyingi qadamga oʻtdi (11.8: til tanishtiruvda tanlanadi)")
    pg.close()
    pg = page(ctx, pre="localStorage.removeItem('onb');localStorage.setItem('onbForce','1');")
    pg.wait_for_timeout(600); pg.click('#onbSkip'); pg.wait_for_timeout(500)
    pg.click('#onbNext'); pg.wait_for_timeout(400); pg.click('#gtLater'); pg.wait_for_timeout(400)
    ok(pg.evaluate("__o50.state().step") == 'purpose' and not pg.is_visible('#gate'), "onboarding: «Keyinroq» → hisobsiz keyingi qadam")
    pg.close()
    # ---------- 11. RU ----------
    pg = page(ctx, pre="localStorage.setItem('uiLang',JSON.stringify('ru'));")
    t = pg.inner_text('#gate')
    ok('Позже' in t and 'Продолжить с Google' in t and 'Войти' in t and 'Регистрация' in t and 'Забыли пароль?' in t, "RU tarjima")
    pg.close()
    b.close()
ok(not errs, "JS xatolari yoʻq" + ('' if not errs else ': ' + '; '.join(errs[:3])))
print('t66:', 'OK' if not fails else f'{len(fails)} FAIL'); print("FAILS:", len(fails)); srv.shutdown(); sys.exit(1 if fails else 0)
