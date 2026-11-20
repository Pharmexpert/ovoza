"""v10.0 ext50/ext53: onboarding, hisob (email/Google), ru daraja testi, individual dastur, rejimlar, hub «Davom ettirish», RU/EN tarjima boʻshligi."""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
PORT = int(os.environ.get('QA_PORT', '8793')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/shots_onb'
os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
# Server/Google mock (qa/mock_native.js ga tegmasdan): N.api → App.onApi, N.googleSignIn → App.onApi
MOCK = """localStorage.setItem('onbForce','1');window.__api=[];
setTimeout(()=>{const N=window.Native;N.apiDevice=()=>'dev-qa';N.appChannel=()=>'side';N.appCode=()=>100;N.appMode=m=>{(window.__calls||[]).push(['appMode',m])};
N.api=(id,path,body)=>{let b={};try{b=body?JSON.parse(body):{}}catch(e){}window.__api.push([path,b]);let r={ok:true};const p=path.split('?')[0];
  if(p==='/auth/email/start'||p==='/auth/email/register')r={ok:true};else if(p==='/auth/email/verify'||p==='/auth/email/register/verify')r=b.code==='123456'?{ok:true,token:'tok-email',email:b.email}:{ok:false,err:'code'};
  else if(p==='/auth/google')r={ok:true,token:'tok-g',email:'g@example.com',name:'Google User',picture:'',new:true};
  else if(p==='/profile')r=b.op==='get'?{ok:true,profile:window.__srvProfile||null}:{ok:true,updated:1};
  else if(p==='/config')r={ok:true,googleClientId:'cid',help:{hub:'https://ovoza.cloud/help/hub.gif',kt:'https://ovoza.cloud/help/kt.mp4',pf:'https://ovoza.cloud/help/pf'},onboarding:{}};
  else if(p==='/ping')r={ok:true};else if(p.startsWith('/update'))r={ok:true,update:false};
  setTimeout(()=>App.onApi(id,JSON.stringify(r)),30)};
N.googleSignIn=id=>{(window.__calls||[]).push(['googleSignIn',id]);setTimeout(()=>App.onApi(id,JSON.stringify({ok:true,idToken:'idt',email:'g@example.com',name:'Google User',picture:''})),30)};N.googleClient=()=>{}},0);"""
CHK = """sel=>{const W=/^(PDF|EPUB|UZ|RU|EN|A1|A2|B1|B2|C1|C2|XP|IELTS|Ovoza|Google|Email|G|OK)$/;const out=[];
  document.querySelectorAll(sel).forEach(root=>{const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);while(tw.nextNode()){const n=tw.currentNode,t=n.nodeValue.trim();if(!t)continue;
  const el=n.parentElement;if(!el||el.closest('.noi18n,input,textarea,option')||!el.offsetParent&&!el.closest('.pksh'))continue;
  if(/[ʻ‘]|\\b(va|bilan|uchun|kitob|oʻqish|qoʻshish|tanlash|matn|yoʻq|boʻsh|saqlash|ochish|daraja|maqsad|hafta|kun|soʻz|daq|keyin|oldin|rejim)\\b/i.test(t)&&!W.test(t))out.push(t.slice(0,70))}});return out}"""
def newpage(b, extra=''):
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, device_scale_factor=2, is_mobile=True, has_touch=True)  # har safar yangi localStorage
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(MOCK)
    if extra: pg.add_init_script(extra)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1800); return pg
