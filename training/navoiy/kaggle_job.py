# Ovoza ovozlari — Kaggle/Colab ish navbati. Har ishga tushirishda tugallanmagan bosqichdan davom etadi:
# 1) ayol nutqi (Navoiy + lex.uz)  2) ayol ovozini o'qitish  3) erkak nutqi (Navoiy + Seamless 180; odatda alohida notebook25 da parallel)  4) erkak ovozini o'qitish
import sys, os, json, time, subprocess, requests
TOK = sys.argv[1]; SRV = 'https://ovoza.cloud/ovoza/api/train'; H = {'X-Train-Token': TOK}
W = '/content' if os.path.isdir('/content') else '/kaggle/working'; T0 = time.time(); BUDGET = float(os.environ.get('JOB_HOURS', '11.4')) * 3600
def get(n): return requests.get(f'{SRV}/f/{n}', headers=H, timeout=120)
def ls():
    d = requests.get(f'{SRV}/ls', headers=H, timeout=60).json(); d = d if isinstance(d, list) else d.get('files', []); return {x['name'] for x in d}
NTS = {}
def nt(f):
    if f not in NTS: NTS[f] = len(json.loads(get(f).content))
    return NTS[f]
def gen_done(tag, texts='nav_texts.json'):
    NT = nt(texts); per = [(NT - s + 1) // 2 for s in (0, 1)]; need = sum((p + 99) // 100 for p in per)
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
def run_logged(cmd, env, name):
    # chiqishni Kaggle jurnaliga ham, serverga ({name}, har 5 daqiqada) ham yozadi — sahifa qotsa ham holat ko'rinadi
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); tail = []; last = 0
    def up():
        try: requests.put(f'{SRV}/f/{name}', headers=H, data=''.join(tail).encode(), timeout=60)
        except Exception: pass
    for line in p.stdout:
        print(line, end='', flush=True); tail = (tail + [line])[-150:]
        if time.time() - last > 300: last = time.time(); up()
    p.wait(); tail.append(f'TUGADI kod {p.returncode}\n'); up(); return p.returncode
for f in ('gen_nav.py', 'nav_run.py'): open(f'{W}/{f}', 'wb').write(get(f).content)
# 25.10: o'qituvchi-shogird — avval ma'lumotni ko'paytirish (asl tasdiqlangan referenslar bilan), shogird o'qitish keyin alohida
TASKS = [('gen', 'nav_ds2', 'nav_ref_lexuz.wav', 'nav_texts2.json'), ('gen', 'nav_ds3', 'nav_ref_lexuz.wav', 'nav_texts3.json'),
         ('gen', 'nav_dsm2', 'nav_ref_seam180.wav', 'nav_texts2.json'), ('gen', 'nav_dsm3', 'nav_ref_seam180.wav', 'nav_texts3.json')]
for kind, tag, x, *rest in TASKS:
    texts = rest[0] if rest else 'nav_texts.json'
    if left_h() < 0.7: print('vaqt tugadi', flush=True); break
    if kind == 'gen':
        if gen_done(tag, texts): print('tayyor:', tag, flush=True); continue
        env = dict(os.environ, NAV_TAG=tag, NAV_REF=x, NAV_TEXTS=texts, NAV_HOURS=str(max(0.5, left_h() - 0.3)))
        print('>>> nutq:', tag, x, flush=True); run_logged([sys.executable, '-u', f'{W}/gen_nav.py', TOK], env, 'gen_log.txt')
        if not gen_done(tag, texts): break
    else:
        if train_done(x, 20000): print('tayyor:', x, flush=True); continue
        if claimed(x): print('band (boshqa notebook oʻqitmoqda):', x, flush=True); continue
        claim(x); stop = threading.Event(); threading.Thread(target=heartbeat, args=(x, stop), daemon=True).start()
        print('>>> oʻqitish:', tag, x, flush=True)
        subprocess.run([sys.executable, '-u', f'{W}/nav_run.py', '--token', TOK, '--tag', tag, '--pfx', x, '--minutes', str(max(20, int(left_h() * 60 - 40)))])
        stop.set(); claim(x, 0)
        if not train_done(x, 20000): break
print('JOB_END', round((time.time() - T0) / 3600, 2), 'soat', flush=True)
