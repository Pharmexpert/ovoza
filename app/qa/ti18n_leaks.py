"""i18n regressiya testi: RU va EN interfeysda ekranlar/oynalar ochiladi va oʻzbekcha qolib ketgan koʻrinadigan matnlar yigʻiladi.

Ishlatish:  timeout 300 python3 qa/ti18n_leaks.py [/tmp]
  ixtiyoriy muhit oʻzgaruvchilari: QA_LANGS=ru (faqat bitta til)  QA_ONLY=pl,set (faqat shu ekranlar)  QA_PORT=8850
                                   QA_VERBOSE=1 (ochilgan ekranlar va bosilgan tugmalar roʻyxati)
Natija: ekranlar boʻyicha guruhlangan hisobot; qolib ketgan matn boʻlsa — «FAILS: N» va exit 1 (run_all.sh shu satrni tekshiradi).

Ishlash tartibi: har bir til alohida jarayonda (parallel). Sahifa toza localStorage bilan yuklanadi; ekranlar orasida oynalar
yopiladi (__reset), holatni oʻzgartiradigan ekranlar (FRESH) va har 12 ekranda sahifa qayta yuklanadi. SCREENS dagi crawl soni >0
boʻlsa, ekrandagi tugmalar birma-bir bosiladi (1-chuqurlik; chip/segment guruhidan faqat 2 tasi) va ochilgan oyna/varaq/toast
ham tekshiriladi. Onboarding (ONB) qadamma-qadam, daraja testi (plDone) oxirigacha yechiladi.

Oʻzbekcha deb hisoblanadi (UZ_JS → __uzLike):
  * soʻz ichida ʻ ʼ ‘ belgisi (oʻ, gʻ, maʼ …);
  * oʻzbekcha tez-tez uchraydigan lotin soʻzlari (TOK: va, uchun, bilan, ta, kerak, mumkin …) yoki oʻzbekcha qoʻshimchalar (SUF);
  * ilovaning oʻz lugʻati (LEX): I18 kalitlaridagi soʻzlar − tarjimalarda uchraydigan soʻzlar − inglizcha deck soʻzlari
    (qisman tarjima — masalan «Вперёд marra» — shu bilan ushlanadi);
  * yolgʻiz turgan «test»/«gap» (RU), «gap» (EN).
Eʼtiborga olinmaydi (SKIP): .noi18n (kitob/oʻquv kontenti: grammatika qoidasi .rule, test izohi .fbx, misol tarjimalari, lugʻatcha),
ilovaning I18SKIP dagi kontent, lugʻat qatorlaridagi UZ/RU tarjimalar, test savol/variantlari (.qt/.ops), input/textarea,
va ALLOW roʻyxatidagi qonuniy holatlar (pastda izohlangan).
"""
import os, sys, json, re, subprocess, time, threading, http.server, socketserver, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')

# Qonuniy istisnolar (ruxsat roʻyxati): regex, matnning oʻziga qoʻllanadi. Har biri izohlangan.
ALLOW = [
    r'^Oʻzbekcha$', r'^Oʻzbekcha \(lotin\)$', r'^Oʻzbekcha \(kirill\)$', r'^Oʻzbek tili$',   # til tanlagichlardagi til nomi (har til oʻz nomi bilan yoziladi)
    r'^«Assalomu alaykum! Ovoza oʻzbekcha gapiradi\.»$',   # oʻzbekcha ovoz namunasi — ataylab oʻzbekcha (TTS sinov gapi)
    r'^Ovoza\b',                  # brend
    r'^(Salom dunyo\. Bu test audio|Test diktovka|Hujjat audio)$', r'«(Test diktovka|Hujjat audio)»$',   # mock_native.js dagi foydalanuvchi audiolari nomi (foydalanuvchi kontenti, masalan oʻchirish xabarida)
    r'(приложения|App version) test\b',   # mock: N.appVersion() === 'test'
]

