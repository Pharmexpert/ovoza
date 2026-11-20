"""10.1.5 · ext65 sinovi: 🔔 Bildirishnomalar markazi (Bosh menyuda, Profilda emas; /notices; oʻqilmaganlar soni; qadalganlari tepada;
koʻrilgach N.noticesSeen; «Muhim» bir marta oyna; notices:<id> dan ochish) va Sozlamalarning yagona tartibi (guruhlar ketma-ketligi,
takrorlanmaslik, bildirishnoma almashtirgichi → N.noticesConfig, telefon ruxsati, anonim statistika).
Ishga tushirish: python3 ext/build.py && timeout 300 python3 qa/t65.py /tmp"""
import os, sys, json, threading, http.server, socketserver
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
# /notices va /ping uchun server mock: 4 ta xabar (alert, qadalgan news, tip, update); murojaatga javob — window.__sup
MOCK = r"""(function(){const now=Math.floor(Date.now()/1000);window.__api=[];window.__ch='play';window.__code=143;
window.__NT=[{id:7,at:now-7200,kind:'alert',pinned:false,push:true,url:'https://ovoza.cloud/x',title:{uz:'Server ishlari',ru:'Технические работы',en:'Maintenance'},body:{uz:'Onlayn ovoz 1 soat ishlamaydi.',ru:'Онлайн-голос недоступен 1 час.',en:'Online voice unavailable for 1 hour.'}},
 {id:6,at:now-86400*2,kind:'news',pinned:true,push:false,url:'',title:{uz:'Yangi markaz',ru:'Новый центр',en:'New centre'},body:{uz:'Barcha xabarlar bir joyda.',ru:'Все сообщения в одном месте.',en:'All messages in one place.'}},
 {id:5,at:now-3600*5,kind:'tip',pinned:false,push:false,url:'',title:{uz:'Maslahat',ru:'Совет',en:'Tip'},body:{uz:'Kitobni tinglang.',ru:'Слушайте книги.',en:'Listen to books.'}},
 {id:3,at:now-86400*3,kind:'update',pinned:false,push:false,url:'',title:{uz:'Yangi versiya',ru:'Новая версия',en:'New version'},body:{uz:'Tuzatishlar.',ru:'Исправления.',en:'Fixes.'}}];
window.__sup=window.__sup==null?0:window.__sup;
Object.assign(window.Native,{apiDevice:()=>'dev-test',proState:()=>JSON.stringify({on:false}),proConfig:()=>'{"paywall":true}',
 api(id,path,body){window.__api.push([path,body]);let r={ok:true};
  if(path.indexOf('/notices')===0){const it=window.__NT;r={ok:true,items:it,max:Math.max(0,...it.map(i=>i.id)),new:it.length}}
  else if(path.indexOf('/ping')===0)r={ok:true,support_unread:window.__sup};
  else if(path==='/support')r={ok:true,tickets:[]};
  setTimeout(()=>App.onApi(id,JSON.stringify(r)),20)}});})();"""
def page(ctx, pre='', popped=True, start=''):
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(MOCK)
    init = "localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));" + ("if(!localStorage.getItem('ntcPop'))localStorage.setItem('ntcPop','[7]');" if popped else '') + pre
    if start: init += "Native.startScreen=(()=>{let s=%s;return ()=>{const r=s;s='';return r}})();" % json.dumps(start)
    pg.add_init_script(init)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{document.querySelectorAll('#nwM,.qlpin').forEach(x=>x.remove());__o20.navTo('hub');try{__o50.tipClose()}catch(e){}}"); pg.wait_for_timeout(300)
    return pg
