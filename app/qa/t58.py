"""v10.0 · ext58 sinovi («Davom ettirish» kartasi, xato hisobotini serverga yuborish). Qolgan sarlavha t56 dan: ext56 sinovi (hujjatda qidirish, lotin yozuvi, kitob lugʻati); sarlavha trd.py dan: oʻquvchi soʻz kartasi (EPUB va PDF), soʻz daftari/toʻplamlar, OCR (mock N.ocrRun → qatlam),
«Oʻzbek manbalari», DjVu → PDF tugmasi, boʻsh ekranlar, TalkBack aria-label, EPUB qaydlar HTML eksporti.
Ishga tushirish: python3 ext/build.py && python3 qa/trd.py [shots_dir]"""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books')
PORT = int(os.environ.get('QA_PORT', '8788')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/shots_58'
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
    pg = newpage(ctx); ids = scan(pg)
    pg.evaluate('()=>__o34.ktOpen&&__o34.ktOpen()'); pg.wait_for_timeout(500)
    ok(not pg.is_visible('.ktcont'), 'hech narsa oʻqilmagan — «Davom ettirish» kartasi yoʻq')
    bid = ids['long.epub']; pg.evaluate('id=>__o34.openBook(id)', bid); pg.wait_for_timeout(900)
    pg.evaluate('()=>__o34.closeRd()'); pg.wait_for_timeout(300); pg.evaluate('()=>__o34.ktOpen&&__o34.ktOpen()'); pg.wait_for_timeout(500)
    ok(pg.is_visible('.ktcont') and pg.get_attribute('.ktcont', 'data-id') == bid, '«Davom ettirish» kartasi oxirgi kitobni koʻrsatadi')
    pg.screenshot(path=f'{OUT}/01_cont.png')
    pg.fill('#ktQ', 'zzz'); pg.wait_for_timeout(500); ok(not pg.is_visible('.ktcont'), 'qidiruvda karta yashirinadi'); pg.fill('#ktQ', ''); pg.wait_for_timeout(500)
    pg.click('.ktcont'); pg.wait_for_timeout(900); ok(pg.is_visible('#kr'), 'kartani bosish kitobni ochadi')
    # xato hisoboti: Diagnostika → «Dasturchiga yuborish» → /support (cat=bug, diag.report)
    ctx2 = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg3 = newpage(ctx2, "Native.crashLog=()=>'2026-10-17 10:00:00 [main] Samsung S25 Android 16\\njava.lang.RuntimeException: test\\n'")
    t = ''
    for _ in range(40):
        pg3.wait_for_timeout(250); t = pg3.inner_text('#toast') if pg3.is_visible('#toast') else ''
        if 'yopildi' in t: break
    ok('yopildi' in t, 'oldingi yopilishdan keyin taklif chiqdi: ' + t[:70])
    pg3.evaluate('()=>__o58.sendReport()'); pg3.wait_for_timeout(400)
    c = pg3.evaluate("()=>window.__calls.filter(c=>c[0]==='api'&&c[1]==='/support').map(c=>JSON.parse(c[2]))")
    ok(len(c) == 1 and c[0]['cat'] == 'bug' and 'RuntimeException' in c[0]['diag']['report'], 'hisobot /support ga yuborildi (cat=bug, xato izi bilan)')
    pg4 = newpage(ctx, "Native.crashLog=()=>'2026-10-17 10:00:00 [main] x\\n';localStorage.setItem('crSeen','1')"); pg4.wait_for_timeout(6500)
    ok(not ('yopildi' in (pg4.inner_text('#toast') if pg4.is_visible('#toast') else '')), 'koʻrilgan yopilish uchun taklif takrorlanmaydi')
    pg3.evaluate('()=>window.dgOpen?dgOpen():(window.__o21&&__o21.dgOpen())'); pg3.wait_for_timeout(800)
    ok(pg3.is_visible('#dgSend'), 'Diagnostikada «Dasturchiga yuborish» tugmasi bor'); pg3.screenshot(path=f'{OUT}/02_diag.png')
    # 10.1: oflayn ovoz modeli ilovada yoʻq → «yuklab olish» bandi, bosilganda N.uzDownload; progress va tugash
    pg5 = newpage(ctx2, "Native.uzTtsBundled=()=>false;Native.uzDownload=()=>{window.__uzdl=(window.__uzdl||0)+1};Native.uzImport=()=>{}")
    pg5.evaluate('()=>__o33.uzSheet()'); pg5.wait_for_timeout(400)
    sh = pg5.inner_text('#pkSheet') if pg5.is_visible('#pkSheet') else ''
    ok('Ovoza UZ v2 ni yuklab olish' in sh, 'model yoʻq — «Ovoza UZ v2 ni yuklab olish (≈56 MB)» bandi bor')
    pg5.evaluate("()=>{const b=[...document.querySelectorAll('#pkSheet [data-k],#pkSheet button,#pkSheet li')].find(x=>/yuklab olish/.test(x.textContent)&&/v2/.test(x.textContent));b&&b.click()}"); pg5.wait_for_timeout(300)
    ok(pg5.evaluate('()=>window.__uzdl') == 1, 'bosilganda N.uzDownload chaqirildi')
    pg5.evaluate("()=>App.onDl('uzv2','37')"); pg5.wait_for_timeout(100); ok('30%' in pg5.inner_text('#toast'), 'yuklash foizi koʻrsatiladi')
    pg5.evaluate("()=>App.onUzDl('done')"); pg5.wait_for_timeout(100); ok('oʻrnatildi' in pg5.inner_text('#toast'), 'tugagach xabar chiqadi')
    b.close()
print('JS xatolar:', errs[:5]); print('FAILS:', len(fails))
sys.exit(1 if fails or errs else 0)
