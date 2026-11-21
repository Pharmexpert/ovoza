"""11.13 · ext121: «Bugun takrorlash» — saqlangan soʻzlar (lib, Soʻz daftari, shaxsiy lugʻat) 1/3/7/14/30 kunlik oraliqlarda,
«Bilaman»/«Yana», bosh ekran kartasi (1 bosishda), kunlik eslatma vaqti (mavjud N.setReminder), bildirishnoma → screen=review.
English, Reader va Ovoza. Ishga tushirish: python3 qa/t121.py"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
S = Server(int(os.environ.get('QA_PORT', '8921')))
DAY = 86400000
now = int(time.time() * 1000)
WNB = json.dumps({'colls': {'c1': {'title': 'Kitob', 'words': [
    {'w': 'resilience', 'l': 'en', 'tr': 'chidamlilik · устойчивость', 'at': now - 2 * DAY, 'ctx': 'Resilience is key.'},
    {'w': 'serendipity', 'l': 'en', 'tr': 'baxtli tasodif', 'at': now - 3 * DAY},
    {'w': 'today', 'l': 'en', 'tr': 'bugun', 'at': now - 1000}], 'at': now}}})
MY = json.dumps([{'id': 'm1', 'at': now - 5 * DAY, 'src': 'uz', 'uz': 'farmakopeya', 'ru': 'фармакопея', 'en': 'pharmacopoeia'}])
LSI = "localStorage.setItem('wnb',%s);localStorage.setItem('myLex',%s);" % (json.dumps(WNB), json.dumps(MY))
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        for prod in ('reader', 'english', 'ovoza'):
            name = S.build(prod, '121'); ok(bool(name), prod + ': yigʻildi')
            pg = S.page(b, name, errs=errs, ls=LSI)
            n = pg.evaluate("__o121.dueToday()")
            ok(n == 3, prod + ': bugun 3 ta soʻz (bugun saqlangan soʻz — ertaga) [%s]' % n)
            pg.wait_for_timeout(500)
            ok(pg.locator('#srs121c').count() == 1 and pg.is_visible('#srs121c'), prod + ': bosh ekranda «Bugun takrorlash · 3» kartasi')
            if prod != 'reader':
                pg.close(); continue
            pg.wait_for_timeout(900); rt = pg.evaluate("(window.__nat.setReminderText||[]).slice(-1)[0]")
            ok(rt and rt[0] == 'Bugun takrorlash: 3 ta soʻz', 'kunlik eslatma matnida takrorlanadigan soʻzlar soni (%s)' % rt)
            pg.click('#srs121c'); pg.wait_for_timeout(300)
            ok(pg.is_visible('#srs121'), 'karta → takrorlash (1 bosish)')
            w0 = pg.inner_text('#srW')
            pg.click('#srShow'); pg.wait_for_timeout(100)
            ok(pg.locator('#srA').count() == 1, '«Javobni koʻrsatish» — tarjima chiqdi')
            ok('ertaga' in pg.inner_text('#srAgain').lower() and 'ertaga' in pg.inner_text('#srKnow').lower(), 'tugmalarda keyingi oraliq koʻrsatilgan («ertaga»)')
            pg.click('#srKnow'); pg.wait_for_timeout(150)
            k = pg.evaluate("Object.values(JSON.parse(localStorage.getItem('srs121')))")
            ok(len(k) == 1 and k[0]['l'] == 1 and abs(k[0]['d'] - now - DAY) < 120000, '«Bilaman» → 1-bosqich, keyingisi 1 kundan keyin')
            pg.click('#srShow'); pg.wait_for_timeout(80); pg.click('#srAgain'); pg.wait_for_timeout(150)
            ok(pg.inner_text('#srN').strip().endswith('/4'), '«Yana» — soʻz shu mashgʻulot oxiriga qaytdi (3 → 4)')
            # bosqichlar: 1,3,7,14,30
            seq = pg.evaluate("""(()=>{const x=__o121.items().find(i=>i.w==='serendipity');const out=[];const S0=JSON.parse(localStorage.getItem('srs121')||'{}');delete S0[x.k];localStorage.setItem('srs121',JSON.stringify(S0));
              for(let i=0;i<6;i++)out.push(__o121.grade(x,true));out.push(__o121.grade(x,false));return out})()""")
            ok(seq == [1, 3, 7, 14, 30, 30, 1], 'oraliqlar 1, 3, 7, 14, 30 (30 da qoladi), «Yana» → 1 (%s)' % seq)
            for _ in range(6):
                if pg.locator('#srShow').count(): pg.click('#srShow'); pg.wait_for_timeout(60); pg.click('#srKnow'); pg.wait_for_timeout(60)
            ok(pg.locator('.sr121done').count() == 1, 'mashgʻulot tugadi — yakuniy ekran')
            pg.check('#srRemOn'); pg.fill('#srRemT', '08:15'); pg.dispatch_event('#srRemT', 'change'); pg.wait_for_timeout(150)
            r = pg.evaluate("(window.__nat.setReminder||[]).slice(-1)[0]")
            ok(r == [True, 8, 15], 'eslatma vaqti mavjud N.setReminder orqali (08:15) [%s]' % r)
            ok(json.loads(pg.evaluate("localStorage.getItem('rem')")) == {'on': True, 'h': 8, 'm': 15}, 'Sozlamalardagi «Kunlik eslatma» bilan bir xil (LS rem)')
            a11y = pg.evaluate("[...document.querySelectorAll('#srs121 button,#srs121 input')].filter(b=>!(b.getAttribute('aria-label')||b.textContent.trim()||b.closest('label'))).length")
            ok(a11y == 0, 'takrorlash ekranida nomsiz tugma yoʻq')
            pg.evaluate("App.back()"); pg.wait_for_timeout(300)
            ok(not pg.is_visible('#srs121'), '«Orqaga» — yopildi')
            # bildirishnoma matni va screen=review
            pg.evaluate("localStorage.removeItem('srs121');localStorage.removeItem('srs121day')")
            pg.evaluate("window.__nat.setReminderText=[];document.dispatchEvent(new Event('visibilitychange'))")
            pg.evaluate("App.onOpen('review')"); pg.wait_for_timeout(400)
            ok(pg.is_visible('#srs121') and pg.locator('#srShow').count() == 1, 'bildirishnoma (screen=review) → takrorlash ekrani')
            pg.close()
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t121:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
