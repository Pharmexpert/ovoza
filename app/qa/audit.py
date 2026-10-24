"""Button audit: open every bottom tab, click every visible control, record JS errors and no-op clicks.
Usage: python3 audit.py <tabIndex 0-4> [out.json]"""
import sys, json, threading, http.server, socketserver, os, time
from playwright.sync_api import sync_playwright
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); PORT = 8766 + int(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ASSETS, **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
TAB = int(sys.argv[1]); OUT = sys.argv[2] if len(sys.argv) > 2 else f'/home/claude/qa/audit_{TAB}.json'
MOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mock_native.js')

SEL = 'button, [role=button], a, [onclick], .card, .tile, .chip, .row, label, summary, input[type=checkbox], select, [tabindex]'
LIST_JS = '''(sel) => {
  const seen = new Set(); const out = [];
  const disp = e => { const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return false;
    if (e.checkVisibility && !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false; return true; };
  const keyOf = e => { const path = []; let n = e; while (n && n !== document.body && path.length < 4) { path.unshift(n.tagName.toLowerCase() + (n.id ? '#' + n.id : '') + (n.className && typeof n.className === 'string' ? '.' + n.className.trim().split(/\\s+/).slice(0, 2).join('.') : '')); n = n.parentElement; }
    return path.join('>') + '|' + (e.textContent || '').trim().slice(0, 30); };
  window.__keyOf = keyOf; window.__disp = disp;
  for (const e of document.querySelectorAll(sel)) {
    if (!disp(e) || e.disabled) continue;
    if (e.closest('#tabbar')) continue;
    if ([...e.querySelectorAll(sel)].some(disp)) continue;
    const key = keyOf(e); if (seen.has(key)) continue;
    const r = e.getBoundingClientRect();
    if (r.bottom > 0 && r.top < innerHeight) { const cx = Math.min(innerWidth - 1, Math.max(0, r.x + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.y + r.height / 2));
      const h = document.elementFromPoint(cx, cy); if (!(h && (h === e || e.contains(h) || h.contains(e)))) continue; }
    seen.add(key);
    out.push({ key, text: (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height), tag: e.tagName.toLowerCase() });
  }
  return out; }'''
CLICK_JS = '''([sel, key]) => {
  const e = [...document.querySelectorAll(sel)].find(x => window.__disp(x) && window.__keyOf(x) === key); if (!e) return null;
  e.scrollIntoView({ block: 'center', inline: 'center' });
  const r = e.getBoundingClientRect(); const cx = Math.min(innerWidth - 1, Math.max(0, r.x + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.y + r.height / 2));
  const h = document.elementFromPoint(cx, cy); const ok = !!h && (h === e || e.contains(h) || h.contains(e));
  return { x: cx, y: cy, ok, hit: h ? h.tagName + (h.id ? '#' + h.id : '') : '' }; }'''
OBS_JS = '''() => { window.__mut = 0; window.__toast = ''; if (window.__mo) window.__mo.disconnect();
  window.__mo = new MutationObserver(ms => { window.__mut += ms.length; }); window.__mo.observe(document.body, { subtree: true, childList: true, attributes: true, characterData: true }); }'''
STATE_JS = '''() => ({ mut: window.__mut, url: location.hash, title: document.title,
  open: [...document.querySelectorAll('.modal.on, .sheet.on, .modal:not([hidden]), .sheet:not([hidden]), [data-screen].on, section.on')].map(e => e.id || e.className).slice(0, 5),
  tab: [...document.querySelectorAll('#tabbar button')].findIndex(b => b.getAttribute('aria-current') === 'page') })'''

results = []; errors = []
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.add_init_script(path=MOCK)
    pg.add_init_script('window.confirm = () => true; window.alert = m => { window.__alert = m }; window.prompt = () => "test";')
    pg.on('pageerror', lambda e: errors.append(('pageerror', str(e)[:300])))
    pg.on('console', lambda m: errors.append(('console', m.text[:300])) if m.type == 'error' else None)
    def load():
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(2200)
        pg.click(f'#tabbar button:nth-child({TAB + 1})'); pg.wait_for_timeout(600)
    load()
    done = set(); rounds = 0; tries = {}
    stack = [None]  # None = root of the tab; otherwise the key that opened a sub-state
    while rounds < 700:
        rounds += 1
        items = pg.evaluate(LIST_JS, SEL)
        todo = [it for it in items if it['key'] not in done]
        if not todo: break
        it = todo[0]; done.add(it['key'])
        nerr = len(errors)
        pg.evaluate(OBS_JS)
        before = pg.evaluate(STATE_JS)
        obscured = ''
        try:
            c = pg.evaluate(CLICK_JS, [SEL, it['key']])
            if c and c['ok']:
                pg.mouse.click(c['x'], c['y']); pg.wait_for_timeout(450)
            else:
                obscured = (c or {}).get('hit', 'gone')
                tries[it['key']] = tries.get(it['key'], 0) + 1
                if tries[it['key']] < 3:
                    done.discard(it['key']); load(); continue
        except Exception as e:
            errors.append(('clickfail', str(e)[:200]))
        after = pg.evaluate(STATE_JS)
        toast = pg.evaluate('''() => { const t = document.querySelector('#toast, .toast'); return t && t.offsetParent !== null ? t.textContent.trim().slice(0, 60) : '' }''')
        newerr = errors[nerr:]
        results.append({'tab': TAB, 'key': it['key'], 'text': it['text'], 'w': it['w'], 'h': it['h'], 'mut': after['mut'], 'toast': toast, 'errors': newerr,
                        'opened': after['open'] != before['open'], 'obscured': obscured, 'tabchange': after['tab'] != before['tab'], 'hash': after['url']})
        # go back to the tab root if something navigated; sub-states get explored because new controls become visible
        if after['tab'] != before['tab'] or after['tab'] == -1:
            # may have navigated into a full screen; let it be explored (its buttons are now visible); but cap depth
            pass
        # every 12 clicks, or if the page looks stuck (no tabbar), reload to the tab root
        if rounds % 12 == 0 or pg.evaluate('() => !document.querySelector("#tabbar button")'):
            load()
    b.close()
srv.shutdown()
json.dump({'results': results, 'errors': errors}, open(OUT, 'w'), ensure_ascii=False, indent=1)
bad = [r for r in results if r['errors']]
noop = [r for r in results if r['mut'] == 0 and not r['toast'] and not r['errors'] and not r['obscured']]
obs = [r for r in results if r['obscured']]
small = [r for r in results if r['h'] < 40 or r['w'] < 40]
print(f'tab {TAB}: clicked {len(results)}; with errors {len(bad)}; no-op {len(noop)}; obscured {len(obs)}; small(<40px) {len(small)}; rounds {rounds}')
for r in obs[:10]: print('  OBSC', r['text'], '|', r['key'][-60:], '| by', r['obscured'])
for r in bad[:15]: print('  ERR', r['text'], '|', r['key'][-60:], '|', r['errors'][0][1][:120])
for r in noop[:25]: print('  NOOP', r['text'], '|', r['key'][-70:])
