"""ONNX modelni baholash: nutqni tanish (Vosk) orqali soʻz xatosi (WER) va tezlik; namunalar WAV."""
import sys, os, json, re, time, wave, numpy as np, onnxruntime as ort
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import uztts_ref as R
from vosk import Model, KaldiRecognizer, SetLogLevel; SetLogLevel(-1)
S = ["Ushbu Qonunning maqsadi dori vositalari va farmatsevtika faoliyati sohasidagi munosabatlarni tartibga solishdan iborat.",
     "Dori vositalari kasalliklar profilaktikasi, ularga tashxis qo'yish va ularni davolash uchun mo'ljallangan.",
     "Agar xalqaro shartnomada boshqacha qoidalar belgilangan bo'lsa, xalqaro shartnoma qoidalari qo'llaniladi.",
     "Bugun havo juda yaxshi, biz bog'da sayr qildik va choy ichdik.",
     "Toshkent shahrida yangi kasalxona qurilishi rejalashtirilgan.",
     "Farzandlarimizning sog'lig'i va kelajagi uchun barchamiz mas'ulmiz.",
     "Kutubxonaga borib, ikkita yangi kitob olib keldim.",
     "Vazirlar Mahkamasi ushbu masala yuzasidan tegishli qaror qabul qildi."]
import json as _j
C2L={'а':'a','б':'b','в':'v','г':'g','д':'d','ё':'yo','ж':'j','з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ц':'s','ч':'ch','ш':'sh','ъ':"'",'ь':'','э':'e','ю':'yu','я':'ya','ў':"o'",'қ':'q','ғ':"g'",'ҳ':'h'}
def lat(t):
    o='';t=t.lower()
    for i,c in enumerate(t):
        if c=='е': o+= 'ye' if (i==0 or not t[i-1].isalpha() or t[i-1] in 'аеёиоуэюяў') else 'e'
        else: o+=C2L.get(c,c)
    return o
_all=[_j.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/sentences.jsonl'))]
S = S + [lat(x['text']) for x in _all[-24:]]
mdl = Model(os.environ.get('VOSK', '/tmp/claude-0/-home-claude/fc1c495e-cb73-57a8-9ae4-9c2fe412ff2a/scratchpad/vosk-model-small-uz-0.22'))
norm = lambda x: re.sub(r"[^a-z'\s]", "", x.lower().replace('ʻ', "'").replace('’', "'")).split()
def wer(r, h):
    r, h = norm(r), norm(h); d = [[0] * (len(h) + 1) for _ in range(len(r) + 1)]
    for i in range(len(r) + 1): d[i][0] = i
    for j in range(len(h) + 1): d[0][j] = j
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1): d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (r[i-1] != h[j-1]))
    return d[-1][-1] / len(r)
def run(path, tag, outdir, sample_text=None):
    so = ort.SessionOptions(); so.intra_op_num_threads = 2
    s = ort.InferenceSession(path, so, providers=['CPUExecutionProvider']); np.random.seed(0)
    ws = []; tsyn = 0; taud = 0
    import onnx as _ox; SR = int({m.key: m.value for m in _ox.load(path, load_external_data=False).metadata_props}.get('sample_rate', 16000))
    from scipy.signal import resample_poly
    to16 = (lambda a: a) if SR == 16000 else (lambda a: resample_poly(a, 16000 // __import__('math').gcd(16000, SR), SR // __import__('math').gcd(16000, SR)).astype('float32'))
    for x in S:
        t = time.time(); a = R.synth(x, s); tsyn += time.time() - t; taud += len(a) / SR
        rec = KaldiRecognizer(mdl, 16000); rec.AcceptWaveform((np.clip(to16(a), -1, 1) * 32767).astype('<i2').tobytes()); h = json.loads(rec.FinalResult())['text']
        ws.append(wer(x, h))
    os.makedirs(outdir, exist_ok=True)
    if sample_text:
        a = R.synth(sample_text, s)
        with wave.open(f'{outdir}/{tag}.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())
    r = {'model': tag, 'WER': round(float(np.mean(ws)), 4), 'RTF': round(tsyn / taud, 3), 'size_MB': round(os.path.getsize(path) / 1e6, 1)}
    print(json.dumps(r), flush=True); return r
if __name__ == '__main__':
    txt = open(sys.argv[3], encoding='utf-8').read() if len(sys.argv) > 3 else None
    run(sys.argv[1], sys.argv[2], 'eval_out', txt)
