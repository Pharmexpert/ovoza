"""Ovoza bazaviy TTS (noldan, MMS siz) — Colab GPU ishga tushirgichi. Uzilsa qayta ishga tushiring: oxirgi yuklangan holatdan davom etadi.
1) serverdan kod (b_code.tgz), lex.uz yozuvlari (p_data.tgz), USC tahlili; 2) USC ni Hugging Face dan yuklaydi; 3) manifest;
4) train_base.py; har saqlashda holat (state_last.pt) va baholash serverga yuklanadi (fon oqimida, oʻqitish toʻxtamaydi).
Foydalanish: python b_run.py --token ... [--steps 200000 --bs 32 --minutes 0]"""
import os, sys, glob, json, time, argparse, subprocess, tarfile, threading, queue, requests

ap = argparse.ArgumentParser()
ap.add_argument('--token', required=True); ap.add_argument('--server', default='https://ovoza.cloud/ovoza/api/train')
ap.add_argument('--steps', type=int, default=200000); ap.add_argument('--bs', type=int, default=32); ap.add_argument('--minutes', type=float, default=0)
ap.add_argument('--work', default='/content/b'); ap.add_argument('--minu', type=float, default=2.4); ap.add_argument('--save', type=int, default=4000)
a = ap.parse_args(); H = {'X-Train-Token': a.token}; W = a.work; os.makedirs(W, exist_ok=True); os.chdir(W)
T0 = time.time()


def log(*x): print(f'[{time.time() - T0:6.0f}s]', *x, flush=True)


