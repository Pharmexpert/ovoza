"""11.13 · ext118: Sozlamalar → «Ovoz va oʻqish»: tezlik 0,5–2×, gaplar orasidagi pauza (N.setPauseScale),
talaffuz lugʻati roʻyxati (qoʻshish, tahrirlash, oʻchirish + bekor qilish, «Orqaga» qoralamani saqlaydi). Barcha 4 ilovada.
Ishga tushirish: python3 qa/t118.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
S = Server(int(os.environ.get('QA_PORT', '8918')))
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        for prod in ('ovoza', 'reader', 'english', 'diary'):
            name = S.build(prod, '118'); ok(bool(name), prod + ': yigʻildi')
            if not name: continue
            pg = S.page(b, name, errs=errs, ls="localStorage.setItem('uzLex','# izoh\\nWHO = Jahon sogʻliqni saqlash tashkiloti')")
            pg.evaluate("window.__o51.set()"); pg.wait_for_timeout(500)
            ok(pg.locator('#vt118').count() == 1, prod + ': «Oʻqib berishni sozlash» boʻlimi bor')
            ok(pg.locator('#stg_voice #vt118').count() == 1, prod + ': u «Ovoz va oʻqish» guruhida')
            rates = pg.evaluate("[...document.querySelectorAll('#setRate button')].map(b=>b.dataset.r)")
            ok('0.5' in rates and '2' in rates, prod + ': tezlik 0,5× dan 2× gacha (%s)' % ','.join(rates))
            if prod == 'reader':
                pg.evaluate("[...document.querySelectorAll('#setRate button')].find(b=>b.dataset.r==='1.5').click()"); pg.wait_for_timeout(200)
                ok(pg.evaluate("window.__o34.SET.rate") == 1.5, 'reader: kitob oʻqish tezligi ham 1,5×')
            pg.evaluate("document.querySelector('#vtPause [data-p=\"1.6\"]').click()"); pg.wait_for_timeout(150)
            ok(pg.evaluate("window.__pk") == 1.6 and pg.evaluate("JSON.parse(localStorage.getItem('pause118'))") == 1.6, prod + ': pauza «Uzun» → N.setPauseScale(1.6)')
            ok(pg.evaluate("document.querySelector('#vtPause [data-p=\"1.6\"]').getAttribute('aria-pressed')") == 'true', prod + ': tanlangan pauza aria-pressed')
            pg.click('#vtTry'); pg.wait_for_timeout(100)
            ok(len(pg.evaluate("window.__nat.readStart||[]")) == 1, prod + ': «Pauzani sinab koʻrish» 3 gapni oʻqiydi')
            pg.click('#vtLex'); pg.wait_for_timeout(300)
            ok(pg.is_visible('#lx118'), prod + ': talaffuz lugʻati 2 bosishda ochildi')
            ok(pg.locator('#lxBody .lxR').count() == 1 and 'WHO' in pg.inner_text('#lxBody'), prod + ': mavjud yozuv roʻyxatda (izoh qatori koʻrinmaydi)')
            if prod != 'ovoza':
                pg.close(); continue
            # qoʻshish
            pg.click('#lxAdd'); pg.wait_for_timeout(250)
            pg.fill('#lxW', 'Ph. Eur.'); pg.fill('#lxRd', 'Yevropa farmakopeyasi')
            # «Orqaga» — qoralama yoʻqolmaydi
            pg.evaluate("App.back()"); pg.wait_for_timeout(300)
            ok(pg.locator('#lxEd').count() == 0 and pg.evaluate("JSON.parse(localStorage.getItem('lx118dr')).w") == 'Ph. Eur.', '«Orqaga»: oyna yopildi, qoralama saqlandi')
            pg.click('#lxAdd'); pg.wait_for_timeout(250)
            ok(pg.input_value('#lxW') == 'Ph. Eur.' and pg.input_value('#lxRd') == 'Yevropa farmakopeyasi', 'qoralama qayta ochilganda tiklandi')
            pg.click('#lxSave'); pg.wait_for_timeout(300)
            lex = pg.evaluate("window.__lex")
            ok('Ph. Eur. = Yevropa farmakopeyasi' in lex and '# izoh' in lex and 'WHO = ' in lex, 'saqlandi: N.uzLexSet (izoh va eski yozuv saqlangan)')
            ok(pg.locator('#lxBody .lxR').count() == 2, 'roʻyxatda 2 ta yozuv')
            # tahrirlash
            pg.evaluate("[...document.querySelectorAll('#lxBody .lxR')].find(b=>b.textContent.includes('WHO')).click()"); pg.wait_for_timeout(250)
            ok(pg.input_value('#lxW') == 'WHO', 'tahrirlash oynasi mavjud qiymat bilan')
            pg.fill('#lxRd', 'JSST'); pg.click('#lxSave'); pg.wait_for_timeout(250)
            ok('WHO = JSST' in pg.evaluate("window.__lex") and 'Jahon' not in pg.evaluate("window.__lex"), 'tahrir saqlandi')
            # oʻchirish + bekor qilish
            pg.evaluate("[...document.querySelectorAll('#lxBody [data-d]')][0].click()"); pg.wait_for_timeout(200)
            ok(pg.locator('#lxBody .lxR').count() == 1, 'oʻchirildi')
            tt = pg.evaluate("document.querySelector('#toast').innerText")
            pg.evaluate("document.querySelector('#toast').lastElementChild.click()"); pg.wait_for_timeout(200)
            ok(pg.locator('#lxBody .lxR').count() == 2, '«Bekor qilish» — qaytdi (%s)' % tt)
            # nomsiz tugma yoʻq
            unl = pg.evaluate("[...document.querySelectorAll('#lx118 button')].filter(b=>!(b.getAttribute('aria-label')||b.textContent.trim())).length")
            ok(unl == 0, 'lugʻat ekranida barcha tugmalar nomlangan')
            pg.evaluate("App.back()"); pg.wait_for_timeout(300)
            ok(not pg.is_visible('#lx118'), '«Orqaga» — Sozlamalarga qaytdi')
            # tarjima (ru)
            pg.evaluate("setUiLang('ru')") if pg.evaluate("typeof setUiLang") == 'function' else None
            pg.close()
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t118:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
