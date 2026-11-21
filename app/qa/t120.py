"""11.13 · ext120: Ovoza Diary — haftalik xulosa: dushanba 09:00 bildirishnomalari (N.noteRemind, 4 hafta oldindan),
bildirishnomadan ochilishi, haftaning birinchi ochilishida karta, xulosa ekrani (yozuvlar, kayfiyat, voqealar, teglar), sozlama.
Ishga tushirish: python3 qa/t120.py"""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
S = Server(int(os.environ.get('QA_PORT', '8920')))
SEED = r"""(()=>{const q=__o37;try{q.load()}catch(e){}const D=q.DB();const now=new Date();const mon=new Date(now.getFullYear(),now.getMonth(),now.getDate());mon.setDate(mon.getDate()-((mon.getDay()+6)%7)-7);
 const mk=(d,h,mood,title)=>{const t=new Date(mon.getTime());t.setDate(t.getDate()+d);t.setHours(h);D.notes.push({id:'w'+d+h,title,created:t.getTime(),updated:t.getTime(),mood,folder:'',prev:title})};
 mk(0,9,4,'Ish kuni #ish');mk(1,20,5,'Oila bilan kechki ovqat #oila');mk(2,21,4,'Majlis #ish');mk(4,8,2,'Charchadim');mk(6,12,0,'Dam olish #oila #ish');
 try{q.saveDB()}catch(e){}__calDB.perm=true;return D.notes.length})()"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        name = S.build('diary', '120'); ok(bool(name), 'diary yigʻildi')
        pg = S.page(b, name, errs=errs, cal=True, wait=3200)
        calls = pg.evaluate("window.__nat.noteRemind||[]")
        ids = [c[0] for c in calls]
        ok(all(('wk120_%d' % i) in ids for i in range(4)), 'keyingi 4 dushanbaga bildirishnoma rejalashtirildi')
        if calls:
            w = pg.evaluate("(t)=>{const d=new Date(t);return [d.getDay(),d.getHours(),d.getMinutes(),t>Date.now()]}", calls[0][3])
            ok(w == [1, 9, 0, True], 'bildirishnoma — dushanba 09:00, kelajakda (%s)' % w)
        n = pg.evaluate(SEED); ok(n >= 5, 'oʻtgan haftaga 5 ta yozuv qoʻshildi')
        pg.wait_for_timeout(700)
        pg.evaluate("document.querySelector('#tabbar [data-t=qd]').click()"); pg.wait_for_timeout(900)
        ok(pg.locator('#wk120c').count() == 1, 'haftaning birinchi ochilishida «Oʻtgan hafta xulosasi» kartasi')
        ok(pg.locator('#wk120go').count() == 1, 'kalendar ostida doimiy «Haftalik xulosa» qatori')
        pg.click('#wkCo'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#wk120'), 'karta bosilganda xulosa ekrani ochildi')
        t = pg.inner_text('#wkBody')
        ok('5' in pg.inner_text('.wk120k:nth-child(1) b'), 'yozuvlar soni: 5')
        ok(pg.inner_text('.wk120k:nth-child(2) b').strip() == '1', 'kalendar voqealari soni (oʻtgan hafta): 1')
        mood = pg.evaluate("[...document.querySelectorAll('.wk120m li b')].map(x=>+x.textContent)")
        ok(mood == [0, 1, 0, 2, 1], 'kayfiyat taqsimoti 😞0 😕1 😐0 🙂2 😄1 (%s)' % mood)
        ok('#ish' in t and '×3' in t and '#oila' in t, 'eng koʻp teglar: #ish ×3, #oila')
        ok(pg.locator('#wk120c').count() == 0, 'koʻrilgach karta yoʻqoldi')
        pg.click('#wkPrev'); pg.wait_for_timeout(200)
        ok(pg.inner_text('.wk120k:nth-child(1) b').strip() == '0', '‹ oldingi hafta — 0 yozuv')
        pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        ok(not pg.is_visible('#wk120'), '«Orqaga» — xulosa yopildi')
        pg.evaluate("App.onOpen('note:wk120_0')"); pg.wait_for_timeout(500)
        ok(pg.is_visible('#wk120') and pg.locator('#ev110,#qe.on').count() == 0, 'bildirishnoma bosilganda xulosa ochiladi (qayd emas)')
        a11y = pg.evaluate("[...document.querySelectorAll('#wk120 button')].filter(b=>!(b.getAttribute('aria-label')||b.textContent.trim())).length")
        ok(a11y == 0, 'xulosa ekranida barcha tugmalar nomlangan')
        pg.evaluate("App.back()"); pg.wait_for_timeout(200)
        pg.evaluate("window.__o51.set()"); pg.wait_for_timeout(500)
        ok(pg.locator('#stg_ntf #wk120sw').count() == 1, 'Sozlamalar → Bildirishnomalar: «Haftalik xulosa» kaliti')
        pg.evaluate("window.__nat.noteRemind=[]"); pg.click('#wk120sw'); pg.wait_for_timeout(200)
        c = pg.evaluate("window.__nat.noteRemind")
        ok(len(c) == 4 and all(x[3] == 0 for x in c) and pg.get_attribute('#wk120sw', 'aria-checked') == 'false', 'oʻchirilganda 4 bildirishnoma bekor qilindi')
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t120:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
