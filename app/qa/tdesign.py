import threading, http.server, socketserver, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
PORT=8822; OUT='/home/claude/qa/design'; os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
SC=[('hub',"__o20.navTo('hub')"),('lib',"__o20.navTo('lib')"),('main',"__o20.navTo('main')"),('au',"__o20.navTo('au')"),('pf',"__o20.navTo('pf')"),
 ('set',"__o20.navTo('hub');document.getElementById('hubSet').click()"),
 ('study',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Oʻrganish/.test(b.textContent)).click()"),
 ('cards',"__o20.navTo('hub');__qa.exOpen&&0;[...document.querySelectorAll('#hub .tile')].find(b=>/Mashqlar/.test(b.textContent)).click()"),
 ('ks',"__qa.ksOpen('A1');__qa.ksUnit(1)"),('lesson',"__qa.ksOpen('A1');__qa.ksLesson(1,'1A')"),
 ('gr',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Grammatika/.test(b.textContent)).click();setTimeout(()=>document.querySelector('#grBody [data-g],#grBody button.lesson,#grBody .row1')&&document.querySelector('#grBody [data-g],#grBody button.lesson,#grBody .row1').click(),100)"),
 ('rd',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Oʻqish/.test(b.textContent)).click();setTimeout(()=>document.querySelector('#rdBody [data-r]').click(),100)"),
 ('word',"__qa.exOpen('big')"),('ie',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/IELTS/.test(b.textContent)).click()"),
 ('dic',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Diktant/.test(b.textContent)).click()"),
 ('trk',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Natijalar/.test(b.textContent)).click()"),
 ('gw',"__o20.navTo('pf');document.getElementById('pfGw').click()"),('ap',"__o20.navTo('au');document.querySelector('#auBody .aui').click()")]
with sync_playwright() as p:
    b=p.chromium.launch()
    for theme in ['light','dark']:
        ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,color_scheme=theme)
        pg=ctx.new_page(); pg.add_init_script(path='mock_native.js')
        if theme=='dark': pg.add_init_script("window.__dark=true")
        for name,js in SC:
            pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1300)
            if theme=='dark': pg.evaluate("()=>{document.documentElement.dataset.theme='dark'}")
            try: pg.evaluate('()=>{'+js+'}')
            except Exception as e: print(name,'ERR',str(e)[:80])
            pg.wait_for_timeout(500)
            pg.screenshot(path=f'{OUT}/{theme}_{name}.png')
        ctx.close()
    b.close()
srv.shutdown()
for theme in ['light','dark']:
    ims=[(n,Image.open(f'{OUT}/{theme}_{n}.png')) for n,_ in SC]
    for part in range(3):
        sub=ims[part*6:(part+1)*6]
        W=sum(i.width//2+6 for _,i in sub); Hh=max(i.height//2 for _,i in sub)+18
        sheet=Image.new('RGB',(W,Hh),'#888'); x=0; d=ImageDraw.Draw(sheet)
        for n,i in sub:
            r=i.resize((i.width//2,i.height//2)); sheet.paste(r,(x,18)); d.text((x+4,3),n,fill='white'); x+=r.width+6
        sheet.save(f'{OUT}/sheet_{theme}_{part+1}.png')
print('done')
