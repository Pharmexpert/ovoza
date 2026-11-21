"""11.13 · ext114: birinchi ishga tushish — bitta ekran (til, «Sinab koʻring» 5 soniyalik diktovka, hisob) + ext115 parolsiz kirish.
Majburiy kirish (ext66 required) va internetsiz vaqtinchalik ishlash (acctGrace), ixtiyoriy rejimda 1 bosishda boshlash, Google,
«Sozlashni qayta boshlash» — eski toʻliq oqim, Orqaga sinovni toʻxtatadi, English mahsulotida sinov inglizcha, ≥48 px tugmalar.
Ishga tushirish: python3 qa/t114.py"""
import os, sys, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8914'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


OUTS = {}
for pid in ['ovoza', 'english']:
    OUTS[pid] = os.path.join(ASSETS, f'_t114_{pid}.html')
    r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=pid, OUT_HTML=OUTS[pid]), capture_output=True, text=True)
    ok(r.returncode == 0, f'{pid} varianti yigʻildi')
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
# yangi oqim: eski sinov bayroqlari olib tashlanadi; server/Google mock (tonb bilan bir xil)
NEW = "localStorage.removeItem('uxLegacy');localStorage.setItem('onbForce','1');"
REQ = "localStorage.removeItem('authOpt');"
MOCK = """window.__api=[];setTimeout(()=>{const N=window.Native;N.apiDevice=()=>'dev-qa';
N.api=(id,path,body)=>{let b={};try{b=body?JSON.parse(body):{}}catch(e){}window.__api.push([path,b]);let r={ok:true};const p=path.split('?')[0];
  if(p==='/auth/email/start')r=b.email==='rate@example.com'?{ok:false,err:'rate'}:{ok:true};else if(p==='/auth/email/verify')r=b.code==='123456'?{ok:true,token:'tok-email',email:b.email}:{ok:false,err:'code'};
  else if(p==='/auth/google')r={ok:true,token:'tok-g',email:'g@example.com',name:'Google User'};else if(p==='/profile')r=b.op==='get'?{ok:true,profile:null}:{ok:true,updated:1};
  setTimeout(()=>App.onApi(id,JSON.stringify(r)),30)};
N.googleSignIn=id=>{(window.__calls||[]).push(['googleSignIn',id]);setTimeout(()=>App.onApi(id,JSON.stringify({ok:true,idToken:'idt',email:'g@example.com',name:'Google User'})),30)};N.googleClient=()=>{}},0);"""
errs = []


def page(b, pid='ovoza', extra=''):
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(NEW + extra); pg.add_init_script(MOCK)
    pg.goto(f'http://127.0.0.1:{PORT}/' + os.path.basename(OUTS[pid])); pg.wait_for_timeout(1800); return pg


