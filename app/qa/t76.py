"""10.4 · ext76/ext34/ext53: Artemis (Galaxy S25 Ultra) testi topilmalari — tuzatishlar sinovi.
1) boshqa ekran ochiq bo'lsa Ovozli daftar yashirin va inert; 2) to'xtatishdan keyingi takroriy bosish yozuvni qayta boshlamaydi;
3) yozish paytida «Tozalash» matnni o'chirmaydi; 4) «Ovozli o'qish» tez menyusi; 5) «Un-named» muallif ko'rsatilmaydi; 6) matn kitobi sarlavhasi foydalanuvchiniki."""
import os, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
PORT=int(os.environ.get('QA_PORT','8808'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: fails.append(m)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={'width':412,'height':900}).new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('lang',JSON.stringify('uz'));localStorage.setItem('profile',JSON.stringify({purposes:['audio','dict']}))")
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2200)
    st=lambda: pg.evaluate("['body>main','#langs','body>header','body>footer'].map(s=>{const e=document.querySelector(s);return e.inert&&getComputedStyle(e).visibility==='hidden'})")
    ok(all(st()),'bosh menyu ochiq: Ovozli daftar yashirin va inert')
    pg.click('#tabbar button[data-t=kt]'); pg.wait_for_timeout(600); ok(all(st()),'Kutubxona ochiq: Ovozli daftar yashirin va inert')
    pg.click('#tabbar button[data-t=main]'); pg.wait_for_timeout(600); ok(not any(st()),'Daftar ochiq: koʻrinadi va bosiladi')
    # 2) mikrofon
    pg.evaluate("window.__calls.length=0"); pg.click('#mic'); pg.wait_for_timeout(300)
    ok(pg.get_attribute('#mic','aria-label')=='Yozishni toʻxtatish','mikrofon: yozish boshlandi')
    pg.click('#mic'); pg.wait_for_timeout(30); pg.click('#mic'); pg.wait_for_timeout(500)
    calls=pg.evaluate("window.__calls.map(c=>c[0]).filter(c=>c==='start'||c==='stop')")
    ok(calls==['start','stop'] and pg.get_attribute('#mic','aria-label')=='Yozishni boshlash', f'to\'xtatishdan keyingi takroriy bosish qayta boshlamadi {calls}')
    # 3) tozalash
    pg.fill('#text','sinov matni'); pg.evaluate("App.onState('listening','vosk')"); pg.wait_for_timeout(100)
    pg.click('#clear'); pg.wait_for_timeout(200)
    ok(pg.input_value('#text')=='sinov matni','yozish paytida «Tozalash» matnni oʻchirmadi')
    pg.evaluate("App.onState('idle','')"); pg.wait_for_timeout(100); pg.click('#clear'); pg.wait_for_timeout(200)
    ok(pg.input_value('#text')=='sinov matni','toʻxtatilgandan keyin 2 s ichida «Tozalash» ham oʻchirmaydi')
    pg.wait_for_timeout(2100); pg.click('#clear'); pg.wait_for_timeout(200)
    ok(pg.input_value('#text')=='','toʻxtagach «Tozalash» ishlaydi')
    # 4) «Ovozli o'qish» katta tugmasi
    pg.click('#tabbar button[data-t=hub]'); pg.wait_for_timeout(600)
    names=pg.evaluate("[...document.querySelectorAll('#hubTop .hbig button span')].map(s=>s.textContent)")
    ok('Oʻqib berish' in names, f'11.8: bosh ekranda «Oʻqib berish» tugmasi {names}')
    pg.evaluate("[...document.querySelectorAll('#hubTop .hbig button')].find(b=>b.textContent.includes('Oʻqib berish'))?.click()"); pg.wait_for_timeout(700)
    sheet=pg.evaluate("(document.getElementById('pkSheet')||{}).textContent||''")
    ok('Buferdan matn' in sheet and 'Matn kiritish' in sheet, 'tez menyu: buferdan matn / matn kiritish')
    pg.evaluate("[...document.querySelectorAll('#pkSheet button')].find(b=>b.textContent.includes('Matn kiritish'))?.click()"); pg.wait_for_timeout(500)
    ok(pg.evaluate("!!document.querySelector('textarea')&&[...document.querySelectorAll('textarea')].some(t=>t.offsetParent)"),'«Matn kiritish» oynasi ochildi')
    pg.keyboard.press('Escape')
    # 5) muallif va 6) sarlavha
    pg.evaluate("__o34.addBooks([{id:'u1',uri:'file:///b/a.docx',name:'AT texnik topshiriq.docx',ext:'docx',size:2000,mod:0,folder:'Hujjatlar',author:'Un-named'}]);__o34.render&&0")
    pg.click('#tabbar button[data-t=kt]'); pg.wait_for_timeout(700)
    pg.evaluate("__o34.SET.tab='all';__o34.saveSet();__o34.ktOpen&&__o34.ktOpen()"); pg.wait_for_timeout(700)
    subs=pg.evaluate("[...document.querySelectorAll('.lbk .lbi small')].map(s=>s.textContent)")
    ok(len(subs)>0 and 'Un-named' not in ' '.join(subs), f'«Un-named» muallif koʻrsatilmadi {subs[:3]}')
    ok(pg.evaluate("__o34.au('Microsoft Office User')===''&&__o34.au('Abdulla Qodiriy')==='Abdulla Qodiriy'"),'standart muallif nomlari filtri')
    # 8) so'z kartasidagi so'z turi va mavzu o'zbekcha
    ok(pg.evaluate("__o51pos('noun')==='ot'&&__o51top('books and literature')==='Kitob va adabiyot'"),'soʻz turi/mavzu: «noun · books and literature» → «ot · Kitob va adabiyot»')
    # 9) klaviatura ochiq: pastki panel yashiriladi
    pg.click('#tabbar button[data-t=lib]'); pg.wait_for_timeout(500); pg.focus('#q'); pg.set_viewport_size({'width':412,'height':520}); pg.wait_for_timeout(500)
    ok(pg.evaluate("document.body.classList.contains('kb')&&getComputedStyle(document.getElementById('tabbar')).display==='none'"),'klaviatura ochiq: pastki panel yashirildi')
    pg.set_viewport_size({'width':412,'height':900}); pg.wait_for_timeout(500)
    ok(pg.evaluate("getComputedStyle(document.getElementById('tabbar')).display!=='none'"),'klaviatura yopildi: pastki panel qaytdi')
    # 10) uzun tanlov oynasi — pastda yana bandlar borligi
    pg.evaluate("__o76.pick('Sinov',[...Array(14)].map((_,i)=>['k'+i,'Band '+i,'izoh']),null,()=>{})"); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.querySelector('#pkSheet .pkb').classList.contains('more76')"),'uzun tanlov oynasi: pastki qism belgisi')
    pg.evaluate("const b=document.querySelector('#pkSheet .pkb');b.scrollTop=b.scrollHeight;b.dispatchEvent(new Event('scroll'))"); pg.wait_for_timeout(150)
    ok(not pg.evaluate("document.querySelector('#pkSheet .pkb').classList.contains('more76')"),'oxirigacha aylantirilganda belgi yoʻqoladi')
    pg.evaluate("document.getElementById('pkSheet').classList.remove('on')")
    # 11) qaydlar: bir nechtasini o'chirish — «Qaytarish»
    pg.click('#tabbar button[data-t=qd]'); pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const o=__o37;o.load();const D=o.DB();D.notes.push({id:'t76a',title:'Sinov qaydi 76',created:Date.now(),updated:Date.now(),folder:null});o.saveDB();o.render()})()"); pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const c=[...document.querySelectorAll('#qd .qn')].find(x=>x.textContent.includes('Sinov qaydi 76'));c&&c.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true}))})()"); pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('qdSelDel')&&document.getElementById('qdSelDel').click()"); pg.wait_for_timeout(300)
    tt=pg.evaluate("document.getElementById('toast').textContent")
    ok('korzinaga' in tt and 'Qaytarish' in tt, f'qayd korzinaga — toastda «Qaytarish» ({tt[:60]})')
    pg.evaluate("document.getElementById('toast').lastElementChild.click()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("!__o37.DB().notes.find(n=>n.id==='t76a').trash"),'«Qaytarish» qaydni tikladi')
    # 12) yordam kartasi o'zi yopilganda bosish ostiga o'tmaydi
    pg.evaluate("document.getElementById('tipC').classList.add('on')"); pg.wait_for_timeout(300)
    r=pg.evaluate("(()=>{const b=document.getElementById('tipC').getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2,b.width]})()")
    pg.evaluate("document.getElementById('tipC').classList.remove('on')")
    pg.wait_for_timeout(50); pg.evaluate("window.__hit76=0;document.addEventListener('click',()=>window.__hit76++)")
    pg.mouse.click(r[0],r[1]); ok(pg.evaluate("window.__hit76")==0,'yopilgan yordam kartasi joyidagi bosish yutildi')
    pg.wait_for_timeout(800); pg.mouse.click(r[0],r[1]); ok(pg.evaluate("window.__hit76")==1,'700 ms dan keyin bosish odatdagidek')
    ok(not errs, f'JS xatolar yoʻq {errs[:2]}')
    b.close()
finally:
    srv.shutdown()
print('FAILS:',len(fails))
