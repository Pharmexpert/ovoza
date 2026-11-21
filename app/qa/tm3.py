"""v10.0 · ext54 M3 dizayn sinovi: tokenlar, tabbar balandligi (80px), rang presetlari (Material You), qorongʻi mavzu kontrasti, ripple, onboarding/skeleton klasslari.
python3 ext/build.py && python3 qa/tm3.py [out]"""
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ASSETS=os.path.join(HERE,'..','assets'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/tm3'
os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,path): return os.path.join(ASSETS,path.split('?')[0].lstrip('/'))
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8847),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]; errs=[]
def ok(c,m):
    print(('  ✓ ' if c else '  ✗ ')+m)
    if not c: fails.append(m)
TOKENS=['--md-primary','--md-on-primary','--md-primary-container','--md-on-primary-container','--md-secondary','--md-secondary-container','--md-tertiary','--md-tertiary-container',
 '--md-surface','--md-surface-1','--md-surface-2','--md-surface-3','--md-on-surface','--md-on-surface-var','--md-outline','--md-error','--md-radius','--md-radius-s','--md-elev',
 '--bg','--surface','--ink','--muted','--line','--accent','--accent-soft','--rec','--rec-soft','--on','--md-inverse-surface','--md-ease','--tabbar-h']
CR=r"""(sel)=>{const lum=c=>{let m=c.match(/[\d.]+/g);if(!m)return null;if(c.startsWith('color(srgb'))m=m.map((v,i)=>i<3?v*255:v);const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(+m[0])+.7152*f(+m[1])+.0722*f(+m[2])};
 const e=document.querySelector(sel);if(!e)return null;const cs=getComputedStyle(e);let bg=null;for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;const m=c.match(/[\d.]+/g);if(m&&(m.length<4||+m[3]>.9)){bg=lum(c);break}}
 if(bg==null)bg=lum(getComputedStyle(document.body).backgroundColor);const fg=lum(cs.color);const hi=Math.max(fg,bg),lo=Math.min(fg,bg);return +((hi+.05)/(lo+.05)).toFixed(2)}"""
