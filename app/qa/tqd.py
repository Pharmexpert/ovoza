"""Qaydlar: papka, yangi qayd, formatlash, qoʻlyozma, rasm, AI, saqlash va roʻyxat."""
import os, sys, threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8792),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[];errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m); c or fails.append(m)
IMG='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='
EXTRA="""setTimeout(()=>{const N=window.Native;window.__store={};N.save=(k,v)=>{window.__store[k]=v;return true};N.load=k=>window.__store[k]||'';
N.qPick=(k,r)=>setTimeout(()=>App.onQPick(r,'ok',k==='audio'?'data:audio/mpeg;base64,AAAA\\nqoshiq.mp3':'%s'),30);window.__said=[];N.start=(l,o)=>{window.__said.push(l);setTimeout(()=>{App.onPartial(JSON.stringify({partial:'salom'}));App.onResult(JSON.stringify({text:'Salom dunyo.'}))},50)};N.stop=()=>{}},0);"""%IMG
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':412,'height':915},has_touch=True); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js')); pg.add_init_script(EXTRA)
    pg.goto('http://127.0.0.1:8792/index.html'); pg.wait_for_timeout(2500)
    labs=pg.eval_on_selector_all('#tabbar .tbl','e=>e.map(x=>x.textContent)'); print(' ',labs); ok('Qaydlar' in labs,'tab nomi «Qaydlar»')
    pg.click('#tabbar [data-t="qd"]'); pg.wait_for_timeout(600); ok(pg.is_visible('#qd'),'Qaydlar ochildi'); ok(pg.eval_on_selector_all('.qfo','e=>e.length')==3,'boshlangʻich papkalar')
    ok(pg.eval_on_selector_all('.qdq button','e=>e.length')==4,'tez amallar: diktovka, hujjatdan audio, audiolar, kitob'); pg.screenshot(path=OUT+'/qd1.png')
    pg.click('#qdNew'); pg.wait_for_timeout(400); ok(pg.is_visible('#qe'),'muharrir ochildi')
    pg.fill('#qeT','IELTS reja'); pg.click('#qeB'); pg.keyboard.type('Bugun reading mashq qilaman. Ertaga writing. Listening har kuni yarim soat.')
    pg.click('[data-b="chk"]'); pg.keyboard.type('Vocabulary 20 soz'); pg.wait_for_timeout(200)
    ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector("ul.qchk li")'),'belgi roʻyxati')
    pg.click('[data-b="penm"]'); pg.wait_for_timeout(200); ok(pg.eval_on_selector('#qeInk','c=>c.classList.contains("on")'),'qoʻlyozma rejimi')
    box=pg.eval_on_selector('#qeInk','c=>{const r=c.getBoundingClientRect();return [r.left,r.top]}')
    pg.mouse.move(box[0]+60,box[1]+300); pg.mouse.down(); [pg.mouse.move(box[0]+60+i*8,box[1]+300+(i%5)*6) for i in range(25)]; pg.mouse.up()
    pg.click('[data-b="hl"]'); pg.mouse.move(box[0]+40,box[1]+360); pg.mouse.down(); pg.mouse.move(box[0]+300,box[1]+362,steps=10); pg.mouse.up()
    n=pg.evaluate('__o37.E().b.ink.length'); ok(n==2,f'2 ta chiziq ({n})'); pg.click('[data-b="pen"]'); pg.click('[data-b="pen"]'); pg.wait_for_timeout(200); ok(pg.is_visible('.qpens'),'qalam sozlamalari (5 tur)'); pg.screenshot(path=OUT+'/qd2.png'); pg.click('#qePop',position={'x':5,'y':5})
    pg.click('[data-b="undo"]'); ok(pg.evaluate('__o37.E().b.ink.length')==1,'bekor qilish'); pg.click('[data-b="redo"]')
    pg.click('[data-b="kbd"]'); pg.click('#qeAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="img"]'); pg.wait_for_timeout(500)
    ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector("img.qimg")'),'rasm qoʻshildi')
    pg.click('#qeAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="tbl"]'); pg.wait_for_timeout(200); ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector("table.qtbl")'),'jadval')
    pg.click('#qeAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="au"]'); pg.wait_for_timeout(400); ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector(".qau")'),'audio fayl')
    pg.click('#qeAdd'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="rec"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="uz"]'); pg.wait_for_timeout(400)
    ok('Salom dunyo.' in pg.eval_on_selector('#qeB','b=>b.textContent'),'ovozli yozuv → matn'); pg.click('#qeRecX')
    pg.click('[data-b="ai"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="sum"]'); pg.wait_for_timeout(300); ok(pg.eval_on_selector('#qeB','b=>!!b.querySelector(".qsum li")'),'AI xulosa')
    pg.click('[data-b="ai"]'); pg.wait_for_timeout(300); pg.click('#pkSheet [data-k="fix"]'); pg.wait_for_timeout(200)
    pg.screenshot(path=OUT+'/qd3.png')
    pg.click('#qeBack'); pg.wait_for_timeout(600)
    ok(pg.eval_on_selector_all('.qn','e=>e.length')==1,'roʻyxatda 1 qayd'); ok(pg.eval_on_selector('.qn .qth','e=>e.classList.contains("img")'),'qayd albomi (rasm)')
    idx=json.loads(pg.evaluate('__store["qd_index.json"]')); ok(idx['notes'][0]['title']=='IELTS reja','saqlandi (index)')
    pg.click('#qdMenu'); pg.wait_for_timeout(300); ok(pg.is_visible('#qdDr.on'),'chap panel'); pg.screenshot(path=OUT+'/qd4.png')
    pg.click('#qdDrB [data-k]:not([data-k="all"]):not([data-k="fav"]):not([data-k="books"]):not([data-k="trash"]) >> nth=0'); pg.wait_for_timeout(300)
    pg.click('#tabbar [data-t="qd"]') if pg.is_visible('#tabbar') else None
    pg.evaluate('__o37.render()'); pg.screenshot(path=OUT+'/qd5.png')
    print('pageerrors',len(errs),errs[:3]); print('FAILS:',len(fails))