calls = lambda pg, n: pg.evaluate("n=>__calls.filter(c=>c[0]===n).map(c=>c.slice(1))", n)
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 900})
    # ---------- 1. 🔔 tugmasi va son ----------
    pg = page(ctx)
    ok(pg.is_visible('#hubNtc'), "🔔 Bosh menyu sarlavhasida")
    ok(pg.evaluate("document.querySelector('#hub .top #hubNtc').nextElementSibling.id") == 'hubSet', "🔔 sozlamalar tugmasidan oldin")
    pg.evaluate("__o20.navTo('pf')"); pg.wait_for_timeout(500)
    ok(pg.locator('#pf .ntcBell, #pfBell').count() == 0, "Profil sarlavhasida 🔔 yoʻq")
    ok(pg.locator('#pfBody [data-q="rem"], #pfBody [data-q="priv"]').count() == 0 and pg.locator('#pfAllSet').count() == 1, "Profilda bildirishnoma/eslatma boshqaruvi yoʻq, «Barcha sozlamalar» bor")
    ok(pg.locator('#pfGuide').count() == 1 and pg.locator('#pfBody [data-q="help"]').count() == 1 and pg.locator('#pfMode').count() == 1, "Profil: Qoʻllanma, Yordam, Rejim saqlangan")
    ok(pg.locator('#pfSes').count() == 1 and pg.locator('#pfLb').count() == 1, "Profil: Sessiyalar va Liderbord (Sozlamalardan koʻchirildi)")
    pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(5200)
    q = [a[0] for a in pg.evaluate('window.__api') if a[0].startswith('/notices')]
    ok(len(q) >= 1 and 'since=0' in q[0] and 'lang=uz' in q[0] and 'ch=play' in q[0] and 'code=143' in q[0], "ishga tushgach /notices soʻraldi: " + (q[0] if q else '—'))
    ok(pg.evaluate("document.querySelector('#hubNtc .ntcB').hidden") is False and pg.inner_text('#hubNtc .ntcB') == '4', "🔔 belgisida 4 ta yangi")
    ok('4' in (pg.get_attribute('#hubNtc', 'aria-label') or ''), "aria-label da son bor")
    ok(any(c and c[0] == 'uz' for c in calls(pg, 'noticesConfig')), "N.noticesConfig('uz', true) chaqirildi")
    pg.click('#tabbar button[data-t="qd"]'); pg.wait_for_timeout(600)
    ok(pg.locator('#qdNtc').count() == 1 and pg.inner_text('#qdNtc .ntcB') == '4', "Qaydlar sarlavhasida ham 🔔 (son bilan)")
    pg.click('#tabbar button[data-t="hub"]'); pg.wait_for_timeout(400)
    # ---------- 2. Markaz ----------
    pg.click('#hubNtc'); pg.wait_for_timeout(600)
    ok(pg.locator('#ntcS.on').count() == 1, "markaz ochildi")
    ks = pg.evaluate("[...document.querySelectorAll('#ntcL .ntci')].map(e=>e.dataset.k)")
    ok(ks[:1] == ['n:6'], "qadalgan xabar birinchi: " + str(ks))
    ok(ks.index('n:7') < ks.index('n:5'), "oʻqilmagan «Muhim» oddiylardan yuqorida")
    kinds = pg.evaluate("[...document.querySelectorAll('#ntcL .ntci')].map(e=>[...e.classList].find(c=>c.startsWith('k-')))")
    ok(set(kinds) >= {'k-alert', 'k-news', 'k-tip', 'k-update'}, "turlar: " + str(kinds))
    ok(pg.locator('#ntcL .ntci.un').count() == 4, "4 ta oʻqilmagan nuqta")
    ok(pg.evaluate("document.querySelector('#hubNtc .ntcB').hidden") is True, "koʻrilgach 🔔 soni tozalandi")
    ok(pg.evaluate("+JSON.parse(localStorage.getItem('ntcSeen'))") == 7, "ntcSeen = 7")
    ok(any(c and int(c[0]) == 7 for c in calls(pg, 'noticesSeen')), "N.noticesSeen(7) chaqirildi")
    pg.click('#ntcS [data-f="ann"]'); pg.wait_for_timeout(200)
    ok(pg.locator('#ntcL .ntci').count() == 4, "«Eʼlonlar»: 4 ta")
    pg.click('#ntcS [data-f="app"]'); pg.wait_for_timeout(200)
    ok(pg.evaluate("[...document.querySelectorAll('#ntcL .ntci')].map(e=>e.dataset.k)") == ['n:3'], "«Ilova»: faqat yangilanish")
    pg.click('#ntcS [data-f="all"]'); pg.wait_for_timeout(200)
    pg.click('#ntcS .ntci[data-k="n:5"] .ntcih'); pg.wait_for_timeout(200)
    ok('open' in pg.get_attribute('#ntcS .ntci[data-k="n:5"]', 'class') and 'un' not in pg.get_attribute('#ntcS .ntci[data-k="n:5"]', 'class').split(), "bosilganda yoyiladi va oʻqilgan boʻladi")
    ok(not pg.locator('#ntcS .ntci[data-k="n:7"] [data-url]').is_visible(), "yigʻiq holatda «Batafsil» koʻrinmaydi")
    pg.click('#ntcS .ntci[data-k="n:7"] .ntcih'); pg.wait_for_timeout(200)
    pg.click('#ntcS .ntci[data-k="n:7"] [data-url]'); pg.wait_for_timeout(100)
    ok(any('ovoza.cloud/x' in str(c) for c in calls(pg, 'openUrl')), "«Batafsil» havolasi N.openUrl orqali")
    pg.click('#ntcMark'); pg.wait_for_timeout(300)
    ok(pg.locator('#ntcL .ntci.un').count() == 0 and pg.locator('#ntcMark').count() == 0, "«Hammasini oʻqilgan deb belgilash»")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok(pg.locator('#ntcS.on').count() == 0, "Escape bilan yopiladi")
    # ---------- 3. Murojaat javoblari ----------
    pg.evaluate("window.__sup=2;__o49.api('/ping',{})"); pg.wait_for_timeout(300)
    ok(pg.inner_text('#hubNtc .ntcB') == '1', "murojaatga javob — 🔔 da 1")
    pg.click('#hubNtc'); pg.wait_for_timeout(400); pg.click('#ntcS [data-f="rep"]'); pg.wait_for_timeout(200)
    ok(pg.locator('#ntcL .ntci[data-k="s"]').count() == 1 and '2' in pg.inner_text('#ntcL .ntci[data-k="s"]'), "«Javoblar»: javob keldi (2)")
    pg.click('#ntcL .ntci[data-k="s"] [data-sup="my"]'); pg.wait_for_timeout(600)
    ok(pg.locator('#supS.on').count() == 1 and 'on' in (pg.get_attribute('#supS [data-t="my"]', 'class') or ''), "«Mening murojaatlarim» ochildi")
    ok(pg.evaluate("+localStorage.getItem('ntcSupN')") == 0, "murojaatlar ochilgach javob soni 0")
    pg.evaluate("document.getElementById('supS').classList.remove('on')")
    # ---------- 4. notices:<id> dan ochish ----------
    pg.evaluate("App.onOpen('notices:5','')"); pg.wait_for_timeout(700)
    ok(pg.locator('#ntcS.on').count() == 1 and 'open' in pg.get_attribute('#ntcS .ntci[data-k="n:5"]', 'class'), "App.onOpen('notices:5') — markaz ochildi, xabar yoyildi")
    pg.evaluate("App.back()"); pg.wait_for_timeout(300)
    ok(pg.locator('#ntcS.on').count() == 0, "Android «Orqaga» markazni yopadi")
    pg.close()
    pg = page(ctx, start='notices:6'); pg.wait_for_timeout(1500)
    ok(pg.locator('#ntcS.on').count() == 1 and 'open' in (pg.get_attribute('#ntcS .ntci[data-k="n:6"]', 'class') or ''), "sovuq ishga tushish (startScreen notices:6) — markaz va xabar")
    pg.close()
    # ---------- 5. «Muhim» bir marta ----------
    ctx2 = b.new_context(viewport={'width': 412, 'height': 900})
    pg = page(ctx2, popped=False); pg.wait_for_timeout(6500)
    ok(pg.locator('#askSheet.on').count() == 1 and 'Server ishlari' in pg.inner_text('#askSheet h4'), "oʻqilmagan «Muhim» oyna boʻlib chiqdi")
    pg.click('#askNo'); pg.wait_for_timeout(300); pg.close()
    pg = page(ctx2, popped=False); pg.wait_for_timeout(6500)
    ok(pg.locator('#askSheet.on').count() == 0, "qayta ochilganda oyna yana chiqmaydi")
    ok(pg.inner_text('#hubNtc .ntcB') == '4', "lekin 🔔 da baribir yangi sifatida koʻrinadi")
    pg.close(); ctx2.close()
    # ---------- 6. Sozlamalar ----------
    pg = page(ctx, pre="localStorage.setItem('acct',JSON.stringify({email:'t@example.com',token:'TOK'}));")
    pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(600)
    order = pg.evaluate("[...document.querySelectorAll('#setBody>.stg')].map(e=>e.id)")
    want = ['stg_acc', 'stg_pro', 'stg_look', 'stg_voice', 'stg_ntf', 'stg_snd', 'stg_priv', 'stg_help', 'stg_about']
    ok([g for g in order if g in want] == want, "guruhlar tartibi: " + ' · '.join(order))
    ok(pg.evaluate("[...document.getElementById('setBody').children].every(e=>e.classList.contains('stg'))"), "barcha boʻlimlar guruhlarda (tartibsiz qolgan yoʻq)")
    heads = pg.evaluate("[...document.querySelectorAll('#setBody>.stg>h4')].map(h=>h.textContent)")
    ok(heads[:3] == ['Hisob', 'Ovoza Premium', 'Til va koʻrinish'] and 'Bildirishnomalar' in heads, "sarlavhalar: " + ' · '.join(heads))
    inside = lambda sel, g: pg.evaluate("([s,g])=>{const e=document.querySelector(s);return !!(e&&e.closest('#'+g))}", [sel, g])
    ok(inside('#accSec', 'stg_acc') and inside('#accDel', 'stg_acc'), "Hisob: #accSec, #accDel")
    ok(inside('#proSec', 'stg_pro'), "Premium: #proSec")
    ok(inside('#sgLang', 'stg_look') and inside('#modeSec', 'stg_look') and inside('#sgTh', 'stg_look') and inside('#sgFs', 'stg_look') and inside('#sgAcc', 'stg_look'), "Til va koʻrinish: til, rejim, mavzu, rang, matn oʻlchami")
    ok(inside('#sgTts', 'stg_voice') and inside('#setRate', 'stg_voice'), "Ovoz va oʻqish: ovoz, tezlik")
    ok(inside('#remOn', 'stg_ntf') and inside('#ntcSw', 'stg_ntf') and inside('#ntcPerm', 'stg_ntf'), "Bildirishnomalar: eslatma, eʼlonlar, ruxsat")
    ok(pg.locator('#sndSec').count() == 0 and inside('#sgVib', 'stg_snd'), "11.10: tugma tovushi sozlamasi yoʻq, tebranish qoldi")
    ok(inside('#pingSw', 'stg_priv') and inside('#bkNow', 'stg_priv') and inside('#stDel', 'stg_priv'), "Maxfiylik: statistika, zaxira, hisobni oʻchirish")
    ok(inside('#sgHelp', 'stg_help') and inside('#sgDiag', 'stg_help') and inside('#stGuide', 'stg_help'), "Yordam: murojaat, qoʻllanma, diagnostika")
    ok(inside('#sgAb', 'stg_about') and inside('#stUpd', 'stg_about'), "Ilova haqida")
    ok(pg.locator('#sgNot').count() == 0 and pg.locator('#remOn').count() == 1 and pg.locator('#sgPfv,#sgSes,#sgLb,#nwSec').count() == 0, "takrorlar yoʻq (eslatma bitta, Profil navigatsiyasi Sozlamalarda emas)")
    ok(pg.locator('#setBody .sec.acc.closed').count() == 0, "yigʻilgan (koʻrinmaydigan) boʻlim yoʻq")
    small = pg.evaluate("[...document.querySelectorAll('#setBody .stg .row1, #setBody .stg input[type=checkbox]')].filter(e=>e.offsetParent).map(e=>[e.id||e.className,Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<28)")
    ok(not small, "boshqaruvlar yetarli kattalikda: " + str(small[:4]))
    rows = pg.evaluate("[...document.querySelectorAll('#setBody .stg .row1')].filter(e=>e.offsetParent).map(e=>Math.round(e.getBoundingClientRect().height)).filter(h=>h<48)")
    ok(not rows, "qatorlar ≥48px: " + str(rows[:4]))
    n0 = len(calls(pg, 'noticesConfig'))
    pg.click('#ntcSw'); pg.wait_for_timeout(200)
    c = calls(pg, 'noticesConfig')
    ok(len(c) > n0 and c[-1][1] in (False, 'false') and pg.get_attribute('#ntcSw', 'aria-checked') == 'false', "almashtirgich → N.noticesConfig('uz', false)")
    pg.click('#ntcSw'); pg.wait_for_timeout(200)
    ok(calls(pg, 'noticesConfig')[-1][1] in (True, 'true'), "qayta yoqildi → noticesConfig(…, true)")
    pg.click('#pingSw'); pg.wait_for_timeout(100)
    ok(pg.evaluate("localStorage.getItem('pingOff')") == 'true' and pg.get_attribute('#pingSw', 'aria-checked') == 'false', "anonim statistika oʻchirildi (pingOff)")
    pg.click('#pingSw'); pg.wait_for_timeout(100)
    pg.click('#ntcOpen'); pg.wait_for_timeout(400)
    ok(pg.locator('#ntcS.on').count() == 1, "Sozlamalar → «Bildirishnomalar markazi» ochadi"); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.evaluate("__o8.setUiLang('ru')"); pg.wait_for_timeout(300)
    ok(calls(pg, 'noticesConfig')[-1][0] == 'ru', "til oʻzgarsa → noticesConfig('ru', …)")
    ok(pg.evaluate("document.querySelector('#stg_ntf>h4').textContent") == 'Уведомления', "RU: guruh sarlavhasi tarjima qilingan")
    pg.evaluate("__o8.setUiLang('uz')"); pg.wait_for_timeout(200)
    pg.close()
    # telefon ruxsati yoʻq
    pg = page(ctx, pre="window.__notifOk=false;")
    pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(500)
    ok(pg.is_visible('#ntcPermBtn'), "ruxsat yoʻq — «Ruxsat berish» tugmasi")
    pg.evaluate("Native.setReminder=function(){__calls.push(['setReminder',...arguments])};Native.noteRemind=function(){__calls.push(['noteRemind',...arguments])}")
    pg.click('#ntcPermBtn'); pg.wait_for_timeout(200)
    ok(sum(1 for c in calls(pg, 'noteRemind') if c and c[0] == '__perm65') == 2 or len(calls(pg, 'setReminder')) >= 1, "ruxsat mavjud mexanizm orqali soʻraldi")
    pg.evaluate("window.__notifOk=true;App.onNotifPerm('ok','')"); pg.wait_for_timeout(300)
    ok(pg.locator('#ntcPermBtn').count() == 0 and 'ok' in pg.get_attribute('#ntcPerm', 'class'), "ruxsat berilgach holat yangilandi")
    for m in ['simple', 'kids', 'elder']:
        pg.evaluate("m=>{__o50.applyMode?__o50.applyMode(m):null}", m); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(300)
        o2 = pg.evaluate("[...document.querySelectorAll('#setBody>.stg')].map(e=>e.id)")
        ok('stg_ntf' in o2 and 'stg_look' in o2 and pg.locator('#modeSec').count() == 1, f"rejim «{m}»: Sozlamalar guruhlari joyida")
    pg.close()
    b.close()
ok(not errs, "JS xatolari yoʻq" + ('' if not errs else ': ' + '; '.join(errs[:3])))
print('t65:', 'OK' if not fails else f'{len(fails)} FAIL'); print("FAILS:", len(fails)); srv.shutdown(); sys.exit(1 if fails else 0)
