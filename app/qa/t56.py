"""v10.0 · ext56 sinovi (hujjatda qidirish, lotin yozuvi, kitob lugʻati); sarlavha trd.py dan: oʻquvchi soʻz kartasi (EPUB va PDF), soʻz daftari/toʻplamlar, OCR (mock N.ocrRun → qatlam),
«Oʻzbek manbalari», DjVu → PDF tugmasi, boʻsh ekranlar, TalkBack aria-label, EPUB qaydlar HTML eksporti.
Ishga tushirish: python3 ext/build.py && python3 qa/trd.py [shots_dir]"""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets'); BOOKS = os.path.join(HERE, 'books')
PORT = int(os.environ.get('QA_PORT', '8786')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/shots_56'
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

UZ = 'Ҳисобот матнлари бўйича ишлар амалга оширилди. Комиссия ишларини мувофиқлаштириш бўйича таклифлар берилди. Матнлар таҳрир қилинди ва ишлар давом этмоқда.'
open(os.path.join(OUT, 'uzc.txt'), 'w').write(UZ)
json.dump({'cover': '', 'chapters': [{'t': 'Ҳисобот', 'h': '<p>' + UZ + '</p><p>' + UZ + '</p>'}], 'author': '', 'title': 'Ҳисобот', 'lang': ''}, open(os.path.join(OUT, 'uzc.txt.json'), 'w'), ensure_ascii=False)
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = newpage(ctx)
    m = [{'id': 'u1', 'uri': 'content://qa/uzc.txt', 'name': 'uzc.txt', 'ext': 'txt', 'size': os.path.getsize(os.path.join(OUT, 'uzc.txt')), 'mod': 0, 'folder': 'Kitoblar', 'title': 'Ҳисобот'}]
    pg.evaluate('m=>{window.__folders=["content://tree/primary%3ABooks"];App.onLibScan("content://tree/primary%3ABooks",JSON.stringify(m))}', m); pg.wait_for_timeout(600)
    pg.evaluate('()=>__o34.openBook("u1")'); pg.wait_for_timeout(1200)
    ok(pg.is_visible('#kr') and 'Ҳисобот' in pg.inner_text('#krText'), 'oʻzbek kirill kitob ochildi')
    # 1) soʻz kartasi → «Hujjatda»
    pg.evaluate("()=>__o51.cardFor('ишларини','uz','')"); pg.wait_for_timeout(400)
    ok(pg.is_visible('#wcFind'), 'soʻz kartasida «🔎 Hujjatda» tugmasi bor'); pg.screenshot(path=f'{OUT}/01_card.png')
    pg.click('#wcFind'); pg.wait_for_timeout(600)
    t = pg.evaluate("()=>{const s=document.querySelector('#pkSheet.on h4,#pkSheet.on .pkh');return s?s.textContent:''}")
    ok('2' in t, 'hujjatdagi uchrashuvlar roʻyxati ochildi: ' + t); pg.screenshot(path=f'{OUT}/02_find.png'); pg.evaluate('()=>App.back()'); pg.wait_for_timeout(400)
    ok(not pg.is_visible('#pkSheet.on'), '«Orqaga» natijalar varagʻini yopadi')
    # 2) lotin yozuvi
    ok(pg.evaluate('()=>__o56.canLat()'), 'lotin yozuviga oʻtkazish taklif qilinadi')
    pg.evaluate('()=>__o56.toggleLat()'); pg.wait_for_timeout(300)
    tx = pg.inner_text('#krText'); ok('Hisobot' in tx and 'boʻyicha' in tx and 'Ҳ' not in tx, 'matn lotinga oʻtdi: ' + tx[:60])
    ok(pg.evaluate("()=>localStorage.getItem('lat_u1')") == 'true', 'tanlov kitob boʻyicha eslab qolindi')
    pg.screenshot(path=f'{OUT}/03_lat.png')
    pg.evaluate('()=>__o56.toggleLat()'); pg.wait_for_timeout(300); ok('Ҳисобот' in pg.inner_text('#krText'), 'asl kirill qaytdi')
    # 3) kitob lugʻati
    pg.evaluate('()=>__o56.voc()'); pg.wait_for_timeout(1500)
    n = pg.eval_on_selector_all('#kvoc .kvl li', 'e=>e.length'); ok(pg.is_visible('#kvoc') and n >= 3, f'kitob lugʻati: {n} ta soʻz')
    words = pg.evaluate("()=>[...document.querySelectorAll('#kvoc .kvl b')].map(b=>b.textContent)"); print('   ', words[:8])
    ok(not any(w.startswith('бўйича') for w in words), 'koʻmakchilar (boʻyicha) roʻyxatga kirmaydi')
    pg.screenshot(path=f'{OUT}/04_voc.png')
    pg.click('#kvAll'); pg.wait_for_timeout(300)
    c = pg.evaluate("()=>{const d=JSON.parse(localStorage.wnb);const c=Object.values(d.colls).find(x=>x.bookId==='u1');return c?c.words.length:0}")
    ok(c == n, f'hammasi kitob toʻplamiga qoʻshildi ({c})')
    pg.evaluate('()=>{__o56.build().then(r=>window.__v2=r)}'); pg.wait_for_timeout(1200)
    ok(pg.evaluate('()=>window.__v2&&window.__v2.list.length') == 0, 'qayta tahlilda daftardagi soʻzlar chiqmaydi')
    ok(pg.evaluate('()=>App.back()') and not pg.is_visible('#kvoc'), '«Orqaga» kitob lugʻatini yopadi')
    # 4) ✨ menyusida bandlar
    pg.click('#krAi'); pg.wait_for_timeout(400); sh = pg.inner_text('#pkSheet')
    ok('Kitob lugʻati' in sh and 'Lotin yozuvida' in sh, '✨ menyusida «Kitob lugʻati» va «Lotin yozuvida oʻqish»')
    # PDF: satrlar oraligʻiga bosish ham eng yaqin soʻzni beradi
    r = pg.evaluate('''()=>{const el=document.createElement('div');el.style.cssText='position:fixed;left:0;top:0;width:100px;height:100px';document.body.appendChild(el);
      const o={w:100,h:100,items:[{str:'hello world',transform:[1,0,0,1,10,80],width:50,height:10},{str:'second line',transform:[1,0,0,1,10,60],width:50,height:10}]};
      const a=__o51.pdfWordAt(o,el,15,27),b=__o51.pdfWordAt(o,el,15,15),c=__o51.pdfWordAt(o,el,15,95);el.remove();return [a&&a.w,b&&b.w,c&&c.w]}''')
    ok(r[0] == 'second' and r[1] == 'hello' and r[2] is None, f'PDF: satr oraligʻi → eng yaqin soʻz, uzoq boʻshliq → hech narsa: {r}')
    # 6) Fonda (ekran bloklangan): bob tugagach keyingi bob ovozi davom etadi — requestAnimationFrame chaqirilmasa ham
    pg2 = newpage(ctx); ids2 = scan(pg2)
    pg2.evaluate('id=>__o34.openBook(id)', ids2['long.epub']); pg2.wait_for_timeout(900)
    pg2.evaluate("()=>{window.__read=[];window.__meta=[];Native.playMeta=(t,s)=>__meta.push([t,s]);Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});window.__raf0=window.requestAnimationFrame;window.requestAnimationFrame=()=>0;__o34.R.playing=true;App.onRead('done','')}")
    pg2.wait_for_timeout(700)
    r = pg2.evaluate("()=>({ch:__o34.R.ch,read:window.__read.length,meta:window.__meta.slice(-1)[0]||null})")
    ok(r['ch'] == 1 and r['read'] >= 1, f'fonda bob oxiri → keyingi bob ovozi boshlandi: {r}')
    ok(bool(r['meta']) and bool(r['meta'][0]), 'bildirishnoma uchun kitob nomi/bob uzatildi (playMeta)')
    pg2.evaluate("()=>App.onMedia('pause','read')"); pg2.wait_for_timeout(200); ok(not pg2.evaluate('()=>__o34.R.playing'), 'bloklangan ekrandagi «Pauza» → oʻqish toʻxtadi')
    pg2.evaluate("()=>{window.__read=[];App.onMedia('play','read')}"); pg2.wait_for_timeout(300); ok(pg2.evaluate('()=>__o34.R.playing&&window.__read.length>0'), '«Davom» → oʻqish qayta boshlandi')
    pg2.evaluate("()=>App.onMedia('next','read')"); pg2.wait_for_timeout(500); ok(pg2.evaluate('()=>__o34.R.ch') == 2, 'quloqchindagi «keyingi» → keyingi bob')
    # uyqu taymeri: Aa varagʻida qator, «Bob oxirida» → keyingi bobga oʻtmaydi; 30 daq → N.sleepTimer(30)
    pg2.evaluate("()=>{window.requestAnimationFrame=window.__raf0;Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});window.__sl=[];Native.sleepTimer=m=>__sl.push(m);Native.sleepLeft=()=>0;Native.playEnd=()=>__sl.push('end')}")
    pg2.click('#krAa'); pg2.wait_for_timeout(500); ok(pg2.is_visible('#aaSleep'), 'Aa varagʻida «⏲ Uyqu taymeri»')
    pg2.click('#aaSleep'); pg2.wait_for_timeout(400); pg2.click('#pkSheet [data-k="30"]'); pg2.wait_for_timeout(200)
    ok(pg2.evaluate('()=>window.__sl[0]') == 30, 'taymer 30 daqiqa Java ga uzatildi')
    pg2.evaluate("()=>__o57.sleepSheet()"); pg2.wait_for_timeout(400); pg2.click('#pkSheet [data-k="eoc"]'); pg2.wait_for_timeout(200)
    ch = pg2.evaluate('()=>{__o34.R.playing=true;window.__read=[];App.onRead("done","");return __o34.R.ch}'); pg2.wait_for_timeout(500)
    ok(pg2.evaluate('()=>__o34.R.ch') == ch and not pg2.evaluate('()=>__o34.R.playing') and 'end' in pg2.evaluate('()=>window.__sl'), '«Bob oxirida» → oʻqish toʻxtadi, keyingi bobga oʻtmadi')
    # onlayn ovoz: joriy bob qolgani + keyingi bob fonda keshga (ttsPrefetchBg)
    pg2.evaluate("()=>{window.__pf=[];Native.ttsOnlineNow=()=>true;Native.ttsPrefetchBg=(j,l)=>__pf.push([JSON.parse(j).length,l]);__o34.rdPlay(0)}"); pg2.wait_for_timeout(500)
    pf = pg2.evaluate('()=>window.__pf'); ok(len(pf) == 1 and pf[0][0] > 3, f'bob qolgani + keyingi bob oldindan yuklashga berildi: {pf}')
    pg2.close()
    # 5) «N ta kitob ochilmaydi» banneri: «×» bilan yopiladi va soni oʻzgarmaguncha qaytmaydi
    pg.evaluate('()=>{App.back();App.back()}'); pg.wait_for_timeout(300)
    pg.evaluate('()=>{Native.libSize=()=>0;__o51.nav("kt")}'); pg.wait_for_timeout(500); pg.evaluate('()=>__o55.scan()'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#ktFix') and pg.is_visible('#ktFixX'), 'banner va «×» tugmasi koʻrinadi'); pg.screenshot(path=f'{OUT}/05_ktfix.png')
    h = pg.evaluate("()=>document.getElementById('ktFix').getBoundingClientRect().height"); ok(h < 260, f'banner choʻzilmaydi ({h:.0f}px)')
    pg.click('#ktFixX'); pg.wait_for_timeout(300); ok(not pg.is_visible('#ktFix'), '«×» bosilganda yopildi')
    pg.evaluate('()=>{document.dispatchEvent(new Event("visibilitychange"))}'); pg.wait_for_timeout(800); ok(not pg.is_visible('#ktFix'), 'qayta skanerda ham chiqmadi (soni oʻzgarmagan)')
    b.close()
print('pageerrors', len(errs), errs[:3]); print('FAILS:', len(fails))
