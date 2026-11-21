"""11.13 · ext125: ixtiyoriy anonim foydalanish statistikasi (odatda OʻCHIQ; yoqilganda faqat funksiya nomlari va sonlari,
tasodifiy oʻrnatish ID, kuniga bir marta POST /api/usage) va Yordamda «Xato hisobotini yuborish» (JS xatolari halqa buferi ext27 →
mavjud /support kanali, oflaynda pochta qoralamasi). Server tekshiruvi: server/ovoza_admin/usage.py (fastapi siz).
Ishga tushirish: python3 qa/t125.py"""
import os, sys, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
HERE = os.path.dirname(os.path.abspath(__file__))
# --- server: kiruvchi maʼlumot tekshiruvi ---
spec = importlib.util.spec_from_file_location('usage', os.path.join(HERE, '..', 'server', 'ovoza_admin', 'usage.py'))
U = importlib.util.module_from_spec(spec); spec.loader.exec_module(U)
e, iid, app, ver, rows = U.parse({'iid': 'ab' * 16, 'app': 'reader', 'ver': '11.13.0<x>', 'days': [{'d': '2026-11-20', 'ev': {'scr:kr': 3, 'srs_known': 7.9, 'matn bilan': 1, 'x' * 60: 2, 'ok_bool': True, 'neg': -5}}, {'d': 'kecha', 'ev': {'a1': 1}}]})
ok(e is None and app == 'reader' and ver == '11.13.0x', 'server: toʻgʻri soʻrov qabul qilindi')
ok(sorted(rows) == [('2026-11-20', 'neg', 0), ('2026-11-20', 'scr:kr', 3), ('2026-11-20', 'srs_known', 7)], 'server: faqat qisqa ID kalitlar va butun sonlar (%s)' % rows)
ok(U.parse({'iid': 'dev-abcdef0123456789', 'app': 'reader', 'days': []})[0] == 'iid', 'server: qurilma ID si rad etiladi (faqat 32 hex)')
ok(U.parse({'iid': 'ab' * 16, 'app': 'x', 'days': []})[0] == 'app', 'server: nomaʼlum ilova rad etiladi')
ok(len(U.parse({'iid': 'ab' * 16, 'app': 'ovoza', 'days': [{'d': '2026-11-%02d' % i, 'ev': {'k%d' % j: 1 for j in range(300)}} for i in range(1, 20)]})[4]) == 14 * 200, 'server: ≤ 14 kun × ≤ 200 kalit')
api2 = open(os.path.join(HERE, '..', 'server', 'ovoza_admin', 'api2.py'), encoding='utf-8').read()
ok('@app.post("/api/usage")' in api2 and '_usage.parse(j)' in api2 and 'dev_hash(iid)' in api2, 'server: /api/usage api2.py da (xeshlangan ID)')
java = open(os.path.join(HERE, '..', 'src', 'uz', 'ovozxat', 'MainActivity.java'), encoding='utf-8').read()
ok('|usage)' in java or 'usage|' in java, 'Java: N.api oq roʻyxatida /usage (va lex_fix, stt_fix)')
S = Server(int(os.environ.get('QA_PORT', '8925')))
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        name = S.build('reader', '125'); ok(bool(name), 'reader yigʻildi')
        pg = S.page(b, name, errs=errs)
        ok(pg.evaluate("__o125.on()") is False, 'statistika odatda oʻchiq')
        pg.evaluate("document.querySelector('#tabbar [data-t=lib]').click()"); pg.wait_for_timeout(400)
        ok(pg.evaluate("localStorage.getItem('use125')") is None, 'oʻchiq: hech narsa sanalmaydi')
        pg.evaluate("window.__o51.set()"); pg.wait_for_timeout(600)
        ok(pg.locator('#stg_priv #use125sw').count() == 1 and pg.get_attribute('#use125sw', 'aria-checked') == 'false', 'Maxfiylik: kalit bor, oʻchiq (role=switch)')
        pg.click('#use125sw'); pg.wait_for_timeout(200)
        ok(pg.evaluate("__o125.on()") is True, 'foydalanuvchi yoqdi')
        iid = pg.evaluate("__o125.iid()")
        ok(len(iid) == 32 and all(c in '0123456789abcdef' for c in iid) and iid != pg.evaluate("Native.apiDevice()"), 'tasodifiy oʻrnatish ID (qurilma ID si emas)')
        pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        pg.evaluate("document.querySelector('#tabbar [data-t=qd]').click()"); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelector('#tabbar [data-t=lib]').click()"); pg.wait_for_timeout(400)
        pg.evaluate("__o125.count('srs_known');__o125.count('Mening shaxsiy matnim!');__o125.flush()")
        st = json.loads(pg.evaluate("localStorage.getItem('use125')"))
        day = list(st['days'].values())[0]
        ok(day.get('scr:qd', 0) >= 1 and day.get('scr:lib', 0) >= 1 and day.get('srs_known') == 1, 'ekran va funksiyalar sanaldi (%s)' % list(day)[:6])
        ok(not any(' ' in k for k in day), 'matn (boʻsh joyli qator) sanalmaydi')
        # kechagi kun yuboriladi (bugungi — ertaga)
        pg.evaluate("""(()=>{const s=JSON.parse(localStorage.getItem('use125'));s.days['2026-11-19']={'scr:kr':4};localStorage.setItem('use125',JSON.stringify(s));localStorage.removeItem('use125last');__o125.reload()})()""")
        pg.evaluate("window.__nat.api=[]"); r = pg.evaluate("__o125.send()"); pg.wait_for_timeout(200)
        calls = [c for c in pg.evaluate("window.__nat.api||[]") if c[1] == '/usage']
        ok(r is True and len(calls) == 1, 'kuniga bir marta /usage ga yuborildi (%s %s)' % (r, pg.evaluate("(window.__nat.api||[]).map(c=>c[1])")))
        if calls:
            body = json.loads(calls[0][2])
            ok(set(body) == {'iid', 'app', 'ver', 'days'} and body['app'] == 'reader' and body['iid'] == iid, 'yuborilgan maydonlar: iid, app, ver, days')
            ok([d['d'] for d in body['days']] == ['2026-11-19'], 'faqat tugagan kunlar yuborildi (bugungisi qoladi)')
        ok('2026-11-19' not in json.loads(pg.evaluate("localStorage.getItem('use125')"))['days'], 'yuborilgan kun telefondan oʻchirildi')
        ok(pg.evaluate("__o125.send()") is False, 'shu kuni qayta yuborilmaydi')
        pg.evaluate("window.__o51.set()"); pg.wait_for_timeout(500)
        pg.click('#use125sw'); pg.wait_for_timeout(200)
        ok(pg.evaluate("localStorage.getItem('use125')") is None, 'oʻchirilganda yigʻilganlar oʻchirildi')
        # xato hisoboti (Yordam)
        pg.evaluate("setTimeout(()=>{throw new Error('t125 sinov xatosi')},0)"); pg.wait_for_timeout(300)
        ok(len(pg.evaluate("window.__errLog()")) >= 1, 'JS xatosi halqa buferiga yozildi (window.onerror)')
        pg.evaluate("setTimeout(()=>{Promise.reject(new Error('t125 promise'))},0)"); pg.wait_for_timeout(300)
        ok(any(x['k'] == 'promise' for x in pg.evaluate("window.__errLog()")), 'unhandledrejection ham yoziladi')
        pg.evaluate("window.__o51.set()"); pg.wait_for_timeout(500)
        ok(pg.locator('#stg_help #err125').count() == 1, 'Yordam: «Xato hisobotini yuborish» qatori (Qoʻshimcha ostida emas)')
        pg.evaluate("window.__nat.api=[]"); pg.click('#err125'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#askSheet') and 'xatolar' in pg.inner_text('#askSheet').lower(), 'yuborishdan oldin nima yuborilishi koʻrsatiladi')
        ok(pg.evaluate("(window.__nat.api||[]).length") == 0, 'foydalanuvchi bosmaguncha yuborilmaydi')
        pg.click('#askOk'); pg.wait_for_timeout(500)
        sup = [c for c in pg.evaluate("window.__nat.api||[]") if c[1] == '/support']
        ok(len(sup) == 1 and 't125 sinov xatosi' in json.loads(sup[0][2])['diag']['report'], 'hisobot mavjud /support kanaliga yuborildi')
        # oflayn — pochta qoralamasi taklifi
        pg.evaluate("Native.isOnline=()=>false;window.__calls.length=0"); pg.click('#err125'); pg.wait_for_timeout(400); pg.click('#askOk'); pg.wait_for_timeout(500)
        ok(pg.is_visible('#askSheet') and 'pochta' in pg.inner_text('#askSheet').lower(), 'internet yoʻq: pochta qoralamasi taklif qilinadi')
        pg.click('#askOk'); pg.wait_for_timeout(200)
        ok(any(c[0] == 'openUrl' and str(c[1]).startswith('mailto:') for c in pg.evaluate("window.__calls")), 'pochta ilovasi qoralama bilan ochildi')
        ok(all('t125' in e for e in errs), 'kutilmagan JS xatosi yoʻq (%s)' % [e for e in errs if 't125' not in e][:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t125:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
