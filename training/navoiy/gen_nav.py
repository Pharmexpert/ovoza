# Navoiy TTS (Aisha AI, Apache-2.0) bilan Ovoza ayol ovozi uchun o'quv nutqi yaratish (referens: lex.uz diktori, ruxsatli).
# Kaggle (2× T4) yoki Colab'da ishlaydi; har 100 gap tar bo'lib serverga yuklanadi; qayta ishga tushirilsa tayyor bo'laklar o'tkazib yuboriladi.
import sys, subprocess, os, io, json, time, tarfile, requests
TOK = sys.argv[1]; SRV = 'https://ovoza.cloud/ovoza/api/train'; H = {'X-Train-Token': TOK}
W = os.environ.get('OVOZA_WORK') or ('/content' if os.path.isdir('/content') else '/kaggle/working')
T0 = time.time(); LIMIT = float(os.environ.get('NAV_HOURS', '11.3')) * 3600
def sh(c):
    print('$', c[:160], flush=True); r = subprocess.run(c, shell=True, capture_output=True, text=True); print((r.stdout + r.stderr)[-1200:], flush=True); return r.returncode
def ls():
    try:
        d = requests.get(f'{SRV}/ls', headers=H, timeout=60).json(); d = d if isinstance(d, list) else d.get('files', [])
        return {x['name'] for x in d}
    except Exception: return set()

def setup():
    os.chdir(W)
    if not os.path.exists('CosyVoice/cosyvoice'):
        sh('git clone -q --recursive https://github.com/FunAudioLLM/CosyVoice.git && cd CosyVoice && git checkout -q 074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc && git submodule update -q --init --recursive')
        sh("grep -viE '^(torch|torchaudio|deepspeed|tensorrt|fastapi|fastapi-cli|gradio|grpcio|grpcio-tools|uvicorn|onnxruntime-gpu|openai-whisper|pyarrow|networkx|numpy|protobuf|transformers)' CosyVoice/requirements.txt | sed 's/==.*//' > req.txt")
        # mavjud torch/torchaudio versiyasini qotirish: bog'liqliklar torch ni yangilab torchaudio bilan nomuvofiqlik keltirmasin (RunPod obrazi)
        sh(sys.executable + " -c \"import torch,importlib.metadata as m;v=lambda p:m.version(p);open('cons.txt','w').write('torch=='+v('torch')+'\\n'+('torchaudio=='+v('torchaudio')+'\\n' if True else ''))\" || true")
        for _t in range(3):  # PyPI ulanishi uzilishi mumkin — qayta urinish
            if sh('pip -q --default-timeout=180 --retries 10 install -c cons.txt -r req.txt "transformers==4.51.3" onnxruntime openai-whisper pyarrow networkx protobuf') == 0: break
        sh('pip -q --default-timeout=180 install -U brotli zstandard')  # httpx dekoderi (HF yuklash) eski brotli bilan ishlamaydi
        if subprocess.run([sys.executable, '-c', 'import torchaudio'], capture_output=True).returncode != 0:
            tv = subprocess.run([sys.executable, '-c', 'import torch;print(torch.__version__.split("+")[0], (torch.version.cuda or "").replace(".", ""))'], capture_output=True, text=True).stdout.split()
            sh(f'pip -q install torchaudio=={tv[0]} --index-url https://download.pytorch.org/whl/cu{tv[1]}' if len(tv) > 1 and tv[1] else f'pip -q install torchaudio=={tv[0]}')
    # o'z-o'zini tuzatish: CosyVoice importida yetishmagan modullarni o'rnatish (obrazlar har xil — Kaggle/Colab/RunPod)
    if not os.path.exists('cons.txt'): open('cons.txt', 'w').write('')
    MAP = {'yaml': 'pyyaml', 'sklearn': 'scikit-learn', 'cv2': 'opencv-python-headless', 'google': 'protobuf', 'whisper': 'openai-whisper'}
    chk = f"import sys; sys.path[:0]=['{W}/CosyVoice','{W}/CosyVoice/third_party/Matcha-TTS']; from cosyvoice.cli.cosyvoice import CosyVoice2; import cosyvoice.dataset.processor, torchaudio"
    for _ in range(8):
        r = subprocess.run([sys.executable, '-c', chk], capture_output=True, text=True)
        if r.returncode == 0: print('CosyVoice import OK', flush=True); break
        import re as _re
        m = _re.findall(r"No module named '([^'.]+)", r.stderr)
        if not m: print('import xato:', r.stderr[-800:], flush=True); break
        mod = m[-1]; print('yetishmaydi:', mod, flush=True); sh(f'pip -q --default-timeout=180 --retries 10 install -c cons.txt {MAP.get(mod, mod)}')
    from huggingface_hub import snapshot_download, hf_hub_download
    base = snapshot_download('FunAudioLLM/CosyVoice2-0.5B', revision='eec1ae6c79877dbd9379285cf8789c9e0879293d')
    nav = snapshot_download('aisha-org/navoiy-tts')
    hf_hub_download('aisha-org/navoiy-tts', 'emotions_40h.json', force_download=True, local_dir=f'{W}/navemo')
    open(f'{W}/ref.wav', 'wb').write(requests.get(f"{SRV}/f/{os.environ.get('NAV_REF', 'nav_ref_lexuz.wav')}", headers=H, timeout=60).content)
    open(f'{W}/texts.json', 'wb').write(requests.get(f"{SRV}/f/{os.environ.get('NAV_TEXTS', 'nav_texts.json')}", headers=H, timeout=120).content)
    return base, nav

