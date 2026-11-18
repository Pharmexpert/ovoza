"""11.8 · 200% shrift sinovi. Android «Shrift oʻlchami» (WebView textZoom, MainActivity.applyTextZoom) har bir matnni
kattalashtiradi — px bilan berilganlarini ham. Shu holat taqlid qilinadi: har bir elementning hisoblangan shrifti ×2.
Har bir asosiy ekranda: gorizontal toʻlib chiqish yoʻq, matn kesilib qolmaydi («…» bilan qisqarishi mumkin),
tugmalar ekran chetidan chiqmaydi. Yorugʻ va qorongʻi mavzu. Ishga tushirish: python3 qa/t95.py [out]"""
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
PORT = int(os.environ.get('QA_PORT', '8895'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


ZOOM = r"""(z)=>{const els=[...document.querySelectorAll('body *')].filter(e=>!(e instanceof SVGElement));
 const fs=els.map(e=>parseFloat(getComputedStyle(e).fontSize));els.forEach((e,i)=>{if(fs[i])e.style.setProperty('font-size',(fs[i]*z)+'px','important')})}"""
AUD = r"""()=>{const W=innerWidth,bad=[];
 const vis=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2||r.bottom<0||r.top>innerHeight)return false;return e.checkVisibility?e.checkVisibility({opacityProperty:true,visibilityProperty:true}):true};
 const key=e=>{let p=[],n=e;while(n&&n!==document.body&&p.length<3){p.unshift(n.tagName.toLowerCase()+(n.id?'#'+n.id:'')+(typeof n.className==='string'&&n.className?'.'+n.className.split(' ')[0]:''));n=n.parentElement}return p.join('>')};
 document.querySelectorAll('body *').forEach(e=>{if(!vis(e)||e.closest('[aria-hidden=true],.noa11y,svg'))return;
  const t=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());const cs=getComputedStyle(e),r=e.getBoundingClientRect();
  const inScroll=(()=>{for(let n=e.parentElement;n&&n!==document.body;n=n.parentElement){const c=getComputedStyle(n);if(/auto|scroll/.test(c.overflowX)&&n.scrollWidth>n.clientWidth)return true}return false})();
  if((e.matches('button,a,[role=button],input,select')||t)&&!inScroll&&cs.position!=='fixed'&&(r.right>W+2||r.left<-2))bad.push('chetdan chiqdi: '+key(e)+' '+Math.round(r.left)+'..'+Math.round(r.right));
  if(t&&cs.overflow!=='visible'&&cs.textOverflow!=='ellipsis'&&!(+cs.webkitLineClamp>0)&&!/auto|scroll/.test(cs.overflowX+cs.overflowY)&&(e.scrollWidth>e.clientWidth+3||e.scrollHeight>e.clientHeight+3)&&e.clientHeight>0)
    bad.push('kesildi: '+key(e)+' «'+e.textContent.trim().slice(0,24)+'»')});
 return {ov:document.documentElement.scrollWidth>W+2,bad:[...new Set(bad)].slice(0,12)}}"""
SCREENS = [('hub', "__o20.navTo('hub')"), ('lugat', "__o20.navTo('lib')"), ('kutubxona', "__o20.navTo('kt')"),
           ('daftar', "__o20.navTo('main')"), ('qaydlar', "__o37.qdOpen()"), ('profil', "__o20.navTo('pf')"),
           ('sozlamalar', "__o20.navTo('hub');document.getElementById('hubSet').click()")]
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        for theme in ('light', 'dark'):
            pg = b.new_context(viewport={'width': 360, 'height': 760}, is_mobile=True, has_touch=True).new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
            pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('onboard',JSON.stringify({done:1}));localStorage.setItem('ntcPop','[1,2,3,4,5,6,7,8,9]');localStorage.setItem('tips',JSON.stringify({hub:1,lib:1,kt:1,main:1,qd:1,pf:1,set:1}));localStorage.setItem('theme',JSON.stringify('%s'))" % theme)
            pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2200)
            for nm, js in SCREENS:
                try:
                    pg.evaluate("document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'))"); pg.evaluate(js); pg.wait_for_timeout(500)
                    pg.evaluate(ZOOM, 2); pg.wait_for_timeout(150)
                    r = pg.evaluate(AUD)
                    pg.screenshot(path=f'{OUT}/t95_{theme}_{nm}.png')
                    ok(not r['ov'] and not r['bad'], f'{theme} · {nm}: 200% shriftda buzilish yoʻq' + ('' if not r['bad'] and not r['ov'] else f" — {'gorizontal toʻlib chiqish; ' if r['ov'] else ''}{'; '.join(r['bad'][:6])}"))
                    pg.reload(); pg.wait_for_timeout(1500)
                except Exception as e:
                    ok(False, f'{theme} · {nm}: {str(e)[:120]}')
            pg.close()
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()
print('t95:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