def get(name, dst=None, need=True):
    dst = dst or os.path.join(W, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 0: return dst
    for k in range(5):
        try:
            r = requests.get(f'{a.server}/f/{name}', headers=H, timeout=(30, 120), stream=True)
            if r.status_code != 200:
                if need and k < 4: time.sleep(10); continue
                if need: raise SystemExit(f'yuklab boʻlmadi: {name} HTTP {r.status_code}')
                return None
            with open(dst + '.part', 'wb') as o:
                for c in r.iter_content(1 << 20): o.write(c)
            os.replace(dst + '.part', dst); return dst
        except requests.RequestException as e:
            log('get xato', name, e); time.sleep(15)
    raise SystemExit(f'yuklab boʻlmadi: {name}')


def get_parts(name, out=None):
    n = int(open(get(name + '.parts')).read().strip()); out = out or os.path.join(W, name)
    os.remove(os.path.join(W, name + '.parts'))
    if not os.path.exists(out):
        with open(out + '.tmp', 'wb') as o:
            for i in range(n):
                t1 = time.time(); p = get(f'{name}.{i:03d}'); log(f'olindi {name}.{i:03d} ({i + 1}/{n}) {time.time() - t1:.0f}s')
                with open(p, 'rb') as f:
                    while True:
                        b = f.read(1 << 24)
                        if not b: break
                        o.write(b)
                os.remove(p)
        os.replace(out + '.tmp', out)
    return out


def put(name, path):
    for k in range(6):
        try:
            with open(path, 'rb') as f: r = requests.put(f'{a.server}/f/{name}', headers=H, data=f, timeout=1800)
            if r.status_code == 200: return True
            log('put', name, r.status_code, r.text[:200])
        except Exception as e: log('put xato', name, e)
        time.sleep(15 * (k + 1))
    return False


def put_parts(name, path, part=95 * 1024 * 1024):
    n = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(part)
            if not b: break
            tmp = f'{path}.up{n:03d}'; open(tmp, 'wb').write(b); ok = put(f'{name}.{n:03d}', tmp); os.remove(tmp)
            if not ok: return False
            n += 1
    pp = path + '.parts'; open(pp, 'w').write(str(n)); return put(name + '.parts', pp)


# ---------- 1. kod ----------
if True:  # kod har safar yangilanadi (kichik)
    f = get_parts('b_code.tgz'); tarfile.open(f).extractall(W); os.remove(f); open('code.ok', 'w').write('1')
ma = os.path.join(W, 'finetune-hf-vits/monotonic_align')
if not glob.glob(ma + '/monotonic_align/core*.so'):
    os.makedirs(ma + '/monotonic_align', exist_ok=True)
    subprocess.run([sys.executable, 'setup.py', 'build_ext', '--inplace'], cwd=ma, check=True, capture_output=True)
    for so in glob.glob(ma + '/core*.so') + glob.glob(ma + '/build/**/core*.so', recursive=True):
        if not glob.glob(ma + '/monotonic_align/core*.so'): os.replace(so, os.path.join(ma, 'monotonic_align', os.path.basename(so)))
log('kod tayyor; monotonic_align:', bool(glob.glob(ma + '/monotonic_align/core*.so')))
for pk in ('pystoi', 'soundfile', 'librosa'):
    try: __import__(pk)
    except ImportError: subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', pk])

# ---------- 2. maʼlumot: lex.uz va USC (parallel) ----------
def lex():
    if os.path.exists('lex.ok'): return
    f = get_parts('p_data.tgz'); tarfile.open(f).extractall(W); os.remove(f); open('lex.ok', 'w').write('1'); log('lex.uz tayyor')


def usc():
    U = os.path.join(W, 'usc'); os.makedirs(U, exist_ok=True)
    if os.path.exists(os.path.join(U, 'x.ok')): return
    tgz = os.path.join(U, 'ISSAI_USC.tar.gz')
    subprocess.run(['wget', '-q', '-c', '-O', tgz, 'https://huggingface.co/datasets/issai/Uzbek_Speech_Corpus/resolve/main/ISSAI_USC.tar.gz'], check=True)
    subprocess.run(['tar', 'xzf', tgz, '-C', U], check=True); os.remove(tgz); open(os.path.join(U, 'x.ok'), 'w').write('1'); log('USC tayyor')


th = [threading.Thread(target=f) for f in (lex, usc)]
[t.start() for t in th]; [t.join() for t in th]
get('usc_survey.json')
if not os.path.exists('manifest.jsonl'):
    subprocess.run([sys.executable, 'prep_base.py', '--usc', os.path.join(W, 'usc'), '--lex', os.path.join(W, 'data'), '--survey', 'usc_survey.json',
                    '--out', 'manifest.jsonl', '--minu', str(a.minu)], check=True)
    put('b_spk_map.json', 'spk_map.json'); put('b_held.json', 'held.json')

# ---------- 3. davom etish nuqtasi ----------
st = {}
try: st = requests.get(f'{a.server}/f/b_state.json', headers=H, timeout=30).json()
except Exception: pass
done = int(st.get('step', 0)) if isinstance(st, dict) else 0
os.makedirs('run', exist_ok=True); resume = ''
if done:
    resume = os.path.join(W, 'run/state_last.pt')
    if not os.path.exists(resume) or json.load(open('run/info.json')).get('step', 0) < done:
        get_parts('b_last.pt', resume + '.dl'); os.replace(resume + '.dl', resume)
log('boshlanish qadami:', done)

# ---------- 4. oʻqitish + fon yuklash ----------
Q = queue.Queue()


def uploader():
    while True:
        step = Q.get()
        if step is None: break
        t = time.time()
        if put_parts('b_last.pt', 'run/state_last.pt'):
            ok = put('b_eval.jsonl', 'run/eval.jsonl') if os.path.exists('run/eval.jsonl') else True
            open('b_state.json', 'w').write(json.dumps({'step': step, 't': int(time.time())})); put('b_state.json', 'b_state.json')
            log('YUKLANDI', step, f'{time.time() - t:.0f}s')
        if step and step % 20000 == 0:  # bosqich nusxasi: faqat generator (eksport/solishtirish uchun)
            import torch
            s = torch.load('run/state_last.pt', map_location='cpu'); torch.save({'G': s['G'], 'step': s['step'], 'nspk': s['nspk']}, f'run/g{step}.pt'); del s
            put_parts(f'b_g{step}.pt', f'run/g{step}.pt'); os.remove(f'run/g{step}.pt'); log('bosqich nusxasi', step)


up = threading.Thread(target=uploader, daemon=True); up.start()
cmd = [sys.executable, '-u', 'train_base.py', '--manifest', 'manifest.jsonl', '--out', 'run', '--steps', str(a.steps), '--bs', str(a.bs),
       '--save_every', str(a.save), '--eval_every', str(a.save * 2), '--held', 'held.json', '--workers', str(min(8, os.cpu_count() or 4))]
if resume: cmd += ['--resume', resume]
if a.minutes: cmd += ['--stop_after_min', str(a.minutes)]
pr = subprocess.Popen(cmd, cwd=W, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
tail = []
for line in pr.stdout:
    if 'Warning' in line or 'warn(' in line or 'WeightNorm' in line: continue
    print(line.rstrip(), flush=True); tail = (tail + [line])[-200:]
    if line.startswith('saved'):
        Q.put(int(line.split()[1]))
        open('b_log.txt', 'w').writelines(tail); put('b_log.txt', 'b_log.txt')
pr.wait(); Q.put(None); up.join(); log('TUGADI, kod', pr.returncode)
