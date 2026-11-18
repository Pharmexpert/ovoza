"""11.9 · ext96 sinovi (Ovoza Diary): ilova qulfi (PIN/barmoq izi), kalendar koʻrinishi, «Shu kuni» xotirasi.
Ishga tushirish: python3 qa/t100.py"""
import os, subprocess, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8900'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


NOW = int(time.time() * 1000)
DAY = 86400000
NOTES = ("(()=>{const now=Date.now(),y=new Date(now);const old=new Date(now);old.setFullYear(y.getFullYear()-1);"
         "const db={v:1,notes:[{id:'n1',title:'Bugungi kun',created:now,updated:now,prev:'Bugun ajoyib kun'},"
         "{id:'n2',title:'Kecha',created:now-86400000,updated:now-86400000,prev:'Kecha'},"
         "{id:'n3',title:'Bir yil oldin',created:old.getTime(),updated:old.getTime(),prev:'Oʻtgan yili shu kuni'}],folders:[]};"
         "Native.save('qd_index.json',JSON.stringify(db));0})()")
out = os.path.join(ASSETS, '_t100.html')
try:
    subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT='diary', OUT_HTML=out), capture_output=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');"
                           "window.__auth=0;Native.secHas=()=>true;Native.secAvail=()=>1;Native.secStore=()=>{};"
                           "Native.secAuth=(id,t,s)=>{window.__auth++;setTimeout(()=>App.onAuth(id,'ok',window.__pin||'1234'),20)};0")
        pg.goto(f'http://127.0.0.1:{PORT}/_t100.html'); pg.wait_for_timeout(2000)
        pg.evaluate(NOTES); pg.evaluate("__o37.load&&__o37.load()")
        pg.evaluate("window.qdOpen&&qdOpen()"); pg.wait_for_timeout(600)
        ok(pg.locator('#dCalWrap .dcal').count() == 1, 'kalendar koʻrsatildi')
        n = pg.evaluate("[...document.querySelectorAll('#dCalWrap .dcd.has')].length")
        ok(n >= 2, f'yozuvli kunlar belgilandi ({n})')
        ok(pg.locator('#dCalWrap .dcd.now').count() == 1, 'bugungi kun ajratildi')
        pg.evaluate("document.querySelector('#dPrev').click()"); pg.wait_for_timeout(300)
        ok(pg.locator('#dCalWrap .dcal').count() == 1, 'oldingi oyga oʻtildi')
        pg.evaluate("document.querySelector('#dNext').click()"); pg.wait_for_timeout(300)
        ok(pg.locator('#dAgo').count() == 1 and 'Shu kuni' in pg.inner_text('#dAgo'), '«Shu kuni · 1 yil oldin» kartasi')
        pg.evaluate("document.querySelector('#dAgo').click()"); pg.wait_for_timeout(500)
        ok(pg.evaluate("(document.getElementById('qeT')||{}).value") == 'Bir yil oldin', 'kartaga bosilsa oʻsha yozuv ochildi')
        pg.evaluate("__o37.closeEd&&__o37.closeEd()"); pg.wait_for_timeout(300)
        # qulf
        ok(pg.evaluate("__o96.on()") is False, 'qulf odatda oʻchiq')
        pg.evaluate("__o96.set(true);0"); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(200)
        pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(300)
        ok(pg.locator('#dlVeil').count() == 1, 'fonga oʻtganda kundalik berkitildi')
        ok(pg.evaluate("document.documentElement.classList.contains('dlock')"), 'yozuvlar xiralashtirildi (dlock)')
        pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(700)
        ok(pg.locator('#qlPin').count() == 1, 'qaytganda PIN oʻrnatish/kiritish oynasi chiqdi')
        pg.evaluate("window.__pin='4321';0"); pg.fill('#qlP1', '4321'); pg.fill('#qlP2', '4321'); pg.evaluate("document.getElementById('qlYes').click()"); pg.wait_for_timeout(800)
        ok(pg.locator('#dlVeil').count() == 0 and pg.evaluate("__qdL.state().key") is True, 'PIN oʻrnatilgach kundalik ochildi')
        pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(300)
        pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(800)
        ok(pg.evaluate("__auth") >= 1, 'keyingi qaytishda barmoq izi soʻraldi (N.secAuth)')
        pg.wait_for_timeout(600)
        ok(pg.locator('#dlVeil').count() == 0, 'barmoq izi bilan ochildi')
        # 11.9: kunlik eslatma matni va PDF kitobcha
        pg.evaluate("window.__rt=[];Native.setReminderText=(a,b)=>{__rt.push([a,b])};0")
        pg.evaluate("__o96.remindText()"); pg.wait_for_timeout(300)
        rt = pg.evaluate("__rt")
        ok(rt and 'Kundalik' in rt[-1][0] and ('kundalik' in rt[-1][1].lower() or 'yozuv' in rt[-1][1].lower()), f'eslatma matni kundalik uchun: {rt and rt[-1]}')
        pg.evaluate("window.__pdf=[];Native.saveB64=(n,m,d)=>{__pdf.push([n,m,d.length])};0")
        pg.evaluate("__o96.book()"); pg.wait_for_timeout(2500)
        P = pg.evaluate("__pdf")
        ok(len(P) == 1 and P[0][0].endswith('.pdf') and P[0][2] > 4000, f'PDF kitobcha saqlandi: {P and P[0][:2]}')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(out)
    except Exception: pass
print('t100:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
