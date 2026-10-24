# Navoiy TTS (Aisha, Apache-2.0, CosyVoice2) — Ovoza 5 gapi; referens ovozlar: lex.uz (litsenziyali), Seamless 120/180 (faqat sinov uchun)
import sys, subprocess, os, io, requests, glob
TOK = sys.argv[1]; SRV = 'https://ovoza.cloud/ovoza/api/train'; H = {'X-Train-Token': TOK}
def sh(c):
    print('$', c[:150], flush=True); r = subprocess.run(c, shell=True, capture_output=True, text=True); print((r.stdout + r.stderr)[-1500:], flush=True); return r.returncode
os.chdir('/content')
if not os.path.exists('CosyVoice'):
    sh('git clone -q --recursive https://github.com/FunAudioLLM/CosyVoice.git && cd CosyVoice && git checkout -q 074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc && git submodule update -q --init --recursive')
    sh("grep -viE '^(torch|torchaudio|deepspeed|tensorrt|fastapi|fastapi-cli|gradio|grpcio|grpcio-tools|uvicorn|onnxruntime-gpu|openai-whisper|pyarrow|networkx|numpy|protobuf|transformers)' CosyVoice/requirements.txt | sed 's/==.*//' > req.txt; cat req.txt | tr '\\n' ' '")
    sh('pip -q install -r req.txt "transformers==4.51.3" onnxruntime openai-whisper')
from huggingface_hub import snapshot_download
base = snapshot_download('FunAudioLLM/CosyVoice2-0.5B', revision='eec1ae6c79877dbd9379285cf8789c9e0879293d')
nav = snapshot_download('aisha-org/navoiy-tts')
from huggingface_hub import hf_hub_download
try: emo = hf_hub_download('aisha-org/navoiy-tts', 'emotions_40h.json', force_download=True, local_dir='/content/navemo')
except Exception as e:
    print('emo fallback', e, flush=True); import json; emo = '/content/emo.json'
    json.dump([{'uz': 'xotirjam', 'tag': '[calm]', 'instruct': 'Speak in a calm, steady, neutral voice with even pacing and relaxed intonation.'}], open(emo, 'w'))
print('emo', emo, os.path.getsize(emo), flush=True)
for r in ('ref_lexuz', 'ref_seam120', 'ref_seam180'):
    open(f'/content/{r}.wav', 'wb').write(requests.get(f'{SRV}/f/nav_{r}.wav', headers=H, timeout=60).content)
S = ["Assalomu alaykum! Bugun 2026-yil 24-oktabr, havo harorati +12°C.", "Siz ertaga majlisga kelasizmi?",
     "Hujjatlar to'plami: ariza, pasport nusxasi, ikkita fotosurat va to'lov kvitansiyasi.",
     "Fuqarolar o'z huquq va erkinliklarini qonunda belgilangan tartibda amalga oshiradilar.",
     "Dori kuniga 3 mahal, 0,5 grammdan, ovqatdan keyin qabul qilinadi."]
for r in ('ref_lexuz', 'ref_seam120', 'ref_seam180'):
    for i, s in enumerate(S, 1):
        rc = sh(f'cd {nav} && PYTHONPATH={nav} python inference.py --cosyvoice-dir /content/CosyVoice --base-model-dir {base} --checkpoint {nav}/emotion_600h_joint.pt --reference /content/{r}.wav --emotions-file {emo} --emotion calm --text "{s}" --output /content/out/{r}_s{i}.wav')
    import numpy as np, soundfile as sf
    parts = []
    for i in range(1, 6):
        p = f'/content/out/{r}_s{i}.wav'
        if os.path.exists(p): a, sr = sf.read(p); parts += [a, np.zeros(int(0.9 * sr))]
    if parts:
        b = io.BytesIO(); sf.write(b, np.concatenate(parts), 24000, format='WAV')
        print('PUT', r, requests.put(f'{SRV}/f/nav_out_{r}.wav', headers=H, data=b.getvalue(), timeout=180).status_code, flush=True)
print('NAV_DONE')