UZ_JS = r"""(lang)=>{
const TOK=new Set(('va uchun bilan yoki ta kerak mumkin emas hozir yangi tayyor kunlik qayta barcha hammasi boshlash boshlang belgilash belgilanadi yakunlandi '+
 'darajasi darajalari darajalaridagi darajasidan oʻrganish takrorlash takrorlashga kun kunlar daqiqa daq soat haftalik bugun kecha ertaga qilish qiling bosing '+
 'tanlang oching saqlash saqlandi yozuv yozuvlar yozish fayl fayllar matn matni ovoz ovozi tinglash mashq mashqlar natija natijalar sozlamalar yordam yuklab olish eslatma '+
 'daftar kitob kitoblar sahifa savol savollar javob keyingi oldingi orqaga davom ettirish tugatish yopish bekor juda faqat hali endi agar lekin ammo shu ular siz '+
 'sizning biz dars darslar ilova tili til yod olindi olingan qoldi haqida qanday nima nega qachon qayerda yana '+
 'hisob kirish chiqish ulanish xabar xabarlar tekshirish yuborish nusxa zaxira tiklash ochish yopiq ochiq bosh menyu profil reja maqsad '+
 'daraja sinov testni topshirish rasmiy taxminiy baho bosmaydi istalgan vaqtda tavsiya tushmaydi avtomatik oldin keyin rejim rejimi tanlash tugadi tugmasi '+
 'mavzu mavzular grammatika misol misollar tarjima tarjimasi gap gaplar harf harflar ovozli yangilash yangilandi yuklanmoqda kutilmoqda xato xatolik '+
 'muvaffaqiyatli bajarildi qabul rad bering oling yozing tinglang ayting gapiring aralash yozma ogʻzaki kurs bilim indeks').split(' '));
TOK.delete('gap');
const WHOLE=lang==='ru'?/^(test|testi|gap)$/i:/^(gap)$/i;   /* inglizcha matnda ham uchraydigan soʻzlar — faqat yolgʻiz turganda */
const SUF=/^[a-zʻʼ]{2,}(larni|lardan|larga|laridagi|lari|ingiz|ingizni|ingizga|moqda|lmoqda|ilgan|langan|lgan|adigan|ydigan|ishni|ishga|dagi|gacha|siz|sini|ganda)$/i;
/* Ilovaning oʻz lugʻati: I18 kalitlaridagi (oʻzbekcha) soʻzlar − tarjimalarda uchraydigan soʻzlar − inglizcha lugʻat (deck) soʻzlari */
const W=s=>(String(s||'').toLowerCase().match(/[a-zʻʼ‘']+/g)||[]);const LEX=new Set(),OK=new Set();
try{const E=__o63.entries();E.forEach(([k])=>W(k).forEach(w=>{if(w.length>=4)LEX.add(w)}));E.forEach(([k,r,e])=>{W(r).forEach(w=>OK.add(w));W(e).forEach(w=>OK.add(w))});
  __ox.base.forEach(x=>{W(x.en).forEach(w=>OK.add(w))});['ovoza','google','ielts','android','premium','email','online','offline','rang','sung','swam'].forEach(w=>OK.add(w));OK.forEach(w=>LEX.delete(w))}catch(e){}
window.__lexN=LEX.size;
window.__uzLike=function(t){if(WHOLE.test(t))return 'whole';if(/[\p{L}][ʻʼ‘][\p{L}]?/u.test(t))return 'apos';
  const ws=t.match(/[A-Za-zʻʼ‘]+/g)||[];for(const w of ws){const l=w.toLowerCase();if(TOK.has(l))return 'tok:'+l;if(SUF.test(l))return 'suf:'+l;if(LEX.has(l))return 'lex:'+l}return ''};
window.__vis=el=>{if(!el)return false;if(el.checkVisibility&&!el.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false;const r=el.getBoundingClientRect();return r.width>0&&r.height>0};
/* oynalar: ekran (section.on) yoki fixed-qatlam; oxirgisi — eng yuqoridagi */
window.__layers=()=>{const L=[...document.querySelectorAll('section.on,.modal.on,.on')].filter(e=>__vis(e)&&(e.tagName==='SECTION'||getComputedStyle(e).position==='fixed')&&e.id!=='tabbar'&&!e.closest('#tabbar'));
  return L.filter(e=>!L.some(o=>o!==e&&o.contains(e)))};
window.__baseOn=new Set([...document.querySelectorAll('.on')]);
window.__reset=()=>{document.querySelectorAll('.on').forEach(e=>{if(__baseOn.has(e)||e.closest('#tabbar'))return;if(e.tagName==='SECTION'||getComputedStyle(e).position==='fixed')e.classList.remove('on')});
  document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'))};
}"""