def run_lt(pg, correct=True):
    """ru/uz daraja testi: toʻgʻri (yoki notoʻgʻri) javob berib oxirigacha."""
    n = 0
    while n < 20:
        st = pg.evaluate("(()=>{const s=__o50.state(),t=__o50.lt();return {view:s&&s.view,a:t&&t.cur?t.cur.a:null,n:t?t.n:0}})()")
        if st['view'] != 'lt': break
        i = st['a'] if correct else (st['a'] + 1) % 4
        pg.click(f'#ltO button[data-i="{i}"]'); pg.wait_for_timeout(120); pg.click('#ltNext'); pg.wait_for_timeout(150); n += 1
    return pg.evaluate("(()=>{const s=__o50.state();return {view:s.view,levels:s.levels}})()"), n
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = newpage(b)
    # 1) birinchi ochilish → onboarding
    ok(pg.is_visible('#onb') and pg.evaluate("document.querySelectorAll('#onb .onbS').length") == 0 and pg.evaluate("document.querySelectorAll('#onb .w97f li').length") == 3, '11.10: birinchi ochilishda bitta tanishuv ekrani (slaydlarsiz, 3 imkoniyat)')
    ok(not pg.is_visible('#tabbar'), 'onboarding paytida tabbar yashirin')
    ok(pg.evaluate('document.documentElement.scrollWidth') <= 360, '360px: gorizontal toʻlib chiqish yoʻq')
    pg.screenshot(path=f'{OUT}/01_intro.png')
    ok(pg.inner_text('#onbNext').strip() == 'Boshlash', '11.8: «Boshlash» birinchi slayddayoq (tanishtiruv ixtiyoriy)')
    pg.click('.onbLang [data-l="ru"]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.documentElement.lang") == 'ru' and 'Начать' in pg.inner_text('#onbFoot'), 'til tanishtiruvda tanlanadi — ekran darhol ruscha')
    pg.click('.onbLang [data-l="uz"]'); pg.wait_for_timeout(300)
    ok(pg.inner_text('#onbNext').strip() == 'Boshlash' and pg.locator('#onbMore').count() == 0, '11.10: faqat «Boshlash» tugmasi')
    pg.click('#onbNext'); pg.wait_for_timeout(350)
    ok(pg.evaluate("__o50.state().step") == 'acct' and not pg.is_visible('#gate') and 'Hisobsiz' in pg.inner_text('#onbLater'), '11.10: hisob qadami — kirish oynasi oʻzi ochilmaydi, «Hisobsiz davom etish» bor')
    pg.click('#onbNext'); pg.wait_for_timeout(350)
    ok(pg.is_visible('#gate') and pg.is_visible('#onbG') and pg.is_visible('#gtEm') and pg.is_visible('#gtLater'), '«Kirish» → kirish ekrani (Google, email + parol, yuqorida «Keyinroq»)')
    pg.screenshot(path=f'{OUT}/02_acct.png')
    # 2) email + parol bilan roʻyxatdan oʻtish (10.1.6: hisob majburiy, kod faqat tasdiqlash uchun)
    pg.click('#gtTabReg'); pg.wait_for_timeout(100); pg.fill('#gtEm', 'akmal@example.com'); pg.fill('#gtPw', 'Parol1234')
    pg.screenshot(path=f'{OUT}/03_email.png'); pg.click('#gtGo'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#gtCode') and any(a[0] == '/auth/email/register' and a[1].get('email') == 'akmal@example.com' and a[1].get('password') == 'Parol1234' for a in pg.evaluate('__api')), 'kod yuborildi: /auth/email/register {email,password,lang}')
    pg.fill('#gtCode', '111111'); pg.wait_for_timeout(400); ok(pg.is_visible('#gtCode'), 'notoʻgʻri kod rad etildi')
    pg.fill('#gtCode', '123456'); pg.wait_for_timeout(700)
    ok(pg.evaluate("JSON.parse(localStorage.acct||'null')") == {'email': 'akmal@example.com', 'token': 'tok-email'}, 'acct saqlandi (email+token)')
    pg.fill('#onbName', 'Akmal Zaynidinov'); pg.click('#onbGen [data-g="m"]'); pg.select_option('#onbYear', '1985'); pg.click('#onbNext'); pg.wait_for_timeout(250)
    ok(pg.evaluate("__o50.state().step") == 'purpose', 'hisob ulangach ism/jins/yil kiritildi; til tanishtiruvda tanlangani uchun darhol maqsad qadami')
    # 4) maqsadlar
    ok(pg.evaluate("document.querySelectorAll('#onbPu .onbOpt').length") == 13, '13 ta maqsad kartasi')
    pg.click('#onbNext'); pg.wait_for_timeout(200); ok(pg.evaluate("__o50.state().step") == 'purpose', 'maqsadsiz oʻtib boʻlmaydi')
    for k in ['ru', 'dict', 'read', 'notes']: pg.click(f'#onbPu [data-p="{k}"]')
    pg.screenshot(path=f'{OUT}/04_purpose.png'); pg.click('#onbNext'); pg.wait_for_timeout(250)
    # 5) rus tili daraja testi
    ok(pg.evaluate("__o50.state().step") == 'level' and 'Rus tili' in pg.inner_text('#onbBody'), 'daraja qadami: Rus tili')
    pg.click('#onbLt'); pg.wait_for_timeout(300)
    ok(pg.evaluate("__o50.lt().lang") == 'ru' and pg.evaluate("__o50.lt().d.q.length") == 36 and pg.evaluate("__o50.lt().li") == 1, 'leveltest_ru.json yuklandi (36 savol), A2 dan boshlanadi')
    ok(pg.evaluate("document.querySelectorAll('#ltO button').length") == 4, '4 variant')
    pg.screenshot(path=f'{OUT}/05_lt.png')
    pg.click('#ltO button[data-i="%d"]' % ((pg.evaluate("__o50.lt().cur.a") + 1) % 4)); pg.wait_for_timeout(150)
    ok(pg.is_visible('.ltE.bad') and pg.evaluate("document.querySelectorAll('#ltO button.ok').length") == 1, 'xato javob: izoh va toʻgʻri variant koʻrsatildi')
    pg.click('#ltNext'); pg.wait_for_timeout(150)
    res, n = run_lt(pg, True)
    ok(res['view'] == 'ltres' and 12 <= pg.evaluate("__o50.lt().n") <= 14, f'test {pg.evaluate("__o50.lt().n")} savolda tugadi (12–14)')
    ok(res['levels'].get('ru') in ('C1', 'C2'), 'hamma toʻgʻri → yuqori daraja: ' + str(res['levels']))
    ok(pg.evaluate("JSON.parse(localStorage.placement_ru).level") == res['levels']['ru'], 'placement_ru saqlandi')
    pg.screenshot(path=f'{OUT}/06_ltres.png'); pg.click('#onbNext'); pg.wait_for_timeout(250)
    # 6) maqsad
    ok(pg.evaluate("__o50.state().step") == 'done' and pg.locator('#gLv').count() == 0, '11.10: «Maqsad» soʻrovnomasi soʻralmaydi (keyingi daraja, 3 oy, kuniga 20 daqiqa)')
    # 7) rejim — 11.8: birinchi ishga tushishda oʻtkaziladi (Sozlamalarda tanlanadi); sinov uchun «Oddiy» belgilanadi
    pg.evaluate("Object.assign(__o50.state(),{mode:'simple',modeTouched:true})")
    # 8) yakun — individual dastur
    ok(pg.evaluate("__o50.state().step") == 'done' and pg.is_visible('.onbCard.plan'), 'yakun: individual dastur kartasi')
    pl = pg.evaluate("__o50.state().plan")
    ok(pl['lang'] == 'ru' and pl['to'] == 'C2' and pl['min'] == 20 and pl['daily'] >= 5 and len(pl['weeks']) == 13 and sum(pl['shares'].values()) in (99, 100, 101), f"dastur: {pl['from']}→{pl['to']}, kuniga {pl['daily']} soʻz, {len(pl['weeks'])} hafta, ulushlar {pl['shares']}")
    pg.screenshot(path=f'{OUT}/08_done.png'); pg.click('#onbFin'); pg.wait_for_timeout(700)
    ok(not pg.is_visible('#onb') and pg.is_visible('#hub') and pg.is_visible('#tabbar'), 'onboarding yopildi, bosh menyu va tabbar')
    L = pg.evaluate("({onb:JSON.parse(localStorage.onb),prof:JSON.parse(localStorage.profile),iplan:JSON.parse(localStorage.iplan),levels:JSON.parse(localStorage.levels),goals:JSON.parse(localStorage.goals)})")
    ok(L['onb'].get('done') and not L['onb'].get('skipped'), 'LS onb.done')
    ok(L['prof']['name'] == 'Akmal Zaynidinov' and L['prof']['gender'] == 'm' and L['prof']['birthYear'] == 1985 and L['prof']['purposes'] == ['ru', 'dict', 'read', 'notes'] and L['prof']['goal']['lang'] == 'ru' and L['prof']['mode'] == 'simple', 'profile: ism, jins, yil, maqsadlar, goal, mode')
    ok(L['levels'].get('ru') == res['levels']['ru'] and L['iplan']['lang'] == 'ru' and L['goals']['min'] == 20, 'levels, iplan, goals.min saqlandi')
    sent = [a for a in pg.evaluate('__api') if a[0] == '/profile' and a[1].get('op') == 'set']
    ok(sent and sent[-1][1]['token'] == 'tok-email' and sent[-1][1]['profile']['name'] == 'Akmal Zaynidinov' and sent[-1][1]['profile']['levels'].get('ru'), 'profil serverga yuborildi: /profile {dev,token,op:set,profile}')
    ok(pg.is_visible('#tipC') and 'Bosh menyu' in pg.inner_text('#tipC'), 'hub uchun «?» koʻrsatma chiqdi'); pg.screenshot(path=f'{OUT}/09_hub.png')
    pg.click('#tipOk'); pg.wait_for_timeout(200); ok(not pg.is_visible('#tipC') and pg.evaluate("JSON.parse(localStorage.tips).hub") , 'koʻrsatma yopildi, tips.hub belgilandi')
    # hub ustuvorligi
    bigs = pg.eval_on_selector_all('.hbig button span', 'e=>e.map(x=>x.textContent)')
    ok(bigs[:3] == ['Gapirib yozish', 'Oʻqib berish', 'Oʻrganish'], f'11.8: Ovoza bosh ekrani — uchta katta tugma: {bigs}')
    ok(pg.is_visible('#hubMore') and not pg.is_visible('#hubTiles'), 'oddiy rejim: plitkalar «Yana ▾» ostida yigʻilgan')
    pg.click('#hubMore'); pg.wait_for_timeout(200); ok(pg.is_visible('#hubTiles') and pg.evaluate("JSON.parse(localStorage.hubMore)") is True, '«Yana» ochildi (LS hubMore)')
    ok(pg.eval_on_selector('#hubTiles .tile:first-child span:not(.hti)', 'e=>e.textContent') == '📅 Mening dasturim', 'HUB boshida «📅 Mening dasturim»')
    pg.click('#hubTiles .tile:first-child'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#iplan') and pg.evaluate("document.querySelectorAll('#iplan .iplw').length") == 13 and pg.evaluate("document.querySelectorAll('#iplan .iplw.cur').length") == 1, 'dastur sahifasi: 13 haftalik yoʻl xaritasi, joriy hafta')
    ok(pg.evaluate("document.querySelectorAll('#iplan .ipl li').length") >= 4 and 'Qaydlar' in pg.inner_text('#iplan .ipl'), 'bugungi vazifalar (ru: kutubxona, diktovka, lugʻat, talaffuz + qaydlar)')
    pg.screenshot(path=f'{OUT}/10_iplan.png'); pg.click('#iplRe2'); pg.wait_for_timeout(300); ok('qayta hisoblandi' in pg.inner_text('#toast'), 'dasturni qayta hisoblash')
    pg.click('#iplan .ipl li:first-child button'); pg.wait_for_timeout(400); ok(not pg.is_visible('#iplan') and pg.is_visible('#kt'), 'vazifa → Kutubxona ochildi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # sozlamalar: rejim
    pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(300)
    ok(pg.is_visible('#modeSec') and pg.evaluate("document.querySelector('#modeCh [aria-pressed=\"true\"]').dataset.m") == 'simple' and pg.is_visible('#setOnb') and pg.is_visible('#setPlan'), 'Sozlamalar: Rejim qatori, Onboardingni qayta koʻrish, Mening dasturim')
    pg.click('#modeCh [data-m="elder"]'); pg.wait_for_timeout(200)
    ok(pg.evaluate("document.documentElement.dataset.mode") == 'elder' and abs(pg.evaluate("parseFloat(getComputedStyle(document.getElementById('set')).fontSize)/parseFloat(getComputedStyle(document.body).fontSize)") - 1.3) < 0.02 and ['appMode', 'elder'] in pg.evaluate('__calls'), 'keksalar rejimi: shrift ×1.3, N.appMode(elder)')
    pg.evaluate("window.__calls.length=0"); pg.click('#setOnb'); pg.wait_for_timeout(300)
    ok(any(c[0] == 'speakNow' and 'qayta' in c[1] for c in pg.evaluate('__calls')), 'keksalar: tugma bosilganda ovozli aytildi')
    ok(pg.is_visible('#onb') and pg.evaluate("__o50.state().rerun") is True, 'Sozlamalardan onboarding qayta ochildi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200); ok(not pg.is_visible('#onb'), 'qayta koʻrishda orqaga → yopildi')
    pg.evaluate("__o53.apply('kids')"); pg.wait_for_timeout(100); pg.evaluate("__o20.navTo('pf')"); pg.wait_for_timeout(500)
    ok(pg.evaluate("document.documentElement.dataset.mode") == 'kids' and '⭐' in pg.inner_text('#pfBody'), 'bolalar rejimi: XP → ⭐')
    ok(pg.is_visible('#pfBody .pfpl') and 'Rus tili' in pg.inner_text('#pfBody .pfpl') and pg.is_visible('#pfMode') and pg.is_visible('#pfGuide'), 'Profil: «Mening dasturim» kartasi, Rejim va Qoʻllanma qatorlari')
    ok(pg.eval_on_selector('#pfBody .pfws .pfw:first-child', 'e=>e.dataset.w') == 'kt', 'Profil tugmalari maqsadga qarab tartiblandi (kt birinchi)')
    pg.screenshot(path=f'{OUT}/11_pf.png'); pg.evaluate("__o53.apply('pro')")
    pg.click('#pfGuide'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#help') and pg.evaluate("document.querySelectorAll('#help .helpS').length") == 7, 'Qoʻllanma: 7 ekran')
    pg.wait_for_timeout(300); ok(pg.evaluate("document.querySelectorAll('#help img.helpM').length") == 1 and pg.evaluate("document.querySelectorAll('#help video.helpM').length") == 1 and pg.evaluate("document.querySelectorAll('#help .helpV').length") == 1, 'config.help: gif → img, mp4 → video, boshqa → havola')
    pg.screenshot(path=f'{OUT}/12_help.png'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200); ok(not pg.is_visible('#help'), 'orqaga: qoʻllanma yopildi')
    # «Davom ettirish» (oxirgi dars)
    pg.evaluate("localStorage.setItem('lastKs',JSON.stringify({L:'A1',n:1,c:'a',ts:Date.now()}));__o20.navTo('hub')"); pg.wait_for_timeout(400)
    ok(pg.is_visible('#hubCont') and 'Davom ettirish' in pg.inner_text('#hubCont') and pg.is_visible('#hubMore') and 'Barchasi' in pg.inner_text('#hubMore') or pg.is_visible('#hubTiles'), '11.8: «Davom ettirish» kartasi, qolgan boʻlimlar «Barchasi» ostida')
    pg.screenshot(path=f'{OUT}/13_hub_pro.png')
    # qayta ochilishda onboarding chiqmaydi
    pg.reload(); pg.wait_for_timeout(1800); ok(not pg.is_visible('#onb') and pg.evaluate("document.documentElement.dataset.mode") == 'pro', 'qayta ochilishda onboarding yoʻq, rejim saqlangan')
    pg.close()
    # Google + ingliz daraja testi (plStart) + «Keyinroq»
    pg = newpage(b, "window.__srvProfile={name:'Server Name',purposes:['en','ielts'],levels:{},mode:'pro'}")
    pg.click('#onbNext'); pg.wait_for_timeout(300); pg.click('#onbNext'); pg.wait_for_timeout(300); pg.click('#onbG'); pg.wait_for_timeout(700)
    ok(any(c[0] == 'googleSignIn' for c in pg.evaluate('__calls')) and pg.evaluate("JSON.parse(localStorage.acct)") == {'email': 'g@example.com', 'token': 'tok-g'}, 'Google: N.googleSignIn → /auth/google → acct')
    pg.click('#onbNext'); pg.wait_for_timeout(250)
    st = pg.evaluate("__o50.state()"); ok(st['step'] == 'purpose' and st['name'] == 'Google User' and st['purposes'] == ['en', 'ielts'], 'serverdagi profil oldindan toʻldirildi (/profile op:get)')
    pg.click('#onbNext'); pg.wait_for_timeout(250)
    ok(pg.evaluate("__o50.state().step") == 'level' and 'Ingliz tili' in pg.inner_text('#onbBody'), 'ingliz tili daraja qadami')
    pg.click('#onbLt'); pg.wait_for_timeout(400); ok(pg.is_visible('#pl') and not pg.is_visible('#onb'), 'plStart(): mavjud ingliz testi ochildi, onboarding yashirin')
    for i in range(32):
        if pg.is_visible('#plApply'): break
        pg.click('#plSkip'); pg.wait_for_timeout(60)
    ok(pg.is_visible('#plApply'), 'ingliz testi yakunlandi'); pg.click('#plApply'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#onb') and pg.evaluate("__o50.state().levels.en") == pg.evaluate("JSON.parse(localStorage.placement).level") and pg.evaluate("__o50.state().step") == 'done' and pg.is_visible('.onbCard.plan'), 'pl yopilgach onboardingga qaytildi, levels.en = placement.level; 11.10: darhol tayyor reja')
    pg.click('#onbFin'); pg.wait_for_timeout(700)
    ok(not pg.is_visible('#onb') and not pg.evaluate("JSON.parse(localStorage.onb).skipped") and pg.evaluate("JSON.parse(localStorage.profile).purposes") == ['en', 'ielts'], 'yakun: tanlangan maqsadlar saqlandi')
    pg.close()
    # «Keyinroq» (yuqoridagi havola): maqsad qadamida oʻtkazib yuborish
    pg = newpage(b)
    pg.click('#onbNext'); pg.wait_for_timeout(300); pg.click('#onbLater'); pg.wait_for_timeout(400)
    ok(pg.evaluate("__o50.state().step") == 'purpose', '«Hisobsiz davom etish» → maqsad qadami')
    pg.click('#onbPu [data-p="en"]'); pg.click('#onbSkip'); pg.wait_for_timeout(300); pg.click('#askOk'); pg.wait_for_timeout(600)
    ok(not pg.is_visible('#onb') and pg.evaluate("JSON.parse(localStorage.onb).skipped") is True and pg.evaluate("JSON.parse(localStorage.profile).purposes") == ['en'], '«Keyinroq»: onb.skipped, tanlangan maqsadlar saqlandi')
    pg.close()
    # ru darajada xato javoblar → past daraja; uz test ham yuklanadi
    pg = newpage(b, "localStorage.setItem('onb',JSON.stringify({done:1,v:1}));localStorage.setItem('acct',JSON.stringify({email:'t@example.com',token:'TOK'}))")
    ok(not pg.is_visible('#onb'), 'onb bor → onboarding chiqmaydi')
    pg.evaluate("__o50.start({from:'purpose'})"); pg.wait_for_timeout(200); pg.click('#onbPu [data-p="uz"]'); pg.click('#onbNext'); pg.wait_for_timeout(200); pg.click('#onbLt'); pg.wait_for_timeout(200)
    ok(pg.evaluate("__o50.lt().lang") == 'uz' and pg.evaluate("__o50.lt().d.q.length") == 36, 'leveltest_uz.json: 36 savol')
    res, n = run_lt(pg, False); ok(res['view'] == 'ltres' and res['levels'].get('uz') == 'A1', f'hamma xato → A1 ({n} savol)')
    pg.close()
    # RU/EN: tarjima qilinmagan satrlar
    for Lg in ['ru', 'en']:
        pg = newpage(b, "localStorage.setItem('uiLang',JSON.stringify('%s'))" % Lg)
        bad = set(); bad.update(pg.evaluate(CHK, '#onb'))
        pg.click('#onbNext'); pg.wait_for_timeout(250); bad.update(pg.evaluate(CHK, '#onb'))
        pg.click('#onbNext'); pg.wait_for_timeout(250)
        pg.wait_for_timeout(150); bad.update(pg.evaluate(CHK, '#gate')); pg.click('#gtTabReg'); pg.fill('#gtEm', 'x@y.zz'); pg.fill('#gtPw', 'Parol1234'); bad.update(pg.evaluate(CHK, '#gate'))
        pg.click('#gtGo'); pg.wait_for_timeout(400); bad.update(pg.evaluate(CHK, '#gate'))
        pg.fill('#gtCode', '123456'); pg.wait_for_timeout(600); bad.update(pg.evaluate(CHK, '#onb'))
        pg.click('#onbNext'); pg.wait_for_timeout(200); bad.update(pg.evaluate(CHK, '#onb'))
        for k in ['ru', 'notes', 'ielts']: pg.click(f'#onbPu [data-p="{k}"]')
        pg.click('#onbNext'); pg.wait_for_timeout(150); bad.update(pg.evaluate(CHK, '#onb'))
        pg.click('#onbLt'); pg.wait_for_timeout(200); bad.update(pg.evaluate(CHK, '#onb')); run_lt(pg, True); bad.update(pg.evaluate(CHK, '#onb'))
        pg.click('#onbNext'); pg.wait_for_timeout(200); bad.update(pg.evaluate(CHK, '#onb')); pg.screenshot(path=f'{OUT}/14_{Lg}_done.png')
        pg.click('#onbFin'); pg.wait_for_timeout(600); bad.update(pg.evaluate(CHK, '#hubTop,#hubSum')); bad.update(pg.evaluate(CHK, '#tipC'))
        pg.evaluate("__o50.planOpen()"); pg.wait_for_timeout(300); bad.update(pg.evaluate(CHK, '#iplan')); pg.evaluate("document.getElementById('iplBack').click()")
        pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(300); bad.update(pg.evaluate(CHK, '#modeSec')); pg.evaluate("document.getElementById('setBack').click()")
        pg.evaluate("__o20.navTo('pf')"); pg.wait_for_timeout(400); bad.update(pg.evaluate(CHK, '#pfBody .pfpl,#pfMode,#pfGuide'))
        pg.evaluate("__o50.helpOpen()"); pg.wait_for_timeout(300); bad.update(pg.evaluate(CHK, '#help'))
        ok(not bad, f'{Lg}: tarjima qilinmagan satrlar yoʻq' + ('' if not bad else ': ' + ' | '.join(sorted(bad))[:900]))
        pg.close()
    b.close()
srv.shutdown()
print('pageerrors:', len(errs)); [print('  ', e[:300]) for e in errs[:15]]
print('FAILS:', len(fails)); [print('  ', f) for f in fails]
sys.exit(1 if fails or errs else 0)
