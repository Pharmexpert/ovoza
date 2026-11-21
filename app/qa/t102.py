"""11.11 · ext98–ext103: lugʻat tuzatishi, soha atamalari, talaffuz bahosi, shifrlangan zaxira, Diary kayfiyat/teglar,
majlis bayonnomasi, katta tugmali tinglash, «Nima yangi?» (mahsulotga qarab).
Ishga tushirish: python3 qa/t102.py"""
import os, io, json, base64, zipfile, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8902'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []; outs = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


DONE = "try{localStorage.removeItem('set97flat')}catch(e){};localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');0"
MOCK = ("window.__saved=[];Native.saveB64=(n,m,b)=>{__saved.push([n,m,b])};window.__api2=[];"
        "Native.api=(id,path,body)=>{__api2.push([path,JSON.parse(body||'{}')]);setTimeout(()=>App.onApi(id,JSON.stringify({ok:true})),20)};0")


def build(prod):
    out = os.path.join(ASSETS, '_t102_%s.html' % prod); outs.append(out)
    subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=prod, OUT_HTML=out), capture_output=True)
    return '_t102_%s.html' % prod


def page(b, html, errs, extra=''):
    pg = b.new_context(viewport={'width': 360, 'height': 780}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script(DONE); pg.add_init_script(MOCK); pg.add_init_script(extra or '0')
    pg.goto(f'http://127.0.0.1:{PORT}/{html}'); pg.wait_for_timeout(2300); return pg


try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        pg = page(b, build('ovoza'), errs)
        # ---------- 1. lugʻat tuzatishi ----------
        pg.evaluate("__o97.bigOpen('resilience')"); pg.wait_for_timeout(700)
        btn = pg.locator('#bgBody li.lx90 .tools button[aria-label="Tarjimani tuzatish"]')
        ok(btn.count() == 1, 'katta lugʻat kartasida ✎ «Tarjimani tuzatish»')
        pg.evaluate("document.querySelector('#bgBody li.lx90 .tools button[aria-label=\"Tarjimani tuzatish\"]').click()"); pg.wait_for_timeout(500)
        ok(pg.input_value('#askIn') == 'chidamlilik', 'tahrir oynasi joriy tarjima bilan ochildi')
        pg.fill('#askIn', 'bardoshlilik, tiklanuvchanlik'); pg.click('#askOk'); pg.wait_for_timeout(500)
        ok(pg.is_visible('#askSheet.on') and 'yuborib' in pg.inner_text('#askSheet'), 'birinchi marta rozilik soʻraldi')
        pg.click('#askOk'); pg.wait_for_timeout(700)
        ok('bardoshlilik' in pg.inner_text('#bgBody li.lx90') and 'sizning tarjimangiz' in pg.inner_text('#bgBody li.lx90'), 'kartada tuzatilgan tarjima koʻrinadi')
        sent = [a for a in pg.evaluate('__api2') if a[0] == '/lex_fix']
        ok(sent and sent[-1][1]['w'] == 'resilience' and sent[-1][1]['fixed'] == 'bardoshlilik, tiklanuvchanlik' and sent[-1][1]['old'] == 'chidamlilik', f'/api/lex_fix ga faqat soʻz va tarjima yuborildi ({sent[-1][1] if sent else None})')
        ok(pg.evaluate("JSON.parse(localStorage.lexfixQ||'[]').length") == 0, 'navbat boʻshadi')
        pg.evaluate("__o97.bigClose()")
        # ---------- 2. soha atamalari ----------
        pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(700)
        pg.click('#nav97 .n97[data-k=learn]'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#sdPk99') and 'Oʻchiq' in pg.inner_text('#sdPk99'), 'Diktovka: «Soha atamalari» qatori (odatda oʻchiq)')
        pg.click('#sdPk99'); pg.wait_for_timeout(400); pg.click('#pkSheet.on [data-k=med]'); pg.wait_for_timeout(500)
        ok(pg.evaluate("JSON.parse(localStorage.pk99)") == ['med'], '«Tibbiyot va farmatsevtika» yoqildi')
        pg.evaluate("document.querySelector('#pkSheet.on [data-k=x]')&&document.querySelector('#pkSheet.on [data-k=x]').click()"); pg.wait_for_timeout(300)
        pg.click('#setBack'); pg.wait_for_timeout(200); pg.click('#setBack'); pg.wait_for_timeout(300)
        pg.evaluate("__o20.navTo('main');recLang='uz';App.onState('listening','')"); pg.wait_for_timeout(200)
        pg.evaluate("App.onResult(JSON.stringify({text:'davlat farmakopiyasining yangi monagrafiyasi tayyor'}))"); pg.wait_for_timeout(400)
        v = pg.evaluate("document.getElementById('text').value")
        ok('farmakopeyasining' in v and 'monografiyasi' in v, f'diktovkada atamalar toʻgʻri yozildi: {v!r}')
        pg.evaluate("App.onState('idle','')")
        # ---------- 3. majlis bayonnomasi ----------
        pg.evaluate("""text.value='Kun tartibi: monografiyalarni tasdiqlash. Karimov: loyiha tayyor. Monografiyalar loyihasi maʼqullandi. Tarjimalarni tekshirish Rahimovaga topshirilsin, 15-dekabrgacha. Standart namunalar boʻlimiga hisobot tayyorlash yuklatilsin, 2 hafta ichida.';0""")
        pg.evaluate("document.getElementById('exp94').click()"); pg.wait_for_timeout(400)
        ok(pg.locator('#pkSheet.on [data-k=min]').count() == 1, '«Eksport» menyusida «Majlis bayonnomasi»')
        pg.click('#pkSheet.on [data-k=min]'); pg.wait_for_timeout(600)
        ok('1 ta qaror, 2 ta topshiriq' in pg.inner_text('#pkSheet.on'), 'tahlil: 1 qaror, 2 topshiriq')
        pg.click('#pkSheet.on [data-k=docx]'); pg.wait_for_timeout(500)
        sv = pg.evaluate('__saved')
        ok(sv and sv[-1][0].startswith('Bayonnoma-') and sv[-1][0].endswith('.docx'), 'Word fayli saqlandi')
        if sv:
            z = zipfile.ZipFile(io.BytesIO(base64.b64decode(sv[-1][2]))); x = z.read('word/document.xml').decode()
            ok('MAJLIS BAYONNOMASI' in x and '<w:tbl>' in x and 'Rahimova' in x and '15-dekabrgacha' in x and 'Standart namunalar boʻlimi' in x and 'Karimov' in x, 'DOCX: sarlavha, topshiriqlar jadvali, masʼul, muddat, ishtirokchi')
            try:
                import docx as D
                d = D.Document(io.BytesIO(base64.b64decode(sv[-1][2]))); ok(len(d.tables) == 1 and len(d.tables[0].rows) == 3, 'python-docx faylni ochdi: 1 jadval, 3 qator')
            except ImportError:
                pass
        # ---------- 4. shifrlangan zaxira ----------
        r = pg.evaluate("(async()=>{const c=await __o101.lockText('Parol123',JSON.stringify({app:'ovozxat',v:1,prog:{},lib:[]}));const o=JSON.parse(c);const back=await __o101.openText('Parol123',o);let bad=false;try{await __o101.openText('xato',o)}catch(e){bad=true}return [o.enc,!c.includes('ovozxat\",\"v\":1,\"date'),JSON.parse(back).app,bad]})()")
        ok(r[0] == 'aes-gcm-pbkdf2' and r[2] == 'ovozxat' and r[3], f'AES-GCM: shifrlash, toʻgʻri parol bilan ochish, notoʻgʻri parol rad etiladi ({r})')
        pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(600); pg.click('#nav97 .n97[data-k=priv]'); pg.wait_for_timeout(300)
        ok(pg.is_visible('#bkEncSw') and pg.is_visible('#lfxSw'), 'Maxfiylik: «Zaxirani parol bilan shifrlash» va «Lugʻat tuzatishlarini yuborish»')
        pg.click('#bkEncSw'); pg.wait_for_timeout(200); pg.evaluate("window.__calls.length=0"); pg.click('#bkNow'); pg.wait_for_timeout(400)
        pg.fill('#askIn', 'Parol123'); pg.click('#askOk'); pg.wait_for_timeout(400); pg.fill('#askIn', 'Parol123'); pg.click('#askOk'); pg.wait_for_timeout(1500)
        ex = [c for c in pg.evaluate('__calls') if c[0] == 'exportFile']
        ok(ex and ex[-1][1].endswith('-shifrlangan.json') and json.loads(ex[-1][2]).get('enc') == 'aes-gcm-pbkdf2', 'yoqilganda «Fayl saqlash» shifrlangan fayl yozdi')
        if ex:
            pg.evaluate("t=>{window.confirm=()=>false;App.onRestore(t)}", ex[-1][2]); pg.wait_for_timeout(400)
            ok(pg.is_visible('#askIn') and pg.evaluate("document.getElementById('askIn').type") == 'password', 'shifrlangan faylni tiklashda parol soʻraldi (yashirin maydon)')
            pg.evaluate("document.getElementById('askNo').click()")
        # ---------- 5. «Nima yangi?» ----------
        pg.evaluate("__o44.newsShow(true)"); pg.wait_for_timeout(400); t = pg.inner_text('#nwM')
        ok('11.12' in t and 'Yangi oʻzbekcha ovoz' in t and 'Kalendar va sinxron' not in t, '«Nima yangi?» 11.12 — Ovoza uchun (Diary bandlari yoʻq)')
        pg.evaluate("document.getElementById('nwOk').click()")
        # ---------- 6. katta tugmali tinglash ----------
        pg.evaluate("document.getElementById('set').classList.remove('on');__o20.navTo('kt')"); pg.wait_for_timeout(300)
        pg.evaluate("void __o34.textBook('Birinchi gap. Ikkinchi gap. Uchinchi gap.');0"); pg.wait_for_timeout(800)
        pg.evaluate("document.getElementById('lbInOk').click()"); pg.wait_for_timeout(1500)
        if pg.locator('#krBig103').count():
            pg.evaluate("document.getElementById('krBig103').click()"); pg.wait_for_timeout(500)
            ok(pg.is_visible('#lis103') and pg.locator('#lis103 .l3b').count() == 3, 'katta tugmali tinglash ochildi: 3 ta katta tugma')
            hb = pg.evaluate("document.getElementById('l3Play').getBoundingClientRect().height")
            ok(hb >= 100, f'tugma balandligi ≥ 100 px ({hb})')
            pg.evaluate("window.__kp=0;document.getElementById('krPlay').addEventListener('click',()=>__kp++)"); pg.click('#l3Play'); pg.wait_for_timeout(400)
            ok(pg.evaluate("__kp") == 1 and len(pg.inner_text('#l3Txt')) > 5, 'katta ijro tugmasi kitob panelidagi ijroni ishga tushiradi, matn yirik koʻrinadi')
            ok(pg.evaluate("App.back()") is True and not pg.is_visible('#lis103'), '«Orqaga» — tinglash ekrani yopildi')
        else:
            ok(False, 'kitob paneli ochilmadi (#krBig103 yoʻq)')
        # ---------- 7. talaffuz bahosi (English) ----------
        errs2 = []
        pg2 = page(b, build('english'), errs2)
        pg2.evaluate("__o100.start([{t:'I think we were here',kind:'sent',tr:''}],'Sinov')"); pg2.wait_for_timeout(400)
        pg2.evaluate("Native.hasModel=()=>true;Native.isOnline=()=>false;document.getElementById('prMic').click()"); pg2.wait_for_timeout(200)
        pg2.evaluate("""App.onResult(JSON.stringify({text:'i think we were here',result:[{word:'i',conf:1},{word:'think',conf:0.42},{word:'we',conf:0.98},{word:'were',conf:0.95},{word:'here',conf:1}]}))"""); pg2.wait_for_timeout(500)
        fb = pg2.inner_text('#prFb')
        ok(pg2.locator('#prFb .df .mid').count() == 1 and pg2.inner_text('#prFb .df .mid') == 'think', 'noaniq aytilgan soʻz sariq («think», ishonch 0,42)')
        sc = int(pg2.inner_text('#prFb .score').rstrip('%'))
        ok(sc < 100 and sc >= 80, f'ball ishonchni hisobga oladi ({sc}%)')
        ok('«th»' in fb, '«th» tovushi boʻyicha maslahat')
        for i in range(2):
            pg2.evaluate("document.getElementById('prMic').click()"); pg2.wait_for_timeout(150)
            pg2.evaluate("""App.onResult(JSON.stringify({text:'i sink we were here',result:[{word:'i',conf:1},{word:'sink',conf:0.6},{word:'we',conf:1},{word:'were',conf:1},{word:'here',conf:1}]}))"""); pg2.wait_for_timeout(300)
        ok('think' in pg2.evaluate("__o100.hardList()"), '«think» qiyin soʻzlar roʻyxatida')
        ok(not errs2, f'English: JS xatosi yoʻq ({errs2[:2]})')
        # ---------- 8. Diary: kayfiyat va teglar ----------
        errs3 = []
        pg3 = page(b, build('diary'), errs3)
        pg3.evaluate("__o20.navTo('qd');__o37.edit(null,{title:'Ish kuni',html:'<p>Bugun loyiha topshirildi #ish #loyiha</p>'})"); pg3.wait_for_timeout(700)
        ok(pg3.is_visible('#md101') and pg3.locator('#md101 button').count() == 5, 'muharrirda 5 darajali kayfiyat')
        pg3.click('#md101 [data-m="5"]'); pg3.wait_for_timeout(200)
        ok(pg3.evaluate("__o37.E().n.mood") == 5 and pg3.get_attribute('#md101 [data-m="5"]', 'aria-checked') == 'true', 'kayfiyat saqlandi (5 — Aʼlo)')
        pg3.evaluate("__o37.saveNote();document.getElementById('qeBack').click()"); pg3.wait_for_timeout(500); pg3.evaluate("window.qdOpen&&qdOpen()"); pg3.wait_for_timeout(900)
        ok(pg3.locator('#dCalWrap .dcd .md').count() >= 1 and '😄' in pg3.inner_text('#dCalWrap'), 'kalendar kunida kayfiyat belgisi')
        ok(pg3.locator('#tg101 [data-t="#ish"]').count() == 1 and 'Bu oy kayfiyat' in pg3.inner_text('#tg101'), 'teglar (#ish) va oylik kayfiyat')
        pg3.click('#tg101 [data-t="#ish"]'); pg3.wait_for_timeout(400)
        ok('Ish kuni' in pg3.inner_text('#pkSheet.on'), 'teg bosilganda shu tegli yozuvlar')
        pg3.evaluate("__o44.newsShow(true)"); pg3.wait_for_timeout(300)
        ok('Kalendar va sinxron' in pg3.inner_text('#nwM') and 'Lugʻatda kross-havolalar' not in pg3.inner_text('#nwM'), '«Nima yangi?» 11.12 — Diary uchun (lugʻat bandlari yoʻq)')
        ok(not errs and not errs3, f'JS xatosi yoʻq ({(errs + errs3)[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for o in outs:
        try: os.remove(o)
        except Exception: pass
print('t102:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
