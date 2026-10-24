import os, sys, threading, http.server, socketserver, json, base64, subprocess
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8795),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
EXTRA="""try{localStorage.setItem('aiOn','1')}catch(e){};setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{__store[k]=v;return true};N.load=k=>__store[k]||'';
window.__key='';N.aiKeyInfo=()=>__key;N.aiModel=()=>'claude-sonnet-5-5';N.aiKeySet=k=>{__key=k};window.__asks=[];
N.aiAsk=(r,b)=>{__asks.push(JSON.parse(b));setTimeout(()=>App.onAi(r,'ok','Asosiy fikr.\\n\\n- Birinchi nuqta\\n- Ikkinchi nuqta'),20)};
window.__pdf=null;N.saveB64=(n,m,b)=>{__pdf=[n,m,b];setTimeout(()=>App.onSaveB('ok',n),10)};
N.auMeta=id=>JSON.stringify({dur:12000});
// sintetik skan: qora fonda qiyshaygan oq varaq
const c=document.createElement('canvas');c.width=800;c.height=1000;const g=c.getContext('2d');g.fillStyle='#333';g.fillRect(0,0,800,1000);g.fillStyle='#f4f4f0';g.beginPath();g.moveTo(120,90);g.lineTo(700,140);g.lineTo(660,900);g.lineTo(90,860);g.closePath();g.fill();g.fillStyle='#222';g.font='28px serif';g.fillText('Hujjat matni',200,300);
window.__cam=c.toDataURL('image/jpeg',.9);N.qPick=(k,r)=>setTimeout(()=>App.onQPick(r,'ok',__cam),20)},0);"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8795/index.html'); pg.wait_for_timeout(2500)
    pg.click('#tabbar [data-t="qd"]'); pg.wait_for_timeout(400); pg.click('#qdNew'); pg.wait_for_timeout(300)
    pg.fill('#qeT','Majlis'); pg.click('#qeB'); pg.keyboard.type('Ertaga soat 10 da yigʻilish. Hisobotni juma kuni topshirish kerak. Akmal monografiyani tekshiradi.')
    pg.click('[data-b="ai"]'); pg.wait_for_timeout(300); items=pg.eval_on_selector_all('#pkSheet [data-k]','e=>e.map(x=>x.dataset.k)'); ok(items[0]=='c_key','kalitsiz: «Claude AI ni ulash» birinchi'); pg.keyboard.press('Escape'); pg.evaluate("document.getElementById('pkSheet').classList.remove('on')")
    pg.evaluate("Native.aiKeySet('sk-ant-test-123456789')"); pg.evaluate("__key='sk-ant-…6789'")
    pg.click('[data-b="ai"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="c_sum"]'); pg.wait_for_timeout(500)
    ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector(".qsum li")'),'Claude xulosa qoʻshildi'); a=pg.evaluate('__asks[0]'); ok('Ertaga' in json.dumps(a,ensure_ascii=False),'soʻrovda qayd matni bor')
    pg.click('[data-b="ai"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="c_todo"]'); pg.wait_for_timeout(500); ok(pg.eval_on_selector_all('#qeB ul.qchk li','e=>e.length')>=2,'vazifalar roʻyxati')
    # tanlangan soʻz chipi
    pg.evaluate("""()=>{const b=document.getElementById('qeB');const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())&&!n.nodeValue.includes('Hisobotni'));const i=n.nodeValue.indexOf('Hisobotni');const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+9);getSelection().removeAllRanges();getSelection().addRange(r)}""")
    pg.wait_for_timeout(200); ok(pg.is_visible('.qsel'),'belgilangan soʻz uchun «Lugʻatga / Tarjima / Izoh»')
    # ovozli qayd audiosi
    pg.evaluate("()=>{getSelection().removeAllRanges()}"); pg.click('#qeAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="rec"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="uz"]'); pg.wait_for_timeout(300)
    pg.click('#qeRecX'); pg.evaluate("App.onAuSaved('dict_1','dict')"); pg.wait_for_timeout(300); ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector(".qvn[data-au=dict_1]")'),'diktovka audiosi qaydga biriktirildi')
    # skaner
    pg.click('#qeAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="scan"]'); pg.wait_for_timeout(1200); ok(pg.is_visible('#scn'),'skaner oynasi')
    qd=pg.evaluate("(async()=>{const i=new Image();i.src=__cam;await i.decode();return __scan.detect(i)})()")
    exp=[(120,90),(700,140),(660,900),(90,860)]; err=max(abs(a[0]-e[0])+abs(a[1]-e[1]) for a,e in zip(qd,exp)); ok(err<40,f'varaq burchaklari topildi (xato {err:.0f}px)')
    pg.screenshot(path=OUT+'/scan1.png')
    pg.click('#scnOk'); pg.wait_for_timeout(1500); pg.click('#pkSheet [data-k="both"]'); pg.wait_for_timeout(800)
    ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector("img.qscan")'),'skan qaydga qoʻshildi'); pdf=pg.evaluate('__pdf'); ok(pdf and pdf[1]=='application/pdf','skan PDF saqlandi')
    open('/tmp/scan.pdf','wb').write(base64.b64decode(pdf[2])); r=subprocess.run(['python3','-c','import pypdf;r=pypdf.PdfReader("/tmp/scan.pdf");print(len(r.pages))'],capture_output=True,text=True); ok(r.stdout.strip()=='1',f'PDF toʻgʻri (pypdf: {r.stdout.strip() or r.stderr[-120:]})')
    pg.screenshot(path=OUT+'/scan2.png')
    # qaydni PDF ga
    pg.evaluate('__pdf=null'); pg.click('#qeMore'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="pdf"]'); pg.wait_for_timeout(3500)
    pdf=pg.evaluate('__pdf'); ok(bool(pdf),'qayd PDF ga saqlandi')
    if pdf:
        open('/tmp/note.pdf','wb').write(base64.b64decode(pdf[2])); r=subprocess.run(['python3','-c','import pypdf;r=pypdf.PdfReader("/tmp/note.pdf");print(len(r.pages))'],capture_output=True,text=True); ok(r.stdout.strip() not in ('','0'),f'qayd PDF sahifalari: {r.stdout.strip() or r.stderr[-120:]}')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
