"""Oila ilovalari uchun Play grafikasi: icon-512, feature-1024x500, 4 ta telefon skrinshoti (1080x1920).
   python3 store/family/make_assets.py  → store/family/<id>/"""
import os, json, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); ASSETS=os.path.join(ROOT,'assets'); OUT=os.path.dirname(os.path.abspath(__file__)); PORT=8871
RAYS="M54.00,38.64L54.00,31.02M58.75,39.39L62.28,28.53M63.03,41.57L68.19,34.46M66.43,44.97L77.80,36.71M68.61,49.25L77.52,46.36M69.36,54.00L81.66,54.00M68.61,58.75L76.41,61.28M66.43,63.03L78.27,71.64M63.03,66.43L69.05,74.72M58.75,68.61L62.73,80.86M54.00,69.36L54.00,76.98M49.25,68.61L45.72,79.47M44.97,66.43L39.81,73.54M41.57,63.03L30.20,71.29M39.39,58.75L30.48,61.64M38.64,54.00L26.34,54.00M39.39,49.25L31.59,46.72M41.57,44.97L29.73,36.36M44.97,41.57L38.95,33.28M49.25,39.39L45.27,27.14"
def logo(bg): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="18 18 72 72" width="100%" height="100%"><rect x="18" y="18" width="72" height="72" fill="{bg}"/><path d="{RAYS}" stroke="#fff" stroke-width="3.04" stroke-linecap="round" fill="none"/><path fill="#FFC447" fill-rule="evenodd" d="M45.07,54a8.93,8.93 0,1 0,17.86,0a8.93,8.93 0,1 0,-17.86,0zM50.43,54a3.57,3.57 0,1 1,7.14,0a3.57,3.57 0,1 1,-7.14,0z"/></svg>'
SHOTS={
 'reader':[('kt',None),('lib',None),('qd',None),('pf',None)],
 'diary':[('qd',"__o37.edit(null,{title:'12-noyabr, payshanba',html:'<p>Bugun ertalab loyiha rejasini yakunladim. Tushdan keyin jamoa bilan uchrashuv boʻldi — yangi versiya sinovdan oʻtdi.</p><p>Ertaga: hisobotni yuborish, kitobning 3-bobini oʻqish.</p>'})"),('main',"(()=>{const t=document.getElementById('text');t.value='Bugungi kun juda samarali oʻtdi. Ertalab rejalarni yozib oldim, kechqurun esa kundalikka gapirib yozdim.';t.dispatchEvent(new Event('input',{bubbles:true}))})()"),('qd',None),('pf',None)],
 'english':[('hub',None),('lib',None),('hub',"document.getElementById('orb80').click()"),('hub',"document.querySelector('[data-q80]').click()")],
}
PURP={'reader':['read','audio'],'diary':['dict','notes'],'english':['en','vocab','pron']}
HEAD={'reader':('Kitobni <em>tinglang</em>','PDF, EPUB va matnlarni oʻzbekcha jonli ovozda — internetsiz ham'),
      'diary':('Kundalikni <em>gapirib yozing</em>','Oʻzbekcha nutq shu zahoti matnga aylanadi'),
      'english':('Ingliz tili — <em>kuniga 10 daqiqa</em>','Oʻzbekcha tushuntirish · 15 000+ soʻz · kurs')}
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p): return os.path.join(ASSETS,p.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
built=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for pid in SHOTS:
        P=json.load(open(os.path.join(ROOT,'products',pid+'.json'),encoding='utf-8')); d=os.path.join(OUT,pid); os.makedirs(d,exist_ok=True)
        page=f'_fam_{pid}.html'; out=os.path.join(ASSETS,page); built.append(out)
        subprocess.run(['python3',os.path.join(ROOT,'ext','build.py')],env=dict(os.environ,PRODUCT=pid,OUT_HTML=out),capture_output=True,check=True)
        # icon
        pg=b.new_context(viewport={'width':512,'height':512}).new_page(); pg.set_content(f'<body style="margin:0">{logo(P["brand"])}</body>'); pg.screenshot(path=os.path.join(d,'icon-512.png')); pg.context.close()
        # telefon skrinshotlari 1080x1920
        for i,(tab,js) in enumerate(SHOTS[pid],1):
            ctx=b.new_context(viewport={'width':360,'height':640},device_scale_factor=3); pg=ctx.new_page()
            pg.add_init_script(path=os.path.join(ROOT,'qa','mock_native.js')); pg.add_init_script(path=os.path.join(ROOT,'qa','mock_lib.js'))
            pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'));localStorage.setItem('profile',JSON.stringify({name:'Akmal',purposes:%s}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}));localStorage.setItem('rate78',JSON.stringify({done:1}))"%json.dumps(PURP[pid]))
            pg.goto(f'http://127.0.0.1:{PORT}/{page}'); pg.wait_for_timeout(2400)
            pg.evaluate("t=>__o75.nav(t)",tab); pg.wait_for_timeout(700)
            if js: pg.evaluate(js); pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(d,f'phone-{i}.png')); ctx.close()
        # feature graphic
        h1,sub=HEAD[pid]
        html=f'''<body style="margin:0;width:1024px;height:500px;overflow:hidden;font-family:Inter,Roboto,sans-serif;color:#fff;position:relative;background:linear-gradient(135deg,{P["brand"]} 0%,color-mix(in srgb,{P["brand"]} 62%,#000) 100%)">
<div style="position:absolute;left:56px;top:70px;width:540px"><div style="display:flex;align-items:center;gap:16px"><div style="width:72px;height:72px;border-radius:18px;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,.25)">{logo(P["brand"])}</div><b style="font-size:40px;font-weight:800">{P["label"]}</b></div>
<h1 style="font-size:46px;line-height:1.08;margin:34px 0 0;font-weight:800;letter-spacing:-.5px">{h1}</h1><p style="font-size:21px;line-height:1.4;margin:16px 0 0;opacity:.92">{sub}</p></div>
<style>em{{font-style:normal;color:#ffd36e}}.ph{{position:absolute;width:210px;height:373px;border-radius:26px;background:#0b0b0b;padding:7px;box-shadow:0 24px 50px rgba(0,0,0,.35)}}.ph img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:20px;display:block}}</style>
<div class="ph" style="right:230px;top:110px;transform:rotate(-6deg)"><img src="file://{d}/phone-1.png"></div><div class="ph" style="right:36px;top:60px;transform:rotate(5deg)"><img src="file://{d}/phone-2.png"></div></body>'''
        f=os.path.join(d,'_f.html'); open(f,'w',encoding='utf-8').write(html)
        pg=b.new_context(viewport={'width':1024,'height':500}).new_page(); pg.goto('file://'+f); pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(d,'feature-1024x500.png')); pg.context.close(); os.remove(f)
        print(pid,'OK',sorted(os.listdir(d)))
    b.close()
finally:
    for f in built:
        try: os.remove(f)
        except OSError: pass
    srv.shutdown()