COLLECT_JS = r"""()=>{
const SKIP='script,style,textarea,input,option,[contenteditable],.noi18n,#textV,#dstV,.ex,.xt,.wt>span,.dl .tx,.phr .pt,.rtext,'+
  /* lugʻat qatoridagi tarjimalar (UZ/RU/≈) — maʼlumot */ '.items li>.o,'+
  /* test savoli va variantlari — inglizcha oʻquv kontenti */ '.q>.qt,.q>.ops';
const out=[];
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,{acceptNode(n){
  if(n.nodeType===1){if(n.matches(SKIP))return NodeFilter.FILTER_REJECT;const cs=getComputedStyle(n);if(cs.display==='none')return NodeFilter.FILTER_REJECT;return NodeFilter.FILTER_SKIP}
  return NodeFilter.FILTER_ACCEPT}});
let n;
while(n=w.nextNode()){const t=n.nodeValue.replace(/\s+/g,' ').trim();if(t.length<2)continue;const why=__uzLike(t);if(!why)continue;const el=n.parentElement;if(!__vis(el))continue;
  out.push([t,why,(el.closest('[id]')||{}).id||el.tagName])}
document.querySelectorAll('[placeholder]').forEach(el=>{if(el.closest('.noi18n'))return;const t=el.getAttribute('placeholder').trim();const why=t&&__uzLike(t);if(why&&__vis(el))out.push(['[placeholder] '+t,why,el.id||el.tagName])});
return out}"""

# 1-chuqurlik crawl: eng yuqori oynadagi koʻrinadigan tugmalar (til almashtiruvchi va orqaga/yopish tugmalari bundan mustasno)
CRAWL_JS = r"""async([op,i,lang])=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));
  const BTN='button,[role=button],.tile,.row1,label.sw,summary';
  /* chip/segment guruhlari (bir ota ostida 3+ tugma): faqat dastlabki 2 tasi bosiladi — qolganlari bir xil matnli holat beradi */
  const list=()=>{const L=__layers();const top=L[L.length-1]||document.body;const cnt=new Map();
    return [...top.querySelectorAll(BTN)].filter(b=>{if(!__vis(b)||b.disabled||b.closest('[data-u],#setUi,#tabbar,.onbLang')||b.dataset.u||/(Back|Close)$/.test(b.id||''))return false;
      const p=b.parentElement;if(!b.id&&!b.matches('.tile,.row1')&&p&&p.querySelectorAll(':scope>button').length>=3){const c=(cnt.get(p)||0)+1;cnt.set(p,c);if(c>2)return false}return true})};
  __reset();const r=eval(op);if(r&&r.then)await r;await sl(70);try{__o50.tipClose()}catch(e){}
  const bs=list();if(i<0)return {n:bs.length};const b=bs[i];if(!b)return {lab:''};
  const lab=(b.id?'#'+b.id+' ':'')+(b.textContent||b.getAttribute('aria-label')||'').replace(/\s+/g,' ').trim().slice(0,26);b.click();await sl(230);
  if(document.documentElement.lang!==lang)__o8.setUiLang(lang);return {lab}}"""

