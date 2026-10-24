"""Ovoza TTS — koʻp mezonli sifat baholash (dekoder uchun).
Mezonlar:
  UTMOS   — TTS tabiiyligi (UTMOS22 strong, 1–5), 20 sinov gapida
  P808    — DNSMOS P808 (train_gpu.py dagi kabi), tashqaridan beriladi
  Quyidagilar — oʻqitishdan chetlatilgan 40 ta asl lex.uz yozuvida (z → dekoder → asl ovoz bilan solishtirish):
  CER     — tushunarlilik/diksiya: MMS-1b (uzb) asl yozuv transkripti ↔ sintez transkripti, harf xatosi ulushi
  STOI    — nutqning tushunarliligi (0–1)
  MCD     — tembr/artikulyatsiya farqi, mel-kepstr masofasi (dB, log-mel DCT asosida)
  F0      — intonatsiya: ohang balandligi farqi (sent, RMSE) va V/UV xatosi (ovozli/ovozsiz chalkashligi)
Umumiy ball (Q): UTMOS + 0.5·P808 + 2·STOI − 3·CER − 0.2·MCD − 0.01·F0sent − 2·VUV   (kattasi yaxshi)
"""
import re, sys, time, subprocess, numpy as np, torch, scipy.signal as ss
try: import pystoi  # noqa
except ImportError: subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'pystoi'], check=False)

HOP = 384


def _edit(a, b):
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        c = [i]
        for j, cb in enumerate(b, 1):
            c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (ca != cb)))
        p = c
    return p[-1]