try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        # A) majburiy kirish, internet bor
        pg = page(b, extra=REQ)
        ok(pg.is_visible('#onb') and pg.locator('#onb .o114').count() == 1, 'birinchi ochilishda bitta ekran (#onb .o114)')
        ok(pg.locator('.o114c').count() == 3 and pg.is_visible('.o114lg') and pg.is_visible('#try114') and pg.is_visible('#onb115Em') and pg.is_visible('#onb115G'), 'bitta ekranda: til, «Sinab koʻring», hisob (Google + email)')
        ok(not pg.is_visible('#onbProg') or pg.evaluate("getComputedStyle(document.getElementById('onbProg')).visibility") == 'hidden', 'qadam koʻrsatkichi yoʻq')
        ok(pg.evaluate('document.documentElement.scrollWidth') <= 360, '360 px: gorizontal toʻlib chiqish yoʻq')
        small = pg.evaluate("""[...document.querySelectorAll('#onb button')].filter(x=>x.offsetParent&&getComputedStyle(x).visibility!=='hidden').map(x=>{const r=x.getBoundingClientRect();return [x.id||x.textContent.trim().slice(0,20),Math.round(r.width),Math.round(r.height)]}).filter(([i,w,h])=>w<48||h<48)""")
        ok(not small, f'barcha tugmalar ≥ 48×48 ({small[:4]})')
        nolabel = pg.evaluate("""[...document.querySelectorAll('#onb button')].filter(x=>x.offsetParent&&!(x.getAttribute('aria-label')||x.textContent.trim())).length""")
        ok(nolabel == 0, 'har bir tugmada yorliq bor')
        tiny = pg.evaluate("""[...document.querySelectorAll('#onb .o114 p,#onb .o114 button,#onb .o114 label')].filter(x=>x.offsetParent&&parseFloat(getComputedStyle(x).fontSize)<14).map(x=>x.textContent.slice(0,20))""")
        ok(not tiny, f'matn ≥ 14 px ({tiny[:3]})')
        pg.click('.o114lg [data-l="ru"]'); pg.wait_for_timeout(300)
        ok(pg.evaluate('document.documentElement.lang') == 'ru' and 'Начать' in pg.inner_text('#onbFoot') and 'Попробуйте' in pg.inner_text('#onb'), 'til darhol qoʻllandi (ruscha)')
        pg.click('.o114lg [data-l="uz"]'); pg.wait_for_timeout(300)
        # «Sinab koʻring»: 5 soniya
        pg.click('#try114'); pg.wait_for_timeout(300)
        ok(['start', 'uz', False] in pg.evaluate('__calls') and pg.get_attribute('#try114', 'aria-pressed') == 'true', 'sinov: N.start(uz) — mikrofon yoqildi')
        pg.wait_for_timeout(5600)
        out = pg.inner_text('#try114t')
        ok(['stop'] in pg.evaluate('__calls') and pg.get_attribute('#try114', 'aria-pressed') == 'false', '5 soniyadan soʻng oʻzi toʻxtadi')
        ok('Salom bugun ob-havo juda yaxshi' in out and out.strip().endswith('.'), f'matn ekranda, tinish belgisi bilan: «{out[:70]}»')
        ok(pg.evaluate("document.getElementById('text').value") == '', 'sinov matni asosiy daftarga yozilmadi')
        # hisobsiz «Boshlash» — majburiy: kirish soʻraladi
        pg.click('#onbNext'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#onb') and 'hisobga kiring' in pg.inner_text('#toast'), 'majburiy kirish: hisobsiz boshlab boʻlmaydi')
        # email + kod
        pg.fill('#onb115Em', 'akmal@'); pg.click('#onb115Go'); pg.wait_for_timeout(200)
        ok('Email manzili notoʻgʻri' in pg.inner_text('#onb115Err'), 'notoʻgʻri email — oddiy tilda xato')
        pg.fill('#onb115Em', 'akmal@example.com'); pg.click('#onb115Go'); pg.wait_for_timeout(400)
        ok(any(a[0] == '/auth/email/start' and a[1]['email'] == 'akmal@example.com' for a in pg.evaluate('__api')) and pg.is_visible('#onb115Code'), 'parolsiz: /auth/email/start → kod maydoni')
        ok(pg.get_attribute('#onb115Code', 'autocomplete') == 'one-time-code' and pg.get_attribute('#onb115Code', 'inputmode') == 'numeric', 'kod maydoni: one-time-code, raqamli klaviatura')
        pg.fill('#onb115Code', '111111'); pg.wait_for_timeout(400)
        ok('Kod notoʻgʻri yoki eskirgan' in pg.inner_text('#onb115Err'), '6-raqamda oʻzi tasdiqlanadi; notoʻgʻri kod — tushunarli xato')
        pg.fill('#onb115Code', '123456'); pg.wait_for_timeout(600)
        ok(pg.evaluate("JSON.parse(localStorage.acct||'null')") == {'email': 'akmal@example.com', 'token': 'tok-email'} and pg.is_visible('.o114ok'), 'hisob ulandi (acct), ekranda ✓')
        ok(not pg.is_visible('#gate'), 'alohida kirish oynasi ochilmadi')
        pg.click('#onbNext'); pg.wait_for_timeout(700)
        ok(not pg.is_visible('#onb') and pg.evaluate("JSON.parse(localStorage.onb).done") and not pg.is_visible('#gate'), '«Boshlash» → bosh ekran, onb.done, kirish oynasi chiqmaydi')
        pg.reload(); pg.wait_for_timeout(1800); ok(not pg.is_visible('#onb'), 'qayta ochilganda tanishuv chiqmaydi')
        # qayta sozlash — eski toʻliq oqim
        pg.evaluate("__o50.start({from:'intro'})"); pg.wait_for_timeout(300)
        ok(pg.is_visible('#onb') and pg.locator('#onb .o114').count() == 0, '«Sozlashni qayta boshlash» — eski toʻliq oqim (bitta ekran faqat birinchi marta)')
        pg.close()
        # B) majburiy, internet yoʻq — vaqtinchalik
        pg = page(b, extra=REQ + "window.__off=1;setTimeout(()=>{Native.isOnline=()=>false},0);")
        ok('internetsiz boshlash' in pg.inner_text('#onbNext') and pg.is_visible('.o114warn'), 'internetsiz: «Hozircha internetsiz boshlash» va tushuntirish')
        pg.click('#onbNext'); pg.wait_for_timeout(1200)
        ok(not pg.is_visible('#onb') and pg.evaluate("+localStorage.acctGrace>0") and not pg.is_visible('#gate'), 'acctGrace: ilova ochildi, kirish oynasi hozircha chiqmaydi')
        pg.close()
        # C) ixtiyoriy kirish — 1 bosishda
        pg = page(b)
        pg.click('#onbNext'); pg.wait_for_timeout(700)
        ok(not pg.is_visible('#onb') and pg.evaluate("+localStorage.acctLater>0") and not pg.is_visible('#gate'), 'ixtiyoriy rejim: 1 bosishda boshlandi (acctLater)')
        pg.close()
        # D) Google
        pg = page(b, extra=REQ)
        pg.click('#onb115G'); pg.wait_for_timeout(700)
        ok(any(c[0] == 'googleSignIn' for c in pg.evaluate('__calls')) and pg.evaluate("JSON.parse(localStorage.acct)") == {'email': 'g@example.com', 'token': 'tok-g'} and pg.is_visible('.o114ok'), 'Google: bir bosishda hisob → ✓')
        pg.click('#onbNext'); pg.wait_for_timeout(600); ok(not pg.is_visible('#onb'), 'Google bilan 2 bosishda bosh ekran')
        pg.close()
        # E) Orqaga sinov paytida — sinov toʻxtaydi, ekran qoladi
        pg = page(b)
        pg.click('#try114'); pg.wait_for_timeout(900); pg.evaluate('App.back()'); pg.wait_for_timeout(300)
        ok(['stop'] in pg.evaluate('__calls') and pg.is_visible('#onb') and pg.get_attribute('#try114', 'aria-pressed') == 'false', '«Orqaga» sinov yozuvini toʻxtatdi, ekran yopilmadi')
        pg.close()
        # F) mikrofon ruxsati yoʻq — oddiy tilda va yechim tugmasi
        pg = page(b, extra="setTimeout(()=>{Native.start=()=>setTimeout(()=>App.onState('denied',''),50)},0);")
        pg.click('#try114'); pg.wait_for_timeout(400)
        t = pg.inner_text('#try114t')
        ok('Mikrofonga ruxsat berilmagan' in t and pg.locator('#try114t .o114fix').count() == 1, f'ruxsat yoʻq: «{t[:60]}» + «Ruxsat berish»')
        pg.close()
        # G) English: sinov inglizcha
        pg = page(b, 'english')
        ok(pg.locator('#onb .o114').count() == 1, 'English: bitta ekran')
        pg.click('#try114'); pg.wait_for_timeout(300)
        ok(any(c[0] == 'start' and c[1] == 'en' for c in pg.evaluate('__calls')), 'English: sinov N.start(en)')
        pg.close()
        # H) RU/EN — tarjima qilinmagan satrlar
        CHK = """()=>{const out=[];const tw=document.createTreeWalker(document.getElementById('onb'),NodeFilter.SHOW_TEXT);while(tw.nextNode()){const n=tw.currentNode,t=n.nodeValue.trim();if(!t)continue;
          const el=n.parentElement;if(!el||el.closest('.noi18n,input,textarea')||!el.offsetParent)continue;if(/[ʻ]|\\b(va|bilan|uchun|kiring|soniya|boshlash|hisob|yoki|kod)\\b/i.test(t))out.push(t.slice(0,60))}return out}"""
        for lg in ['ru', 'en']:
            pg = page(b, extra=REQ + f"localStorage.setItem('uiLang',JSON.stringify('{lg}'));")
            bad = pg.evaluate(CHK)
            pg.fill('#onb115Em', 'x@y.zz'); pg.click('#onb115Go'); pg.wait_for_timeout(400); bad += pg.evaluate(CHK)
            ok(not bad, f'{lg}: tarjima qilinmagan satr yoʻq {bad[:4]}')
            pg.close()
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for f in OUTS.values():
        try: os.remove(f)
        except Exception: pass
print(('t114: ✓ hammasi joyida' if not fails else 't114: ✗ %d kamchilik' % len(fails)))
print('FAILS:', len(fails))
sys.exit(1 if fails else 0)