HUB = "__o20.navTo('hub');"
def tile(i): return HUB + f"(()=>{{const t=[...document.querySelectorAll('#hubTiles .tile')][{i}];if(!t)throw 'no tile';t.click()}})()"
# (nom, ochuvchi JS, crawl: nechta tugma bosiladi (0 — bosilmaydi))
SCREENS = [
    ('hub', HUB, 60), ('kt', "__o20.navTo('kt')", 30), ('lib', "__o20.navTo('lib')", 14), ('main', "__o20.navTo('main')", 30),
    ('au', "__o20.navTo('au')", 30), ('pf', "__o20.navTo('pf')", 60),
    ('set', HUB + "document.getElementById('hubSet').click()", 70),
    ('word', "__qa.exOpen('big')", 30), ('ap', "__o20.navTo('au');document.querySelector('#auBody .aui').click()", 30),
    ('ks', "__qa.ksOpen('A1')", 12), ('ksUnit', "__qa.ksOpen('A1');__qa.ksUnit(1)", 30), ('ksLesson', "__qa.ksOpen('A1');__qa.ksLesson(1,'1A')", 20),
    ('ksTest', "__qa.ksOpen('A1');__qa.ksTest(1)", 0),
    ('gr', "__o63.open('gr')", 12), ('grTopic', "__o63.open('gr');document.querySelector('#grBody [data-g],#grBody .row1,#grBody button.lesson').click()", 20),
    ('rd', "__o63.open('rd')", 8), ('rdText', "__o63.open('rd');document.querySelector('#rdBody [data-r]').click()", 12),
    ('ie', "__o63.open('ie')", 30), ('trk', "__o63.open('trk')", 20),
    ('sto', "__o16.stoOpen()", 0), ('gw', "__o17.grOpen17()", 0), ('wh', "__o17.whOpen()", 0), ('diag', "__o21.dgOpen()", 6),
    ('cert', "__o12.certOpen()", 6), ('ses', "__o12.sesOpen()", 0), ('lb', "__o12.lbOpen()", 0), ('ab', "__o9.abOpen()", 10),
    ('sup', "__o49.supOpen()", 20), ('plan', "__o50.planOpen()", 20), ('help', "__o50.helpOpen('hub')", 0), ('gs', "__o44.gsOpen()", 0),
    ('tts', "__qa.ttsSheet()", 0), ('uzSheet', "__o14.uzSheet()", 0), ('paywall', "__pro.paywall()", 6), ('notes', "__o37.qdOpen()", 30),
    ('sleep', "__o57.sleepSheet()", 0), ('tpl', "__o42.tplSheet()", 0), ('remind', "__o42.remindSheet()", 0), ('aikey', "__ai.keySheet()", 0),
    ('pk', "__o52.pkSheet()", 0), ('wnb', "__o51.wnbOpen()", 0), ('opds', "__o34.opdsOpen()", 0),
    ('pl', "__o63.open('pl')", 0), ('plDone', "__o63.plFinishAll()", 4),
    ('gate', "__o66.show({force:true})", 14), ('gateReg', "__o66.show({force:true});document.getElementById('gtTabReg').click()", 6),
    ('ntc', "__o65._set([{id:9,at:Math.floor(Date.now()/1000)-7200,kind:'alert',url:'https://ovoza.cloud',title:{uz:'Muhim',ru:'Важно',en:'Important'},body:{uz:'Matn',ru:'Текст',en:'Text'}},{id:8,at:Math.floor(Date.now()/1000)-86400*3,kind:'tip',pinned:true,title:{uz:'Maslahat'},body:{uz:'Matn'}},{id:7,at:Math.floor(Date.now()/1000)-86400*30,kind:'update',title:{uz:'Versiya'},body:{uz:'Matn'}},{id:6,at:Math.floor(Date.now()/1000)-60,kind:'news',title:{uz:'Yangilik'},body:{uz:'Matn'}}]);__o65.setSup(2);__o65.open()", 20), ('ntcEmpty', "__o65._set([]);__o65.setSup(0);__o65.open({f:'rep'})", 6),
]
# Onboarding: qadamma-qadam oʻtiladi (toza sahifa, onbForce); har qadamdan keyin matnlar yigʻiladi
ONB = [
    ('intro', "__o50.start()"), ('acct', "__o50.start({from:'acct'})"), ('email', "document.getElementById('onbNext').click();document.getElementById('gtTabReg').click()"), ('reset', "document.getElementById('gtTabIn').click();document.getElementById('gtForgot').click()"),
    ('lang', "__o66.hide(true);__o50.start({from:'lang'})"), ('purpose', "__o50.start({from:'purpose'})"),
    ('level', "['ru'].forEach(k=>{const b=document.querySelector('#onbPu [data-p=\"'+k+'\"]');if(b&&!b.classList.contains('on'))b.click()});document.getElementById('onbNext').click()"),
    ('lt', "document.getElementById('onbLt').click()"),
    ('ltWrong', "const t=__o50.lt();document.querySelector('#ltO button[data-i=\"'+((t.cur.a+1)%4)+'\"]').click()"),
    ('ltRes', "return (async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));for(let k=0;k<40;k++){const s=__o50.state();if(!s||s.view!=='lt')break;"
              "const t=__o50.lt();if(!document.querySelector('#ltO button.ok')){document.querySelector('#ltO button[data-i=\"'+t.cur.a+'\"]').click();await sl(30)}"
              "document.getElementById('ltNext').click();await sl(60)}})()"),
    ('goal', "for(let k=0;k<4&&__o50.state().step==='level';k++)document.getElementById('onbNext').click()"),
    ('mode', "document.getElementById('onbNext').click()"), ('done', "document.getElementById('onbNext').click()"),
]

