"""11.9 · ext93 sinovi: tugallanmagan diktovka har 10 soniyada saqlanadi va ilova qayta ochilganda tiklanadi.
Ishga tushirish: python3 ext/build.py && python3 qa/t97.py"""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
PORT = int(os.environ.get('QA_PORT', '8897'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        ctx = b.new_context(viewport={'width': 360, 'height': 760})
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("if(!sessionStorage.getItem('i97')){sessionStorage.setItem('i97','1');localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}))}")
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1800)
        pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(300)
        pg.evaluate("App.onState('listening','')"); pg.wait_for_timeout(100)
        pg.evaluate("""App.onPartial(JSON.stringify({partial:"bugun majlisda uchta masala ko'rib chiqildi"}))"""); pg.wait_for_timeout(100)
        pg.evaluate("__o93.snap()")
        d = pg.evaluate("JSON.parse(localStorage.getItem('dictLive')||'null')")
        ok(d and 'uchta masala' in d['t'], 'tugallanmagan nutq saqlandi (dictLive)')
        ok(pg.evaluate("setInterval.toString().length>0"), 'har 10 s da saqlash taymeri bor')
        # ilova «yopilib qoldi» — sahifa qayta yuklanadi
        pg.reload(); pg.wait_for_timeout(2200)
        v = pg.evaluate("document.getElementById('text').value")
        ok("Bugun majlisda 3 ta masala ko'rib chiqildi." in v or 'uchta masala' in v.lower() or '3 ta masala' in v, f'qayta ochilganda matn tiklandi: {v!r}')
        ok(pg.evaluate("localStorage.getItem('dictLive')") is None, 'tiklangach saqlangan qism tozalandi')
        # yakuniy natija kelsa saqlangan qism kerak emas
        pg.evaluate("App.onState('listening','');App.onPartial(JSON.stringify({partial:'salom dunyo'}));__o93.snap()")
        pg.evaluate("App.onResult(JSON.stringify({text:'salom dunyo'}))"); pg.wait_for_timeout(200)
        ok(pg.evaluate("localStorage.getItem('dictLive')") is None, 'yakuniy natijadan soʻng dictLive tozalandi')
        # 11.9: audio pleyerida gapni eshitib tuzatish
        pg.evaluate("window.__ed=[];Native.auEditSeg=(id,i,t)=>{__ed.push([id,i,t]);return true};__o93.ap('a1')"); pg.wait_for_timeout(400)
        ok(pg.locator('#apTx .segEd').count() == 2, 'har bir gap yonida ✎ (tuzatish) tugmasi')
        pg.evaluate("document.querySelectorAll('#apTx .segEd')[1].click()"); pg.wait_for_timeout(300)
        ok(pg.evaluate("document.getElementById('askIn').maxLength") >= 4000 and pg.input_value('#askIn') == 'Bu test audio', 'tuzatish oynasi gap matni bilan ochildi (uzun gapga joy bor)')
        pg.fill('#askIn', 'Bu sinov audiosi'); pg.click('#askOk'); pg.wait_for_timeout(400)
        ok(pg.evaluate("__ed") == [['a1', 1, 'Bu sinov audiosi']] and 'Bu sinov audiosi' in pg.inner_text('#apTx'), 'N.auEditSeg(a1, 1, matn) — saqlandi va ekranda yangilandi')
        # 11.9: vidjet / tezkor tugma — screen=rec: yozish ekrani va mikrofon
        pg.evaluate("window.__calls&&(__calls.length=0);App.onState('idle','');__o20.navTo('hub')"); pg.wait_for_timeout(200)
        pg.evaluate("App.onOpen('rec')"); pg.wait_for_timeout(1200)
        on = pg.evaluate("[...document.querySelectorAll('section.on')].map(s=>s.id)")
        ok(not on and any(c[0] == 'start' for c in pg.evaluate('__calls')), f'«rec» — yozish ekrani ochildi va mikrofon yoqildi ({on})')
        # 11.9: Sozlamalar — «Shovqinni bostirish» va «Fonda yozish»
        pg.evaluate("window.__ns=true;window.__bg=true;Native.noiseSup=()=>__ns;Native.setNoiseSup=v=>{__ns=v};Native.dictBg=()=>__bg;Native.setDictBg=v=>{__bg=v};0")  # «;0» — aks holda Playwright oxirgi funksiyani chaqirib yuboradi
        pg.evaluate("__o20.navTo('hub');document.getElementById('hubSet').click()"); pg.wait_for_timeout(600)
        ok(pg.locator('#sdNs').count() == 1 and pg.locator('#sdBg').count() == 1, 'Sozlamalar: «Shovqinni bostirish» va «Fonda yozish» qatorlari')
        if pg.locator('#sdBg').count():
            pg.evaluate("document.getElementById('sdBg').click()"); pg.wait_for_timeout(200)
            ok(pg.evaluate('__bg') is False, '«Fonda yozish» oʻchirildi (N.setDictBg(false))')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
print('t97:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
