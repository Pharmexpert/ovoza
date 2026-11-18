"""Ovoza ayol ovozi (Navoiy TTS nutqi, referens lex.uz) — uz_base dan fine-tune. Kaggle/Colab GPU ishga tushirgichi.
Avvalgi tavsif: Uzilsa qayta ishga tushiring: oxirgi yuklangan holatdan davom etadi.
1) serverdan kod (b_code.tgz), lex.uz yozuvlari (p_data.tgz), USC tahlili; 2) USC ni Hugging Face dan yuklaydi; 3) manifest;
4) train_base.py; har saqlashda holat (state_last.pt) va baholash serverga yuklanadi (fon oqimida, oʻqitish toʻxtamaydi).
Foydalanish: python b_run.py --token ... [--steps 200000 --bs 32 --minutes 0]"""
import os, sys, io, glob, json, time, argparse, subprocess, tarfile, threading, queue, requests

ap = argparse.ArgumentParser()
ap.add_argument('--token', required=True); ap.add_argument('--server', default='https://ovoza.cloud/ovoza/api/train')
ap.add_argument('--sr', type=int, default=16000); ap.add_argument('--steps', type=int, default=20000); ap.add_argument('--tag', default='nav_ds'); ap.add_argument('--pfx', default='n_'); ap.add_argument('--bs', type=int, default=16); ap.add_argument('--minutes', type=float, default=650)
ap.add_argument('--work', default=os.path.join(os.environ['OVOZA_WORK'], 'n') if os.environ.get('OVOZA_WORK') else ('/content/n' if os.path.isdir('/content') else '/kaggle/working/n')); ap.add_argument('--minu', type=float, default=2.4); ap.add_argument('--save', type=int, default=2000)
a = ap.parse_args(); a.work = a.work + a.pfx.rstrip('_') if a.work.endswith('/n') else a.work; H = {'X-Train-Token': a.token}; W = a.work; os.makedirs(W, exist_ok=True); os.chdir(W)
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
    for fn in ('train_base.py',):
        if os.path.exists(fn): os.remove(fn)
        get('n_' + fn, os.path.join(W, fn))
ma = os.path.join(W, 'finetune-hf-vits/monotonic_align')
if not glob.glob(ma + '/monotonic_align/core*.so'):
    os.makedirs(ma + '/monotonic_align', exist_ok=True)
    subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'cython', 'numpy'], check=False)  # RunPod obrazida Cython yo'q
    _b = subprocess.run([sys.executable, 'setup.py', 'build_ext', '--inplace'], cwd=ma, capture_output=True, text=True)
    if _b.returncode: log('monotonic_align build xato:', (_b.stdout + _b.stderr)[-1500:]); raise SystemExit(1)
    for so in glob.glob(ma + '/core*.so') + glob.glob(ma + '/build/**/core*.so', recursive=True):
        if not glob.glob(ma + '/monotonic_align/core*.so'): os.replace(so, os.path.join(ma, 'monotonic_align', os.path.basename(so)))
log('kod tayyor; monotonic_align:', bool(glob.glob(ma + '/monotonic_align/core*.so')))
# GPU tekshiruvi: Kaggle'ning yangi obrazida torch T4 (sm_75) ni qo'llamasligi mumkin — unda CPU da 12x sekin ketadi
_chk = "import torch;print(torch.__version__, torch.version.cuda, torch.cuda.is_available());x=torch.ones(4,device='cuda');print('OK', float((x*2).sum()), torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))"
_r = subprocess.run([sys.executable, '-c', _chk], capture_output=True, text=True); log('GPU:', (_r.stdout + _r.stderr)[-600:])
_old = False
try: _old = tuple(int(x) for x in _r.stdout.split()[0].split('+')[0].split('.')[:2]) < (2, 6)
except Exception: pass
if _old: log('torch < 2.6 — transformers 5 uni talab qiladi')
if (_old or 'OK' not in _r.stdout) and subprocess.run('nvidia-smi', shell=True, capture_output=True).returncode == 0:
    log('torch GPU ni ko\'rmayapti — cu124 torch 2.6.0 o\'rnatilmoqda')
    subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'torch==2.6.0', 'torchaudio==2.6.0', '--index-url', 'https://download.pytorch.org/whl/cu124'], check=False)
    _r = subprocess.run([sys.executable, '-c', _chk], capture_output=True, text=True); log('GPU (qayta):', (_r.stdout + _r.stderr)[-600:])