def run_lang(lang, port, only):
    from playwright.sync_api import sync_playwright
    class H(http.server.SimpleHTTPRequestHandler):
        def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
        def log_message(s, *a): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', port), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    seen = {}; per = collections.OrderedDict(); errs = []; opened = []; clicked = []
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        pg.add_init_script("""(()=>{window.confirm=()=>true;window.alert=()=>{};window.prompt=()=>null;const q=new URLSearchParams(location.search);
          try{localStorage.clear();localStorage.setItem('authOpt','1');localStorage.setItem('uiLang',JSON.stringify(q.get('l')));
          if(q.get('onb')){localStorage.setItem('onbForce','1')}else{localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}))}}catch(e){}})()""")
        def load(name):
            pg.goto(f'http://127.0.0.1:{port}/index.html?l={lang}&s={name}' + ('&onb=1' if name == 'onb' else ''))
            pg.wait_for_function("window.__o63&&window.__o20", timeout=15000); pg.wait_for_timeout(350); pg.evaluate(UZ_JS, lang)
        def run(js): pg.evaluate("async()=>{const r=(()=>{" + js + "})();if(r&&r.then)await r}")
        def collect(name):
            for t, why, where in pg.evaluate(COLLECT_JS):
                if any(re.search(a, t) for a in ALLOW) or t in seen: continue
                seen[t] = name; per.setdefault(name, []).append((t, why, where))
        def crawl(name, js, cap):
            nb = pg.evaluate(CRAWL_JS, [js, -1, lang])['n']; k = 0
            for i in range(min(nb, cap)):
                try: lab = pg.evaluate(CRAWL_JS, [js, i, lang])['lab']
                except Exception as e: errs.append(f'{name}#{i}: {str(e)[:120]}'); load(name); continue
                if lab: k += 1; clicked.append(f'{name} › {lab}'); collect(f'{name} › {lab}')
            opened.append(f'{name} (+{k}/{nb} clicks)')
        screens = list(SCREENS)
        load('tiles'); ntiles = pg.evaluate("()=>{" + HUB + "return document.querySelectorAll('#hubTiles .tile').length}")
        # plitkalar hub crawl orqali bosiladi; QA_TILES=1 — har birini alohida ekran sifatida ham ochish
        screens += [('tile%d' % i, tile(i), 0) for i in range(ntiles)] if os.environ.get('QA_TILES') else []
        FRESH = {'pl', 'plDone', 'ksTest', 'notes'}   # holatni oʻzgartiradigan ekranlar — toza sahifada
        since = 0
        for name, js, cap in screens:
            if only and name not in only: continue
            t0 = time.time()
            if name in FRESH or since >= 12: load(name); since = 0
            since += 1
            try: pg.evaluate("()=>{__reset()}"); run(js)
            except Exception as e: per.setdefault(name, []).append(('OPEN-ERR: ' + str(e)[:160], '', '')); since = 99; continue
            pg.wait_for_timeout(350); opened.append(name); collect(name)
            if cap: crawl(name, "(()=>{" + js + "})()", cap); since = 99
            opened[-1] += ' %.1fs' % (time.time() - t0)
        if not only or 'onb' in only:
            load('onb')
            for k, js in ONB:
                try: run(js); pg.wait_for_timeout(350); opened.append('onb:' + k); collect('onb:' + k)
                except Exception as e: per.setdefault('onb:' + k, []).append(('OPEN-ERR: ' + str(e)[:160], '', ''))
        b.close()
    srv.shutdown()
    return {'per': per, 'errs': errs, 'opened': opened, 'clicked': clicked}

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--child':
        lang, port = sys.argv[2], int(sys.argv[3]); only = set(filter(None, os.environ.get('QA_ONLY', '').split(',')))
        print(json.dumps(run_lang(lang, port, only), ensure_ascii=False)); sys.exit(0)
    langs = [l for l in os.environ.get('QA_LANGS', 'ru,en').split(',') if l]
    base = int(os.environ.get('QA_PORT', '8850'))
    procs = {l: subprocess.Popen([sys.executable, os.path.abspath(__file__), '--child', l, str(base + i)], stdout=subprocess.PIPE, text=True) for i, l in enumerate(langs)}
    total = 0; bad = []
    for l, pr in procs.items():
        out, _ = pr.communicate()
        try: r = json.loads(out.strip().splitlines()[-1])
        except Exception: print(f'✗ {l}: child crashed'); bad.append(l); continue
        n = sum(len(v) for v in r['per'].values()); total += n
        print(f'== {l.upper()}: {n} leaks on {len(r["per"])} screens ({len(r["opened"])} opened)')
        for scr, items in r['per'].items():
            print(f'  [{scr}] {len(items)}')
            for t, why, where in items: print(f'     ✗ {t[:150]!r}  ({why} @{where})')
        if os.environ.get('QA_VERBOSE'): print('  opened:', ', '.join(r['opened'])); print('  clicked:', ' | '.join(r.get('clicked', [])))
        if r['errs']: print('  page/crawl errors (info):', r['errs'][:5])
    print('FAILS:', total + len(bad))
    sys.exit(1 if total or bad else 0)
