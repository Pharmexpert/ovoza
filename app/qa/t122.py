"""11.13 · ext122: Reader — bir bosishda tarjima (≤ 300 ms, internetsiz; 2-bosish → Katta lugʻat; «Batafsil» → toʻliq karta)
va uyqu taymeri (15/30/60/bob oxirigacha, «+15 daqiqa», tugmada qolgan vaqt; 2 bosishda). Ishga tushirish: python3 qa/t122.py"""
import os, sys, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
BK = tempfile.mkdtemp(prefix='t122_')
EN = 'The water is cold today. Photosynthesis needs light and water. We read a book together every evening.'
json.dump({'cover': '', 'chapters': [{'t': 'One', 'h': '<p>' + EN + '</p>'}, {'t': 'Two', 'h': '<p>' + EN + '</p>'}], 'author': '', 'title': 'Test', 'lang': 'en'},
          open(os.path.join(BK, 'en.txt.json'), 'w'), ensure_ascii=False)
open(os.path.join(BK, 'en.txt'), 'w').write(EN)
S = Server(int(os.environ.get('QA_PORT', '8922')), books=BK)
POS = """(w)=>{const sp=[...document.querySelectorAll('#krText .snt')];for(const s of sp){const walk=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);let t;while(t=walk.nextNode()){const i=t.nodeValue.indexOf(w);if(i>=0){
  const r=document.createRange();r.setStart(t,i);r.setEnd(t,i+w.length);const rc=r.getBoundingClientRect();return {x:rc.left+rc.width/2,y:rc.top+rc.height/2}}}}return null}"""
TAP = """([x,y])=>{const el=document.elementFromPoint(x,y);const t0=performance.now();el.dispatchEvent(new MouseEvent('click',{clientX:x,clientY:y,bubbles:true,cancelable:true}));
  const ms=performance.now()-t0;const p=document.getElementById('tp122');return {ms,open:!!p,txt:p?p.innerText:''}}"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        name = S.build('reader', '122'); ok(bool(name), 'reader yigʻildi')
        pg = S.page(b, name, errs=errs, extra="Native.isOnline=()=>false")
        m = [{'id': 'u1', 'uri': 'content://qa/en.txt', 'name': 'en.txt', 'ext': 'txt', 'size': len(EN), 'mod': 0, 'folder': 'Kitoblar', 'title': 'Test'}]
        pg.evaluate('m=>{window.__folders=["content://tree/primary%3ABooks"];App.onLibScan("content://tree/primary%3ABooks",JSON.stringify(m))}', m); pg.wait_for_timeout(500)
        pg.evaluate('()=>__o34.openBook("u1")'); pg.wait_for_timeout(1500)
        ok(pg.is_visible('#kr') and 'water' in pg.inner_text('#krText'), 'kitob ochildi (internet yoʻq)')
        xy = pg.evaluate(POS, 'water')
        r = pg.evaluate(TAP, [xy['x'], xy['y']])
        ok(r['open'], 'soʻzga bosish → tarjima oynasi')
        ok(r['ms'] < 300, 'oyna %.0f ms da ochildi (≤ 300 ms)' % r['ms'])
        ok('UZ' in r['txt'] and 'suv' in r['txt'].lower(), 'kichik lugʻatdan tarjima: water → suv (%s)' % r['txt'].replace('\n', ' | ')[:80])
        ok(pg.locator('#wcard.on').count() == 0, 'toʻliq karta ochilmadi (avval kichik oyna)')
        r2 = pg.evaluate(TAP, [xy['x'], xy['y']]); pg.wait_for_timeout(400)
        ok(pg.is_visible('#big97'), '2-bosish → Katta lugʻat')
        ok('water' in pg.inner_text('#bgBody').lower(), 'Katta lugʻatda shu soʻz kartasi')
        for _ in range(5):
            if not pg.is_visible('#big97'): break
            pg.evaluate("App.back()"); pg.wait_for_timeout(250)
        ok(pg.is_visible('#kr') and not pg.is_visible('#big97'), '«Orqaga» — kitobga qaytdi')
        xy2 = pg.evaluate(POS, 'Photosynthesis')
        r = pg.evaluate(TAP, [xy2['x'], xy2['y']])
        ok(r['open'] and r['ms'] < 300 and ('fotosintez' in r['txt'].lower() or 'фотосинтез' in r['txt'].lower()), 'kichik lugʻatda yoʻq soʻz — Katta lugʻatdan (%.0f ms): %s' % (r['ms'], r['txt'].replace('\n', ' | ')[:80]))
        pg.click('#tpMore'); pg.wait_for_timeout(400)
        ok(pg.is_visible('#wcard'), '«Batafsil» — avvalgi toʻliq soʻz kartasi')
        pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        un = pg.evaluate("(()=>{const r=__o122.show({w:'water',ctx:''});const n=[...r.querySelectorAll('button')].filter(b=>!(b.getAttribute('aria-label')||b.textContent.trim())).length;__o122.closePop();return n})()")
        ok(un == 0, 'tarjima oynasidagi tugmalar nomlangan')
        # uyqu taymeri
        if not pg.evaluate("document.getElementById('kr').classList.contains('aud')"): pg.click('#krAud'); pg.wait_for_timeout(300)
        ok(pg.is_visible('#krSlp87'), 'tinglash panelida uyqu taymeri tugmasi (1-bosish)')
        pg.click('#krSlp87'); pg.wait_for_timeout(300)
        opts = pg.evaluate("[...document.querySelectorAll('#pkSheet.on [data-k]')].map(b=>b.dataset.k)")
        ok(all(k in opts for k in ('15', '30', '60', 'eoc')), '15/30/60 daqiqa va «bob oxirigacha» (%s)' % opts)
        pg.click('#pkSheet [data-k="30"]'); pg.wait_for_timeout(1300)
        ok(pg.evaluate("window.__nat.sleepTimer.slice(-1)[0][0]") == 30, '2-bosish: 30 daqiqa (N.sleepTimer)')
        ok('30' in (pg.get_attribute('#krSlp87', 'aria-label') or ''), 'tugmada qolgan vaqt: %s' % pg.get_attribute('#krSlp87', 'aria-label'))
        pg.click('#krSlp87'); pg.wait_for_timeout(300)
        ok(pg.locator('#pkSheet [data-k="p15"]').count() == 1 and '30' in pg.inner_text('#pkSheet h4'), 'faol taymer: «+15 daqiqa» va qolgan vaqt sarlavhada')
        pg.click('#pkSheet [data-k="p15"]'); pg.wait_for_timeout(200)
        ok(pg.evaluate("window.__nat.sleepTimer.slice(-1)[0][0]") == 45, '+15 → 45 daqiqa')
        pg.click('#krSlp87'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="eoc"]'); pg.wait_for_timeout(1300)
        ok('bob' in (pg.get_attribute('#krSlp87', 'aria-label') or '').lower(), 'bob oxirigacha — tugmada koʻrinadi')
        pg.evaluate("__o34.R.playing=true;App.onRead('done','')"); pg.wait_for_timeout(200)
        ok(pg.evaluate("__o34.R.playing") is False and len(pg.evaluate("window.__nat.playEnd||[]")) >= 1, 'bob oxirida ijro aniq toʻxtadi (keyingi bob boshlanmadi)')
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t122:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
