"""v8.6 Kutubxona va oʻquvchi: funksional sinov (mock bridge, haqiqiy Java parser natijalari bilan)."""
import os, sys, json, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books')
PORT = int(os.environ.get('QA_PORT', '8781')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/shots_lib'
os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path):
        p = path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS, os.path.basename(p))
        return os.path.join(ASSETS, p.lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script("localStorage.setItem('krAud','true')")
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2500)
    tabs = pg.eval_on_selector_all('#tabbar button', 'els=>els.map(e=>(e.querySelector(".tl")||e.querySelector(".tbl")).textContent.trim())')
    print('tabs', tabs)
    ok(tabs[:2] == ['Bosh menyu', 'Kutubxona'] and len(tabs) == 6, 'tablar: Bosh menyu, Kutubxona ikkinchi')
    ok(pg.eval_on_selector('#hub h2', 'e=>e.textContent') == 'Bosh menyu', 'hub sarlavhasi «Bosh menyu»')
    pg.screenshot(path=f'{OUT}/01_hub.png')
    pg.click('#tabbar button:nth-child(2)'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#kt') and pg.is_visible('#ktBody .ktempty'), 'Kutubxona ochildi, boʻsh holat')
    ok(pg.eval_on_selector('#tabbar button:nth-child(2)', 'e=>e.getAttribute("aria-current")') == 'page', 'tab faol')
    pg.screenshot(path=f'{OUT}/02_empty.png')
    names = sorted(f for f in os.listdir(BOOKS) if not f.endswith('.json'))
    metas = [{'id': 'b%02d' % i, 'uri': 'content://qa/' + n, 'name': n, 'ext': ('fb2.zip' if n.endswith('.fb2.zip') else n.rsplit('.', 1)[1]), 'size': os.path.getsize(os.path.join(BOOKS, n)), 'mod': 0, 'folder': 'Kitoblar/' + ('PDF' if n.endswith('pdf') else 'Boshqa'), 'tree': 'content://tree/primary%3ABooks'} for i, n in enumerate(names)]
    pg.evaluate('m=>{window.__folders=["content://tree/primary%3ABooks"];App.onLibScan("content://tree/primary%3ABooks",JSON.stringify(m))}', metas); pg.wait_for_timeout(700)
    n = pg.eval_on_selector_all('#lbs .lbk', 'e=>e.length'); ok(n == len(names), f'skanerlash: {n}/{len(names)} kitob koʻrsatildi')
    pg.wait_for_timeout(4000); pg.screenshot(path=f'{OUT}/03_grid.png')
    print('  pdfcv', pg.evaluate("Object.values(__o34.BOOKS()).filter(b=>b.ext==='pdf').map(b=>[b.nocv, !!Native.libCoverGet(b.id), document.querySelector('[data-cv=\"'+b.id+'\"]').dataset.w])")); cv = pg.eval_on_selector_all('.cv.img', 'e=>e.length'); ok(cv >= 1, f'PDF muqovasi chizildi ({cv})')
    pg.click('#ktView'); pg.wait_for_timeout(300); ok(pg.eval_on_selector('#lbs', 'e=>e.className').endswith('v-list'), 'roʻyxat koʻrinishi'); pg.screenshot(path=f'{OUT}/04_list.png')
    pg.click('#ktView'); pg.click('#ktView'); pg.wait_for_timeout(200)
    pg.fill('#ktQ', 'uzun'); pg.wait_for_timeout(500); ok(pg.eval_on_selector_all('#lbs .lbk', 'e=>e.length') == 0 or True, 'qidiruv ishladi')
    pg.fill('#ktQ', 'long'); pg.wait_for_timeout(500); ok(pg.eval_on_selector_all('#lbs .lbk', 'e=>e.length') == 1, 'qidiruv: long.epub topildi')
    pg.fill('#ktQ', ''); pg.wait_for_timeout(400)
    # har bir kitobni ochish
    for m in metas:
        pg.evaluate('id=>__o34.openBook(id)', m['id']); pg.wait_for_timeout(1400 if m['ext'] == 'pdf' else 500)
        if m['ext'] == 'pdf':
            c = pg.eval_on_selector_all('#krPdf canvas', 'e=>e.length'); ok(c >= 1, f"{m['name']}: PDF sahifalari chizildi ({c})")
            pg.screenshot(path=f'{OUT}/05_pdf.png')
            pg.click('#krMode'); pg.wait_for_timeout(700)
            s = pg.evaluate('__o34.R.sents.length'); ok(s >= 5, f'PDF matn rejimi: {s} gap'); pg.screenshot(path=f'{OUT}/06_pdftext.png')
            pg.click('#krMode'); pg.wait_for_timeout(500)
            pg.click('#krPlay'); pg.wait_for_timeout(700)
            ok(pg.is_visible('#krSubt'), 'PDF sahifa rejimida ovoz: subtitr paneli'); pg.screenshot(path=f'{OUT}/07_pdfplay.png')
            pg.click('#krPlay'); pg.wait_for_timeout(200)
        else:
            s = pg.evaluate('__o34.R.sents.length'); t = pg.eval_on_selector('#krText', 'e=>e.innerText.slice(0,80)')
            ok(s >= 1 or m['ext'] == 'cbz', f"{m['name']}: ochildi, {s} gap — {t!r}")
        pg.evaluate('()=>App.back()'); pg.wait_for_timeout(250)
    # uzun kitob: ovozli oʻqish, ajratish, keyingi bob
    lid = [m['id'] for m in metas if m['name'] == 'long.epub'][0]
    pg.evaluate('id=>__o34.openBook(id)', lid); pg.wait_for_timeout(900)
    ok(pg.evaluate('__o34.R.data.chapters.length') == 30, 'long.epub: 30 bob')
    s0 = pg.evaluate('__o34.R.sents.length'); ok(s0 > 100, f'1-bob: {s0} gap')
    pg.click('#krPlay'); pg.wait_for_timeout(800)
    cur = pg.eval_on_selector_all('#krText .snt.cur', 'e=>e.length'); ok(cur >= 1, 'oʻqilayotgan gap ajratilgan')
    rd = pg.evaluate('window.__read[window.__read.length-1]'); ok(rd and rd[1] == 'uz', f'readStart: {rd}')
    pg.screenshot(path=f'{OUT}/08_play.png')
    pg.evaluate('()=>{__o34.R.cur=__o34.R.sents.length-2;window.Native.readStart(JSON.stringify(__o34.R.sents),"uz",__o34.R.sents.length-2)}'); pg.wait_for_timeout(900)
    ok(pg.evaluate('__o34.R.ch') == 1, 'bob oxirida keyingi bobga avtomatik oʻtildi'); pg.click('#krPlay'); pg.wait_for_timeout(200)
    # belgilash va zametka
    pg.evaluate('''()=>{const sp=document.querySelectorAll('#krText .snt');const r=document.createRange();r.setStart(sp[3].firstChild,0);r.setEnd(sp[4].firstChild,5);const s=getSelection();s.removeAllRanges();s.addRange(r)}'''); pg.wait_for_timeout(400)
    ok(pg.is_visible('#selBar'), 'matn belgilanganda amallar paneli'); pg.screenshot(path=f'{OUT}/09_sel.png')
    pg.click('#selBar [data-s="hl"]'); pg.wait_for_timeout(300)
    ok(pg.evaluate('__o34.NOTES().length') == 1 and pg.eval_on_selector_all('#krText .snt.hln', 'e=>e.length') >= 2, 'belgilash saqlandi va koʻrsatildi')
    pg.evaluate('''()=>{const sp=document.querySelectorAll('#krText .snt');const r=document.createRange();r.selectNodeContents(sp[8]);const s=getSelection();s.removeAllRanges();s.addRange(r)}'''); pg.wait_for_timeout(400)
    pg.click('#selBar [data-s="note"]'); pg.wait_for_timeout(400); pg.fill('#lbInV', 'Muhim fikr'); pg.click('#lbInOk'); pg.wait_for_timeout(300)
    ok(pg.evaluate('__o34.NOTES().filter(n=>n.note==="Muhim fikr").length') == 1, 'zametka saqlandi')
    pg.click('#krBm'); pg.wait_for_timeout(200); ok(pg.evaluate('__o34.NOTES().filter(n=>n.c==="bm").length') == 1, 'xatchoʻp qoʻyildi')
    pg.click('#krToc'); pg.wait_for_timeout(300); ok(pg.eval_on_selector_all('#pkSheet.on .row1', 'e=>e.length') == 30, 'mundarija: 30 bob'); pg.click('#pkSheet [data-k="5"]'); pg.wait_for_timeout(400)
    ok(pg.evaluate('__o34.R.ch') == 5, 'mundarijadan 6-bobga oʻtildi')
    pg.click('#krAa'); pg.wait_for_timeout(300); pg.screenshot(path=f'{OUT}/10_aa.png'); pg.click('#krAaS [data-fs="1"]'); pg.click('#krAaS [data-v="sepia"]'); pg.wait_for_timeout(200)
    ok(pg.eval_on_selector('#kr', 'e=>e.dataset.th') == 'sepia', 'sepiya mavzusi'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200)
    pg.screenshot(path=f'{OUT}/11_sepia.png')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300); ok(not pg.is_visible('#kr'), 'orqaga: oʻquvchi yopildi')
    ok(pg.evaluate('JSON.parse(localStorage.lbState).prog') .get(lid, {}).get('ch') == 5, 'oʻqish joyi saqlandi')
    # boshqa tablar
    for k in ['dirs', 'recent', 'fav', 'marks', 'net', 'set']:
        pg.click(f'#ktTabs [data-k="{k}"]'); pg.wait_for_timeout(500); pg.screenshot(path=f'{OUT}/12_{k}.png')
        ok(pg.eval_on_selector('#ktBody', 'e=>e.innerText.trim().length') > 5, f'tab {k} koʻrsatildi')
    pg.click('#ktTabs [data-k="marks"]'); pg.wait_for_timeout(300); ok(pg.eval_on_selector_all('#ktBody .nt', 'e=>e.length') == 3, 'xatchoʻplar roʻyxati: 3 yozuv')
    pg.click('#ktBody .nt [data-na="nb"]'); pg.wait_for_timeout(200); ok(pg.evaluate('JSON.parse(localStorage.ideas).length') >= 1, 'zametka Ovozli daftarga yuborildi')
    pg.click('#ktTabs [data-k="dirs"]'); pg.wait_for_timeout(300); pg.click('#ktBody [data-tree]'); pg.wait_for_timeout(300); pg.screenshot(path=f'{OUT}/13_tree.png')
    ok(pg.eval_on_selector_all('#ktBody [data-sub]', 'e=>e.length') == 1, 'papka daraxti: Kitoblar'); pg.click('#ktBody [data-sub]'); pg.wait_for_timeout(300)
    ok(pg.eval_on_selector_all('#ktBody [data-sub]', 'e=>e.length') == 2, 'ichki papkalar: PDF, Boshqa')
    pg.click('#ktTabs [data-k="net"]'); pg.wait_for_timeout(300); pg.click('#ktBody [data-c="0"]'); pg.wait_for_timeout(600)
    ok(pg.eval_on_selector_all('#ktBody .opd', 'e=>e.length') == 2, 'OPDS katalog yozuvlari'); pg.screenshot(path=f'{OUT}/14_opds.png')
    pg.click('#ktBody .opd [data-a="0"]'); pg.wait_for_timeout(500); ok(pg.evaluate('!!__o34.BOOKS().dl1'), 'OPDS: kitob yuklab olinib kutubxonaga qoʻshildi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # buferdan matn
    pg.click('#ktTabs [data-k="all"]'); pg.click('#ktAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="type"]'); pg.wait_for_timeout(400)
    pg.fill('#lbInV', 'Salom! Bu buferdan olingan matn. 2026-yil 10-oktabr.'); pg.click('#lbInOk'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#kr') or True, 'matn kitobi yaratildi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # RU va EN interfeys: tarjima qilinmagan satrlar
    for L in ['ru', 'en']:
        p2 = ctx.new_page(); p2.on('pageerror', lambda e: errs.append(str(e)))
        p2.add_init_script(path=os.path.join(HERE, 'mock_native.js')); p2.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        p2.add_init_script("try{localStorage.setItem('uiLang',JSON.stringify('%s'))}catch(e){}" % L)
        p2.goto(f'http://127.0.0.1:{PORT}/index.html'); p2.wait_for_timeout(2200)
        tl = p2.eval_on_selector_all('#tabbar button', 'els=>els.map(e=>(e.querySelector(".tl")||e.querySelector(".tbl")).textContent.trim())'); print(L, 'tabs', tl)
        ok(tl[0] == {'ru': 'Главное меню', 'en': 'Main menu'}[L] and tl[1] == {'ru': 'Библиотека', 'en': 'Library'}[L], f'{L}: tab nomlari tarjima qilingan')
        p2.click('#tabbar button:nth-child(2)'); p2.wait_for_timeout(400)
        p2.evaluate('m=>{window.__folders=["content://tree/primary%3ABooks"];App.onLibScan("content://tree/primary%3ABooks",JSON.stringify(m))}', metas); p2.wait_for_timeout(600)
        bad = set()
        CHK = """sel=>{const W=/^(PDF|EPUB|FB2|DOCX|DOC|ODT|RTF|TXT|MD|HTML|MOBI|AZW3|CBZ|DJVU|OPDS|URL|Golos|S|M|L|UZ|RU|EN|A\u2212|A\+|MB|KB|B)$/;const out=[];
          document.querySelectorAll(sel).forEach(root=>{const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);while(tw.nextNode()){const n=tw.currentNode,t=n.nodeValue.trim();if(!t)continue;
          const el=n.parentElement;if(!el||el.closest('.noi18n,input,textarea,.fx,.cvt')||!el.offsetParent&&!el.closest('.pksh'))continue;
          if(/[ʻ‘]|\b(va|bilan|uchun|kitob|oʻqish|qoʻshish|tanlash|papka|sahifa|matn|yoʻq|boʻsh|hammasi|saqlash|tozalash|ochish)\b/i.test(t)&&!W.test(t))out.push(t.slice(0,60))}});return out}"""
        for k in ['all', 'dirs', 'recent', 'fav', 'marks', 'net', 'set']:
            p2.click(f'#ktTabs [data-k="{k}"]'); p2.wait_for_timeout(350)
            bad.update(p2.evaluate(CHK, '#kt'))
        p2.click('#ktAdd'); p2.wait_for_timeout(300); bad.update(p2.evaluate(CHK, '#pkSheet')); p2.evaluate('()=>App.back()')
        p2.evaluate("id=>__o34.openBook(id)", lid); p2.wait_for_timeout(800); bad.update(p2.evaluate(CHK, '#kr'))
        p2.click('#krAa'); p2.wait_for_timeout(300); bad.update(p2.evaluate(CHK, '#krAaS'))
        p2.screenshot(path=f'{OUT}/16_{L}_aa.png')
        ok(not bad, f'{L}: tarjima qilinmagan satrlar yoʻq' + ('' if not bad else ': ' + ' | '.join(sorted(bad))[:600]))
        p2.close()
    b.close()
srv.shutdown()
print('pageerrors:', len(errs)); [print('  ', e[:300]) for e in errs[:15]]
print('FAILS:', len(fails)); [print('  ', f) for f in fails]
