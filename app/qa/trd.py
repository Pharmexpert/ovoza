"""v10.0 · ext51 sinovi: oʻquvchi soʻz kartasi (EPUB va PDF), soʻz daftari/toʻplamlar, OCR (mock N.ocrRun → qatlam),
«Oʻzbek manbalari», DjVu → PDF tugmasi, boʻsh ekranlar, TalkBack aria-label, EPUB qaydlar HTML eksporti.
Ishga tushirish: python3 ext/build.py && python3 qa/trd.py [shots_dir]"""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books')
PORT = int(os.environ.get('QA_PORT', '8784')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/shots_rd'
os.makedirs(OUT, exist_ok=True)
# rasm-sahifali (matn qatlamisiz) PDF — OCR sinovi uchun
def img_pdf(path):
    objs = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Kids[3 0 R 4 0 R]/Count 2>>', b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 400 600]>>', b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 400 600]>>']
    out = b'%PDF-1.4\n'; offs = []
    for i, o in enumerate(objs): offs.append(len(out)); out += b'%d 0 obj\n' % (i + 1) + o + b'\nendobj\n'
    x = len(out); out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % o for o in offs)
    out += b'trailer\n<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, x); open(path, 'wb').write(out)
img_pdf(os.path.join(OUT, 'scan.pdf')); open(os.path.join(OUT, 'scan.djvu'), 'wb').write(b'AT&TFORM' + b'\0' * 100)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path):
        p = path.split('?')[0]
        if p.startswith('/qabooks/'):
            n = os.path.basename(p); q = os.path.join(OUT, n)
            return q if os.path.exists(q) else os.path.join(BOOKS, n)
        return os.path.join(ASSETS, p.lstrip('/'))
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []; fails = []
def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)
MOCK10 = r"""
(function(){const A=()=>window.App;window.__ocr=[];window.__b64=[];window.__web=[];
Object.assign(window.Native,{
  ocrAvail:()=>true, ocrLangs:()=>JSON.stringify({installed:['eng'],all:['uzb','uzb_cyrl','rus','eng']}),
  ocrDownload(l){setTimeout(()=>A().onOcr('dl',l,'100'),30)},
  ocrRun(id,b64,langs){window.__ocr.push([id,b64.length,langs]);setTimeout(()=>A().onOcr('done',id,JSON.stringify({w:800,h:1200,text:'Scanned heading here.\n\nThe quick brown fox jumps over the lazy dog. Second scanned sentence works!',
    words:[{t:'Scanned',x:60,y:80,w:160,h:30,c:95},{t:'heading',x:230,y:80,w:150,h:30,c:93},{t:'here.',x:390,y:80,w:90,h:30,c:90},{t:'The',x:60,y:140,w:60,h:26},{t:'quick',x:130,y:140,w:90,h:26},{t:'brown',x:230,y:140,w:100,h:26},{t:'fox',x:340,y:140,w:60,h:26}]})),60)},
  webOpen(u,t){window.__web.push([u,t])},
  libConvert(u){window.__calls.push(['libConvert',u]);setTimeout(()=>A().onLib('convert',JSON.stringify({ok:true,id:'cv1',uri:'content://qa/t.pdf',name:'scan.pdf',ext:'pdf',size:3251,mod:0,folder:''})),80)},
  saveB64(n,m,b){window.__b64.push(['save',n,m,b])}, shareB64(a,n,b){window.__b64.push(['share',a,n,b])}, shareUri(u,t){window.__calls.push(['shareUri',u,t])},
  apiDevice:()=>'dev-test', appChannel:()=>'side', appCode:()=>1000,
  api(id,path,body){window.__calls.push(['api',path,body]);const r=path.startsWith('/sources')?{ok:true,sources:[{id:'z',title:'ZiyoNET kutubxonasi',desc:'Bepul kitoblar',url:'https://kutubxona.ziyonet.uz',kind:'web',lang:'uz',icon:'📚'},{id:'m',title:'Mutolaa',desc:'E-kitoblar',url:'https://mutolaa.uz',kind:'web',lang:'uz',icon:'📖'},{id:'g',title:'Gutenberg (OPDS)',desc:'https://m.gutenberg.org/ebooks.opds/',url:'https://m.gutenberg.org/ebooks.opds/',kind:'opds',lang:'en',icon:'🌐'}]}
    :path.startsWith('/packs')?{ok:true,packs:[{id:'p1',title:'Test lugʻat',kind:'dict',ver:1,size:2048,url:'/pack/p1.json',lang:'en'},{id:'p2',title:'Hikoyalar',kind:'text',ver:1,url:'/pack/p2.json',lang:'uz'},{id:'p3',title:'Yangiliklar 10.1',kind:'news',ver:'10.1',url:'/pack/p3.json'}]}
    :path==='/pack/p1.json'?{kind:'dict',entries:[{en:'zymurgy',uz:'zimurgiya (achitish kimyosi)',ru:'зимургия',pos:'noun',lvl:'C2',t:'science',ex:['*Zymurgy* is the study of fermentation.']},{en:'quokka',uz:'kvokka',ru:'квокка',lvl:'B2'}]}
    :path==='/pack/p2.json'?{kind:'text',items:[{title:'Kichik hikoya',lang:'uz',text:'Bir bor ekan, bir yoʻq ekan. Qadim zamonda bir dehqon yashagan ekan.'}]}
    :path==='/pack/p3.json'?{kind:'news',ver:'10.1',items:[{icon:'📦',title:'Paketlar','text':'Kontent paketlari serverdan keladi.'}]}
    :path==='/stats'?{ok:true}:path.startsWith('/ping')?{ok:true}:{ok:false};
    setTimeout(()=>A().onApi(id,JSON.stringify(r)),40)}
});})();"""
CLEAN = "()=>{document.querySelectorAll('#nwM,.qlpin').forEach(x=>x.remove())}"
def newpage(ctx, init=''):
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js')); pg.add_init_script(MOCK10)
    pg.add_init_script("localStorage.setItem('krAud','true');localStorage.setItem('ocrLang',JSON.stringify('eng'));localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}))" + (';' + init if init else ''))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2600); pg.evaluate(CLEAN); return pg
