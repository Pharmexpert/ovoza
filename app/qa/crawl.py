"""DFS button crawl with resume. Usage: python3 crawl.py <tab 0-4> [depth=3] [seconds=270]
State is kept in /home/claude/qa/crawl_<tab>.json so repeated runs continue where they stopped."""
import sys, json, threading, http.server, socketserver, os, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, '..', 'assets')
TAB = int(sys.argv[1]); DEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 3; BUDGET = float(sys.argv[3]) if len(sys.argv) > 3 else 270
PORT = 8780 + TAB; ST = f'/home/claude/qa/crawl_{TAB}.json'
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ASSETS, **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()

SEL = 'button, [role=button], a, [onclick], .card, .tile, .chip, label, summary, input[type=checkbox], select, [tabindex]'
HELPERS = r'''(sel) => {
  window.__disp = e => { const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return false;
    if (e.checkVisibility && !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false; return true; };
  window.__keyOf = e => { const path = []; let n = e; while (n && n !== document.body && path.length < 4) { path.unshift(n.tagName.toLowerCase() + (n.id ? '#' + n.id : '') + (n.className && typeof n.className === 'string' ? '.' + n.className.trim().split(/\s+/).slice(0, 2).join('.') : '')); n = n.parentElement; }
    return path.join('>') + '|' + (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 30); };
  window.__hit = e => { const r = e.getBoundingClientRect(); const cx = Math.min(innerWidth - 1, Math.max(0, r.x + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.y + r.height / 2));
    const h = document.elementFromPoint(cx, cy); return { ok: !!h && (h === e || e.contains(h) || h.contains(e)), x: cx, y: cy, hit: h ? h.tagName + (h.id ? '#' + h.id : '') : '' }; };
  window.__topSec = () => { const sc = [...document.querySelectorAll('section.screen.on, section.on')].filter(__disp);
    sc.sort((a, b) => { const za = +getComputedStyle(a).zIndex || 0, zb = +getComputedStyle(b).zIndex || 0; if (za !== zb) return zb - za; return a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? 1 : -1; });
    return sc[0] || null; };
  window.__list = () => { const seen = new Set(); const out = []; const top = __topSec();
    const layer = !!document.querySelector('.modal.on, .pksh.on, #bk.on');
    for (const e of document.querySelectorAll(sel)) {
      if (!__disp(e) || e.disabled || e.closest('#tabbar')) continue;
      const inLayer = !!e.closest('.modal.on, .pksh.on, #bk.on');
      if (layer && !inLayer) continue;            // a sheet/modal is open: only its controls count
      if (!layer && top && !top.contains(e)) continue;   // only the top-most screen's controls
      if ([...e.querySelectorAll(sel)].some(__disp)) continue;
      const key = __keyOf(e); if (seen.has(key)) continue;
      const r = e.getBoundingClientRect();
      if (r.bottom > 0 && r.top < innerHeight && !__hit(e).ok) continue;
      seen.add(key); out.push({ key, text: (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height), tag: e.tagName.toLowerCase(), type: e.type || '' });
    } return out; };
  window.__find = key => [...document.querySelectorAll(sel)].find(x => __disp(x) && __keyOf(x) === key) || null;
  window.__sig = () => [...document.querySelectorAll('section.screen, .modal, .sheet, [id$="Modal"], .overlay, .pop')].filter(e => __disp(e)).map(e => e.id || e.className).join(',');
  window.__mut = 0; if (!window.__mo) { window.__mo = new MutationObserver(ms => { window.__mut += ms.length; }); window.__mo.observe(document.body, { subtree: true, childList: true, attributes: true, characterData: true }); }
}'''
CLICK = '''key => { const e = __find(key); if (!e) return null; e.scrollIntoView({ block: 'center', inline: 'center' }); return __hit(e); }'''
TOAST = '''() => { const t = document.querySelector('#toast, .toast'); return t && t.offsetParent !== null ? t.textContent.trim().slice(0, 60) : '' }'''

state = json.load(open(ST)) if os.path.exists(ST) else {'done': [], 'results': [], 'errors': [], 'pending': None}
done = set(state['done']); results = state['results']; errors = state['errors']
t0 = time.time()
def save():
    state['done'] = sorted(done); json.dump(state, open(ST, 'w'), ensure_ascii=False, indent=0)

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.add_init_script(path=os.path.join(HERE, 'mock_native.js'))
    pg.add_init_script('window.confirm = () => true; window.alert = m => { window.__alert = m }; window.prompt = () => "test";')
    pg.on('pageerror', lambda e: errors.append(('pageerror', str(e)[:300])))
    pg.on('console', lambda m: errors.append(('console', m.text[:300])) if m.type == 'error' else None)
    def helpers(): pg.evaluate(HELPERS, SEL)
    def load():
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2000)
        pg.click(f'#tabbar button:nth-child({TAB + 1})'); pg.wait_for_timeout(500); helpers()
    def click_key(key):
        c = pg.evaluate(CLICK, key)
        if not c or not c['ok']: return c
        pg.mouse.click(c['x'], c['y']); pg.wait_for_timeout(420); return c
    def replay(prefix):
        load()
        for k in prefix:
            c = click_key(k)
            if not c or not c['ok']: return False
        return True
    class Stop(Exception): pass
    def explore(prefix, depth):
        """prefix: keys clicked from the tab root to reach this state."""
        dirty = False
        items = pg.evaluate('() => __list()')
        for it in items:
            pid = '/'.join(prefix + [it['key']])
            if pid in done: continue
            if time.time() - t0 > BUDGET: raise Stop()
            if dirty:
                if not replay(prefix): done.add(pid); continue
                dirty = False
            sig0 = pg.evaluate('() => __sig()'); pg.evaluate('() => { window.__mut = 0 }'); n0 = len(errors)
            c = click_key(it['key'])
            rec = {'tab': TAB, 'path': prefix, 'key': it['key'], 'text': it['text'], 'w': it['w'], 'h': it['h'], 'tag': it['tag']}
            if not c or not c['ok']:
                rec['obscured'] = (c or {}).get('hit', 'gone'); results.append(rec); done.add(pid); dirty = True; continue
            sig1 = pg.evaluate('() => __sig()'); rec['mut'] = pg.evaluate('() => window.__mut'); rec['toast'] = pg.evaluate(TOAST)
            rec['errors'] = errors[n0:]; rec['nav'] = sig1 != sig0; rec['sig'] = sig1[:120]
            results.append(rec); done.add(pid)
            if rec['nav']:
                if depth > 0: explore(prefix + [it['key']], depth - 1)
                dirty = True
            elif rec['mut'] == 0 and not rec['toast']:
                pass
            # stay on the same state for the next sibling if nothing navigated
            if len(results) % 10 == 0: save()
    try:
        load(); explore([], DEPTH); state['finished'] = True
    except Stop:
        state['finished'] = False
    b.close()
srv.shutdown(); save()
bad = [r for r in results if r.get('errors')]; noop = [r for r in results if r.get('mut') == 0 and not r.get('toast') and not r.get('errors') and not r.get('obscured')]
obs = [r for r in results if r.get('obscured')]; small = [r for r in results if r['h'] < 40 or r['w'] < 40]
print(f"tab {TAB}: total clicked {len(results)}; errors {len(bad)}; no-op {len(noop)}; obscured {len(obs)}; small {len(small)}; finished={state.get('finished')}; {int(time.time()-t0)}s")
