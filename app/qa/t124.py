"""11.13 · ext124: pastki panel izchilligi (4 ilova: kanonik tartib, bir xil belgilar, Profil oxirida, aria-label; «Orqaga» —
hub paneli yoʻq ilovada boshlangʻich boʻlimga) va avtomatik qulaylik tekshiruvi: asosiy ekranlarda (har bir tab, Sozlamalar,
yangi 11.13 ekranlari) nomsiz belgili tugma va < 48 px bosish maydoni — 0 ta; yangi ekranlarda matn ≥ 14 px va kontrast ≥ 4,5:1.
Ishga tushirish: python3 qa/t124.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker, A11Y_JS
from playwright.sync_api import sync_playwright

fails, ok = checker()
S = Server(int(os.environ.get('QA_PORT', '8924')))
ORDER = ['hub', 'kt', 'lib', 'main', 'qd', 'au', 'pf']
TABS_JS = "[...document.querySelectorAll('#tabbar>button[data-t]')].map(b=>[b.dataset.t,(b.querySelector('.tbi svg')||{}).innerHTML||'',b.getAttribute('aria-label')||''])"
# matn oʻlchami va kontrast (WCAG): koʻrinadigan matn tugunlari
TXT_JS = r"""(sel)=>{const lum=c=>{const m=c.match(/[\d.]+/g);if(!m)return null;const [r,g,b]=m.slice(0,3).map(v=>{v=v/255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return [.2126*r+.7152*g+.0722*b,m[3]==null?1:+m[3]]};
 const bgOf=e=>{while(e&&e.nodeType===1){const c=getComputedStyle(e).backgroundColor;const l=lum(c);if(l&&l[1]>.5)return l[0];e=e.parentElement}return lum(getComputedStyle(document.body).backgroundColor)[0]};
 const out={small:[],low:[],n:0};document.querySelectorAll(sel).forEach(R=>{const w=document.createTreeWalker(R,NodeFilter.SHOW_TEXT);let t;while(t=w.nextNode()){const s=t.nodeValue.trim();if(!s||!/\p{L}|\d/u.test(s))continue;
   const e=t.parentElement;if(!e||e.closest('svg,[aria-hidden=true]'))continue;const r=e.getBoundingClientRect();if(r.width<1||r.height<1||r.top>innerHeight||r.bottom<0)continue;const cs=getComputedStyle(e);if(cs.visibility==='hidden'||+cs.opacity<.5)continue;
   out.n++;const fs=parseFloat(cs.fontSize);if(fs<13.9)out.small.push(s.slice(0,24)+' '+fs.toFixed(1));
   const fg=lum(cs.color);if(!fg)continue;const bg=bgOf(e);const L1=Math.max(fg[0],bg),L2=Math.min(fg[0],bg);const cr=(L1+.05)/(L2+.05);if(cr<4.5)out.low.push(s.slice(0,24)+' '+cr.toFixed(2))}});return out}"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []; icons = {}
        for prod in ('ovoza', 'reader', 'english', 'diary'):
            name = S.build(prod, '124'); ok(bool(name), prod + ': yigʻildi')
            pg = S.page(b, name, errs=errs, cal=True, wait=2800)
            pg.evaluate("document.querySelectorAll('.tip50,.coach,[id^=tip]').forEach(e=>e.remove())")
            tb = pg.evaluate(TABS_JS); keys = [x[0] for x in tb]
            start = pg.evaluate("(window.OVZ_PRODUCT&&OVZ_PRODUCT.start)||'hub'")
            rest = [k for k in keys if k != start]
            ok(keys[0] == start and rest == sorted(rest, key=lambda k: ORDER.index(k) if k in ORDER else 50) and keys[-1] == 'pf',
               prod + ': panel tartibi kanonik (%s)' % keys)
            ok(all(x[2] for x in tb), prod + ': har bir tab nomlangan (aria-label)')
            for k, ic, _ in tb:
                icons.setdefault(k, set()).add(ic)
            # har bir tab ekrani + Sozlamalar
            bad_unl, bad_small = [], []
            for k in keys:
                pg.evaluate("k=>document.querySelector('#tabbar [data-t=\"'+k+'\"]').click()", k); pg.wait_for_timeout(900)
                r = pg.evaluate(A11Y_JS, 'section.on,#tabbar')
                bad_unl += [k + ':' + x for x in r['unl']]; bad_small += [k + ':' + x for x in r['small']]
            pg.evaluate("window.__o51.set()"); pg.wait_for_timeout(900)
            r = pg.evaluate(A11Y_JS, 'section.on')
            bad_unl += ['set:' + x for x in r['unl']]; bad_small += ['set:' + x for x in r['small']]
            ok(not bad_unl, prod + ': asosiy ekranlarda nomsiz tugma yoʻq %s' % bad_unl[:6])
            ok(not bad_small, prod + ': asosiy ekranlarda < 48 px bosish maydoni yoʻq %s' % bad_small[:8])
            # «Orqaga»
            if prod in ('reader', 'diary'):
                pg.evaluate("App.back()"); pg.wait_for_timeout(300)
                for _ in range(3):
                    pg.evaluate("document.querySelectorAll('#pkSheet.on,.modal.on').forEach(e=>e.classList.remove('on'))")
                    pg.evaluate("document.querySelector('#tabbar [data-t=pf]').click()"); pg.wait_for_timeout(500)
                    r1 = pg.evaluate("App.back()"); pg.wait_for_timeout(500)
                    on = pg.evaluate("[...document.querySelectorAll('section.on')].map(s=>s.id)")
                    if 'pf' not in on: break
                ok('hub' not in on and (start in on or (start == 'main' and not on)), prod + ': «Orqaga» Profildan boshlangʻich boʻlimga (%s), yashirin bosh menyuga emas' % on)
                r2 = pg.evaluate("App.back()")
                ok(r2 is False, prod + ': boshlangʻich boʻlimda «Orqaga» — ilovadan chiqish (false)')
            pg.close()
        for k, s in icons.items():
            ok(len(s) == 1, 'tab «%s» barcha ilovalarda bir xil belgi bilan' % k)
        # yangi ekranlar: matn ≥ 14 px, kontrast ≥ 4,5:1, nomsiz tugma / kichik maydon yoʻq
        for prod, js, sel in (('ovoza', "window.__o118.open()", '#lx118'), ('reader', "window.__o121.open()", '#srs121'),
                              ('english', "window.__o123.open()", '#prh123'), ('diary', "window.__o120.open()", '#wk120'),
                              ('english', "(window.__o124.scan(),1)", '#pl123')):
            name = S.build(prod, '124b'); pg = S.page(b, name, errs=errs, cal=True, wait=2600)
            pg.evaluate(js); pg.wait_for_timeout(700)
            t = pg.evaluate(TXT_JS, sel); a = pg.evaluate(A11Y_JS, sel)
            ok(t['n'] > 0 and not t['small'], '%s: matn ≥ 14 px (%d ta) %s' % (sel, t['n'], t['small'][:5]))
            ok(not t['low'], '%s: kontrast ≥ 4,5:1 %s' % (sel, t['low'][:5]))
            ok(not a['unl'] and not a['small'], '%s: nomsiz tugma/kichik maydon yoʻq %s %s' % (sel, a['unl'][:4], a['small'][:4]))
            pg.close()
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t124:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