def scan(pg):
    names = sorted(f for f in os.listdir(BOOKS) if not f.endswith('.json')) + ['scan.pdf', 'scan.djvu']
    metas = [{'id': 'b%02d' % i, 'uri': 'content://qa/' + n, 'name': n, 'ext': ('fb2.zip' if n.endswith('.fb2.zip') else n.rsplit('.', 1)[1]), 'size': os.path.getsize(os.path.join(OUT if n.startswith('scan.') else BOOKS, n)), 'mod': 0, 'folder': 'Kitoblar', 'tree': 'content://tree/primary%3ABooks'} for i, n in enumerate(names)]
    pg.evaluate('m=>{window.__folders=["content://tree/primary%3ABooks"];App.onLibScan("content://tree/primary%3ABooks",JSON.stringify(m))}', metas); pg.wait_for_timeout(600)
    return {m['name']: m['id'] for m in metas}
WORD_CLICK = """()=>{const sp=[...document.querySelectorAll('#krText .snt')].find(s=>s.firstChild&&s.firstChild.nodeType===3&&/\\p{L}{4,}/u.test(s.firstChild.nodeValue));
  const t=sp.firstChild,v=t.nodeValue,m=/\\p{L}{4,}/u.exec(v);const r=document.createRange();r.setStart(t,m.index);r.setEnd(t,m.index+m[0].length);const rc=r.getBoundingClientRect();
  return {w:m[0],x:rc.left+rc.width/2,y:rc.top+rc.height/2,ctx:sp.textContent.trim()}}"""
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    # ---------- boʻsh ekranlar (kitobsiz, audiosiz) ----------
    pg = newpage(ctx, 'window.__noAu=1'); pg.evaluate('()=>{window.__audios=[]}')
    pg.evaluate('()=>__o51.nav("kt")'); pg.wait_for_timeout(500)
    ok(pg.eval_on_selector_all('#ktBody .ktempty .e51 #e51Add', 'e=>e.length') == 1, 'Kutubxona boʻsh: «Birinchi kitobni qoʻshing» tugmasi'); pg.screenshot(path=f'{OUT}/01_kt_empty.png')
    pg.click('#e51Src'); pg.wait_for_timeout(500); ok(pg.is_visible('#uzSrc'), 'boʻsh ekrandan «Oʻzbek manbalari» → Tarmoq boʻlimi ochildi')
    pg.click('#tabbar button[data-t="qd"]'); pg.wait_for_timeout(500)
    ok(pg.eval_on_selector_all('#qdBody .qdempty .e51 [data-t]', 'e=>e.length') >= 4, 'Qaydlar boʻsh: shablonlar va «Birinchi qaydni yarating»'); pg.screenshot(path=f'{OUT}/02_qd_empty.png')
    pg.click('#qdBody .e51 [data-t="todo"]'); pg.wait_for_timeout(800)
    ok(pg.is_visible('#qe') and pg.eval_on_selector('#qeB', 'e=>e.innerText').strip() != '', 'shablon bosilganda yangi qayd matn bilan ochildi'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    pg.evaluate('()=>__o51.nav("au")'); pg.wait_for_timeout(500)
    ok(pg.eval_on_selector_all('#auBody .e51 #e51Dict', 'e=>e.length') == 1, 'Audiolar boʻsh: «Diktovkani boshlang»')
    pg.evaluate('()=>__o51.wnbOpen()'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#wnb .wnbe') and pg.eval_on_selector_all('#wnb .wnbe li', 'e=>e.length') == 3, 'Soʻz daftari boʻsh: 3 bosqichli yoʻriqnoma'); pg.screenshot(path=f'{OUT}/03_wnb_empty.png')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200)
    # TalkBack: matnsiz tugmalar
    for f in ['__o51.nav("hub")', '__o51.nav("lib")', '__o51.nav("pf")', '__o51.nav("kt")', '__o51.trk()', '__o51.set()']:
        pg.evaluate('()=>' + f); pg.wait_for_timeout(350)
    pg.evaluate('()=>__o51.a11y()')
    miss = pg.evaluate("()=>[...document.querySelectorAll('button:not([aria-label]):not([aria-labelledby])')].filter(b=>!b.textContent.trim()&&b.querySelector('svg')).map(b=>b.id||b.className).slice(0,10)")
    ok(len(miss) == 0, 'TalkBack: aria-label siz ikonkali tugmalar yoʻq' + ('' if not miss else ': ' + ', '.join(miss)))
    lab = pg.evaluate("()=>{const b=document.querySelector('#ktView');return b&&b.getAttribute('aria-label')}"); ok(bool(lab), f'ikonkadan yorliq olindi (#ktView → {lab!r})')
    pg.close()
    # ---------- kitoblar bilan ----------
    pg = newpage(ctx); ids = scan(pg)
    # Oʻzbek manbalari (Tarmoq)
    pg.evaluate('()=>__o51.nav("kt")'); pg.wait_for_timeout(300); pg.click('#ktTabs [data-k="net"]'); pg.wait_for_timeout(900)
    n = pg.eval_on_selector_all('#uzSrc .row1', 'e=>e.length'); ok(n >= 3, f'Oʻzbek manbalari roʻyxati Tarmoq tepasida ({n} ta)')
    ok(pg.evaluate("()=>JSON.parse(localStorage.srcs).list.length") == 3, 'manbalar serverdan olinib keshlandi (LS srcs)'); pg.screenshot(path=f'{OUT}/04_sources.png')
    pg.click('#uzSrc .row1[data-s="0"]'); pg.wait_for_timeout(200)
    ok(pg.evaluate('()=>window.__web.length&&window.__web[0][0]') == 'https://kutubxona.ziyonet.uz', 'web manba N.webOpen bilan ochildi')
    pg.evaluate('''()=>App.onWeb('download',JSON.stringify({id:'w1',uri:'file:///books/z.epub',name:'z.epub',ext:'epub',size:1960,mod:0,folder:''}))'''); pg.wait_for_timeout(300)
    ok(pg.evaluate('()=>!!__o34.BOOKS().w1'), 'brauzerdan yuklangan kitob kutubxonaga qoʻshildi (App.onWeb)')
    pg.click('#uzSrc .row1[data-s="2"]'); pg.wait_for_timeout(900)
    ok(pg.eval_on_selector_all('#ktBody .opd', 'e=>e.length') == 2, 'OPDS manba — katalog ochildi (OPDS yozuvlari)'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # EPUB: soʻz kartasi
    lid = ids['long.epub']; pg.evaluate('id=>__o34.openBook(id)', lid); pg.wait_for_timeout(900)
    w = pg.evaluate(WORD_CLICK); pg.mouse.click(w['x'], w['y']); pg.wait_for_timeout(700)
    # 11.13 (ext122): bir bosish — tezkor tarjima oynasi; «Batafsil» — toʻliq karta
    ok(pg.is_visible('#tp122'), 'EPUB: soʻzga bir marta bosilganda tezkor tarjima oynasi')
    ok(w['w'] in pg.inner_text('#tp122'), 'tezkor oynada bosilgan soʻz')
    pg.evaluate("document.getElementById('tpMore').click()"); pg.wait_for_timeout(600)
    ok(pg.is_visible('#wcard.on'), 'EPUB: «Batafsil» — soʻz kartasi ochildi')
    ok(pg.eval_on_selector('#wcW', 'e=>e.textContent') == w['w'], f"kartada soʻz: {w['w']!r}")
    ok(not pg.evaluate("()=>document.getElementById('kr').classList.contains('imm')"), 'bosish immersiv rejimni almashtirmadi')
    pg.wait_for_timeout(300); body = pg.eval_on_selector('#wcB', 'e=>e.innerText'); ok(len(body.strip()) > 3, 'karta tanasi: maʼno yoki tarjima bor — ' + repr(body[:60]))
    pg.screenshot(path=f'{OUT}/05_card_epub.png')
    pg.click('#wcHandle'); pg.wait_for_timeout(300); ok(pg.evaluate("()=>document.getElementById('wcard').classList.contains('full')"), 'tutqich bosilganda karta kattalashdi')
    # soʻz daftariga
    pg.click('#wcNb'); pg.wait_for_timeout(400); ok(pg.is_visible('#pkSheet.on'), 'toʻplam tanlash varagʻi')
    pg.click('#pkSheet [data-k^="new:"]'); pg.wait_for_timeout(400)
    wnb = pg.evaluate('()=>JSON.parse(localStorage.wnb)'); colls = list(wnb['colls'].values())
    ok(len(colls) == 1 and colls[0]['bookId'] == lid and colls[0]['words'][0]['w'] == w['w'], 'soʻz kitob toʻplamiga saqlandi (LS wnb)')
    ok(pg.evaluate('()=>__o51.bk().includes("wnb")'), 'wnb zaxira kalitlariga qoʻshildi')
    pg.wait_for_timeout(1500); ok(pg.eval_on_selector_all('#krText .wtap', 'e=>e.length') == 0, 'chiziq 1,5 s dan soʻng olib tashlandi')
    pg.evaluate('()=>__o51.cardClose()'); pg.wait_for_timeout(200)
    # selBar «Lugʻat»
    pg.evaluate('''()=>{const sp=document.querySelectorAll('#krText .snt');const r=document.createRange();r.selectNodeContents(sp[6]);const s=getSelection();s.removeAllRanges();s.addRange(r)}'''); pg.wait_for_timeout(400)
    ok(pg.is_visible('#selBar [data-w]'), 'tanlov panelida «Lugʻat» tugmasi'); pg.click('#selBar [data-w]'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#wcard.on') and len(pg.eval_on_selector('#wcW', 'e=>e.textContent')) > 3, 'tanlangan ibora → karta'); pg.evaluate('()=>__o51.cardClose()')
    # belgilash + HTML eksport
    pg.evaluate('''()=>{const sp=document.querySelectorAll('#krText .snt');const r=document.createRange();r.setStart(sp[2].firstChild,0);r.setEnd(sp[3].firstChild,4);const s=getSelection();s.removeAllRanges();s.addRange(r)}'''); pg.wait_for_timeout(400)
    pg.click('#selBar [data-s="hl"]'); pg.wait_for_timeout(300)
    pg.evaluate('id=>__o47.share(Object.assign({},__o34.BOOKS()[id]))', lid); pg.wait_for_timeout(400)
    ok(pg.is_visible('#pkSheet [data-k="html"]'), 'EPUB «Faylni yuborish» → «Qaydlar bilan (HTML)» varianti'); pg.click('#pkSheet [data-k="html"]'); pg.wait_for_timeout(1500)
    html = pg.evaluate("()=>{const x=window.__b64[0];if(!x)return '';return decodeURIComponent(escape(atob(x[3])))}")
    ok('<mark' in html and '1-bob' in html and html.count('<section class="ch"') == 30, f'HTML eksport: 30 bob, <mark> belgilash ({len(html)} belgi)')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # soʻz daftari ekrani
    pg.evaluate('()=>__o51.wnbOpen()'); pg.wait_for_timeout(400); ok(pg.eval_on_selector_all('#wnb .wnbc', 'e=>e.length') == 1, 'Soʻz daftari: 1 toʻplam')
    pg.click('#wnb .wnbc'); pg.wait_for_timeout(300); ok(pg.eval_on_selector_all('#wnb .wnbw', 'e=>e.length') == 1, 'toʻplam sahifasi: 1 soʻz'); pg.screenshot(path=f'{OUT}/06_wnb.png')
    pg.click('#wnb .wnbt [data-a="fc"]'); pg.wait_for_timeout(400); ok(pg.is_visible('#wnq') and pg.is_visible('#wnqCard'), 'kartochka mashqi ochildi'); pg.click('#wnqCard'); pg.wait_for_timeout(200); pg.click('#wnqYes'); pg.wait_for_timeout(300)
    ok('1 / 1' in pg.eval_on_selector('#wnqB', 'e=>e.innerText'), 'kartochka natijasi'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200)
    pg.click('#wnb .wnbt [data-a="dc"]'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#wnqIn') or pg.is_visible('#dic'), 'diktovka mashqi ochildi'); pg.screenshot(path=f'{OUT}/07_dict.png')
    if pg.is_visible('#wnqIn'):
        pg.fill('#wnqIn', w['w']); pg.click('#wnqChk'); pg.wait_for_timeout(300); ok('✓' in pg.eval_on_selector('#wnqFb', 'e=>e.textContent'), 'diktovka: toʻgʻri javob tekshirildi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(200)
    pg.click('#wnbMore'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="exp"]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("()=>window.__calls.some(c=>c[0]==='exportFile'&&/\\.txt$/.test(c[1]))"), 'toʻplam TXT eksport'); pg.evaluate('()=>App.back()'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    ok(pg.eval_on_selector('#wnbLibBtn small', 'e=>e.textContent').startswith('1 '), 'Lugʻat ekranida «Kitoblardan · 1 ta soʻz»')
    # PDF: matn qatlamidagi soʻz
    pid = ids['t.pdf']; pg.evaluate('id=>__o34.openBook(id)', pid); pg.wait_for_timeout(1800)
    it = pg.evaluate('''async()=>{const o=await __o51.pdfItems(1);const el=document.querySelector('#krPdf .pg[data-p="1"]');const rc=el.getBoundingClientRect(),k=rc.width/o.w;const i=o.items.find(x=>x.str.trim().split(' ').length>3)||o.items[0];const t=i.transform;
      return {str:i.str,n:o.n,x:rc.left+(t[4]+4)*k,y:rc.top+(o.h-t[5]-i.height*.4)*k}}''')
    pg.mouse.click(it['x'], it['y']); pg.wait_for_timeout(700)
    ok(pg.is_visible('#wcard.on'), 'PDF: matn qatlamidagi soʻzga bosilganda karta')
    cw = pg.eval_on_selector('#wcW', 'e=>e.textContent'); ok(cw and cw in it['str'], f'PDF kartadagi soʻz qatordan: {cw!r} ⊂ {it["str"][:40]!r}')
    ok(pg.eval_on_selector_all('#krPdf .wtapp', 'e=>e.length') == 1, 'PDF: soʻz ostida chiziq'); pg.screenshot(path=f'{OUT}/08_card_pdf.png')
    pg.evaluate('()=>__o51.cardClose()'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # OCR: skanerlangan PDF
    sid = ids['scan.pdf']; pg.evaluate('id=>__o34.openBook(id)', sid); pg.wait_for_timeout(1800)
    ok(pg.is_visible('#ocrBan.on'), 'rasm-sahifa: OCR banneri koʻrindi'); pg.screenshot(path=f'{OUT}/09_ocr_banner.png')
    pg.click('#ocrGo'); pg.wait_for_timeout(900)
    ok(pg.evaluate('()=>window.__ocr.length') == 1 and pg.evaluate('()=>window.__ocr[0][2]') == 'eng', 'N.ocrRun chaqirildi (til: eng, JPEG b64)')
    nl = pg.eval_on_selector_all('#krPdf .pg[data-p="1"] .ocrlay .ocrl', 'e=>e.length'); ok(nl == 7, f'koʻrinmas OCR matn qatlami: {nl} soʻz')
    ok(pg.evaluate('id=>!!Native.load("ocr_"+id+".json")', sid), 'OCR natijasi kitob keshiga yozildi (N.save ocr_<id>.json)')
    ok(not pg.is_visible('#ocrBan.on'), 'banner yashirildi')
    pg.click('#krPdf .ocrl:nth-child(5)'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#wcard.on') and pg.eval_on_selector('#wcW', 'e=>e.textContent') == 'quick', 'OCR soʻziga bosilganda karta (quick)'); pg.evaluate('()=>__o51.cardClose()')
    pg.click('#krPlay'); pg.wait_for_timeout(500)
    rd = pg.evaluate('()=>window.__read[window.__read.length-1]'); ok(bool(rd) and rd[0] >= 2, f'ovozli oʻqish OCR matni bilan (readStart: {rd})'); pg.click('#krPlay'); pg.wait_for_timeout(200); pg.evaluate('()=>__o34.gotoPage(1)'); pg.wait_for_timeout(300)
    pg.click('#krMode'); pg.wait_for_timeout(1100)
    ok(pg.eval_on_selector_all('#krText .snt', 'e=>e.length') >= 2, 'matn rejimida OCR matni gaplarga boʻlindi'); pg.screenshot(path=f'{OUT}/10_ocr_text.png')
    pg.click('#krMode'); pg.wait_for_timeout(400)
    pg.click('#krOcr'); pg.wait_for_timeout(300); ok(pg.is_visible('#pkSheet [data-k="find"]'), 'OCR menyusi: qidiruv, Qaydlarga saqlash')
    pg.click('#pkSheet [data-k="note"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="cur"]'); pg.wait_for_timeout(400)
    ok(pg.evaluate('()=>{__o37.load();return __o37.DB().notes.some(n=>/Scanned heading/.test(n.body||n.prev||JSON.stringify(n)))}') or pg.evaluate('()=>!!Native.load("qd_index.json")'), 'OCR matni Qaydlarga saqlandi')
    pg.click('#krOcr'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="all"]'); pg.wait_for_timeout(1200)
    ok(pg.evaluate('()=>window.__ocr.length') == 2, 'butun kitob: faqat aniqlanmagan sahifa (2-sahifa) OCR qilindi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # DjVu → PDF
    did = ids['scan.djvu']; pg.evaluate('id=>__o34.openBook(id)', did); pg.wait_for_timeout(500)
    ok(pg.is_visible('#djvuConv'), 'DjVu: «PDF ga aylantirish» tugmasi'); pg.screenshot(path=f'{OUT}/11_djvu.png'); pg.click('#djvuConv'); pg.wait_for_timeout(900)
    ok(pg.evaluate("()=>window.__calls.some(c=>c[0]==='libConvert')"), 'N.libConvert chaqirildi')
    ok(pg.evaluate('()=>!!__o34.BOOKS().cv1&&__o34.BOOKS().cv1.ext==="pdf"'), 'aylantirilgan PDF kutubxonaga qoʻshildi')
    pg.wait_for_timeout(1500); ok(pg.evaluate('()=>__o34.R.b&&__o34.R.b.id==="cv1"&&__o34.R.kind==="pdf"'), 'yangi PDF oʻquvchida ochildi')
    pg.evaluate('()=>App.back()'); pg.wait_for_timeout(300)
    # oflayn DjVu
    pg.evaluate('()=>{Native.isOnline=()=>false}'); pg.evaluate('id=>__o34.openBook(id)', did); pg.wait_for_timeout(400); pg.click('#djvuConv'); pg.wait_for_timeout(200)
    ok('Internet' in pg.eval_on_selector('#toast span', 'e=>e.textContent'), 'oflayn: «Internet kerak»'); pg.evaluate('()=>{Native.isOnline=()=>true}'); pg.evaluate('()=>App.back()')
    # ---------- RU interfeys: tarjimasiz satrlar ----------
    p2 = newpage(ctx, "localStorage.setItem('uiLang',JSON.stringify('ru'))"); ids2 = scan(p2)
    p2.evaluate('id=>__o34.openBook(id)', ids2['long.epub']); p2.wait_for_timeout(800); w2 = p2.evaluate(WORD_CLICK); p2.mouse.click(w2['x'], w2['y']); p2.wait_for_timeout(600)
    tp = p2.eval_on_selector('#tp122', 'e=>e.innerText'); p2.evaluate("document.getElementById('tpMore').click()"); p2.wait_for_timeout(600)
    txt = p2.eval_on_selector('#wcard', 'e=>e.innerText') + tp; bad = [t for t in ['Lugʻatga oʻtish', 'Soʻz daftariga', 'Izoh', 'Lugʻatda yoʻq', 'Batafsil', 'Katta lugʻat'] if t in txt]
    ok(not bad, 'ru: karta tugmalari tarjima qilingan' + ('' if not bad else ': ' + ', '.join(bad))); p2.screenshot(path=f'{OUT}/12_ru_card.png'); p2.close()
    pg.close(); b.close()
srv.shutdown()
print('pageerrors:', len(errs)); [print('  ', e[:300]) for e in errs[:15]]
print('FAILS:', len(fails)); [print('  ', f) for f in fails]
