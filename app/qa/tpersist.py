"""Persistence: change settings & progress → reload → still there. Backup → wipe → restore → identical."""
import threading, http.server, socketserver, json
from playwright.sync_api import sync_playwright
PORT=8840
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    pg=ctx.new_page()
    # persistent mock storage across reloads: keep Native store in sessionStorage
    pg.add_init_script("""(()=>{const KEY='__nstore';const st=JSON.parse(sessionStorage.getItem(KEY)||'{}');
      window.__nst=st;window.__nsave=()=>sessionStorage.setItem(KEY,JSON.stringify(st));})()""")
    pg.add_init_script(path='mock_native.js')
    pg.add_init_script("""(()=>{const N=window.Native;N.load=k=>window.__nst[k]||'';N.save=(k,v)=>{window.__nst[k]=v;window.__nsave();return true};
       N.exportFile=(name,data)=>{sessionStorage.setItem('__export',data)};})()""")
    pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    U=f'http://127.0.0.1:{PORT}/index.html'
    pg.goto(U); pg.wait_for_timeout(1500)
    # 1) learn 3 words, set ui lang ru, font scale, goal, theme; open a word (word history)
    pg.evaluate("()=>{__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')].find(b=>/Oʻrganish/.test(b.textContent)).click()}"); pg.wait_for_timeout(300)
    for i in range(3): pg.click('#sLearn'); pg.wait_for_timeout(150)
    pg.evaluate("()=>{__qa.exOpen('big')}"); pg.wait_for_timeout(200)
    pg.evaluate("()=>{localStorage.setItem('fontScale','1.15');__o8.setUiLang('ru')}"); pg.wait_for_timeout(300)
    before=pg.evaluate("()=>({prog:Object.keys(JSON.parse(Native.load('prog.json')||'{}')).length,ui:localStorage.getItem('uiLang'),fs:localStorage.getItem('fontScale'),wh:(JSON.parse(localStorage.getItem('wordHist')||'[]')).length,stats:localStorage.getItem('stats')})")
    print('before reload',{k:(v if k!='stats' else len(v or '')) for k,v in before.items()})
    pg.reload(); pg.wait_for_timeout(1500)
    after=pg.evaluate("()=>({prog:Object.keys(JSON.parse(Native.load('prog.json')||'{}')).length,ui:localStorage.getItem('uiLang'),fs:localStorage.getItem('fontScale'),wh:(JSON.parse(localStorage.getItem('wordHist')||'[]')).length,htmlLang:document.documentElement.lang,font:document.documentElement.style.fontSize})")
    print('after reload ',after)
    # 2) backup → wipe → restore
    data=pg.evaluate("()=>{return (typeof window.__bk==='function')?null:null}")
    exp=pg.evaluate("()=>{const b=document.querySelector('#bkExp');return !!b}")
    pg.evaluate("()=>{const t=[...document.querySelectorAll('#hub .tile')].find(b=>/Zaxira|Резерв|Backup|копия/i.test(b.textContent));__o20.navTo('hub');(t||{click(){}}).click()}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const b=document.getElementById('bkExp');b&&b.click()}"); pg.wait_for_timeout(300)
    backup=pg.evaluate("()=>sessionStorage.getItem('__export')")
    print('backup file size',len(backup or ''),'has keys',sorted(json.loads(backup)['ls'].keys())[:60] if backup else None)
    snap=json.loads(backup) if backup else None
    # fresh install: new context, empty storage
    ctx2=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg2=ctx2.new_page()
    pg2.add_init_script("""(()=>{const KEY='__nstore';const st=JSON.parse(sessionStorage.getItem(KEY)||'{}');window.__nst=st;window.__nsave=()=>sessionStorage.setItem(KEY,JSON.stringify(st));})()""")
    pg2.add_init_script(path='mock_native.js')
    pg2.add_init_script("""(()=>{const N=window.Native;N.load=k=>window.__nst[k]||'';N.save=(k,v)=>{window.__nst[k]=v;window.__nsave();return true};})()""")
    pg2.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg2.goto(U); pg2.wait_for_timeout(1500)
    print('fresh install',pg2.evaluate("()=>({prog:Object.keys(JSON.parse(Native.load('prog.json')||'{}')).length,ui:localStorage.getItem('uiLang'),fs:localStorage.getItem('fontScale')})"))
    pg2.evaluate("t=>App.onRestore(t)",backup); pg2.wait_for_timeout(500)
    pg2.click('#askOk'); pg2.wait_for_timeout(2200)
    print('after restore',pg2.evaluate("()=>({prog:Object.keys(JSON.parse(Native.load('prog.json')||'{}')).length,ui:localStorage.getItem('uiLang'),fs:localStorage.getItem('fontScale'),wh:(JSON.parse(localStorage.getItem('wordHist')||'[]')).length,lang:document.documentElement.lang,font:document.documentElement.style.fontSize})"))
    b.close()
srv.shutdown(); print('JS errors',errs)