# torch yangilangach eski torchvision buziladi (torchvision::nms) — VITS ga kerak emas, olib tashlaymiz
if subprocess.run([sys.executable, '-c', 'import torchvision'], capture_output=True).returncode != 0:
    subprocess.run([sys.executable, '-m', 'pip', '-q', 'uninstall', '-y', 'torchvision'], check=False); log('torchvision olib tashlandi (mos emas)')
# o'qitish bog'liqliklari (faqat o'qitish podida gen_nav ishlamaydi — transformers ham shu yerda o'rnatiladi)
for mod, pk in (('pystoi', 'pystoi'), ('soundfile', 'soundfile'), ('librosa', 'librosa'), ('transformers', 'transformers>=4.46'),
                ('accelerate', 'accelerate'), ('matplotlib', 'matplotlib'), ('scipy', 'scipy'), ('sentencepiece', 'sentencepiece')):
    try: __import__(mod)
    except ImportError:
        for _ in range(3):
            if subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', '--retries', '10', '--timeout', '60', pk]).returncode == 0: break
        log('o\'rnatildi:', pk)

# ---------- 2. maʼlumot: Navoiy TTS nutqi (nav_ds_*.tar) → 16 kHz, manifest ----------
import re, json as _j
def _ls():
    r = requests.get(f'{a.server}/ls', headers=H, timeout=60).json(); return r if isinstance(r, list) else r.get('files', [])
if not os.path.exists('manifest.jsonl'):
    import soundfile as sf, numpy as np, librosa
    sys.path.insert(0, W)
    from transformers import VitsTokenizer
    tok = VitsTokenizer.from_pretrained(os.path.join(W, 'config')); VOC = set(tok.get_vocab())
    def ptext(t):
        t = t.lower().replace('…', '.')
        t = re.sub(r'\s*[,;:()«»"“”–—]+\s*', ' – ', t.strip())
        end = re.search(r'([.!?])[\s.!?–]*$', t); mark = {'?': ' 0', '!': ' 1'}.get(end.group(1), '') if end else ''
        t = re.sub(r'[.!?]+[\s–]*$', '', t)
        t = re.sub(r'\s*\?+\s+', ' 0 — ', t); t = re.sub(r'\s*!+\s+', ' 1 — ', t)
        t = re.sub(r'\s*[.!?]+\s+', ' — ', t)
        return re.sub(r'(\s*–\s*)+', ' – ', t).strip(' –') + mark
    def ids_of(cyr):
        t = ptext(cyr)
        if any(c not in VOC for c in t): return None
        return tok(t, return_attention_mask=False)['input_ids']
    D = os.path.join(W, 'nav'); os.makedirs(D, exist_ok=True); rows = []; drop = 0
    tars = sorted(x['name'] for x in _ls() if any(x['name'].startswith(t + '_s') for t in a.tag.split(',')) and x['name'].endswith('.tar'))  # bir nechta to'plam: nav_ds,nav_ds2
    log('Navoiy toʻplamlari:', len(tars))
    for ti, tn in enumerate(tars):
        if ti % 10 == 0: log(f'toʻplam {ti}/{len(tars)}', len(rows) if 'rows' in dir() else '')
        p = get(tn); tf = tarfile.open(p); meta = {}
        for m in tf.getmembers():
            if m.name == 'meta.jsonl':
                for l in tf.extractfile(m).read().decode().splitlines(): x = _j.loads(l); meta[x['id']] = x
        for m in tf.getmembers():
            if not m.name.endswith('.wav'): continue
            k = m.name[:-4]; x = meta.get(k)
            if not x: continue
            w, sr = sf.read(io.BytesIO(tf.extractfile(m).read()), dtype='float32')
            if sr != a.sr: w = librosa.resample(w, orig_sr=sr, target_sr=a.sr)
            # boshidagi/oxiridagi jimlikni qisqartirish
            idx = np.where(np.abs(w) > 0.01 * max(1e-4, np.abs(w).max()))[0]
            if len(idx): w = w[max(0, idx[0] - 1600):idx[-1] + 2400]
            ids = ids_of(x['train'])
            if ids is None or len(w) < a.sr: drop += 1; continue
            fp = os.path.join(D, k + '.wav'); sf.write(fp, w, a.sr, subtype='PCM_16')
            rows.append({'p': fp, 'ids': ids, 'spk': 0, 'n': len(w), 'src': 'lex'})
        tf.close(); os.remove(p)
    with open('manifest.jsonl', 'w') as o:
        for r in rows: o.write(_j.dumps(r) + '\n')
    log('manifest', len(rows), 'gap,', round(sum(r['n'] for r in rows) / a.sr / 3600, 2), 'soat; tashlandi', drop)
