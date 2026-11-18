"""11.2 · ext90 sinovi: «Katta lugʻat» — oʻquv bazasida yoʻq inglizcha soʻz uchun transkripsiya,
soʻz turkumi, inglizcha taʼrif, rus/oʻzbek tarjimasi; sinonimga bosilganda qayta qidiruv;
«Lugʻatimga qoʻshish» foydalanuvchi lugʻatiga qoʻshadi. Diary variantida baza yoʻq — xato chiqmaydi."""
import os, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8890'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


out = os.path.join(ASSETS, '_t90.html')
r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')],
                   env=dict(os.environ, PRODUCT='english', OUT_HTML=out), capture_output=True, text=True)
ok(r.returncode == 0, 'english varianti yigʻildi')

idx = os.path.join(ASSETS, 'lx_idx.json')
ok(os.path.exists(idx), 'lx_idx.json assetlarda bor')
if os.path.exists(idx):
    I = json.load(open(idx, encoding='utf-8'))
    ok(I['n'] > 100000, f"bazada {I['n']} soʻz")
    ok(all(os.path.exists(os.path.join(ASSETS, 'lx_%s.json' % s)) for s in I['shards']), 'har bir shard fayli joyida')

ti = os.path.join(ASSETS, 'lt_idx.json')
ok(os.path.exists(ti), 'lt_idx.json (mavzular) assetlarda bor')
if os.path.exists(ti):
    TI = json.load(open(ti, encoding='utf-8'))
    ok(len(TI['n']) >= 20, f"{len(TI['n'])} mavzu, {sum(TI['n'].values())} soʻz")
    ok(all(os.path.exists(os.path.join(ASSETS, 'lt_%s.json' % c)) for c in TI['n']),
       'har bir mavzu fayli joyida')
    import glob as _g
    noth = 0
    for _p in sorted(_g.glob(os.path.join(ASSETS, 'lx_??.json')))[:40]:
        for _r in json.load(open(_p, encoding='utf-8')):
            if not _r.get('t'):
                noth += 1
    ok(noth == 0, f'mavzusiz soʻz: {noth}')

