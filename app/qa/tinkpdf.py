"""Uzun PDF da qoʻlyozma: kanvas oyna kattaligida, aylantirishda chiziq oʻz joyida, qotish yoʻq"""
import os, sys, threading, http.server, socketserver, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); BOOKS=os.path.join(HERE,'books_extra'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path):
        p=path.split('?')[0]
        if p.startswith('/qabooks/'): return os.path.join(BOOKS,os.path.basename(p))
        return os.path.join(ASSETS,p.lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8804),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{__store[k]=v;return true};N.load=k=>__store[k]||''},0);localStorage.setItem('newsSeen',JSON.stringify('9.0'))")
    pg.goto('http://127.0.0.1:8804/index.html'); pg.wait_for_timeout(2500)
    pg.evaluate("__o34.addBooks([{id:'bP',uri:'content://qa/long.pdf',name:'long.pdf',ext:'pdf',size:%d,mod:0}])"%os.path.getsize(os.path.join(BOOKS,'long.pdf')))
    pg.evaluate("__o34.ktOpen();__o34.openBook('bP')"); pg.wait_for_timeout(4000)
    H=pg.evaluate("document.getElementById('krPdf').scrollHeight"); print('    PDF balandligi',H); ok(H>20000,'uzun PDF ochildi (%d px)'%H)
    pg.click('#krPen48'); pg.wait_for_timeout(400)
    ch=pg.evaluate("(()=>{const c=document.querySelector('#krWrap .krink');return c?[c.width,c.height]:null})()"); print('    kanvas',ch)
    ok(ch and ch[1]<=915*2+10,'kanvas faqat oyna kattaligida')
    pg.mouse.move(100,400); pg.mouse.down(); [pg.mouse.move(100+i*10,400+i*3) for i in range(20)]; pg.mouse.up(); pg.wait_for_timeout(300)
    n=pg.evaluate("JSON.stringify(Object.keys(JSON.parse(__store['ink_bP.json']||'{}')))"); ok(n=='["p1"]','chiziq 1-sahifaga bogʻlandi: '+n)
    pg.evaluate("document.getElementById('krWrap').scrollTop=15000"); pg.wait_for_timeout(400)
    pg.mouse.move(120,500); pg.mouse.down(); [pg.mouse.move(120+i*10,500) for i in range(15)]; pg.mouse.up(); pg.wait_for_timeout(300)
    s=pg.evaluate("Object.keys(JSON.parse(__store['ink_bP.json']))"); print('    kalitlar',s); ok(len(s)==2 and int(s[1][1:])>20,'ikkinchi chiziq pastki sahifaga bogʻlandi')
    pg.evaluate("document.getElementById('krWrap').scrollTop=0"); pg.wait_for_timeout(500)
    px=pg.evaluate("(()=>{const c=document.querySelector('#krWrap .krink'),g=c.getContext('2d'),r=c.getBoundingClientRect(),d=c.width/r.width;const im=g.getImageData(Math.round((180-r.left)*d)-6,Math.round((400-r.top)*d)-6,12,12).data;let n=0;for(let i=3;i<im.length;i+=4)if(im[i]>0)n++;return n})()")
    ok(px>0,'yuqoriga qaytilganda birinchi chiziq oʻz joyida chizildi')
    pg.click('#krInkBar [data-t="tx"]'); pg.wait_for_timeout(200); pg.mouse.click(80,600); pg.wait_for_timeout(300)
    ok(pg.is_visible('#lbInV'),'Matn vositasi: sahifaga matn oynasi'); pg.fill('#lbInV','Muhim: shu bandni tarjimada tekshirish kerak'); pg.click('#lbInOk'); pg.wait_for_timeout(400)
    tx=pg.evaluate("Object.values(JSON.parse(__store['ink_bP.json'])).flat().filter(x=>x.t==='tx').map(x=>x.s)"); ok(tx==['Muhim: shu bandni tarjimada tekshirish kerak'],'matnli qayd sahifaga saqlandi')
    # kattalashtirish: chiziq sahifa bilan birga koʻchishi kerak
    pg.evaluate("document.getElementById('krWrap').scrollTop=0"); pg.wait_for_timeout(300)
    def inkpos():
        return pg.evaluate("""(()=>{const c=document.querySelector('#krWrap .krink'),g=c.getContext('2d'),r=c.getBoundingClientRect(),d=c.width/r.width,im=g.getImageData(0,0,c.width,c.height).data;
          let x0=1e9,y0=1e9;for(let y=0;y<c.height;y+=2)for(let x=0;x<c.width;x+=2){if(im[(y*c.width+x)*4+3]>0&&im[(y*c.width+x)*4]>200&&im[(y*c.width+x)*4+2]<120){if(y<y0){y0=y;x0=x}}}
          const p=document.querySelector('#krPdf .pg').getBoundingClientRect();return [(x0/d+r.left-p.left)/p.width,(y0/d+r.top-p.top)/p.width]})()""")
    a=inkpos(); pg.evaluate("document.getElementById('krZi').click()"); pg.wait_for_timeout(1200); pg.evaluate("document.getElementById('krWrap').scrollTop=0"); pg.wait_for_timeout(500); b2=inkpos()
    print('    nisbiy joy oldin/keyin',[round(x,3) for x in a],[round(x,3) for x in b2]); ok(abs(a[0]-b2[0])<0.03 and abs(a[1]-b2[1])<0.03,'kattalashtirilganda chiziq sahifada oʻz joyida')
    pg.screenshot(path=OUT+'/inkpdf.png')
    # qaydlar bilan PDF: yuborishda fayl ichida boʻlishi kerak
    pg.evaluate("""(()=>{const N=window.Native;N.assetB64=n=>{const x=new XMLHttpRequest();x.open('GET','/'+n,false);x.overrideMimeType('text/plain; charset=x-user-defined');x.send();let s='';for(let i=0;i<x.responseText.length;i++)s+=String.fromCharCode(x.responseText.charCodeAt(i)&255);return btoa(s)};
      N.shareB64=(n,t,b)=>{window.__shared={n,t,b}}})()""")
    ok(pg.evaluate("__o47.hasInk('bP')"),'kitobda qaydlar borligi aniqlandi')
    pg.evaluate("__o47.run(__o34.BOOKS()['bP'],'share')")
    for _ in range(60):
        if pg.evaluate("!!window.__shared"): break
        pg.wait_for_timeout(500)
    sh=pg.evaluate("window.__shared&&{n:__shared.n,len:__shared.b.length,b:__shared.b}")
    ok(bool(sh),'qaydli PDF tayyorlanib yuborishga berildi')
    if sh:
        import base64, subprocess, pypdf
        fp=OUT+'/inkexp.pdf'; open(fp,'wb').write(base64.b64decode(sh['b'])); print('    fayl',sh['n'],os.path.getsize(fp))
        r=pypdf.PdfReader(fp); r0=pypdf.PdfReader(os.path.join(BOOKS,'long.pdf')); ok(len(r.pages)==len(r0.pages),'sahifalar soni saqlandi (%d)'%len(r.pages))
        subprocess.run(['pdftoppm','-r','60','-f','1','-l','1','-png',fp,OUT+'/inkexp'],check=True)
        subprocess.run(['pdftoppm','-r','60','-f','1','-l','1','-png',os.path.join(BOOKS,'long.pdf'),OUT+'/inkorig'],check=True)
        from PIL import Image, ImageChops
        im=lambda f:Image.open([OUT+'/'+x for x in os.listdir(OUT) if x.startswith(f) and x.endswith('.png')][0]).convert('RGB')
        A=im('inkexp');B=im('inkorig');d=ImageChops.difference(A,B).getbbox(); print('    farq hududi',d,A.size)
        ok(d is not None,'1-sahifada qoʻlyozma koʻrinadi')
        t=r.pages[0].extract_text() or ''; ok('tarjimada' in t or 'Muhim' in t,'matnli izoh PDF matnida bor')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