def worker(shard, nshard, base, nav):
    sys.path.insert(0, f'{W}/CosyVoice'); sys.path.insert(0, f'{W}/CosyVoice/third_party/Matcha-TTS'); sys.path.insert(0, nav)
    import torch, torchaudio, random, soundfile as sf
    from cosyvoice.cli.cosyvoice import CosyVoice2
    from uztts.normalize import normalize
    emo = {e['uz'].lower(): e for e in json.load(open(f'{W}/navemo/emotions_40h.json'))}
    instr = next((e['instruct'] for e in emo.values() if 'calm' in e['tag'].lower()), 'Speak in a calm, steady, neutral voice with even pacing and relaxed intonation.') + '<|endofprompt|>'
    m = CosyVoice2(base, load_jit=False, load_trt=False, fp16=True)
    st = torch.load(f'{nav}/emotion_600h_joint.pt', map_location='cpu', weights_only=True)
    for k in ('state_dict', 'model', 'llm'):
        if isinstance(st, dict) and isinstance(st.get(k), dict): st = st[k]
    m.model.llm.load_state_dict(st, strict=False); m.model.llm.eval()
    items = json.load(open(f'{W}/texts.json'))[shard::nshard]
    done = ls(); B = 100
    for b in range(0, len(items), B):
        name = f"{os.environ.get('NAV_TAG', 'nav_ds')}_s{shard}_{b // B:04d}.tar"
        if name in done: continue
        if time.time() - T0 > LIMIT: print('vaqt tugadi', flush=True); return
        buf = io.BytesIO(); tf = tarfile.open(fileobj=buf, mode='w'); meta = []
        for it in items[b:b + B]:
            try:
                random.seed(1986); torch.manual_seed(1986)
                with torch.inference_mode():
                    ch = [r['tts_speech'].cpu() for r in m.inference_instruct2(normalize(it['say'], mode='infer'), instr, f'{W}/ref.wav', stream=False, speed=1.0)]
                a = torch.cat(ch, dim=1).squeeze(0).numpy()
                wb = io.BytesIO(); sf.write(wb, a, 24000, format='WAV', subtype='PCM_16'); data = wb.getvalue()
                ti = tarfile.TarInfo(f"{it['id']}.wav"); ti.size = len(data); tf.addfile(ti, io.BytesIO(data))
                meta.append({'id': it['id'], 'train': it['train'], 'say': it['say'], 'sec': round(len(a) / 24000, 2)})
            except Exception as e: print('xato', it['id'], e, flush=True)
        mj = '\n'.join(json.dumps(x, ensure_ascii=False) for x in meta).encode()
        ti = tarfile.TarInfo('meta.jsonl'); ti.size = len(mj); tf.addfile(ti, io.BytesIO(mj)); tf.close()
        for a in range(4):
            try:
                r = requests.put(f'{SRV}/f/{name}', headers=H, data=buf.getvalue(), timeout=600)
                if r.status_code == 200: break
            except Exception as e: print('put xato', e, flush=True)
            time.sleep(20)
        print(f'[{(time.time() - T0) / 60:.0f} daq] {name} {len(meta)} gap, {sum(x["sec"] for x in meta) / 60:.1f} daq audio', flush=True)
    print('SHARD_DONE', shard, flush=True)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'worker':
        worker(int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]); sys.exit()
    base, nav = setup()
    import torch
    g = max(1, torch.cuda.device_count()); k = int(os.environ.get('NAV_PER_GPU', '1')); n = g * k; print('GPU:', g, 'jarayon/GPU:', k, flush=True)
    ps = [subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__), TOK, 'worker', str(i), str(n), base, nav], env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(i % g))) for i in range(n)]
    for p in ps: p.wait()
    print('NAV_GEN_DONE', flush=True)
