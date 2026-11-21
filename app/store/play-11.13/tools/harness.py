"""Play 11.13 store assets — shared capture harness (serves app/assets, mock bridges, neutral demo data)."""
import os, json, subprocess, threading, http.server, socketserver
ROOT = '/home/claude/ovoza/app'; ASSETS = os.path.join(ROOT, 'assets'); QA = os.path.join(ROOT, 'qa')
HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS = os.path.join(HERE, 'books'); os.makedirs(BOOKS, exist_ok=True)
NAT = open(os.path.join(QA, 'h118.py')).read().split('NAT = r"""', 1)[1].split('"""', 1)[0]

CALN = {
 'en': dict(p='Personal', w='Work', h='Holidays', ev=['Team meeting', 'Dentist', 'Gym', 'English lesson', 'Project deadline', 'Family dinner', 'Conference', 'Book club'], loc='Main office'),
 'ru': dict(p='Личный', w='Работа', h='Праздники', ev=['Встреча команды', 'Стоматолог', 'Спортзал', 'Урок английского', 'Срок проекта', 'Семейный ужин', 'Конференция', 'Книжный клуб'], loc='Главный офис'),
 'uz': dict(p='Shaxsiy', w='Ish', h='Bayramlar', ev=['Jamoa yigʻilishi', 'Tish shifokori', 'Sport zali', 'Ingliz tili darsi', 'Loyiha muddati', 'Oilaviy kechki ovqat', 'Konferensiya', 'Kitob klubi'], loc='Bosh ofis'),
}

def cal_js(L):
    c = CALN[L]
    return """(function(){if(!window.__calDB)return;const now=new Date(),y=now.getFullYear(),m=now.getMonth(),d=now.getDate();const t=(D,h,mi)=>new Date(y,m,D,h,mi||0).getTime();
const C=%s;const D=window.__calDB;
D.cals=[{id:1,name:C.p,account:'Google',type:'com.google',color:'#039BE5',visible:true,writable:true,primary:true},{id:2,name:C.w,account:'Outlook',type:'com.microsoft.office.outlook',color:'#E67C73',visible:true,writable:true},{id:3,name:C.h,account:'Google',type:'com.google',color:'#0B8043',visible:true,writable:false}];
const E=C.ev;D.ev=[
 {id:11,cal:2,title:E[0],begin:t(3,10),end:t(3,11),color:'#E67C73',calName:C.w,rrule:'FREQ=WEEKLY'},{id:12,cal:2,title:E[0],begin:t(10,10),end:t(10,11),color:'#E67C73',calName:C.w},{id:13,cal:2,title:E[0],begin:t(17,10),end:t(17,11),color:'#E67C73',calName:C.w},{id:14,cal:2,title:E[0],begin:t(24,10),end:t(24,11),color:'#E67C73',calName:C.w},
 {id:15,cal:1,title:E[1],begin:t(d+1,10),end:t(d+1,11),color:'#039BE5',calName:C.p},
 {id:16,cal:1,title:E[2],begin:t(5,18),end:t(5,19),color:'#33B679',calName:C.p},{id:17,cal:1,title:E[2],begin:t(12,18),end:t(12,19),color:'#33B679',calName:C.p},{id:18,cal:1,title:E[2],begin:t(19,18),end:t(19,19),color:'#33B679',calName:C.p},{id:19,cal:1,title:E[2],begin:t(26,18),end:t(26,19),color:'#33B679',calName:C.p},
 {id:20,cal:1,title:E[3],begin:t(d,19,30),end:t(d,20,30),color:'#7986CB',calName:C.p},
 {id:21,cal:2,title:E[4],begin:t(27,9),end:t(27,10),color:'#F6BF26',calName:C.w},
 {id:22,cal:1,title:E[5],begin:t(d,13,0),end:t(d,14,0),color:'#8E24AA',calName:C.p},
 {id:23,cal:2,title:E[6],begin:t(13,9),end:t(14,18),color:'#E67C73',calName:C.w,loc:C.loc},
 {id:24,cal:1,title:E[7],begin:t(d,16,30),end:t(d,17,30),color:'#F4511E',calName:C.p}];
D.next=100;D.perm=true;})();""" % json.dumps(c, ensure_ascii=False)

