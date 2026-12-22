"""Open every screen in RU and EN UI language; collect visible text nodes that still contain Uzbek UI words."""
import threading, http.server, socketserver, json, re, collections
from playwright.sync_api import sync_playwright
PORT=8830
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/app/assets',**k)
    def log_message(s,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
SC=[('hub',"__o20.navTo('hub')"),('lib',"__o20.navTo('lib')"),('main',"__o20.navTo('main')"),('au',"__o20.navTo('au')"),('pf',"__o20.navTo('pf')"),
 ('set',"__o20.navTo('hub');document.getElementById('hubSet').click()"),
 ('study',"__o20.navTo('hub');[...document.querySelectorAll('#hub .tile')][0]&&[...document.querySelectorAll('#hub .tile')].find(b=>b.querySelector('svg')&&/rgan|Learn|Изуч/.test(b.textContent)).click()"),
 ('ks',"__qa.ksOpen('A1')"),('ksu',"__qa.ksOpen('A1');__qa.ksUnit(1)"),('lesson',"__qa.ksOpen('A1');__qa.ksLesson(1,'1A')"),
 ('word',"__qa.exOpen('big')"),('sto',"__o16.stoOpen()"),('gw',"__o20.navTo('pf');document.getElementById('pfGw').click()"),
 ('ap',"__o20.navTo('au');document.querySelector('#auBody .aui').click()"),('diag',"__o21.dgOpen()"),('cert',"__o12.certOpen()")]
UZW=re.compile(r"\b(va|uchun|bilan|soʻz|soʻzlar|boshlash|yoʻq|ham|kun|daqiqa|oʻqish|lugʻat|grammatika|takrorlash|sozlamalar|bugun|yangi|barcha|ta|qilish|qiling|oching|tanlang|saqlash|oʻchirish|ovoz|tinglash|mashq|natijalar|boʻlim|darslar|matn|xato|tayyor|yuklab|olish|eslatma)\b",re.I)
res={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for lang in ['ru','en']:
        pg=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page(); pg.add_init_script(path='mock_native.js')
        pg.add_init_script(f"try{{localStorage.setItem('uiLang',JSON.stringify('{lang}'))}}catch(e){{}}")
        found=collections.OrderedDict()
        for name,js in SC:
            pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1300)
            try: pg.evaluate('()=>{'+js+'}')
            except Exception as e: found[(name,'OPEN-ERR')]=str(e)[:80]; continue
            pg.wait_for_timeout(500)
            texts=pg.evaluate("""()=>{const sc=[...document.querySelectorAll('section.on,.modal.on,#tabbar')];const out=[];
              const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
              while(n=w.nextNode()){const t=n.nodeValue.trim();if(t.length<3)continue;const el=n.parentElement;if(!el||!el.offsetParent)continue;
                if(el.closest('.noi18n,textarea,input,.rtext,.ex,.sal,.wt,.qt,.ops,#exList,.cue,.seg2,.rule,table'))continue;
                const r=el.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)continue;out.push(t)}return out}""")
            for t in texts:
                if UZW.search(t) and not re.search(r'[А-Яа-я]',t): found.setdefault((name,t[:90]),1)
        res[lang]=list(found.keys())
    b.close()
srv.shutdown()
for lang,v in res.items():
    print(f'== {lang}: {len(v)} untranslated Uzbek strings')
    for x in v[:60]: print('   ',x)
import os as _os
json.dump(res,open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'i18n_missing.json'),'w'),ensure_ascii=False,indent=0)
