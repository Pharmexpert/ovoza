"""11.13 · ext112: diktovkadan keyin avtomatik tinish belgilari va bosh harf (uz/ru/en), ovozli buyruqlar,
asosiy diktovka ekrani (fmt) va qayd muharriri (ext37) da qoʻllanishi, «Avto tinish» oʻchirilganda — oʻzgarmaydi.
Ishga tushirish: python3 qa/t112.py"""
import os, sys, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8912')); OUT = os.path.join(ASSETS, '_t112.html')


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT='ovoza', OUT_HTML=OUT), capture_output=True, text=True)
ok(r.returncode == 0, 'ovoza varianti yigʻildi' + ('' if r.returncode == 0 else ': ' + r.stdout[-300:] + r.stderr[-300:]))
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()

CASES = [
    # (til, kirish, kutilgan)
    ('ru', 'привет как дела', 'Привет как дела.'),
    ('ru', 'как тебя зовут', 'Как тебя зовут?'),
    ('ru', 'где находится вокзал', 'Где находится вокзал?'),
    ('ru', 'знаешь ли ты этого человека', 'Знаешь ли ты этого человека?'),
    ('ru', 'я хотел прийти но не успел', 'Я хотел прийти, но не успел.'),
    ('ru', 'я знаю что ты прав', 'Я знаю, что ты прав.'),
    ('ru', 'я остался дома потому что шёл дождь', 'Я остался дома, потому что шёл дождь.'),
    ('ru', 'он пришёл чтобы помочь', 'Он пришёл, чтобы помочь.'),
    ('ru', 'это мой брат а это моя сестра', 'Это мой брат, а это моя сестра.'),
    ('ru', 'первая строка точка новая строка вторая строка запятая и всё', 'Первая строка.\nВторая строка, и всё.'),
    ('ru', 'с моей точки зрения это верно', 'С моей точки зрения это верно.'),
    ('ru', 'ты придёшь завтра вопросительный знак', 'Ты придёшь завтра?'),
    ('en', 'hello my name is akmal', 'Hello my name is akmal.'),
    ('en', 'what time is it', 'What time is it?'),
    ('en', 'where are you going', 'Where are you going?'),
    ('en', 'do you like coffee', 'Do you like coffee?'),
    ('en', 'is the shop open today', 'Is the shop open today?'),
    ('en', 'can i help you', 'Can I help you?'),
    ('en', 'do the dishes please', 'Do the dishes please.'),
    ('en', 'when i arrived it was raining', 'When I arrived it was raining.'),
    ('en', 'i wanted to go but it was late', 'I wanted to go, but it was late.'),
    ('en', 'how much is this', 'How much is this?'),
    ('en', 'first line period new line second line comma then more', 'First line.\nSecond line, then more.'),
    ('en', 'it lasted for a period of time', 'It lasted for a period of time.'),
    ('en', 'are you sure question mark', 'Are you sure?'),
    ('uz', 'bugun havo qanday', 'Bugun havo qanday?'),
    ('uz', 'siz ertaga kelasizmi', 'Siz ertaga kelasizmi?'),
    ('uz', 'men keldim lekin u ketgan edi', 'Men keldim, lekin u ketgan edi.'),
    ('uz', 'u kelmadi chunki kasal edi', 'U kelmadi, chunki kasal edi.'),
    ('uz', 'birinchi gap nuqta yangi qator ikkinchi gap', 'Birinchi gap.\nIkkinchi gap.'),
    ('uz', 'qachon qaytasiz', 'Qachon qaytasiz?'),
]
errs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context(viewport={'width': 412, 'height': 900}).new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js'))
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('lang',JSON.stringify('uz'))")
        pg.goto(f'http://127.0.0.1:{PORT}/_t112.html'); pg.wait_for_timeout(2000)
        bad = []
        for lg, src, want in CASES:
            got = pg.evaluate("([t,l])=>__dictPost(t,l,{punct:true,itn:true})", [src, lg])
            if got != want: bad.append(f'{lg}: «{src}» → «{got}» (kutilgan «{want}»)')
        ok(not bad, f'{len(CASES) - len(bad)}/{len(CASES)} qoida toʻgʻri (uz/ru/en: bosh harf, ?/., vergul, ovozli buyruqlar)' + ('' if not bad else ':\n     ' + '\n     '.join(bad)))
        ok(pg.evaluate("__dictPost('как дела','ru',{punct:false})") == 'как дела', '«Avto tinish» oʻchiq — matn oʻzgarmaydi (ru)')
        # asosiy ekran: ruscha diktovka natijasi fmt() orqali
        pg.evaluate("()=>document.querySelector('#langs [data-l=\"ru\"]').click()"); pg.wait_for_timeout(200)
        pg.evaluate("()=>document.getElementById('mic').click()"); pg.wait_for_timeout(250)
        pg.evaluate("()=>{clearInterval(window.__recT);App.onResult(JSON.stringify({text:'где ты был вчера'}))}"); pg.wait_for_timeout(150)
        v = pg.evaluate("document.getElementById('text').value")
        ok(v.endswith('Где ты был вчера?'), f'asosiy ekran (ru): «{v[-40:]}»')
        pg.evaluate("()=>document.getElementById('mic').click()"); pg.wait_for_timeout(1700)  # ext76: toʻxtatgandan keyin 1,5 s himoya
        pg.evaluate("()=>document.querySelector('#langs [data-l=\"en\"]').click()"); pg.wait_for_timeout(200)
        pg.evaluate("()=>document.getElementById('mic').click()"); pg.wait_for_timeout(250)
        pg.evaluate("()=>{clearInterval(window.__recT);App.onResult(JSON.stringify({text:'i think it works but i am not sure'}))}"); pg.wait_for_timeout(150)
        v = pg.evaluate("document.getElementById('text').value")
        ok(v.endswith('I think it works, but I am not sure.'), f'asosiy ekran (en): «{v[-45:]}»')
        pg.evaluate("()=>document.getElementById('mic').click()"); pg.wait_for_timeout(400)
        # qayd muharriri (ext37/ext107): inglizcha diktovka
        pg.evaluate("__o37.edit(null,{title:'t112'})"); pg.wait_for_timeout(400)
        pg.evaluate("__o37.startDict('en')"); pg.wait_for_timeout(300)
        pg.evaluate("()=>{clearInterval(window.__recT);App.onResult(JSON.stringify({text:'where is the station'}))}"); pg.wait_for_timeout(150)
        pg.evaluate("__o37.stopDict()"); pg.wait_for_timeout(400)
        body = pg.evaluate("document.getElementById('qeB').innerText")
        ok('Where is the station?' in body, f'qayd muharriri (en): «{body.strip()[-60:]}»')
        # sozlamalar: «Ovozli buyruqlar» qatori
        pg.evaluate("()=>{try{__o37.closeEd()}catch(e){};__o20.navTo('hub');document.getElementById('hubSet').click()}"); pg.wait_for_timeout(500)
        ok(pg.locator('#sdCmd112').count() == 1 and pg.get_attribute('#sdCmd112', 'aria-label'), 'Sozlamalar → Diktovka: «Ovozli buyruqlar» qatori (aria-label bilan)')
        pg.evaluate("()=>document.getElementById('sdCmd112').click()"); pg.wait_for_timeout(300)
        t = pg.inner_text('#pkSheet')
        ok('точка' in t and 'comma' in t and 'vergul' in t, 'buyruqlar roʻyxati uch tilda')
        # ru/en tarjima
        pg.evaluate("localStorage.setItem('uiLang',JSON.stringify('ru'))"); pg.reload(); pg.wait_for_timeout(1800)
        pg.evaluate("()=>{__o20.navTo('hub');document.getElementById('hubSet').click()}"); pg.wait_for_timeout(500)
        rt = pg.evaluate("(document.getElementById('sdCmd112')||{}).innerText||''")
        ok('Голосовые команды' in rt and 'интернета' in rt and 'на узбекском' in pg.evaluate("document.getElementById('sdPun').innerText"), f'ruscha tarjima: «{rt[:60]}»')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(OUT)
    except Exception: pass
print(('t112: ✓ hammasi joyida' if not fails else 't112: ✗ %d kamchilik' % len(fails)))
print('FAILS:', len(fails))
sys.exit(1 if fails else 0)
