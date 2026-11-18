"""11.9 · ext94 sinovi: eksport (TXT, DOCX, PDF) va Kirill ↔ Lotin.
DOCX python-docx bilan ochilib tekshiriladi (Word ochadigan haqiqiy fayl). Ishga tushirish: python3 ext/build.py && python3 qa/t98.py"""
import os, io, base64, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
PORT = int(os.environ.get('QA_PORT', '8898'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


TXT = "Bugun 18-noyabr. Oʻzbekiston Respublikasi gʻalaba qozondi.\nIkkinchi qator: shoshilinch choralar, yoʻl, ayol, yetti, ellik."
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        pg = b.new_context(viewport={'width': 360, 'height': 760}).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));window.__saved=[];Native.saveB64=(n,m,d)=>{__saved.push([n,m,d])}")
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1800)
        pg.evaluate("__o20.navTo('main')"); pg.wait_for_timeout(300)
        ok(pg.locator('#exp94').count() == 1, 'Daftar panelida «Eksport» tugmasi')
        cyr = pg.evaluate("t=>__o94.uzCyr(t)", "Oʻzbekiston gʻalaba shoshilinch choralar yoʻl ayol yetti ellik eshik yangi")
        ok(cyr == "Ўзбекистон ғалаба шошилинч чоралар йўл аёл етти эллик эшик янги", f'Lotin → Kirill: {cyr}')
        lat = pg.evaluate("t=>__o94.uzLatin(t)", cyr)
        ok(lat.lower().replace("'", 'ʻ') == "oʻzbekiston gʻalaba shoshilinch choralar yoʻl ayol yetti ellik eshik yangi", f'Kirill → Lotin: {lat}')
        pg.evaluate("t=>{const x=document.getElementById('text');x.value=t;x.dispatchEvent(new Event('input'))}", TXT)
        for k in ('txt', 'docx', 'pdf'):
            pg.evaluate("document.getElementById('exp94').click()"); pg.wait_for_timeout(300)
            pg.evaluate("k=>document.querySelector('#pkSheet [data-k=\"'+k+'\"]').click()", k); pg.wait_for_timeout(1200 if k == 'pdf' else 300)
        S = pg.evaluate('__saved')
        ok(len(S) == 3 and S[0][0] == 'Bugun 18-noyabr.txt'.replace('.txt','.txt'), f'uchta fayl saqlandi: {[s[0] for s in S]}')
        if len(S) >= 2:
            ok(S[0][0].endswith('.txt') and base64.b64decode(S[0][2]).decode() == TXT, 'TXT: matn aynan saqlandi (UTF-8)')
            import docx
            d = docx.Document(io.BytesIO(base64.b64decode(S[1][2])))
            paras = [x.text for x in d.paragraphs]
            ok(S[1][0].endswith('.docx') and 'Oʻzbekiston Respublikasi' in paras[0] and paras[1].startswith('Ikkinchi qator'), f'DOCX: Word fayli ochildi, {len(paras)} xatboshi')
        if len(S) >= 3:
            pdf = base64.b64decode(S[2][2])
            ok(S[2][0].endswith('.pdf') and pdf[:5] == b'%PDF-' and len(pdf) > 5000, f'PDF: {len(pdf)} bayt')
        pg.evaluate("document.getElementById('exp94').click()"); pg.wait_for_timeout(300)
        pg.evaluate("document.querySelector('#pkSheet [data-k=\"cyr\"]').click()"); pg.wait_for_timeout(300)
        v = pg.evaluate("document.getElementById('text').value")
        ok(v.startswith('Бугун 18-ноябр. Ўзбекистон Республикаси ғалаба'), f'Daftar matni bir bosishda kirillga: {v[:40]}')
        ok(pg.evaluate("JSON.parse(localStorage.getItem('texts'))[__o20?Object.keys(JSON.parse(localStorage.getItem('texts')))[0]:0]") is not None, 'oʻgirilgan matn saqlandi')
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
print('t98:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
