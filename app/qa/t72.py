"""10.2.3 ext72: PDF ni tuzilma boʻyicha oʻqish, jadval xulosasi, havolalar, soʻzma-soʻz ajratish (haqiqiy pdf.js bilan)."""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books72')
PORT = int(os.environ.get('QA_PORT72', '8794')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path):
        p = path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS, os.path.basename(p))
        return os.path.join(ASSETS, p.lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []; errs = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
import subprocess
r = subprocess.run(['node', os.path.join(HERE, 't72_unit.js')], capture_output=True, text=True); print(r.stdout.strip()); ok(r.returncode == 0, 'birlik testi t72_unit.js')
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script("localStorage.setItem('krAud','true')")
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2500)
    meta = [{'id': 'p72', 'uri': 'content://qa/t72.pdf', 'name': 't72.pdf', 'ext': 'pdf', 'size': os.path.getsize(os.path.join(BOOKS, 't72.pdf')), 'mod': 0, 'folder': 'PDF', 'tree': 'content://tree/x'}]
    pg.evaluate('m=>{window.__folders=["content://tree/x"];App.onLibScan("content://tree/x",JSON.stringify(m))}', meta); pg.wait_for_timeout(600)
    pg.evaluate("()=>{__o34.SET.rlang='en'}")
    pg.evaluate("()=>__o34.openBook('p72')"); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{window.__said=null;Native.readStart=(j,l,f)=>{window.__said=JSON.parse(j);window.__lang=l}}")
    pg.click('#krMode'); pg.wait_for_timeout(1200)
    txt = pg.eval_on_selector('#krText', 'e=>e.innerText'); print('  --- matn rejimi ---\n' + '\n'.join('   | ' + x for x in txt.split('\n') if x.strip()))
    ok('Chapter 1' not in txt and 'Copyright' not in txt and 'electronic rights' not in txt, 'kolontitul va mualliflik qatorlari yoʻq')
    ok('Sources:' not in txt and 'Labour Force Survey' not in txt, 'manba va sahifa osti izohi oʻtkazildi')
    ok('own boss.3' not in txt and 'own boss. 3' not in txt, 'izoh raqami olib tashlandi')
    ok('NEWFOUNDLAND' in txt and '17,335' in txt, 'jadval matn rejimida koʻrinadi')
    pg.evaluate("()=>__o34.rdPlay(0)"); pg.wait_for_timeout(400)
    said = pg.evaluate('window.__said') or []; sents = pg.evaluate('__o34.R.sents')
    print('  --- ovozga ---'); [print('   ' + json.dumps(s[:90])) for s in said]
    ok(len(said) == len(sents) and len(said) > 4, f'roʻyxat uzunligi = gaplar soni ({len(said)})')
    ok(not any('17,335' in s or '236,688' in s for s in said), 'jadval raqamlari ovozga berilmaydi')
    ok(any(s.startswith('Table with 5 rows') for s in said), 'jadval oʻrniga qisqa xulosa')
    ok(not any('http' in s or 'tripleflip' in s or '//' in s for s in said), 'havolalar va // tozalangan')
    ok(any(s == 'The reward of independence.' for s in said), 'sarlavha gap sifatida (nuqta bilan)')
    ok(any('and or' in s for s in said), 'and/or → and or')
    # soʻzma-soʻz ajratish: matn rejimida — matnning oʻzida (CSS highlight), taxminiy vaqt va telefon TTS «word» hodisasi
    pg.evaluate("()=>{__o34.R.playing=true;App.onRead('idx','1')}"); pg.wait_for_timeout(800)
    h1 = pg.evaluate("(()=>{const h=CSS.highlights.get('kw72');if(!h)return null;const r=[...h][0];return r.toString()})()")
    ok(h1 and h1 != 'The', f'matn rejimida soʻz yoritildi, vaqt bilan siljidi ({h1!r})')
    pg.evaluate("()=>App.onRead('word','1:3:20')"); pg.wait_for_timeout(250)
    h2 = pg.evaluate("[...CSS.highlights.get('kw72')][0].toString()"); ok(h2 == 'independence', f'telefon TTS soʻz hodisasi → 3/20 soʻz ({h2!r})')
    pg.screenshot(path=f'{OUT}/t72_inline.png')
    # katta subtitr
    pg.evaluate("()=>{__o72.set('big',1);App.onRead('idx','2')}"); pg.wait_for_timeout(500)
    ok(pg.eval_on_selector('#krSubt', 'e=>e.classList.contains("on")&&e.classList.contains("big")'), 'katta subtitr koʻrinadi')
    ok(pg.eval_on_selector_all('#krSubt .kw.on', 'e=>e.length') == 1, 'subtitrda joriy soʻz yoritilgan')
    top = pg.evaluate("(()=>{const r=document.getElementById('krSubt').getBoundingClientRect();const e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return e&&(e.id||e.className)+'|'+!!e.closest('#krSubt')})()")
    ok(top.endswith('true'), f'subtitr ustida boshqa element yoʻq (bosish mumkin): {top}')
    pg.screenshot(path=f'{OUT}/t72_big.png')
    pg.evaluate("document.getElementById('krSubt').click()"); pg.wait_for_timeout(200)
    ok(not pg.eval_on_selector('#krSubt', 'e=>e.classList.contains("big")'), 'subtitrga bosish → oddiy oʻlcham')
    pg.evaluate("()=>{__o72.set('big',0);__o34.R.playing=false}")
    # sozlamalar
    pg.evaluate("()=>{const d=document.createElement('div');d.id='t72c';document.body.appendChild(d);__o72.controls(d)}")
    ok(pg.eval_on_selector_all('#t72c input', 'e=>e.length') == 5 and pg.eval_on_selector_all('#t72c .chips button', 'e=>e.length') == 5, 'sozlamalar boʻlimi')
    pg.evaluate("document.querySelector('#k72tb button[data-v=read]').click()"); pg.evaluate("()=>__o34.rdPlay(0)"); pg.wait_for_timeout(300)
    said2 = pg.evaluate('window.__said') or []; ok(any('17,335' in s for s in said2), '«Toʻliq oʻqish» rejimida jadval raqamlari oʻqiladi')
    ok(not [e for e in errs if 'ext72' in e or '__o72' in e], f'JS xatolar yoʻq {errs[:2]}')
    b.close()
srv.shutdown(); print('FAILS:', len(fails)); sys.exit(1 if fails else 0)
