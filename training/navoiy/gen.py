import sys, re, numpy as np, soundfile as sf, torch, json, os
sys.path.insert(0, '/home/claude/ttstrain/base'); import uznorm
from transformers import VitsModel, VitsTokenizer
OUT = '/home/claude/tts_cmp/wav'; os.makedirs(OUT, exist_ok=True)
S = ["Assalomu alaykum! Bugun 2026-yil 24-oktabr, havo harorati +12°C.",
     "Siz ertaga majlisga kelasizmi?",
     "Hujjatlar to'plami: ariza, pasport nusxasi, ikkita fotosurat va to'lov kvitansiyasi.",
     "Fuqarolar o'z huquq va erkinliklarini qonunda belgilangan tartibda amalga oshiradilar.",
     "Dori kuniga 3 mahal, 0,5 grammdan, ovqatdan keyin qabul qilinadi."]
L2C = [("o'", "ў"), ("g'", "ғ"), ("sh", "ш"), ("ch", "ч"), ("yo", "ё"), ("yu", "ю"), ("ya", "я"), ("ye", "е")]
M = dict(zip("abdefghijklmnopqrstuvxyz", "абдэфгҳижклмнопқрстувхйз"))
def raw_cyr(t):  # qoidasiz: faqat harf almashtirish (raqam/belgi qoladi — model ularni tashlab ketadi)
    t = t.lower().replace("ʻ", "'")
    for a, b in L2C: t = t.replace(a, b)
    return "".join(M.get(c, c) for c in t)
def load(p):
    m = VitsModel.from_pretrained(p).eval(); return m, VitsTokenizer.from_pretrained(p)
def synth(m, tk, text, ns=0.667, nsw=0.8, ls=1.0):
    m.noise_scale, m.noise_scale_duration, m.speaking_rate = ns, nsw, 1.0 / ls
    e = tk(text, return_tensors='pt')
    if e['input_ids'].shape[1] < 2: return np.zeros(1600, np.float32)
    with torch.no_grad(): torch.manual_seed(0); w = m(**e).waveform[0].numpy()
    return w
PAUSE = {',': .18, ';': .26, ':': .26, '–': .2, '.': .42, '!': .46, '?': .48}
def ruled(m, tk, text, **kw):  # qoidalar: normalizatsiya + tinish belgisida boʻlish va pauza
    n = uznorm.normalize(text); out = []
    for part, p in re.findall(r"([^,;:.!?–]+)([,;:.!?–]*)", n):
        if not part.strip(): continue
        w = synth(m, tk, part.strip(), **kw); w = w / max(1e-4, np.abs(w).max()) * 0.85
        out += [w, np.zeros(int(16000 * max([PAUSE.get(c, 0) for c in p] + [0.08])), np.float32)]
    return np.concatenate(out)
V = {}
mms = load('facebook/mms-tts-uzb-script_cyrillic'); lex = load('/home/claude/ttstrain/ckpt7/step1500')
for i, s in enumerate(S, 1):
    sf.write(f'{OUT}/s{i}_A_mms_asl.wav', synth(*mms, raw_cyr(s)), 16000)
    sf.write(f'{OUT}/s{i}_B_mms_qoida.wav', ruled(*mms, s, ns=0.4, nsw=0.6, ls=1.05), 16000)
    sf.write(f'{OUT}/s{i}_C_lex_qoida.wav', ruled(*lex, s, ns=0.85, nsw=1.0, ls=1.0), 16000)
    print(i, uznorm.normalize(s))
