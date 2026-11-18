"""Cross-link test through real buttons: every unit → reading; every lesson → grammar; word window synonyms → navigate & back."""
import threading, http.server, socketserver, json, sys
from playwright.sync_api import sync_playwright
PORT=8820
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
C=json.load(open('/home/claude/app/assets/course.json')); G={g['id']:g for g in json.load(open('/home/claude/app/assets/grammar.json'))}
R={r['id']:r for r in json.load(open('/home/claude/app/assets/reading.json'))}
errs=[]; bad=[]; ok={'read':0,'gram':0,'syn':0,'back':0}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':915},is_mobile=True,has_touch=True).new_page()
    pg.add_init_script(path='mock_native.js'); pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1800)
    for lv in C:
        L=lv['lv']
        for u in lv['units']:
            # unit → reading via the real button
            pg.evaluate("([L,n])=>{__qa.ksOpen(L);__qa.ksUnit(n)}",[L,u['n']]); pg.wait_for_timeout(60)
            if u.get('read'):
                has=pg.evaluate("()=>!!document.getElementById('ksRead')")
                if not has: bad.append(('no reading button',L,u['n'])); 
                else:
                    pg.evaluate("()=>document.getElementById('ksRead').click()"); pg.wait_for_timeout(60)
                    got=pg.evaluate("()=>[__qa.rdCur(),document.getElementById('rd').classList.contains('on'),document.getElementById('rdH').textContent]")
                    if got[0]!=u['read'] or not got[1]: bad.append(('reading mismatch',L,u['n'],u['read'],got))
                    else: ok['read']+=1
                    pg.evaluate("()=>{document.getElementById('rd').classList.remove('on')}")
            for ls in u['ls']:
                if not ls.get('g'): continue
                pg.evaluate("([L,n,c])=>{__qa.ksOpen(L);__qa.ksLesson(n,c)}",[L,u['n'],ls['c']]); pg.wait_for_timeout(40)
                has=pg.evaluate("()=>!!document.getElementById('ksGr')")
                if not has: bad.append(('no grammar button',L,ls['c'],ls['g'])); continue
                pg.evaluate("()=>document.getElementById('ksGr').click()"); pg.wait_for_timeout(40)
                got=pg.evaluate("()=>[__qa.grCur(),document.getElementById('gr').classList.contains('on')]")
                if got[0]!=ls['g'] or not got[1]: bad.append(('grammar mismatch',L,ls['c'],ls['g'],got))
                else: ok['gram']+=1
                pg.evaluate("()=>{document.getElementById('gr').classList.remove('on')}")
    # word window: synonym navigation for sample words
    SA=json.load(open('/home/claude/app/assets/synant.json'))
    sample=[k for k in ['big','happy','buy','bold','hire','fast','rich','quiet','begin','important','answer','famous','clever','dangerous','strange']]
    for k in sample:
        pg.evaluate("k=>{__qa.exOpen(k)}",k); pg.wait_for_timeout(150)
        chips=pg.evaluate("()=>[...document.querySelectorAll('#exList .sac')].map(e=>e.dataset.k)")
        exp=[w for w,_ in SA.get(k,[[],[]])[0]]+[w for w,_ in SA.get(k,[[],[]])[1]]
        if sorted(chips)!=sorted(exp): bad.append(('chips differ',k,chips,exp)); 
        if chips:
            t=chips[0]
            pg.evaluate("t=>{const e=[...document.querySelectorAll('#exList .sac')].find(x=>x.dataset.k===t);e.click()}",t); pg.wait_for_timeout(150)
            st=pg.evaluate("()=>[__qa.exStack(),document.getElementById('exT').textContent]")
            if st[1]!=t: bad.append(('syn click did not open',k,t,st))
            else: ok['syn']+=1
            pg.evaluate("()=>document.getElementById('exBack').click()"); pg.wait_for_timeout(100)
            st=pg.evaluate("()=>[document.getElementById('exT').textContent,document.getElementById('exs').classList.contains('on')]")
            if st[0]!=k or not st[1]: bad.append(('back did not return',k,st))
            else: ok['back']+=1
        pg.evaluate("()=>{while(__qa.exStack().length)document.getElementById('exBack').click()}")
    b.close()
srv.shutdown()
print('OK',ok); print('BAD',len(bad)); [print('  ',x) for x in bad[:25]]; print('JS errors',len(errs),errs[:5])