try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        errs = []
        pg = b.new_context(viewport={'width': 412, 'height': 900}).new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js'))
        pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('lang',JSON.stringify('uz'))")
        pg.goto(f'http://127.0.0.1:{PORT}/_t90.html'); pg.wait_for_timeout(2200)

        ok(pg.evaluate("!!(window.__o90&&__o90.idx())"), 'baza indeksi ilovada ochildi')
        ok(pg.evaluate("__o90.lookup('photosynthesis',3).length>0"), 'noyob soʻz bazadan topildi')

        pg.evaluate("()=>document.getElementById('openLib').click()"); pg.wait_for_timeout(400)
        pg.fill('#q', 'photosynthesis'); pg.wait_for_timeout(700)
        ok(pg.locator('li.lx90').count() > 0, '«Katta lugʻat» kartochkasi chiqdi')
        txt = pg.evaluate("(document.querySelector('li.lx90')||{}).textContent||''")
        ok('photosynthesis' in txt.lower(), 'kartochkada soʻzning oʻzi bor')
        ok(pg.locator('li.lx90 .lxi').count() > 0, 'transkripsiya koʻrsatildi')
        ok(pg.locator('li.lx90 .lxp ol li').count() > 0, 'inglizcha taʼrif koʻrsatildi')
        ok('RU' in txt or 'UZ' in txt, 'rus yoki oʻzbek tarjimasi koʻrsatildi')

        # oʻquv bazasidagi soʻz ikki marta chiqmasin
        pg.fill('#q', 'water'); pg.wait_for_timeout(700)
        dup = pg.evaluate("""()=>{const n=[...document.querySelectorAll('#libList li')]
            .filter(li=>((li.querySelector('.en')||{}).textContent||'').trim().toLowerCase().replace(/^№\\d+\\s*/,'')==='water');return n.length}""")
        ok(dup <= 1, f'«water» takrorlanmadi ({dup} marta)')

        # sinonimga bosilsa qayta qidiruv
        pg.fill('#q', 'enormous'); pg.wait_for_timeout(700)
        if pg.locator('li.lx90 .xrl').count():
            w = pg.evaluate("document.querySelector('li.lx90 .xrl').dataset.w")
            pg.evaluate("()=>document.querySelector('li.lx90 .xrl').click()"); pg.wait_for_timeout(600)
            ok(pg.input_value('#q').lower() == str(w).lower(), 'sinonimga bosilganda qidiruv almashdi')
        else:
            print('  · sinonim chipi yoʻq — oʻtkazildi')

        # lugʻatimga qoʻshish
        pg.fill('#q', 'photosynthesis'); pg.wait_for_timeout(700)
        pg.evaluate("""()=>{const b=[...document.querySelectorAll('li.lx90 .tools .ib')]
            .find(x=>/qoʻshish|Добавить|Add/i.test(x.getAttribute('aria-label')||''));if(b)b.click()}""")
        pg.wait_for_timeout(500)
        ok(pg.evaluate("(document.getElementById('eEn')||{}).value||''").lower() == 'photosynthesis',
           'yozuv tahrir oynasiga toʻldirilgan holda tushdi')

        # 11.3: soʻz shakli asos soʻzga olib boradi
        pg.fill('#q', 'mice'); pg.wait_for_timeout(800)
        ok(pg.evaluate("JSON.stringify(__o90r.formOf('mice'))") == '["mouse","pl"]', 'shakl indeksi: mice → mouse (koʻplik)')
        txt = pg.evaluate("(document.querySelector('#libList')||{}).textContent||''")
        ok('mouse' in txt, 'kartochkada asos soʻz koʻrsatildi')

        # 11.3: oʻzbekcha soʻrov inglizcha soʻzni topadi
        pg.fill('#q', 'yurak'); pg.wait_for_timeout(900)
        txt = pg.evaluate("(document.querySelector('#libList')||{}).textContent||''").lower()
        ok('heart' in txt, 'oʻzbekcha soʻrov «yurak» → heart')

        # 11.3: ruscha soʻrov
        pg.fill('#q', 'вода'); pg.wait_for_timeout(900)
        txt = pg.evaluate("(document.querySelector('#libList')||{}).textContent||''").lower()
        ok('water' in txt, 'ruscha soʻrov «вода» → water')

        # 11.3: WordNet sinonim/antonim
        pg.fill('#q', 'increase'); pg.wait_for_timeout(800)
        txt = pg.evaluate("(document.querySelector('li.lx90')||{}).textContent||''")
        ok(pg.evaluate("__o90.lookup('increase',1)[0].p.some(b=>b.s&&b.s.length)"), 'WordNet sinonimlari bor')
        ok(pg.evaluate("__o90.lookup('increase',1)[0].p.some(b=>b.a&&b.a.length)"), 'WordNet antonimlari bor')

        # 11.4: har bir soʻzga kamida uchta misol (krossxavola bilan toʻldiriladi)
        for w in ('water', 'penguin', 'photosynthesis', 'enormous', 'excipient'):
            pg.fill('#q', w); pg.wait_for_timeout(800)
            n = pg.evaluate("""w=>{const li=[...document.querySelectorAll('li.lx90')]
                .find(x=>((x.querySelector('.en')||{}).textContent||'').trim().toLowerCase().startsWith(w));
                return li?li.querySelectorAll('.lxex .lxx').length:-1}""", w)
            ok(n >= 3, f'«{w}»: {n} ta misol koʻrsatildi')

        # 11.6: soʻz shakli/muqobil shakl — asosiy soʻz va uning tarjimasi koʻrsatiladi (rf)
        pg.fill('#q', 'whale sharks'); pg.wait_for_timeout(800)
        txt = pg.evaluate("""()=>{const li=[...document.querySelectorAll('li.lx90')]
            .find(x=>((x.querySelector('.en')||{}).textContent||'').trim().toLowerCase().startsWith('whale sharks'));
            return li?li.textContent:''}""")
        ok('whale shark' in txt and 'koʻplik' in txt.lower(), '«whale sharks» → koʻplik: whale shark')
        ok('baliq baliqlari' not in txt, 'soʻz shaklining xato mashina tarjimasi koʻrsatilmadi')

        # 11.7: inglizcha iboralar — kamida 3 misol, iboraning oʻzi (oʻrinbosar bilan)
        # uchraydigan misol, mavzu va oʻzbekcha maʼnosi
        for w, key in (("hold one's horses", 'horses'), ("pull oneself together", 'together'),
                       ("get on someone's nerves", 'nerves')):
            pg.fill('#q', w); pg.wait_for_timeout(900)
            r = pg.evaluate("""w=>{const li=[...document.querySelectorAll('li.lx90')]
                .find(x=>((x.querySelector('.en')||{}).textContent||'').trim().toLowerCase().startsWith(w));
                if(!li) return null;
                return {n:li.querySelectorAll('.lxex .lxx').length,
                        x:[...li.querySelectorAll('.lxex .lxx')].map(e=>e.textContent.toLowerCase()),
                        cat:li.querySelectorAll('.lxcat').length,
                        uz:!!li.querySelector('.lxgm') || [...li.querySelectorAll('div.o:not(.lxmt) i')].some(i=>i.textContent=='UZ')}}""", w)
            ok(bool(r) and r['n'] >= 3 and r['cat'] > 0, f'«{w}»: {r and r["n"]} misol, mavzu {r and r["cat"]}')
            ok(bool(r) and any(key in x for x in r['x'][:3]), f'«{w}»: iboraning oʻzi misolda uchradi')
            ok(bool(r) and r['uz'], f'«{w}»: oʻzbekcha maʼnosi koʻrsatildi')

        # 11.9: mavzudan tayyor toʻplam (IELTS uchun iboralar ham shu yoʻl bilan)
        pg.evaluate("()=>document.getElementById('openLib').click()"); pg.wait_for_timeout(400)
        LIB = "JSON.parse(Native.load('lib.json')||'[]')"
        n0 = pg.evaluate(LIB + ".length")
        n = pg.evaluate("__o90.addSet('ibor',20)"); pg.wait_for_timeout(400)
        lib = pg.evaluate(LIB)
        ok(n == 20 and len(lib) - n0 == 20, f'«Iboralar» mavzusidan 20 ta ibora qoʻshildi ({n})')
        ok(all(e.get('en') and (e.get('uz') or e.get('ru')) for e in lib[-20:]), 'har bir yozuvda ibora va tarjimasi bor')
        ok(sum(1 for e in lib[-20:] if e.get('note')) >= 18, 'yozuvlarda taʼrif va misollar izohda')
        ok(pg.evaluate("__o90.addSet('ibor',20)") == 20 and pg.evaluate(LIB + ".length") == n0 + 40, 'ikkinchi toʻplam — takrorlanmaydigan yangi iboralar')

        # 11.9: misolda soʻzning oʻzi ajratib koʻrsatiladi
        for w, frag in (('water', 'water'), ('penguin', 'penguin'), ("hold one's horses", 'horses')):
            pg.fill('#q', w); pg.wait_for_timeout(900)
            n = pg.evaluate("""w=>{const li=[...document.querySelectorAll('li.lx90')]
                .find(x=>((x.querySelector('.en')||{}).textContent||'').trim().toLowerCase().startsWith(w));
                if(!li)return null;const ex=[...li.querySelectorAll('.lxex .lxx')];
                return [ex.length, ex.filter(p=>p.querySelector('b.lxw')).length,
                        ex.map(p=>[...p.querySelectorAll('b.lxw')].map(b=>b.textContent.toLowerCase()))]}""", w)
            ok(bool(n) and n[1] >= max(1, n[0] - 1) and any(frag in x for row in n[2] for x in row),
               f'«{w}»: {n and n[1]}/{n and n[0]} misolda soʻz ajratildi')

        # 11.7: feʼlli ibora mavzusi oxirgi soʻzdan olinmaydi («take it out on» ≠ geografiya)
        for w, good in (("take it out on", ('hiss', 'ibor')), ("come by", ('ibor',)), ("man up", ('ibor', 'hiss', 'psix'))):
            pg.fill('#q', w); pg.wait_for_timeout(800)
            t = pg.evaluate("""w=>{const li=[...document.querySelectorAll('li.lx90')]
                .find(x=>((x.querySelector('.en')||{}).textContent||'').trim().toLowerCase().startsWith(w));
                const c=li&&li.querySelector('.lxcat'); return c?c.dataset.t:''}""", w)
            ok(t in good, f'«{w}»: mavzu {t!r}')

        # 11.4: mavzu yorligʻi va mavzu boʻyicha soʻzlar roʻyxati
        pg.fill('#q', 'penguin'); pg.wait_for_timeout(800)
        ok(pg.locator('li.lx90 .lxcat').count() > 0, 'mavzu yorligʻi koʻrsatildi')
        if pg.locator('li.lx90 .lxcat').count():
            pg.evaluate("()=>document.querySelector('li.lx90 .lxcat').click()"); pg.wait_for_timeout(400)
            ok(pg.locator('li.lx90 .lxcl button').count() > 5, 'mavzu boʻyicha soʻzlar roʻyxati ochildi')

        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
    try: os.remove(out)
    except Exception: pass

print(('t90: ✓ hammasi joyida' if not fails else 't90: ✗ %d kamchilik: %s' % (len(fails), fails)))
raise SystemExit(1 if fails else 0)