def _norm(t):
    t = t.lower(); t = re.sub(r"[‘’ʻʼ`´]", "'", t); t = re.sub(r"[^a-z0-9' ]", ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def pick_held(Z, n=40, lo=150, hi=650):
    """Deterministik tanlov: uzunligi 2.4–10 s boʻlgan yozuvlardan teng qadam bilan n tasi (indekslar)."""
    ok = [i for i, z in enumerate(Z) if lo <= z.shape[1] <= hi]
    if not ok:
        return []
    step = max(1, len(ok) // n)
    return ok[::step][:n]


def score(r, pitch=True):
    """pitch=False — z̃ (matn yoʻli) baholashda: asl yozuv ohangi bilan solishtirish maʼnosiz, F0/VUV hisobga olinmaydi."""
    if not pitch: r = {k: v for k, v in r.items() if k not in ('F0sent', 'VUV')}
    q = r.get('UTMOS', 0) + 0.5 * r.get('P808', 0) + 2 * r.get('STOI', 0) - 3 * r.get('CER', 0) - 0.2 * r.get('MCD', 0) \
        - 0.01 * r.get('F0sent', 0) - 2 * r.get('VUV', 0)
    return round(float(q), 4)


class QEval:
    def __init__(self, dev, held_z, held_w, log=print):
        self.dev, self.log = dev, log
        self.hz = held_z; self.ref = [self._16k(w.astype(np.float32) / 32767) for w in held_w]
        t0 = time.time()
        self.utmos = None
        try:
            # pip dagi «speechmos» (DNSMOS) paketi hub repozitoriyasidagi bir xil nomli paketni toʻsadi — vaqtincha chetlatiladi
            saved = {k: sys.modules.pop(k) for k in list(sys.modules) if k == 'speechmos' or k.startswith('speechmos.')}
            try:
                self.utmos = torch.hub.load('tarepan/SpeechMOS:v1.2.0', 'utmos22_strong', trust_repo=True).to(dev).eval()
            finally:
                for k in [k for k in list(sys.modules) if k == 'speechmos' or k.startswith('speechmos.')]: sys.modules.pop(k)
                sys.modules.update(saved)
        except Exception as e:
            log('UTMOS yuklanmadi:', str(e)[:200])
        self.mp = self.mm = None
        try:
            from transformers import Wav2Vec2ForCTC, AutoProcessor
            self.mp = AutoProcessor.from_pretrained('facebook/mms-1b-all', target_lang='uzb-script_latin')
            self.mm = Wav2Vec2ForCTC.from_pretrained('facebook/mms-1b-all', target_lang='uzb-script_latin', ignore_mismatched_sizes=True,
                                                     torch_dtype=torch.float16 if dev == 'cuda' else torch.float32).to(dev).eval()
        except Exception as e:
            log('MMS yuklanmadi:', str(e)[:200])
        self.ref_txt = [self._asr(x) for x in self.ref] if self.mm is not None else []
        self.ref_f0 = [self._f0(x) for x in self.ref]
        self.ref_mc = [self._mcep(x) for x in self.ref]
        log(f'QEval tayyor: {len(self.ref)} ta asl yozuv, UTMOS={"ha" if self.utmos else "yoʻq"}, MMS={"ha" if self.mm else "yoʻq"}, {time.time() - t0:.0f} s')
        if self.ref_txt:
            log('  namuna transkript:', self.ref_txt[0][:120])

    @staticmethod
    def _16k(x):
        return ss.resample_poly(x, 2, 3).astype(np.float32)

    def _asr(self, x):
        i = self.mp(x, sampling_rate=16000, return_tensors='pt')
        v = i['input_values'].to(self.dev, dtype=self.mm.dtype)
        with torch.no_grad():
            return _norm(self.mp.decode(self.mm(input_values=v).logits[0].argmax(-1)))

    @staticmethod
    def _f0(x):
        import librosa
        f0, vf, _ = librosa.pyin(x, fmin=65, fmax=420, sr=16000, frame_length=1024, hop_length=160)
        return np.nan_to_num(f0), vf

    @staticmethod
    def _mcep(x):
        import librosa, scipy.fft
        m = librosa.feature.melspectrogram(y=x, sr=16000, n_fft=1024, hop_length=160, n_mels=80, power=2.0)
        lm = np.log(np.maximum(m, 1e-10))
        return 0.5 * scipy.fft.dct(lm, type=2, axis=0, norm='ortho')[1:25]  # ln|X| asosida (quvvat → amplituda), c0 chiqarib tashlanadi

    def _utmos(self, waves16):
        if self.utmos is None or not waves16:
            return None
        s = []
        with torch.no_grad():
            for x in waves16:
                s.append(float(self.utmos(torch.tensor(x, device=self.dev).unsqueeze(0), 16000).item()))
        return float(np.mean(s))

    def run(self, G, eval_waves16=None):
        """G — HiFi-GAN dekoder (eval rejimiga oʻtkaziladi va qaytariladi). eval_waves16 — 20 sinov gapining 16 kHz toʻlqinlari (UTMOS uchun)."""
        was = G.training; G.eval(); out = {}
        u = self._utmos(eval_waves16 or [])
        if u is not None:
            out['UTMOS'] = round(u, 3)
        from pystoi import stoi
        cer_e = cer_n = 0; st, mc, f0e, vuv = [], [], [], []
        with torch.no_grad():
            for i, z in enumerate(self.hz):
                w = G(torch.tensor(z.astype(np.float32), device=self.dev).unsqueeze(0)).reshape(-1).float().cpu().numpy()
                y = self._16k(np.clip(w, -1, 1)); r = self.ref[i]; n = min(len(y), len(r)); y, r = y[:n], r[:n]
                st.append(stoi(r, y, 16000, extended=False))
                a, b = self.ref_mc[i], self._mcep(y); k = min(a.shape[1], b.shape[1])
                mc.append(float(np.mean((10 / np.log(10)) * np.sqrt(2 * np.sum((a[:, :k] - b[:, :k]) ** 2, 0)))))
                (fr, vr), (fs, vs) = self.ref_f0[i], self._f0(y); k = min(len(fr), len(fs)); fr, vr, fs, vs = fr[:k], vr[:k], fs[:k], vs[:k]
                both = vr & vs & (fr > 0) & (fs > 0)
                if both.sum() > 5:
                    f0e.append(float(np.sqrt(np.mean((1200 * np.log2(fs[both] / fr[both])) ** 2))))
                vuv.append(float(np.mean(vr != vs)))
                if self.mm is not None and self.ref_txt[i]:
                    h = self._asr(y); cer_e += _edit(self.ref_txt[i], h); cer_n += len(self.ref_txt[i])
        out.update({'STOI': round(float(np.mean(st)), 4), 'MCD': round(float(np.mean(mc)), 3),
                    'F0sent': round(float(np.mean(f0e)), 1) if f0e else 0.0, 'VUV': round(float(np.mean(vuv)), 4)})
        if cer_n:
            out['CER'] = round(cer_e / cer_n, 4)
        if was:
            G.train()
        return out
