"""O'qitilgan ovozni ilovaga tayyorlash: serverdan {pfx}last.pt → ONNX → baholash (Vosk WER, RTF) → tinglash namunasi (MP3).
Foydalanish: python release_voice.py n_ uzfem   (ayol)  |  python release_voice.py m_ uzmale  (erkak)
Natija: out/<nom>.onnx, out/<nom>.json (sha256, size, WER, RTF, step), out/<nom>_namuna.mp3
Token: ~/.ovoza_train_token (tools/setup_env.sh) yoki OVOZA_TRAIN_TOKEN."""
import os, sys, json, hashlib, subprocess, requests
HERE = os.path.dirname(os.path.abspath(__file__)); PFX, NAME = sys.argv[1], sys.argv[2]
SRV = 'https://ovoza.cloud/ovoza/api/train'
TOK = os.environ.get('OVOZA_TRAIN_TOKEN') or open(os.path.expanduser('~/.ovoza_train_token')).read().strip()
H = {'X-Train-Token': TOK}; OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
PY = os.environ.get('PY', sys.executable)  # torch + transformers 4.x + onnx kerak (/home/claude/ttstrain/venv)
SAMPLE = ("Assalomu alaykum! Men Ovoza ilovasining yangi ovoziman. "
          "Bugun, 2026-yil 24-oktyabr, havo harorati 18 daraja. "
          "Dori vositalari kasalliklar profilaktikasi, tashxis qo'yish va davolash uchun mo'ljallangan. "
          "Kitob o'qish insonni dono qiladi, shunday emasmi?")

def get(name):
    r = requests.get(f'{SRV}/f/{name}', headers=H, timeout=600); r.raise_for_status(); return r.content
ck = os.path.join(OUT, PFX + 'last.pt')
n = int(get(PFX + 'last.pt.parts').decode().strip())
with open(ck, 'wb') as f:
    for i in range(n): f.write(get(f'{PFX}last.pt.{i:03d}'))
st = json.loads(get(PFX + 'state.json')); print('checkpoint qadam:', st.get('step'))
onnx_p = os.path.join(OUT, NAME + '.onnx')
subprocess.run([PY, os.path.join(HERE, 'export_base.py'), ck, onnx_p], check=True)
r = subprocess.run([PY, os.environ.get('EVAL', '/home/claude/ttstrain/eval_onnx.py'), onnx_p, NAME], capture_output=True, text=True,
                   input=None, env=dict(os.environ))
print(r.stdout[-800:], r.stderr[-800:])
ev = {}
for line in r.stdout.splitlines():
    if line.startswith('{'): ev = json.loads(line)
open(os.path.join(OUT, 'sample.txt'), 'w', encoding='utf-8').write(SAMPLE)
subprocess.run([PY, os.environ.get('EVAL', '/home/claude/ttstrain/eval_onnx.py'), onnx_p, NAME + '_namuna', os.path.join(OUT, 'sample.txt')],
               cwd=OUT, capture_output=True)
wav = os.path.join(OUT, 'eval_out', NAME + '_namuna.wav')
if os.path.exists(wav):
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', wav, '-b:a', '96k', os.path.join(OUT, NAME + '_namuna.mp3')], check=False)
b = open(onnx_p, 'rb').read()
meta = {'name': NAME, 'step': st.get('step'), 'size': len(b), 'sha256': hashlib.sha256(b).hexdigest(), **{k: ev.get(k) for k in ('WER', 'RTF', 'size_MB')}}
json.dump(meta, open(os.path.join(OUT, NAME + '.json'), 'w'), indent=1); print(json.dumps(meta, ensure_ascii=False))
