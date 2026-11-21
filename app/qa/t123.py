"""11.13 · ext123: Ovoza English — bosh ekranda «Bugungi reja · 10 daqiqa» (5 soʻz, talaffuz — __o100.start, tinglash — diktant)
✓ belgilari bilan; talaffuz bahosi kunlar boʻyicha saqlanadi, «Talaffuz natijalari» — 14 kunlik diagramma va haftalik oʻrtacha.
Ishga tushirish: python3 qa/t123.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
S = Server(int(os.environ.get('QA_PORT', '8923')))
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        name = S.build('english', '123'); ok(bool(name), 'english yigʻildi')
        # 10 kunlik tarix (har kuni 2 urinish) — oldingi versiyalardan qolgan maʼlumot emas, sinov uchun
        seed = "(()=>{if(localStorage.getItem('prh123'))return;const h={};const t=new Date();for(let i=1;i<=10;i++){const d=new Date(t.getFullYear(),t.getMonth(),t.getDate()-i);const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');h[k]=[2*(50+i*3),2]}localStorage.setItem('prh123',JSON.stringify(h))})();"
        pg = S.page(b, name, errs=errs, ls=seed, wait=2800)
        ok(pg.locator('#pl123').count() == 1 and pg.is_visible('#pl123'), 'bosh ekranda «Bugungi reja · 10 daqiqa» kartasi')
        items = pg.evaluate("[...document.querySelectorAll('#pl123 .pl123i')].map(b=>b.innerText.replace(/\\s+/g,' '))")
        ok(len(items) == 3 and '5' in items[0] and 'alaffuz' in items[1] and 'iktant' in items[2], '3 band: 5 soʻz, talaffuz, tinglash (%s)' % items)
        ok(not pg.is_visible('#hubLesson'), 'eski «Bugungi dars» bloki takrorlanmaydi')
        ok('0/3' in pg.inner_text('#pl123 .pl123h'), 'holat 0/3')
        # talaffuz — ext100 orqali
        pg.evaluate("window.__o100.__s=window.__o100.start;window.__prCalls=[];window.__o100.start=(c,t)=>{window.__prCalls.push([c&&c.length,t])}")
        pg.click('#pl123 [data-i="1"]'); pg.wait_for_timeout(200)
        ok(pg.evaluate("window.__prCalls.length") == 1 or pg.is_visible('#pr'), 'talaffuz bandi → ext100 mashqi (1 bosish)')
        # bugun 5 ta talaffuz va 5 ta diktant bajarildi deb belgilaymiz (statistika)
        pg.evaluate("""(()=>{const k=new Date();const key=k.getFullYear()+'-'+String(k.getMonth()+1).padStart(2,'0')+'-'+String(k.getDate()).padStart(2,'0');const s=JSON.parse(localStorage.getItem('stats')||'{}');s[key]=Object.assign(s[key]||{},{pr:5,d:5});localStorage.setItem('stats',JSON.stringify(s))})()""")
        pg.evaluate("__o123.record(80);__o123.record(90)")
        pg.reload(); pg.wait_for_timeout(2800)
        ok('2/3' in pg.inner_text('#pl123 .pl123h'), 'bajarilganlar ✓ bilan: 2/3')
        ok(pg.locator('#pl123 .pl123i.ok').count() == 2, '2 band ✓ belgisi bilan')
        lab = pg.get_attribute('#pl123 [data-i="1"]', 'aria-label')
        ok(lab and 'bajarildi' in lab, 'band aria-label holatni aytadi (%s)' % lab)
        pg.click('#pl123h'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#prh123'), '«Talaffuz natijalari» ekrani')
        bars = pg.evaluate("document.querySelectorAll('#prh123 svg.ph123c rect:not(.b0)').length")
        ok(bars >= 7, '14 kunlik diagrammada ≥ 7 kun natijasi (%d)' % bars)
        ok(pg.locator('.ph123w li').count() == 4, 'haftalik oʻrtacha — 4 hafta')
        t = pg.inner_text('#phBody')
        ok(pg.evaluate("__o123.series(1)[0].avg") == 85 and '85' in pg.evaluate("[...document.querySelectorAll('#prh123 svg text.vl')].map(x=>x.textContent).join(',')"), 'bugungi natija (80, 90 → 85) diagrammada')
        ok(bool(pg.get_attribute('#prh123 svg.ph123c', 'aria-label')), 'diagramma ekran oʻquvchi uchun tavsiflangan (aria-label)')
        pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        ok(not pg.is_visible('#prh123') and pg.is_visible('#hub'), '«Orqaga» — bosh ekranga')
        # prDone yozib boradi
        n0 = pg.evaluate("Object.values(JSON.parse(localStorage.getItem('prh123'))).reduce((a,v)=>a+v[1],0)")
        pg.evaluate("window.__o100.start=window.__o100.__s||window.__o100.start")
        ok(n0 >= 22, 'tarixda urinishlar soni saqlangan (%d)' % n0)
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t123:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
