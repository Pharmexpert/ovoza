# Ovoza ovozlari — RunPod (pullik GPU) ish navbati. Pod ichida ishga tushadi, tugagach podni o'zi o'chiradi (pul behuda ketmasin).
# Bosqichlar (tugallanganlari o'tkazib yuboriladi, qayta ishga tushirilsa davom etadi):
#   1) ayol nutqi: nav_ds3 (o'z matnlarimiz)  2) ayol shogirdi 24 kHz (f24_)  3) erkak nutqi: nav_dsm2, nav_dsm3  4) erkak shogirdi 24 kHz (m24_)
# Muhit: OVOZA_TOKEN (server train tokeni), RUNPOD_API_KEY va RUNPOD_POD_ID (o'zini o'chirish uchun), RP_TASKS (ixtiyoriy, vergul bilan: gen_f,train_f,gen_m,train_m)
import sys, os, json, time, subprocess, requests
TOK = os.environ['OVOZA_TOKEN']; SRV = 'https://ovoza.cloud/ovoza/api/train'; H = {'X-Train-Token': TOK}
W = os.environ.setdefault('OVOZA_WORK', '/workspace/ovoza'); os.makedirs(W, exist_ok=True); os.chdir(W)
T0 = time.time(); STEPS = int(os.environ.get('RP_STEPS', '100000'))
LOG = []
def log(*x):
    s = f'[{(time.time() - T0) / 60:6.1f} daq] ' + ' '.join(str(i) for i in x); print(s, flush=True); LOG.append(s + '\n'); put_log()
def put_log():
    try: requests.put(f'{SRV}/f/rp_log.txt', headers=H, data=''.join(LOG[-300:]).encode(), timeout=60)
    except Exception: pass
def get(n): return requests.get(f'{SRV}/f/{n}', headers=H, timeout=300)
def ls():
    d = requests.get(f'{SRV}/ls', headers=H, timeout=60).json(); d = d if isinstance(d, list) else d.get('files', []); return {x['name'] for x in d}
def gen_done(tag, texts):
    # tayyorlik: paketlardagi gaplar soni (meta) emas, paketlar soni ~ N/100; turli bo'linmalarda ham ishlashi uchun 97% chegara
    nt = len(json.loads(get(texts).content)); have = sum(1 for n in ls() if n.startswith(tag + '_s') and n.endswith('.tar'))
    return have >= int(0.97 * ((nt + 99) // 100))
def train_done(pfx):
    r = get(pfx + 'state.json'); return r.status_code == 200 and r.json().get('step', 0) >= STEPS
def run(cmd, env=None, name='rp_sub_log.txt'):
    import threading
    p = subprocess.Popen(cmd, env=env or os.environ.copy(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); tail = []
    def pusher():  # jim bosqichlarda ham (yuklab olish, manifest) holat ko'rinsin: har 3 daqiqada
        while p.poll() is None:
            time.sleep(180)
            try: requests.put(f'{SRV}/f/{name}', headers=H, data=(''.join(tail[-200:]) + f'[jonli {(time.time() - T0) / 60:.0f} daq]\n').encode(), timeout=60)
            except Exception: pass
    threading.Thread(target=pusher, daemon=True).start()
    for line in p.stdout:
        print(line, end='', flush=True); tail.append(line); del tail[:-200]
    p.wait(); tail.append(f'TUGADI kod {p.returncode}\n')
    try: requests.put(f'{SRV}/f/{name}', headers=H, data=''.join(tail).encode(), timeout=60)
    except Exception: pass
    return p.returncode
def terminate():
    pid, key = os.environ.get('RUNPOD_POD_ID'), os.environ.get('RUNPOD_API_KEY')
    log('pod o\'chirilmoqda', pid)
    if pid and key:
        for _ in range(3):
            try:
                r = requests.delete(f'https://rest.runpod.io/v1/pods/{pid}', headers={'Authorization': f'Bearer {key}'}, timeout=60)
                log('delete', r.status_code); break
            except Exception as e: log('delete xato', e); time.sleep(20)

def fetch():
    for f in ('gen_nav.py', 'nav_run.py'): open(f'{W}/{f}', 'wb').write(get(f).content)
fetch()
subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv'], check=False)
FEM = 'nav_ds,nav_ds2,nav_ds3'; MALE = 'nav_dsm,nav_dsm2,nav_dsm3'
PLAN = {
    'gen_f': [('nav_ds3', 'nav_ref_lexuz.wav', 'nav_texts3.json'), ('nav_ds2', 'nav_ref_lexuz.wav', 'nav_texts2.json')],  # ds2 ni Kaggle tugatyapti
    'train_f': ('f24_', FEM),
    'gen_m': [('nav_dsm2', 'nav_ref_seam180.wav', 'nav_texts2.json'), ('nav_dsm3', 'nav_ref_seam180.wav', 'nav_texts3.json')],
    'train_m': ('m24_', MALE),
}
def wait_cmd(mins=30):
    # xato bo'lsa podni darhol o'chirmaymiz (yuklangan ma'lumot saqlanadi): serverdagi rp_cmd.txt ni kutamiz — retry | stop
    log('XATO: buyruq kutilmoqda (rp_cmd.txt: retry|stop),', mins, 'daqiqa')
    t = time.time()
    while time.time() - t < mins * 60:
        time.sleep(30)
        try: r = get('rp_cmd.txt'); c = r.text.strip() if r.status_code == 200 else ''
        except Exception: c = ''
        if c in ('retry', 'stop'):
            try: requests.put(f'{SRV}/f/rp_cmd.txt', headers=H, data=b'-', timeout=60)
            except Exception: pass
            log('buyruq:', c); return c == 'retry'
    return False

def job():
    ok = True
    for step in os.environ.get('RP_TASKS', 'gen_f,train_f,gen_m,train_m').split(','):
        if step.startswith('gen'):
            for tag, ref, texts in PLAN[step]:
                if gen_done(tag, texts): log('tayyor:', tag); continue
                log('>>> nutq:', tag, ref, texts)
                env = dict(os.environ, NAV_TAG=tag, NAV_REF=ref, NAV_TEXTS=texts, NAV_HOURS='40', NAV_PER_GPU=os.environ.get('NAV_PER_GPU', '3'))
                run([sys.executable, '-u', f'{W}/gen_nav.py', TOK], env, 'rp_gen_log.txt')
                if not gen_done(tag, texts): log('nutq tugallanmadi:', tag); return False
        else:
            pfx, tags = PLAN[step]
            if train_done(pfx): log('tayyor:', pfx); continue
            log('>>> shogird 24 kHz:', pfx, tags, STEPS, 'qadam')
            rc = run([sys.executable, '-u', f'{W}/nav_run.py', '--token', TOK, '--tag', tags, '--pfx', pfx, '--sr', '24000',
                      '--steps', str(STEPS), '--bs', os.environ.get('RP_BS', '32'), '--save', '5000', '--minutes', '0'],
                     None, pfx + 'rp.txt')
            if not train_done(pfx): log('o\'qitish tugallanmadi:', pfx, 'kod', rc); return False
    return ok

try:
    while True:
        try: ok = job()
        except Exception as e: log('RP_JOB xato:', repr(e)); ok = False
        if ok or not wait_cmd(): break
        fetch()
    log('RP_JOB_END', 'OK' if ok else 'XATO', round((time.time() - T0) / 3600, 2), 'soat')
finally:
    if os.environ.get('RP_KEEP') != '1': terminate()
