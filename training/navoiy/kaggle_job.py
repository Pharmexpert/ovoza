# Ovoza ovozlari — Kaggle/Colab ish navbati. Har ishga tushirishda tugallanmagan bosqichdan davom etadi:
# 1) ayol nutqi (Navoiy + lex.uz)  2) ayol ovozini o'qitish  3) erkak nutqi (Navoiy + Seamless 180; odatda alohida notebook25 da parallel)  4) erkak ovozini o'qitish
import sys, os, json, time, subprocess, requests
TOK = sys.argv[1]; SRV = 'https://ovoza.cloud/ovoza/api/train'; H = {'X-Train-Token': TOK}
W = '/content' if os.path.isdir('/content') else '/kaggle/working'; T0 = time.time(); BUDGET = float(os.environ.get('JOB_HOURS', '11.4')) * 3600
def get(n): return requests.get(f'{SRV}/f/{n}', headers=H, timeout=120)
def ls():
    d = requests.get(f'{SRV}/ls', headers=H, timeout=60).json(); d = d if isinstance(d, list) else d.get('files', []); return {x['name'] for x in d}
NT = len(json.loads(get('nav_texts.json').content))
def gen_done(tag):
    per = [(NT - s + 1) // 2 for s in (0, 1)]; need = sum((p + 99) // 100 for p in per)
    return sum(1 for n in ls() if n.startswith(tag + '_s') and n.endswith('.tar')) >= need
def train_done(pfx, steps):
    r = get(pfx + 'state.json'); return r.status_code == 200 and r.json().get('step', 0) >= steps
def left_h(): return (BUDGET - (time.time() - T0)) / 3600
# Bir nechta notebook parallel ishlaganda bitta vazifani ikki marta olmaslik: {pfx}claim.json {"until": epoch}
import threading
def claimed(pfx):
    r = get(pfx + 'claim.json')
    try: return r.status_code == 200 and r.json().get('until', 0) > time.time()
    except Exception: return False
def claim(pfx, sec=1800):
    try: requests.put(f'{SRV}/f/{pfx}claim.json', headers=H, data=json.dumps({'until': time.time() + sec}).encode(), timeout=60)
    except Exception as e: print('claim xato', e, flush=True)
def heartbeat(pfx, stop):
    while not stop.wait(600): claim(pfx)
for f in ('gen_nav.py', 'nav_run.py'): open(f'{W}/{f}', 'wb').write(get(f).content)
TASKS = [('gen', 'nav_ds', 'nav_ref_lexuz.wav'), ('train', 'nav_ds', 'n_'), ('gen', 'nav_dsm', 'nav_ref_seam180.wav'), ('train', 'nav_dsm', 'm_')]
for kind, tag, x in TASKS:
    if left_h() < 0.7: print('vaqt tugadi', flush=True); break
    if kind == 'gen':
        if gen_done(tag): print('tayyor:', tag, flush=True); continue
        env = dict(os.environ, NAV_TAG=tag, NAV_REF=x, NAV_HOURS=str(max(0.5, left_h() - 0.3)))
        print('>>> nutq:', tag, x, flush=True); subprocess.run([sys.executable, '-u', f'{W}/gen_nav.py', TOK], env=env)
        if not gen_done(tag): break
    else:
        if train_done(x, 40000): print('tayyor:', x, flush=True); continue
        if claimed(x): print('band (boshqa notebook oʻqitmoqda):', x, flush=True); continue
        claim(x); stop = threading.Event(); threading.Thread(target=heartbeat, args=(x, stop), daemon=True).start()
        print('>>> oʻqitish:', tag, x, flush=True)
        subprocess.run([sys.executable, '-u', f'{W}/nav_run.py', '--token', TOK, '--tag', tag, '--pfx', x, '--minutes', str(max(20, int(left_h() * 60 - 40)))])
        stop.set(); claim(x, 0)
        if not train_done(x, 40000): break
print('JOB_END', round((time.time() - T0) / 3600, 2), 'soat', flush=True)
