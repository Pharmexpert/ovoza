import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
ASSETS='/home/claude/app/assets'; PORT=8796
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ASSETS,**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js'); pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2000)
    top=lambda: pg.evaluate("()=>{const e=document.elementFromPoint(206,300);return e?(e.closest('section')||{}).id+' z='+getComputedStyle(e.closest('section')||document.body).zIndex:'none'}")
    def go(tab,js,label):
        pg.evaluate("()=>__o20.navTo('"+['hub','lib','main','au','pf'][tab-1]+"')"); pg.wait_for_timeout(300); pg.evaluate(js); pg.wait_for_timeout(300)
        print(label.ljust(34), 'open:', pg.evaluate("()=>[...document.querySelectorAll('section.on')].map(s=>s.id+'/'+getComputedStyle(s).zIndex).join(' ')"), '| top:', top())
    for bid,label in [('pfGw','Bilim oʻsishi'),('pfWhAll','Soʻzlar tarixi Barchasi'),('pfTrk','Haftalik faollik'),('pfCert','Sertifikat'),('pfAllB','Barchasi B'),('pfAllM','Barchasi M'),('pfFree','Erkin tezlikda'),('pfEdit','Ism'),('pfBell','Qoʻngʻiroq')]:
        go(5,"()=>{const b=document.getElementById('%s');b&&b.click()}"%bid,'pf → '+label)
    for i in range(4):
        go(5,"()=>{const t=[...document.querySelectorAll('#pf button')].filter(b=>!b.id);t[%d]&&t[%d].click()}"%(i,i),'pf → tile %d'%i)
    go(4,"()=>{document.getElementById('auDoc').click()}",'au → Hujjatdan audio')
    go(4,"()=>{document.getElementById('auRecT').click()}",'au → Diktovkani yozish toggle')
    go(4,"()=>{document.querySelector('#auBody .aui .ai, #auBody .aui').click()}",'au → item')
    go(4,"()=>{const b=document.querySelector('#auBody .aui button, #auBody .aui [aria-label]');b&&b.click()}",'au → item share/menu')
    b.close()
srv.shutdown()