PURP = {'ovoza': ['dict', 'read', 'en', 'vocab', 'notes'], 'reader': ['read', 'audio'], 'diary': ['dict', 'notes'], 'english': ['en', 'vocab', 'pron']}

def flags_js(pid, L, extra_ls=None):
    ls = {'onb': '1', 'onboard': json.dumps({'done': 1}), 'uiLang': json.dumps(L), 'lang': json.dumps('en' if pid == 'english' else L),
          'profile': json.dumps({'name': '', 'purposes': PURP[pid]}), 'tips': json.dumps({k: 1 for k in ['hub', 'kt', 'lib', 'main', 'qd', 'pf', 'big', 'kr', 'au']}),
          'rate78': json.dumps({'done': 1}), 'crSeen': '999', 'newsSeen': '"11.13"', 'tipsKeep': 'false', 'acctLater': '1'}
    ls.update(extra_ls or {})
    s = ''.join("localStorage.setItem(%s,%s);" % (json.dumps(k), json.dumps(v)) for k, v in ls.items())
    return "try{localStorage.removeItem('set97flat');localStorage.removeItem('uxLegacy');%s}catch(e){}" % s

class Server:
    def __init__(self, port=8957):
        class H(http.server.SimpleHTTPRequestHandler):
            def translate_path(s, path):
                p = path.split('?')[0]
                if p.startswith('/qabooks/'): return os.path.join(BOOKS, p[9:])
                return os.path.join(ASSETS, p.lstrip('/'))
            def log_message(s, *a): pass
        socketserver.TCPServer.allow_reuse_address = True
        self.port = port; self.srv = socketserver.TCPServer(('127.0.0.1', port), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start(); self.built = {}

    def build(self, pid):
        if pid in self.built: return self.built[pid][0]
        name = '_play_%s.html' % pid; out = os.path.join(ASSETS, name)
        r = subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=dict(os.environ, PRODUCT=pid, OUT_HTML=out), capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stdout[-500:] + r.stderr[-1500:])
        self.built[pid] = (name, out); return name

    def page(self, b, pid, L, extra='', w=360, h=720, scale=3, wait=2600, ls=None, errs=None):
        name = self.build(pid)
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=scale, locale={'en': 'en-US', 'ru': 'ru-RU', 'uz': 'uz-UZ'}[L])
        pg = ctx.new_page()
        if errs is not None: pg.on('pageerror', lambda e: errs.append(str(e)))
        for f in ('mock_native.js', 'mock_lib.js', 'mock_cal.js'):
            pg.add_init_script(path=os.path.join(QA, f))
        pg.add_init_script(NAT)
        pg.add_init_script(cal_js(L))
        pg.add_init_script(flags_js(pid, L, ls))
        if extra: pg.add_init_script(extra)
        pg.goto('http://127.0.0.1:%d/%s' % (self.port, name)); pg.wait_for_timeout(wait)
        pg.evaluate(CLEAN)
        return pg

    def close(self):
        self.srv.shutdown()
        for n, out in self.built.values():
            try: os.remove(out)
            except OSError: pass

# hide developer artefacts: toasts, tips, modals left open, net badge
CLEAN = """()=>{document.querySelectorAll('#acctGate,#gt66,.toast,#toast,.tip,.tipBox,#rate78,#news44,#netBadge,#nwM').forEach(e=>{e.classList.remove('on');e.style.display='none'});
 let st=document.getElementById('__playcss');if(!st){st=document.createElement('style');st.id='__playcss';st.textContent='.toast,#toast,.snack,#snack{display:none!important}*{caret-color:transparent!important}';document.head.appendChild(st)}}"""
