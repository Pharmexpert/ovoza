"""11.0 · V-toʻplam: V1 subtitr+tarjima, V2 bugungi xulosa, V3 qayddan MP3, V4 silkitib bekor qilish, V5 orb halqasi, V6 shaxsiy atamalar, V8 uyqu taymeri tugmasi."""
import os, threading, http.server, socketserver, datetime
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets')
PORT=int(os.environ.get('QA_PORT','8811')); PAGE=os.environ.get('PAGE','index.html')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: fails.append(m)
def res(pg,t): pg.evaluate("t=>{App.onResult(JSON.stringify({text:t}))}",t); pg.wait_for_timeout(80)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':360,'height':780}); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    now=datetime.datetime.now().replace(hour=20,minute=30,second=0,microsecond=0)
    pg.clock.set_fixed_time(now)
    pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script(path=os.path.join(HERE,'mock_lib.js'))
    pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('profile',JSON.stringify({name:'Akmal',purposes:['dict','read','notes']}));localStorage.setItem('tips',JSON.stringify({hub:1,kt:1,lib:1,main:1,qd:1,pf:1}));localStorage.setItem('rate78',JSON.stringify({done:1}))")
    pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}'); pg.wait_for_timeout(2200)
    # ---------- V5: orb halqasi ----------
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(600)
    ok(pg.evaluate("!!document.querySelector('#orb80 .r87 .r87p')"),'V5: orb atrofida halqa bor')
    off0=pg.evaluate("+document.querySelector('#orb80 .r87p').getAttribute('stroke-dashoffset')")
    # ---------- V6 + V2: Daftar diktovkasi ----------
    pg.evaluate("__o75.nav('main')"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const t=document.getElementById('text');t.value='';t.dispatchEvent(new Event('input',{bubbles:true}))}")
    res(pg,'farmokopiya maqolasi ovoza ilovasida tayyorlandi')
    pg.wait_for_timeout(100)
    v=pg.evaluate("document.getElementById('text').value"); ok('farmokopiya' in v.lower(), f'diktovka Daftarga tushdi: {v!r}')
    words=pg.evaluate("__o87.today().words||0"); ok(words>=5, f'V2: diktovka soʻzlari hisoblandi: {words}')
    # foydalanuvchi xato soʻzni tuzatadi
    pg.evaluate("""()=>{const t=document.getElementById('text');t.value=t.value.replace(/farmokopiya/i,m=>m[0]==='F'?'Farmakopeya':'farmakopeya');t.dispatchEvent(new Event('input',{bubbles:true}));__o88.check();}""")
    pg.wait_for_timeout(300)
    L=pg.evaluate("__o88.load()"); ok('farmokopiya' in L.get('uz',{}), f'V6: tuzatish eslab qolindi: {L}')
    pg.evaluate("""()=>{const t=document.getElementById('text');t.value=t.value.replace('ovoza','Ovoza');t.dispatchEvent(new Event('input',{bubbles:true}));__o88.check();}""")
    pg.wait_for_timeout(300)
    L=pg.evaluate("__o88.load()"); ok(L.get('uz',{}).get('ovoza',{}).get('t')=='Ovoza', 'V6: atoqli ot bosh harfi oʻrganildi')
    # uslubiy almashtirish oʻrganilmasin
    pg.evaluate("""()=>{const t=document.getElementById('text');t.value=t.value.replace('maqolasi','hujjati');t.dispatchEvent(new Event('input',{bubbles:true}));__o88.check();}""")
    pg.wait_for_timeout(300)
    ok('maqolasi' not in pg.evaluate("__o88.load()").get('uz',{}),'V6: oʻxshamagan (uslubiy) almashtirish oʻrganilmadi')
    # yarim yozilgan soʻz oʻrganilmasin (kursor soʻz ichida)
    res(pg,'tabletka qobigi')
    pg.evaluate("""()=>{const t=document.getElementById('text');t.focus();t.value=t.value.replace('qobigi','qobiq');const i=t.value.indexOf('qobiq')+5;t.setSelectionRange(i,i);__o88.check()}""")
    ok('qobigi' not in pg.evaluate("__o88.load()").get('uz',{}),'V6: kursor soʻz ichida — hali oʻrganilmaydi')
    pg.evaluate("document.getElementById('text').blur()")
    # keyingi diktovkada oʻzi toʻgʻri yoziladi
    res(pg,'yangi farmokopiya ovoza uchun')
    v=pg.evaluate("document.getElementById('text').value")
    ok('Yangi farmakopeya Ovoza uchun' in v, f'V6: keyingi diktovkada oʻzi tuzatildi: {v[-60:]!r}')
    # ---------- V4: oxirgi boʻlakni bekor qilish ----------
    before=pg.evaluate("document.getElementById('text').value")
    res(pg,'bu boʻlak keraksiz')
    ok(pg.evaluate("__o88.undoLast()"),'V4: bekor qilish taklifi chiqdi')
    pg.wait_for_timeout(300); pg.click('#askOk'); pg.wait_for_timeout(400)
    after=pg.evaluate("document.getElementById('text').value")
    ok('keraksiz' not in after and after.strip()==before.strip(), f'V4: oxirgi boʻlak oʻchirildi')
    ok(pg.evaluate("!__o88.saved().uz.includes('keraksiz')"),'V4: saqlangan matndan ham oʻchdi')
    # ---------- V5 halqa toʻldi, V2 karta ----------
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(900)
    off1=pg.evaluate("+document.querySelector('#orb80 .r87p').getAttribute('stroke-dashoffset')")
    ok(off1<off0, f'V5: diktovkadan keyin halqa toʻldi ({off0:.0f} → {off1:.0f})')
    ok(pg.evaluate("!!document.getElementById('sum87')&&document.getElementById('sum87').offsetParent!==null"),'V2: kechqurun «Bugungi xulosa» kartasi')
    ok(pg.evaluate("/Diktovka/.test(document.getElementById('sum87').textContent)&&/soʻz/.test(document.getElementById('sum87').textContent)"),'V2: kartada diktovka soʻzlari')
    pg.click('#s87save'); pg.wait_for_timeout(900)
    ok(pg.evaluate("document.getElementById('qe').classList.contains('on')&&/Diktovka/.test(document.getElementById('qeB').textContent)"),'V2: kun yakuni Qaydga saqlandi')
    pg.evaluate("__o37.closeEd()"); pg.wait_for_timeout(300)
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(500)
    ok(not pg.evaluate("!!document.getElementById('sum87')"),'V2: saqlangandan keyin bugunga yashirildi')
    # ---------- V1: subtitr + tarjima ----------
    pg.evaluate("__o86.open()"); pg.wait_for_timeout(300)
    pg.click('#c86tr'); pg.wait_for_timeout(300)
    pg.click("#pkSheet [data-k='ru'], #pkSheet button:has-text('Русский')"); pg.wait_for_timeout(2600)
    st=pg.evaluate("__o86.state()")
    ok(st['tgt']=='ru','V1: tarjima tili tanlandi (ru)')
    ok(pg.evaluate("!!document.querySelector('#c86t .t86')"), 'V1: subtitr ostida tarjima qatori')
    ok(pg.evaluate("/\\[ru\\]/.test(document.querySelector('#c86t .t86').textContent)"),'V1: tarjima matni chiqdi')
    print('   ', pg.evaluate("[...document.querySelectorAll('#cap86 *')].filter(e=>e.getBoundingClientRect().right>window.innerWidth+1).map(e=>e.tagName+'#'+e.id+'.'+e.className+'|'+e.parentElement.id+'.'+e.parentElement.className+'|'+Math.round(e.getBoundingClientRect().right)).slice(0,6)"))
    tw=pg.evaluate("document.getElementById('cap86').scrollWidth<=document.getElementById('cap86').clientWidth+1"); ok(tw,'V1: 360 px kenglikda gorizontal toshish yoʻq')
    # V4: ikki marta urish — toʻxtatish
    pg.click('#c86t'); pg.click('#c86t'); pg.wait_for_timeout(400)
    ok(not pg.evaluate("__o86.state().want"),'V4: subtitrda ikki marta urish — toʻxtatdi')
    pg.evaluate("__o86.close()"); pg.wait_for_timeout(300)
    # ---------- V6: Sozlamalarda roʻyxat ----------
    pg.evaluate("__o8.setOpen&&__o8.setOpen()"); pg.wait_for_timeout(800)
    ok(pg.evaluate("!!document.getElementById('sdTerm88')&&!!document.getElementById('sdShk88')"),'V6/V4: Sozlamalarda «Shaxsiy atamalar» va «Silkitib bekor qilish»')
    # ---------- V3: qayddan MP3 ----------
    pg.evaluate("__o37.edit(null,{title:'Sinov',html:'<p>Bu qayd audio boʻladi. Ikkinchi gap.</p>'})"); pg.wait_for_timeout(600)
    pg.click('#qeMore') if pg.evaluate("!!document.getElementById('qeMore')") else None
    pg.wait_for_timeout(300)
    has=pg.evaluate("[...document.querySelectorAll('#pkSheet button')].some(b=>/MP3/.test(b.textContent))")
    ok(has,'V3: qayd menyusida «Audio (MP3) qilish»')
    if has:
        pg.evaluate("[...document.querySelectorAll('#pkSheet button')].find(b=>/MP3/.test(b.textContent)).click()"); pg.wait_for_timeout(900)
        ok(pg.evaluate("!!document.getElementById('dp')&&document.getElementById('dp').classList.contains('on')"),'V3: «Hujjatdan audio» oynasi qayd matni bilan ochildi')
    # ---------- V8: uyqu taymeri tugmasi ----------
    ok(pg.evaluate("typeof __o87.slpBtn==='function'&&typeof __o57.sleepSheet==='function'"),'V8: uyqu taymeri tugmasi funksiyasi')
    ok(not errs, f'JS xatolar yoʻq {errs[:3]}')
    b.close()
finally: srv.shutdown()
print('FAILS:',len(fails))
