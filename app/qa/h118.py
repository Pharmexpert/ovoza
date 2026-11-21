"""11.13 · t118–t125 sinovlari uchun umumiy yordamchi (sinov emas): mahsulot varianti alohida HTML ga yigʻiladi
(PRODUCT=<id> OUT_HTML=assets/_t118_<id>.html), shu sababli boshqa ishlar bilan parallel ishlaydi."""
import os, subprocess, threading, http.server, socketserver

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')

NAT = r"""(function(){window.__nat={};const L=(k,a)=>{(window.__nat[k]=window.__nat[k]||[]).push([...a])};
Object.assign(Native,{uzLexGet:()=>window.__lex||'',uzLexSet(v){window.__lex=v;L('uzLexSet',arguments)},setPauseScale(k){window.__pk=k;L('setPauseScale',arguments)},
 readStart(){L('readStart',arguments)},readStop(){L('readStop',arguments)},noteRemind(){L('noteRemind',arguments)},noteReminders:()=>'{}',
 sleepTimer(m){window.__slp=m>0?Date.now()+m*60000:0;L('sleepTimer',arguments)},sleepLeft:()=>window.__slp?Math.max(0,window.__slp-Date.now()):0,
 apiDevice:()=>'dev-abcdef0123456789',api(id,p,b){L('api',arguments);setTimeout(()=>App.onApi&&App.onApi(id,JSON.stringify({ok:true})),20)},
 setReminder(){L('setReminder',arguments)},setReminderText(){L('setReminderText',arguments)},playEnd(){L('playEnd',arguments)}});})();"""


class Server:
    def __init__(self, port, books=None):
        class H(http.server.SimpleHTTPRequestHandler):
            def translate_path(s, path):
                p = path.split('?')[0]
                if books and p.startswith('/qabooks/'): return os.path.join(books, p[9:])
                return os.path.join(ASSETS, p.lstrip('/'))
            def log_message(s, *a): pass
        socketserver.TCPServer.allow_reuse_address = True
        self.port = port; self.srv = socketserver.TCPServer(('127.0.0.1', port), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start(); self.built = []

    def build(self, prod, tag):
        name = '_t%s_%s.html' % (tag, prod); out = os.path.join(ASSETS, name)
        r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=prod, OUT_HTML=out), capture_output=True, text=True)
        self.built.append(out)
        if r.returncode: print(r.stdout[-500:], r.stderr[-1500:])
        return name if r.returncode == 0 else None

    def page(self, b, name, extra='', errs=None, cal=False, w=412, h=900, wait=2300, ls=None):
        pg = b.new_context(viewport={'width': w, 'height': h}).new_page()
        if errs is not None: pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(path=os.path.join(HERE, 'mock_native.js'))
        pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
        if cal: pg.add_init_script(path=os.path.join(HERE, 'mock_cal.js'))
        pg.add_init_script(NAT)
        pg.add_init_script("localStorage.setItem('onb','1');localStorage.setItem('lang',JSON.stringify('uz'));localStorage.setItem('crSeen','99');" + (ls or ''))
        if extra: pg.add_init_script(extra)
        pg.goto('http://127.0.0.1:%d/%s' % (self.port, name)); pg.wait_for_timeout(wait)
        return pg

    def close(self):
        self.srv.shutdown()
        for f in self.built:
            try: os.remove(f)
            except Exception: pass


def checker():
    fails = []
    def ok(c, m):
        print(('  ✓ ' if c else '  ✗ ') + m)
        if not c: fails.append(m)
    return fails, ok


# a11y: koʻrinadigan interaktiv elementlar — nomsiz ikonka tugmalari va <48 px bosish maydoni (t48 — ::before bilan kengaytirilgan)
A11Y_JS = r"""(sel)=>{const vis=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return false;const s=getComputedStyle(e);if(s.visibility==='hidden'||s.display==='none'||+s.opacity===0)return false;
  if(r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)return false;let p=e;while(p){if(p.hidden||p.inert)return false;p=p.parentElement}return true};
 const name=e=>(e.getAttribute('aria-label')||e.getAttribute('title')||e.getAttribute('aria-labelledby')&&'x'||'').trim()||(e.innerText||'').replace(/[\s​]+/g,' ').trim();
 const size=e=>{const r=e.getBoundingClientRect();let w=r.width,h=r.height;if(e.classList.contains('t48')){const b=getComputedStyle(e,'::before');const bw=parseFloat(b.width)||0,bh=parseFloat(b.height)||0;w=Math.max(w,bw);h=Math.max(h,bh)}return [w,h]};
 const roots=sel?[...document.querySelectorAll(sel)]:[document.body];const out={unl:[],small:[],n:0};
 roots.forEach(R=>R.querySelectorAll('button,[role=button],a[href],input:not([type=hidden]),select,[role=switch],[role=tab]').forEach(e=>{if(!vis(e))return;out.n++;
   const id=(e.id||'')+'.'+String(e.className||'').split(' ')[0]+'@'+((e.closest('section,[id]')||{}).id||'');
   if(!/^(INPUT|SELECT)$/.test(e.tagName)&&!name(e))out.unl.push(id);
   const [w,h]=size(e);if(e.type!=='checkbox'&&e.type!=='radio'&&(w<47.5||h<47.5))out.small.push(id+' '+Math.round(w)+'x'+Math.round(h))}));
 return out}"""