get('b_held.json', os.path.join(W, 'held.json'))
init = os.path.join(W, 'init.pt')
if not os.path.exists(init): get_parts('b_last.pt', init)

# ---------- 3. davom etish nuqtasi ----------
st = {}
try: st = requests.get(f'{a.server}/f/{a.pfx}state.json', headers=H, timeout=30).json()
except Exception: pass
done = int(st.get('step', 0)) if isinstance(st, dict) else 0
os.makedirs('run', exist_ok=True); resume = ''
if done:
    resume = os.path.join(W, 'run/state_last.pt')
    if not os.path.exists(resume) or json.load(open('run/info.json')).get('step', 0) < done:
        get_parts(a.pfx + 'last.pt', resume + '.dl'); os.replace(resume + '.dl', resume)
log('boshlanish qadami:', done)

# ---------- 4. oʻqitish + fon yuklash ----------
Q = queue.Queue()


def uploader():
    while True:
        step = Q.get()
        if step is None: break
        t = time.time()
        if put_parts(a.pfx + 'last.pt', 'run/state_last.pt'):
            ok = put(a.pfx + 'eval.jsonl', 'run/eval.jsonl') if os.path.exists('run/eval.jsonl') else True
            open('st.json', 'w').write(json.dumps({'step': step, 't': int(time.time())})); put(a.pfx + 'state.json', 'st.json')
            log('YUKLANDI', step, f'{time.time() - t:.0f}s')
        if step and step % 8000 == 0:  # bosqich nusxasi: faqat generator (eksport/solishtirish uchun)
            import torch
            s = torch.load('run/state_last.pt', map_location='cpu'); torch.save({'G': s['G'], 'step': s['step'], 'nspk': s['nspk']}, f'run/g{step}.pt'); del s
            put_parts(f'{a.pfx}g{step}.pt', f'run/g{step}.pt'); os.remove(f'run/g{step}.pt'); log('bosqich nusxasi', step)


up = threading.Thread(target=uploader, daemon=True); up.start()
_ng = int(subprocess.run([sys.executable, '-c', 'import torch;print(torch.cuda.device_count())'], capture_output=True, text=True).stdout.strip() or 0)
_launch = [sys.executable, '-u', '-m', 'torch.distributed.run', '--nproc_per_node', str(_ng)] if _ng >= 2 else [sys.executable, '-u']
log('GPU soni', _ng, '— DDP' if _ng >= 2 else '')
cmd = _launch + ['train_base.py', '--manifest', 'manifest.jsonl', '--out', 'run', '--steps', str(a.steps), '--bs', str(a.bs),
       '--save_every', str(a.save), '--eval_every', str(a.save * 2), '--held', 'held.json', '--lr', '1e-4', '--max_sec', '14', '--sr', str(a.sr), '--workers', str(max(1, min(8, (os.cpu_count() or 4) // max(1, _ng))))]
cmd += ['--resume', resume] if resume else ['--init', init]
if a.minutes: cmd += ['--stop_after_min', str(a.minutes)]
pr = subprocess.Popen(cmd, cwd=W, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
tail = []
for line in pr.stdout:
    if 'Warning' in line or 'warn(' in line or 'WeightNorm' in line: continue
    print(line.rstrip(), flush=True); tail = (tail + [line])[-200:]
    if len(tail) in (40, 120) or line.startswith('step '):
        if len(tail) in (40, 120) or int(line.split()[1]) % 1000 == 0: open('lg.txt', 'w').writelines(tail); put(a.pfx + 'log.txt', 'lg.txt')
    if line.startswith('saved'):
        Q.put(int(line.split()[1]))
        open('lg.txt', 'w').writelines(tail); put(a.pfx + 'log.txt', 'lg.txt')
pr.wait(); Q.put(None); up.join(); log('TUGADI, kod', pr.returncode)
# oxirgi jurnal har doim serverga (xato boʻlsa ham — sababini koʻrish uchun)
open('lg.txt', 'w').writelines(tail + [f'TUGADI kod {pr.returncode}\n']); put(a.pfx + 'log.txt', 'lg.txt')
