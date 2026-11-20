"""11.10 · modern minimal qobiq (ext97, ext80, ext50, ext60, ext66):
bezaksiz bosh ekran, Sozlamalar roʻyxati → boʻlim, koʻrinadigan «Katta lugʻat» (mavzular, A–Z, qidiruv), qisqa birinchi kirish, tovushsiz ilova.
Ishga tushirish: python3 qa/t101.py"""
import os, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8901'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []; outs = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


DONE = "localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');0"
AC = "try{localStorage.removeItem('set97flat')}catch(e){};window.__acN=0;for(const k of ['AudioContext','webkitAudioContext']){const C=window[k];if(C)window[k]=function(){window.__acN++;return new C()}}"


def build(prod):
    out = os.path.join(ASSETS, '_t101_%s.html' % prod); outs.append(out)
    subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=prod, OUT_HTML=out), capture_output=True)
    return '_t101_%s.html' % prod


def page(b, html, errs, init):
    pg = b.new_context(viewport={'width': 360, 'height': 780}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
    pg.add_init_script(AC); pg.add_init_script(init)
    pg.goto(f'http://127.0.0.1:{PORT}/{html}'); pg.wait_for_timeout(2300); return pg


try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        # ---------- Ovoza: bosh ekran ----------
        pg = page(b, build('ovoza'), errs, DONE)
        pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(700)
        ok(pg.evaluate("!document.querySelector('#hero80 .g80')&&!document.querySelector('#hero80 svg rect[transform]')"), 'bosh ekranda girih (sharqona) bezagi yoʻq')
        ok(pg.evaluate("getComputedStyle(document.getElementById('orb80')).animationName") == 'none', 'asosiy karta aylanmaydi/pulslamaydi (tinch)')
        ok(pg.inner_text('#orb80 .h80c').strip() == 'Gapirib yozish' and pg.locator('#hero80 .q80').count() == 3, 'bitta asosiy amal + uchta tezkor tugma')
        r = pg.evaluate("(()=>{const r=document.getElementById('orb80').getBoundingClientRect();return [r.width,r.height,r.bottom]})()")
        ok(r[0] >= 300 and r[1] >= 160 and r[2] < 400, f'asosiy karta katta va birinchi ekranda ({r})')
        ok(pg.is_visible('#sum97') and not pg.is_visible('#hubSum'), 'kunlik reja bitta ixcham qatorda (yigʻilgan)')
        h0 = pg.evaluate("document.querySelector('#hub .scroll').scrollHeight")
        ok(h0 <= 780, f'bosh menyu bir ekranga sigʻadi ({h0}px ≤ 780)')
        pg.click('#sum97'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#hubSum') and pg.get_attribute('#sum97', 'aria-expanded') == 'true', 'qator bosilganda reja ochiladi')
        pg.click('#sum97'); pg.wait_for_timeout(300)
        # ---------- Sozlamalar ----------
        pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(800)
        ks = pg.evaluate("[...document.querySelectorAll('#nav97 .n97')].map(b=>b.dataset.k)")
        ok(ks == ['acc', 'look', 'voice', 'learn', 'ntf', 'priv', 'help'], f'Sozlamalar — 7 qatorli roʻyxat ({ks})')
        sh = pg.evaluate("document.getElementById('setBody').scrollHeight")
        ok(sh <= 780, f'Sozlamalar bir ekranga sigʻadi ({sh}px; ilgari ≈ 5950px)')
        ok(pg.evaluate("[...document.querySelectorAll('#setBody>.stg')].every(g=>!g.offsetParent)"), 'boʻlimlar yopiq — faqat roʻyxat koʻrinadi')
        ok(pg.locator('#sndSec').count() == 0 and pg.locator('#stg_snd').count() == 0, '«Tovushlar» boʻlimi yoʻq')
        pg.click('#nav97 .n97[data-k=help]'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#stg_help') and not pg.is_visible('#nav97') and pg.inner_text('#set .top h2').strip() == 'Yordam va ilova haqida', 'boʻlim alohida sahifa sifatida ochildi (sarlavha almashdi)')
        ok(pg.is_visible('#stGuide') and pg.is_visible('#stUpd') and pg.is_visible('#sgAb'), '«Yordam» va «Ilova haqida» birlashtirilgan')
        ok(pg.locator('#adv97 #sgDiag').count() == 1 and not pg.is_visible('#sgDiag'), '«Diagnostika» — «Qoʻshimcha» ostida (yopiq)')
        pg.click('#setBack'); pg.wait_for_timeout(300)
        ok(pg.is_visible('#nav97') and pg.evaluate("document.getElementById('set').classList.contains('on')") and pg.inner_text('#set .top h2').strip() == 'Sozlamalar', '«Orqaga» — roʻyxatga qaytdi (Sozlamalar yopilmadi)')
        pg.click('#nav97 .n97[data-k=ntf]'); pg.wait_for_timeout(300)
        ok(pg.is_visible('#sgVib'), '«Tebranishlar» — Bildirishnomalar ichida')
        ok(pg.evaluate("App.back()") is True and pg.is_visible('#nav97'), 'telefonning «Orqaga» tugmasi ham roʻyxatga qaytaradi')
        pg.click('#nav97 .n97[data-k=learn]'); pg.wait_for_timeout(300)
        ok(pg.locator('#stg_learn .sec.c97.closed97').count() >= 3 and pg.is_visible('#sdPun'), 'uzun boʻlimda kichik boʻlimlar yopiq sarlavhalar, diktovka qatorlari koʻrinadi')
        pg.click('#setBack'); pg.wait_for_timeout(200); pg.click('#setBack'); pg.wait_for_timeout(300)
        ok(not pg.evaluate("document.getElementById('set').classList.contains('on')"), 'roʻyxatdan «Orqaga» — Sozlamalar yopildi')
        pg.evaluate("__o65.setGo('ntf')"); pg.wait_for_timeout(700)
        ok(pg.is_visible('#stg_ntf') and not pg.is_visible('#nav97') and pg.is_visible('#remOn'), 'boshqa ekrandan havola (Profil → «Eslatmalar») kerakli boʻlimni ochadi')
        pg.click('#setBack'); pg.wait_for_timeout(200); pg.click('#setBack'); pg.wait_for_timeout(300)
        # ---------- Katta lugʻat ----------
        pg.evaluate("__o20.navTo('lib')"); pg.wait_for_timeout(900)
        n = pg.evaluate("__o90.idx().n")
        ok(pg.is_visible('#big97go') and ('%d' % n)[:3] in pg.inner_text('#big97go').replace(' ', ''), f'Lugʻat ekranida «Katta lugʻat» qatori va soni ({n})')
        pg.click('#big97go'); pg.wait_for_timeout(700)
        ok(pg.is_visible('#big97') and pg.locator('#bgBody .t97').count() >= 40, f"mavzular roʻyxati ({pg.locator('#bgBody .t97').count()} ta)")
        pg.evaluate("document.querySelector('#bgBody [data-th=tib]').click()"); pg.wait_for_timeout(500)
        ok(pg.locator('#bgBody .w97[data-w]').count() >= 100, 'mavzu ichida soʻzlar roʻyxati')
        w = pg.evaluate("document.querySelector('#bgBody .w97[data-w]').dataset.w"); pg.evaluate("document.querySelector('#bgBody .w97[data-w]').click()"); pg.wait_for_timeout(600)
        ok(pg.locator('#bgBody li.lx90').count() == 1 and w in pg.inner_text('#bgBody li.lx90 .en'), f'soʻz bosilganda toʻliq karta ({w})')
        ok(pg.evaluate("App.back()") is True and pg.locator('#bgBody .w97[data-w]').count() >= 100, '«Orqaga» — mavzu roʻyxatiga')
        pg.evaluate("App.back()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelector('.seg97 [data-t=az]').click()"); pg.wait_for_timeout(600)
        ok(pg.locator('.az97 button').count() == 26 and pg.locator('#bgBody .w97[data-w]').count() > 50, 'A–Z boʻyicha varaqlash')
        pg.evaluate("document.querySelector('.az97 [data-l=q]').click()"); pg.wait_for_timeout(600)
        ok(pg.evaluate("document.querySelector('#bgBody .w97[data-w]').dataset.w[0].toLowerCase()") == 'q', 'harf tanlanganda shu harfdagi soʻzlar')
        pg.fill('#bgQ', 'resilience'); pg.wait_for_timeout(700)
        ok(pg.locator('#bgBody li.lx90').count() == 1 and 'resilience' in pg.inner_text('#bgBody li.lx90 .en'), 'inglizcha qidiruv — toʻliq karta')
        pg.fill('#bgQ', 'kitob'); pg.wait_for_timeout(700)
        ok(pg.evaluate("[...document.querySelectorAll('#bgBody .w97[data-w]')].some(b=>b.dataset.w==='book')"), 'oʻzbekcha qidiruv («kitob» → book)')
        pg.fill('#bgQ', ''); pg.wait_for_timeout(400); pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        ok(not pg.is_visible('#big97') and pg.is_visible('#lib'), 'ekran yopildi — Lugʻatga qaytdi')
        ok(pg.evaluate('window.__acN') == 0, 'butun sessiyada hech qanday tovush yaratilmadi (AudioContext = 0)')
        # ---------- birinchi kirish ----------
        pg = page(b, '_t101_ovoza.html', errs, "localStorage.setItem('onbForce','1');0")
        ok(pg.evaluate("document.getElementById('onb').classList.contains('on')") and pg.locator('#onb .onbS').count() == 0 and pg.locator('#onb .w97f li').count() == 3, 'birinchi kirish: slaydlarsiz bitta ekran, 3 ta imkoniyat')
        ok(pg.locator('#onbMore').count() == 0 and pg.inner_text('#onbNext').strip() == 'Boshlash' and pg.locator('#onbMus').count() == 0, 'bitta tugma — «Boshlash» (musiqa tugmasi yoʻq)')
        ok(pg.evaluate("getComputedStyle(document.querySelector('.w97logo span')).animationName") != 'none', 'belgi jonli (animatsiya)')
        pg.click('#onbNext'); pg.wait_for_timeout(600)
        ok(not pg.is_visible('#gate') and pg.is_visible('#onbLater') and 'Hisobsiz' in pg.inner_text('#onbLater'), 'hisob qadami: kirish oynasi oʻzi ochilmaydi, «Hisobsiz davom etish» koʻrinadi')
        pg.click('#onbNext'); pg.wait_for_timeout(600)
        gy = pg.evaluate("(()=>{const r=document.getElementById('gtLater').getBoundingClientRect();return [r.top,r.bottom]})()")
        ok(pg.is_visible('#gate') and gy[0] >= 0 and gy[1] < 120, f'kirish oynasida «Keyinroq» yuqorida, varaqlamasdan koʻrinadi ({gy})')
        pg.click('#gtLater'); pg.wait_for_timeout(700)
        ok(pg.is_visible('#onbPu'), '«Keyinroq» → maqsad tanlash (Ovoza)')
        pg.evaluate("document.querySelector('#onbPu [data-p=dict]').click()"); pg.click('#onbNext'); pg.wait_for_timeout(1300)
        ok(not pg.evaluate("document.getElementById('onb').classList.contains('on')") and pg.evaluate("!!localStorage.getItem('onb')"), 'til oʻrganilmasa — maqsad/xulosa oynalarisiz toʻgʻridan-toʻgʻri ilovaga (4 bosish)')
        ok(pg.evaluate('window.__acN') == 0, 'birinchi kirishda musiqa/tovush yoʻq')
        # ---------- English ----------
        errs2 = []
        pg = page(b, build('english'), errs2, DONE)
        pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(700)
        ok('Bugungi dars' in pg.inner_text('#orb80') and not pg.is_visible('#hubLesson'), 'English: asosiy karta — bugungi dars (takroriy tugma yashirilgan)')
        pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(800); pg.click('#nav97 .n97[data-k=learn]'); pg.wait_for_timeout(300)
        ok(pg.locator('#sdPun').count() == 0 and pg.locator('#sgLv').count() == 1 and pg.inner_text('#set .top h2').strip() == 'Oʻrganish', 'English sozlamalarida diktovka qatorlari yoʻq')
        pg = page(b, '_t101_english.html', errs2, "localStorage.setItem('onbForce','1');0")
        pg.click('#onbNext'); pg.wait_for_timeout(500); pg.click('#onbLater'); pg.wait_for_timeout(600)
        ok(pg.is_visible('#onbLt') and pg.is_visible('#onbLm'), 'English: 3-qadam — daraja (test yoki oʻzim tanlayman)')
        pg.click('#onbLm'); pg.evaluate("document.querySelector('#onbLv [data-v=A2]').click()"); pg.wait_for_timeout(700)
        ok(pg.is_visible('#onbFin') and pg.locator('#onb .onbCard.plan').count() == 1 and pg.locator('#gLv').count() == 0, '«Maqsad» soʻrovnomasi soʻralmaydi — tayyor reja koʻrsatiladi')
        ok('A2 → B1' in pg.inner_text('#onb .onbCard.plan'), 'reja: keyingi daraja avtomatik (A2 → B1)')
        pg.click('#onbFin'); pg.wait_for_timeout(1300)
        ok(not pg.evaluate("document.getElementById('onb').classList.contains('on')"), 'English: 5 bosishda ilovaga')
        # ---------- Reader ----------
        errs3 = []
        pg = page(b, build('reader'), errs3, DONE)
        pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(700)
        ok(pg.inner_text('#orb80 .h80c').strip() == 'Oʻqib berish' and pg.locator('#q80lib').count() == 1, 'Reader: asosiy karta — «Oʻqib berish» (mikrofon emas)')
        pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(800)
        pg.click('#nav97 .n97[data-k=learn]'); pg.wait_for_timeout(300)
        ok(pg.locator('#gTarget').count() == 0 and pg.locator('#sdPun').count() == 0, 'Reader sozlamalarida oʻquv maqsadi va diktovka yoʻq')
        pg.evaluate("__o20.navTo('lib')"); pg.wait_for_timeout(800)
        ok(pg.is_visible('#big97go'), 'Reader: «Katta lugʻat» qatori koʻrinadi')
        pg = page(b, '_t101_reader.html', errs3, "localStorage.setItem('onbForce','1');0")
        pg.click('#onbNext'); pg.wait_for_timeout(500); pg.click('#onbLater'); pg.wait_for_timeout(1300)
        ok(not pg.evaluate("document.getElementById('onb').classList.contains('on')"), 'Reader: birinchi kirish — 2 bosish')
        ok(not errs and not errs2 and not errs3, f'JS xatosi yoʻq ({(errs + errs2 + errs3)[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    for o in outs:
        try: os.remove(o)
        except Exception: pass
print('t101:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
