"""v10.0 · ext52 sinovi: haftalik statistika kartasi va «Kamchiligim qayerda» (Natijalar), anonim /stats yuborish,
kontent paketlari (serverdan roʻyxat → lugʻat/matn/yangiliklar oʻrnatish → oʻchirish), Profil «Yangi kontent», Sozlamalar roʻyxati.
Ishga tushirish: python3 ext/build.py && python3 qa/tstat.py [shots_dir]"""
import os, sys, json, threading, http.server, socketserver, datetime
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books')
PORT = int(os.environ.get('QA_PORT', '8785')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/shots_stat'
os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path):
        p = path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS, os.path.basename(p))
        return os.path.join(ASSETS, p.lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
# 14 kunlik statistika: diktantda koʻp xato, talaffuz yaxshi, 3 kun faol
today = datetime.date.today(); stats = {}
for i in range(14):
    d = today - datetime.timedelta(days=i); k = d.isoformat()
    if i in (0, 2, 5, 8, 9, 12): stats[k] = {'n': 4, 'k': 2, 'r': 6, 'd': 10, 'dOk': 4, 'g': 6, 'gOk': 5, 'pr': 8, 'prOk': 8, 'rd': 0, 't': 900, 'ks': 1}
MOCK = r"""
(function(){const A=()=>window.App;window.__api=[];
Object.assign(window.Native,{apiDevice:()=>'dev-test',appChannel:()=>'side',appCode:()=>1000,
  api(id,path,body){window.__api.push([path,body]);const r=path.startsWith('/packs')?{ok:true,packs:[{id:'p1',title:'Test lugʻat',kind:'dict',ver:1,size:2048,url:'/pack/p1.json',lang:'en'},{id:'p2',title:'Hikoyalar',kind:'text',ver:1,url:'/pack/p2.json',lang:'uz'},{id:'p3',title:'Yangiliklar 10.1',kind:'news',ver:'10.1',url:'/pack/p3.json'}]}
    :path==='/pack/p1.json'?{kind:'dict',entries:[{en:'zymurgy',uz:'zimurgiya (achitish kimyosi)',ru:'зимургия',pos:'noun',lvl:'C2',t:'science',ex:['*Zymurgy* is the study of fermentation.']},{en:'quokka',uz:'kvokka',ru:'квокка',lvl:'ZZ'}]}
    :path==='/pack/p2.json'?{kind:'text',items:[{title:'Kichik hikoya',lang:'uz',text:'Bir bor ekan, bir yoʻq ekan. Qadim zamonda bir dehqon yashagan ekan.'}]}
    :path==='/pack/p3.json'?{kind:'news',ver:'10.1',items:[{icon:'📦',title:'Paketlar',text:'Kontent paketlari serverdan keladi.'}]}
    :path==='/stats'?{ok:true}:path.startsWith('/ping')?{ok:true}:{ok:false};setTimeout(()=>A().onApi(id,JSON.stringify(r)),40)}});})();"""
CLEAN = "()=>{document.querySelectorAll('#nwM,.qlpin').forEach(x=>x.remove())}"
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(MOCK)
    pg.add_init_script("localStorage.setItem('stats',%s);localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}))" % json.dumps(json.dumps(stats, ensure_ascii=False)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2600); pg.evaluate(CLEAN)
    # ---------- statistika kartasi ----------
    pg.evaluate('()=>__o51.trk()'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#wk52') and pg.eval_on_selector('#trkBody', 'e=>e.firstElementChild.id') == 'wk52', 'Natijalar: haftalik statistika kartasi eng tepada'); pg.screenshot(path=f'{OUT}/01_week.png')
    kp = pg.eval_on_selector_all('#wk52 .wkk b', 'els=>els.map(e=>e.textContent)'); ok(len(kp) == 4 and kp[3] == '3/7', f'7 kun: XP/soʻz/daqiqa/faol kun = {kp}')
    ok(pg.eval_on_selector_all('#wk52 .gsvg', 'e=>e.length') == 1, 'XP grafigi (lineSvg)')
    W = pg.eval_on_selector_all('#wk52 .wkw b', 'els=>els.map(e=>e.textContent)'); print('   kamchiliklar:', W)
    ok(any('Diktant' in w for w in W), 'tahlil: diktant eng koʻp xato / aniqligi past'); ok(any('Muntazamlik' in w for w in W) or any('matn' in w.lower() for w in W), 'tahlil: muntazamlik yoki oʻqish kamchiligi')
    ok(not any('Talaffuz' in w for w in W), 'talaffuz 100% — kamchilik emas')
    pg.click('#wk52 .wkw [data-w]'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#dic') and not pg.is_visible('#trk'), '«Mashq qilish» → Diktant ekrani ochildi'); pg.screenshot(path=f'{OUT}/02_practice.png'); pg.click('#dicBack'); pg.wait_for_timeout(300)
    pg.evaluate('()=>__o51.trk()'); pg.wait_for_timeout(400); pg.click('#wk52p [data-p="30"]'); pg.wait_for_timeout(300)
    ok(pg.eval_on_selector('#wk52 .wkk:last-child b', 'e=>e.textContent') == '6/30', '30 kunlik koʻrinish'); ok(pg.evaluate("()=>JSON.parse(localStorage.wk52per)") == 30, 'davr tanlovi saqlandi')
    ok('Haftalik xulosa' in pg.eval_on_selector('#wk52', 'e=>e.innerText'), 'haftalik xulosa matni')
    # anonim yuborish
    pg.evaluate('()=>__o52.sendStats()'); pg.wait_for_timeout(300)
    st = [a for a in pg.evaluate('()=>window.__api') if a[0] == '/stats']; ok(len(st) == 1 and len(json.loads(st[0][1])['week']['days']) == 7, '/stats: 7 kunlik anonim statistika yuborildi')
    ok(pg.evaluate("()=>localStorage.statsWk") is not None, 'yuborilgan hafta belgilandi'); pg.evaluate('()=>__o52.sendStats()'); pg.wait_for_timeout(200)
    ok(len([a for a in pg.evaluate('()=>window.__api') if a[0] == '/stats']) == 1, 'bir haftada ikkinchi marta yuborilmaydi')
    pg.evaluate("()=>{localStorage.setItem('pingOff','true');localStorage.removeItem('statsWk')}"); pg.evaluate('()=>__o52.sendStats()'); pg.wait_for_timeout(200)
    ok(len([a for a in pg.evaluate('()=>window.__api') if a[0] == '/stats']) == 1, 'ping oʻchiq boʻlsa yuborilmaydi'); pg.evaluate("()=>localStorage.removeItem('pingOff')")
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200)
    # ---------- kontent paketlari ----------
    fresh = pg.evaluate('()=>__o52.pkCheck(true)'); ok(fresh and len(fresh) == 3, f'/packs: {len(fresh or [])} yangi paket')
    pg.evaluate('()=>__o51.nav("pf")'); pg.wait_for_timeout(500); ok(pg.is_visible('#pkNew52'), 'Profil: «Yangi kontent» kartasi'); pg.screenshot(path=f'{OUT}/03_profile_new.png')
    pg.click('#pkOpen52'); pg.wait_for_timeout(400); ok(pg.is_visible('#pkS52.on') and pg.eval_on_selector_all('#pkS52 [data-in]', 'e=>e.length') == 3, 'paketlar varagʻi: 3 ta yuklab olish tugmasi'); pg.screenshot(path=f'{OUT}/04_packs.png')
    pg.click('#pkS52 [data-in="p1"]'); pg.wait_for_timeout(800)
    ok(pg.evaluate("()=>JSON.parse(localStorage.packs).p1&&JSON.parse(localStorage.packs).p1.kind==='dict'"), 'lugʻat paketi oʻrnatildi (LS packs)')
    r = pg.evaluate("()=>{const r=__o51.cardFor('zymurgy','en','');return document.getElementById('wcB').innerText}"); ok('зимургия' in r and 'C2' in r, 'paket soʻzi lugʻat indeksida (lookup → karta): ' + repr(r[:50])); pg.evaluate('()=>__o51.cardClose()')
    ok(pg.evaluate("()=>__o52.dictEntries().find(e=>e.en==='quokka').lvl") == 'B1', 'notoʻgʻri daraja B1 ga tuzatildi')
    pg.click('#pkS52 [data-in="p2"]'); pg.wait_for_timeout(800)
    ok(pg.evaluate("()=>Object.values(__o34.BOOKS()).some(b=>b.title==='Kichik hikoya')"), 'matn paketi kutubxonaga TXT kitob sifatida qoʻshildi')
    pg.click('#pkS52 [data-in="p3"]'); pg.wait_for_timeout(800); pg.evaluate(CLEAN)
    ok(pg.evaluate("()=>__o44.NEWS[0][0]==='10.1'&&__o44.NEWS[0][1][0][1]==='Paketlar'"), 'yangiliklar paketi «Nima yangi» roʻyxatiga qoʻshildi')
    ok(pg.eval_on_selector_all('#pkS52 [data-rm]', 'e=>e.length') == 3 and pg.eval_on_selector_all('#pkS52 [data-in]', 'e=>e.length') == 0, 'varaq: 3 oʻrnatilgan, yangi yoʻq')
    ok(pg.evaluate("()=>(JSON.parse(localStorage.packsNew)||[]).length") == 0, 'packsNew tozalandi'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200)
    pg.evaluate('()=>__o51.nav("pf")'); pg.wait_for_timeout(400); ok(not pg.is_visible('#pkNew52'), 'Profil kartasi yoʻqoldi')
    pg.evaluate('()=>__o51.set()'); pg.wait_for_timeout(400); ok(pg.is_visible('#pkSec52') and '3' in pg.eval_on_selector('#pkSec52 p', 'e=>e.textContent'), 'Sozlamalar: «Kontent paketlari» · 3'); pg.screenshot(path=f'{OUT}/05_settings.png')
    pg.click('#pkCfg52'); pg.wait_for_timeout(300); pg.click('#pkS52 [data-rm="p1"]'); pg.wait_for_timeout(300); pg.click('#askSheet .tb.pri, #askSheet .dng'); pg.wait_for_timeout(500)
    ok(pg.evaluate("()=>!JSON.parse(localStorage.packs).p1"), 'paket oʻchirildi')
    r2 = pg.evaluate("()=>{__o51.cardFor('zymurgy','en','');return document.getElementById('wcI').innerText}"); ok('yoʻq' in r2 or 'Нет' in r2, 'oʻchirilgandan soʻng soʻz indeksda yoʻq'); pg.evaluate('()=>__o51.cardClose()')
    # kunlik tekshiruv bir marta
    n0 = len([a for a in pg.evaluate('()=>window.__api') if a[0].startswith('/packs')]); pg.evaluate('()=>__o52.pkCheck(false)'); pg.wait_for_timeout(200)
    ok(len([a for a in pg.evaluate('()=>window.__api') if a[0].startswith('/packs')]) == n0, 'kuniga bir marta tekshiriladi')
    # RU
    p2 = ctx.new_page(); p2.on('pageerror', lambda e: errs.append(str(e)))
    p2.add_init_script(path=os.path.join(HERE, 'mock_native.js')); p2.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); p2.add_init_script(MOCK)
    p2.add_init_script("localStorage.setItem('stats',%s);localStorage.setItem('uiLang',JSON.stringify('ru'));localStorage.setItem('onb','1')" % json.dumps(json.dumps(stats)))
    p2.goto(f'http://127.0.0.1:{PORT}/index.html'); p2.wait_for_timeout(2400); p2.evaluate(CLEAN); p2.evaluate('()=>__o51.trk()'); p2.wait_for_timeout(500)
    t = p2.eval_on_selector('#wk52', 'e=>e.innerText'); bad = [x for x in ['Haftalik statistika', 'Kamchiligim', 'Mashq qilish', 'faol kun'] if x in t]
    ok(not bad, 'ru: statistika kartasi tarjima qilingan' + ('' if not bad else ': ' + ', '.join(bad))); p2.screenshot(path=f'{OUT}/06_ru.png'); p2.close()
    pg.close(); b.close()
srv.shutdown()
print('pageerrors:', len(errs)); [print('  ', e[:300]) for e in errs[:15]]
print('FAILS:', len(fails)); [print('  ', f) for f in fails]
