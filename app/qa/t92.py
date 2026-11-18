"""11.8 · Birinchi ishga tushish ≤ 60 s: har bir ilovada yangi foydalanuvchi onboardingdan asosiy ekrangacha
eng qisqa yoʻl bilan oʻtadi (hisob — «Keyinroq», tanishtiruv — darhol «Boshlash»). Bosishlar sanaladi va
taxminiy vaqt = bosishlar × 3 s (oʻqish va qaror) + ekran vaqti. Nishon: ≤ 60 s, Reader/Diary ≤ 4 bosish.
Ishga tushirish: python3 qa/t92.py"""
import os, time, subprocess, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ASSETS = os.path.join(ROOT, 'assets')
PORT = int(os.environ.get('QA_PORT', '8892'))


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s, path): return os.path.join(ASSETS, path.split('?')[0].lstrip('/'))
    def log_message(s, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []


def ok(c, m):
    print(('  ✓ ' if c else '  ✗ ') + m)
    if not c: fails.append(m)


INIT = "localStorage.setItem('onbForce','1');"
rows = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        errs = []
        for prod in ('reader', 'diary', 'english', 'ovoza'):
            out = os.path.join(ASSETS, f'_t92_{prod}.html')
            env = dict(os.environ, OUT_HTML=out)
            if prod != 'ovoza': env['PRODUCT'] = prod
            subprocess.run(['python3', os.path.join(ROOT, 'ext', 'build.py')], env=env, capture_output=True, text=True)
            ctx = b.new_context(viewport={'width': 360, 'height': 760}, is_mobile=True, has_touch=True)
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script(path=os.path.join(HERE, 'mock_native.js')); pg.add_init_script(path=os.path.join(HERE, 'mock_lib.js'))
            pg.add_init_script(INIT)
            t0 = time.time()
            pg.goto(f'http://127.0.0.1:{PORT}/_t92_{prod}.html'); pg.wait_for_timeout(1500)
            taps, steps = 0, []

            def tap(sel):
                global taps
                pg.click(sel); pg.wait_for_timeout(250)

            n = 0
            for _ in range(14):
                st = pg.evaluate("(()=>{const s=window.__o50&&__o50.state();return s?{step:s.step,view:s.view}:null})()")
                if not st or not pg.is_visible('#onb'):
                    break
                steps.append(st['step'])
                if pg.is_visible('#gate') and pg.is_visible('#gtLater'):
                    pg.click('#gtLater'); n += 1
                elif st['step'] == 'purpose':
                    pg.click('#onbPu .onbOpt:first-child'); pg.click('#onbNext'); n += 2
                elif st['step'] == 'level':
                    pg.click('#onbLm'); pg.wait_for_timeout(150); pg.click('#onbLv [data-v="B1"]'); n += 2
                    if pg.is_visible('#onbNext'):
                        pg.click('#onbNext'); n += 1
                elif st['step'] == 'done':
                    pg.click('#onbFin'); n += 1
                else:
                    pg.click('#onbNext'); n += 1
                pg.wait_for_timeout(300)
            wall = time.time() - t0
            est = n * 3 + wall
            done = not pg.is_visible('#onb')
            rows.append((prod, n, round(est), ' → '.join(dict.fromkeys(steps))))
            lim = 4 if prod in ('reader', 'diary') else 12
            ok(done and est <= 60 and n <= lim, f'{prod}: {n} bosish, ~{round(est)} s ({" → ".join(dict.fromkeys(steps))})')
            ctx.close()
            try: os.remove(out)
            except Exception: pass
        ok(not errs, f'JS xatosi yoʻq ({errs[:2]})')
        b.close()
except Exception as e:
    ok(False, f'sinov bajarilmadi: {e}')
finally:
    srv.shutdown()

print('t92:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik' % len(fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