VAR="(n)=>getComputedStyle(document.documentElement).getPropertyValue(n).trim()"
with sync_playwright() as p:
    b=p.chromium.launch()
    for theme in ['light','dark']:
        print('==',theme)
        pg=b.new_page(viewport={'width':360,'height':780},device_scale_factor=1,is_mobile=True,has_touch=True)
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script("localStorage.setItem('newsSeen',JSON.stringify('9.0'));localStorage.setItem('themeMode',JSON.stringify('%s'))"%theme)
        pg.goto('http://127.0.0.1:8847/index.html'); pg.wait_for_timeout(1800)
        pg.evaluate("document.documentElement.dataset.theme='%s'"%theme); pg.wait_for_timeout(200)
        # 1. tokenlar
        missing=[t for t in TOKENS if not pg.evaluate(VAR,t)]
        ok(not missing,'M3 tokenlar mavjud ('+str(len(TOKENS))+')'+(': yoʻq '+','.join(missing) if missing else ''))
        ok(pg.evaluate("document.documentElement.dataset.m3")=='54','html[data-m3] oʻrnatilgan')
        ok(pg.evaluate("document.documentElement.dataset.accent") in ('lapis','blue','teal','coral','violet'),'html[data-accent] oʻrnatilgan')
        ff=pg.evaluate("getComputedStyle(document.body).fontFamily"); ok('Golos' in ff,'shrift Golos: '+ff[:30])
        # 2. tabbar
        pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(500)
        h=pg.evaluate("document.getElementById('tabbar').getBoundingClientRect().height"); ok(abs(h-80)<1.5,f'tabbar balandligi 80px (={h})')
        ic=pg.evaluate("document.querySelector('#tabbar button svg').getBoundingClientRect().width"); ok(abs(ic-24)<1,f'tabbar ikonka 24px (={ic})')
        pill=pg.evaluate("(()=>{const r=document.querySelector('#tabbar button[aria-current=page] .tbi').getBoundingClientRect();return [r.width,r.height]})()"); ok(abs(pill[1]-32)<1 and pill[0]>=56,f'faol pill {pill[0]:.0f}×{pill[1]:.0f}')
        lb=pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#tabbar .tbl')).fontSize)"); ok(10<=lb<=14.5,f'yorliq {lb:.1f}px (11.13: kamida 14px — ext124)')
        clip=pg.evaluate("[...document.querySelectorAll('#tabbar .tbl')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)"); ok(not clip,'tabbar yorliqlari kesilmagan (360px) '+str(clip))
        bot=pg.evaluate("innerHeight-document.querySelector('section.on.root').getBoundingClientRect().bottom"); ok(abs(bot-80)<1.5,f'root ekran tabbar ustida tugaydi (boʻsh joy {bot:.0f}px)')
        # 3. tugma, karta, switch, sheet
        pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(500)
        tg=pg.evaluate("(()=>{const t=document.querySelector('.tgl');const r=t.getBoundingClientRect();return [r.width,r.height,getComputedStyle(t).borderRadius]})()"); ok(abs(tg[0]-52)<1 and abs(tg[1]-32)<1,f'switch 52×32 (={tg[0]:.0f}×{tg[1]:.0f})')
        rr=pg.evaluate("getComputedStyle(document.querySelector('.grp')).borderRadius"); ok(rr=='20px',f'karta radius 20px (={rr})')
        tb=pg.evaluate("(()=>{const t=[...document.querySelectorAll('.tb')].find(x=>x.offsetParent);if(!t)return null;return [t.getBoundingClientRect().height,getComputedStyle(t).borderRadius]})()")
        if tb: ok(tb[0]>=44 and tb[0]<=56 and tb[1].startswith('999'),f'.tb {tb[0]:.0f}px, pill radius {tb[1]}')
        ok(pg.evaluate("!!document.getElementById('sgAcc')&&document.querySelectorAll('#sgAcc .accd').length===5"),'Sozlamalarda «Asosiy rang» qatori (5 preset)')
        acc=pg.evaluate("(()=>{const b=document.querySelector('#sgAcc .accd');const r=b.getBoundingClientRect();return [r.width,r.height]})()"); ok(min(acc)>=44,f'rang tugmasi ≥44px ({acc[0]:.0f}×{acc[1]:.0f})')
        # 4. preset almashtirish
        base=pg.evaluate(VAR,'--md-primary')
        for a in ['teal','coral','violet','blue']:
            pg.evaluate("a=>document.querySelector('#sgAcc .accd[data-a=\"'+a+'\"]').click()",a); pg.wait_for_timeout(150)
            v=pg.evaluate(VAR,'--md-primary'); acv=pg.evaluate(VAR,'--accent'); ls=pg.evaluate("JSON.parse(localStorage.getItem('accent'))")
            ok(pg.evaluate("document.documentElement.dataset.accent")==a and ls==a and v and acv,f'preset {a}: --md-primary={v} LS={ls}')
            if a!='blue': ok(v!=base,f'preset {a} rangi odatiydan farq qiladi')
            # tugma kontrasti: .tb.pri yoki tabbar faol yorliq
            pg.evaluate("document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'));__o20.navTo('hub')"); pg.wait_for_timeout(300)
            c=pg.evaluate(CR,'#hubPl') or pg.evaluate(CR,'.tb.pri')
            if c: ok(c>=4.5,f'  {a}: filled tugma matn kontrasti {c}:1')
            c2=pg.evaluate(CR,'#tabbar button[aria-current=page] .tbl'); ok(c2>=4.5,f'  {a}: tabbar faol yorliq kontrasti {c2}:1')
            pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(250)
        ok(pg.evaluate("document.documentElement.dataset.accent")=='blue','preset «blue» ga qaytdi')
        # 5. kontrast: muted matn, row1, chip
        pg.evaluate("document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'));__o20.navTo('hub')"); pg.wait_for_timeout(300)
        for sel,nm in [('.sec p.muted','muted matn'),('.plan li button','reja bandi'),('#tabbar button:not([aria-current=page]) .tbl','tabbar nofaol yorliq'),('.sec h4','karta sarlavhasi')]:
            c=pg.evaluate(CR,sel)
            if c is not None: ok(c>=4.5,f'kontrast {nm}: {c}:1')
        pg.evaluate("document.getElementById('hubSet').click()"); pg.wait_for_timeout(250)
        for sel,nm in [('.grp>h4','guruh sarlavhasi'),('.row1 b','roʻyxat matni'),('.row1 em','roʻyxat qiymati')]:
            c=pg.evaluate(CR,sel)
            if c is not None: ok(c>=4.5,f'kontrast {nm}: {c}:1')
        if theme=='dark':
            ok(pg.evaluate(VAR,'--md-surface')=='#101321','dark --md-surface #101321')
            ok(pg.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(16, 19, 33)','dark body foni')
        # 6. sheet, snackbar
        pg.evaluate("document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'));__o20.navTo('hub');document.getElementById('hubSet').click();document.getElementById('sgLang').click()"); pg.wait_for_timeout(600)
        sh=pg.evaluate("(()=>{const s=document.querySelector('.pksh.on .pkb,.modal.on .sheet');if(!s)return null;const cs=getComputedStyle(s);const h=getComputedStyle(s,'::before');return [cs.borderTopLeftRadius,h.width,h.height,s.getBoundingClientRect().width]})()")
        if sh: ok(sh[0]=='28px' and sh[1]=='32px' and sh[2]=='4px' and sh[3]<=360,f'bottom sheet radius {sh[0]}, drag handle {sh[1]}×{sh[2]}, kenglik {sh[3]:.0f}')
        else: print('  · sheet ochilmadi (sgLang pickSheet emas) — oʻtkazildi')
        pg.evaluate("try{App2.back()}catch(e){}"); pg.wait_for_timeout(300)
        pg.evaluate("__o54.toast('Sinov xabari','Bekor',()=>{})"); pg.wait_for_timeout(350)
        t=pg.evaluate("(()=>{const t=document.getElementById('toast');const cs=getComputedStyle(t);return [cs.opacity,cs.backgroundColor,t.getBoundingClientRect().height]})()"); ok(t[0]=='1' and t[2]>=48,f'snackbar koʻrindi, balandligi {t[2]:.0f}')
        c=pg.evaluate(CR,'#toast button'); ok(c>=3,f'snackbar «Bekor» kontrasti {c}:1')
        c=pg.evaluate(CR,'#toast'); ok(c>=4.5,f'snackbar matn kontrasti {c}:1')
        # 7. ripple
        pg.evaluate("document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'));__o20.navTo('hub')"); pg.wait_for_timeout(300)
        n=pg.evaluate("(()=>{const b=document.querySelector('#hubTiles .tile');const r=b.getBoundingClientRect();b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:r.left+10,clientY:r.top+10,button:0}));return b.querySelectorAll('.rp').length})()")
        ok(n==1,'ripple span yaratildi (.rp)'); pg.wait_for_timeout(800)
        ok(pg.evaluate("document.querySelectorAll('.rp').length")==0,'ripple oʻzini tozaladi')
        # 8. umumiy klasslar: onboarding, skeleton, wcard, dlg
        r=pg.evaluate("""(()=>{const d=document.createElement('div');d.className='onb';d.innerHTML='<div class="onb-hero"><div class="onb-ic">★</div></div><h1 class="onb-title">S</h1><p class="onb-text">t</p><div class="onb-dots"><i class="on"></i><i></i></div><button class="onb-btn">Boshlash</button><div class="skel line"></div><div id="wcard"><div class="wc-word">w</div><div class="wc-tr">t</div></div>';document.body.appendChild(d);
          const g=e=>getComputedStyle(e);const out={onb:g(d).position,btn:[d.querySelector('.onb-btn').getBoundingClientRect().height,g(d.querySelector('.onb-btn')).borderRadius],dot:g(d.querySelector('.onb-dots i.on')).width,skel:getComputedStyle(d.querySelector('.skel'),'::after').animationName,wc:g(d.querySelector('.wc-word')).fontSize,z:g(d).zIndex};d.remove();return out})()""")
        ok(r['onb']=='fixed' and abs(r['btn'][0]-56)<1 and r['btn'][1].startswith('999') and r['dot']=='26px','onboarding klasslari (.onb .onb-btn 56px .onb-dots)')
        ok(r['skel']=='skel','skeleton animatsiyasi (.skel)'); ok(r['wc']=='28px','#wcard .wc-word display 28px')
        # 9. rejim atributlari
        m=pg.evaluate("(()=>{const R=document.documentElement,o={};for(const k of ['simple','kids','elder']){R.dataset.mode=k;o[k]=[getComputedStyle(document.querySelector('section.on')).fontSize,getComputedStyle(document.querySelector('.tile')).minHeight]}delete R.dataset.mode;return o})()")
        fs=lambda k:float(m[k][0].replace('px','')); ok(fs('simple')>16 and fs('kids')>=16 and fs('elder')>=fs('simple'),f'rejimlar (--mode-fs): simple {m["simple"][0]}, kids {m["kids"][0]}, elder {m["elder"][0]}')
        pg.screenshot(path=f'{OUT}/{theme}_hub.png'); pg.close()
    # planshet
    pg=b.new_page(viewport={'width':800,'height':1100},device_scale_factor=1); pg.add_init_script(path=os.path.join(HERE,'mock_native.js')); pg.add_init_script("localStorage.setItem('newsSeen',JSON.stringify('9.0'))")
    pg.goto('http://127.0.0.1:8847/index.html'); pg.wait_for_timeout(1500); pg.evaluate("__o20.navTo('hub')"); pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const m=document.getElementById('hubMore');if(m&&m.getAttribute('aria-expanded')!=='true')m.click()})()"); pg.wait_for_timeout(200)  # 11.8: «Barchasi»
    cols=pg.evaluate("getComputedStyle(document.getElementById('hubTiles')).gridTemplateColumns.split(' ').length"); ok(cols==4,f'planshet 800px: hub plitkalari {cols} ustun')
    pg.evaluate("__o20.navTo('pf')"); pg.wait_for_timeout(400)
    pc=pg.evaluate("getComputedStyle(document.getElementById('pfBody')).gridTemplateColumns.split(' ').length"); ok(pc==2,f'planshet: profil {pc} ustun')
    ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"),'planshet: gorizontal aylanish yoʻq'); pg.screenshot(path=f'{OUT}/tablet_pf.png'); pg.close()
    b.close()
srv.shutdown()
print('pageerrors:',len(errs),errs[:3]); print('FAILS:',len(fails)); [print('   ',f) for f in fails]
sys.exit(1 if fails or errs else 0)
