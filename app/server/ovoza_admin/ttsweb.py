"""Veb platforma uchun oʻzbekcha ovoz chiqarish (2-bosqich) — TTS serverda.

Ilovada sintez telefonning oʻzida kechadi (ONNX Runtime + `UzTts.java`). Brauzerda oʻzbek ovozi yoʻq,
shuning uchun shu yerda xuddi oʻsha ikki bosqichli quvur takrorlanadi:

    matn → kirill → belgilar id'lari → uz_text.onnx → latent z → uz_dec_hq.onnx → toʻlqin (24 kHz)

Transliteratsiya `UzNorm.toCyr`, belgilar jadvali esa `UzTts` dagi bilan bir xil — ilovadagi va
veb'dagi ovoz bir xil chiqishi uchun.

CHEKLOV: bu yerda faqat harf-belgi darajasidagi tayyorlash bor. Ilovadagi `UzNorm` raqamlarni soʻzga
aylantiradi, qisqartmalarni ochadi, sanalarni oʻqiydi — oʻsha qism hali koʻchirilmagan, shuning uchun
raqamli matn vaqtincha raqamma-raqam yoki notoʻgʻri oʻqilishi mumkin.

LITSENZIYA: «Ovozxat UZ v2» modellari (uz_text.onnx, uz_dec_hq.onnx) CC-BY-NC — faqat bepul rejimda.

Sozlash:
    OVOZA_TTS_MODELS — modellar papkasi (odatda $OVOZA_DATA/models)
    OVOZA_TTS_CACHE  — tayyor MP3/WAV keshi (odatda $OVOZA_DATA/ttscache)
"""
import hashlib
import os
import re
import subprocess
import threading
from pathlib import Path

DATA = Path(os.environ.get("OVOZA_DATA", "/var/lib/ovoza"))
MODELS = Path(os.environ.get("OVOZA_TTS_MODELS", DATA / "models"))
CACHE = Path(os.environ.get("OVOZA_TTS_CACHE", DATA / "ttscache"))
SR = 24000                      # uz_dec_hq.onnx metamaʼlumoti
MAX_CHARS = 4000                # bitta soʻrovdagi eng uzun matn

# UzTts.java dagi jadval — belgi → model id
_KV = (" 44", "0 36", "1 37", "2 38", "3 42", "4 39", "5 43", "6 40", "а 1", "б 9", "в 24", "г 8",
       "д 6", "е 19", "ж 30", "з 16", "и 2", "й 20", "к 15", "л 4", "м 11", "н 3", "о 7", "п 28",
       "р 5", "с 13", "т 12", "у 10", "ф 31", "х 23", "ч 22", "ш 18", "ъ 35", "ь 41", "э 25",
       "ю 34", "я 27", "ё 26", "ў 17", "ғ 29", "қ 14", "ҳ 21", "– 32", "— 33")
VOCAB = {s[0]: int(s[s.rindex(" ") + 1:]) for s in _KV}

_AP = "'\u02bb\u2019\u0060\u00b4"
_VOW = "aeiou\u0430\u0435\u0451\u0438\u043e\u0443\u044d\u044e\u044f\u045e"
_LAT = "abdfghijklmnopqrstuvxyzcw"
_CYR = "\u0430\u0431\u0434\u0444\u0433\u04b3\u0438\u0436\u043a\u043b\u043c\u043d\u043e\u043f\u049b\u0440\u0441\u0442\u0443\u0432\u0445\u0439\u0437\u0441\u0432"


def _ap(c):
    return c in _AP


def to_cyr(s):
    """Oʻzbek lotin → kirill. `UzNorm.toCyr` ning aynan koʻchirmasi."""
    s = (s or "").lower()
    o, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        nx = s[i + 1] if i + 1 < n else ""
        pv = s[i - 1] if i else ""
        start = (i == 0) or (not pv.isalpha() and not _ap(pv))
        if c == "o" and _ap(nx):
            o.append("\u045e"); i += 2; continue
        if c == "g" and _ap(nx):
            o.append("\u0493"); i += 2; continue
        if c == "s" and nx == "h":
            o.append("\u0448"); i += 2; continue
        if c == "c" and nx == "h":
            o.append("\u0447"); i += 2; continue
        if c == "y" and nx in ("o", "u", "a", "e"):
            if nx == "o" and i + 2 < n and _ap(s[i + 2]):
                o.append("\u0439"); i += 1; continue
            o.append({"o": "\u0451", "u": "\u044e", "a": "\u044f", "e": "\u0435"}[nx]); i += 2; continue
        if (c == "t" and nx == "s" and not start and i + 2 < n
                and s[i + 2] in _VOW and i >= 1 and pv in _VOW):
            o.append("\u0446"); i += 2; continue
        if c == "e":
            o.append("\u044d" if (start or pv in _VOW) else "\u0435"); i += 1; continue
        if _ap(c):
            if i > 0 and pv.isalpha() and nx.isalpha():
                o.append("\u044a")
            i += 1; continue
        if c == "c":
            o.append("\u0441" if nx in ("e", "i", "y") else "\u043a"); i += 1; continue
        k = _LAT.find(c)
        o.append(_CYR[k] if k >= 0 else c)
        i += 1
    # rus harflari va imlo yaqinlashtirish
    r, q = "".join(o), []
    for i, c in enumerate(r):
        if c == "\u0446":
            q.append("\u0441" if (i == 0 or not r[i - 1].isalpha()) else "\u0442\u0441")
        elif c == "\u0449": q.append("\u0448")
        elif c == "\u044b": q.append("\u0438")
        elif c in "\u00e4\u00e1\u00e0": q.append("\u0430")
        elif c in "\u00e9\u00e8\u00ea": q.append("\u0435")
        elif c in "\u00f6\u00f3": q.append("\u043e")
        elif c in "\u00fc\u00fa": q.append("\u0443")
        elif c == "\u00f1": q.append("\u043d")
        else: q.append(c)
    return "".join(q)


def ids_of(text):
    """Kirill matn → model id'lari.

    VITS odatiga koʻra belgilar orasiga 0 («blank») qoʻyiladi — `UzTts.pcm` dagi bilan aynan bir xil:
    0, id, 0, id, 0 … Busiz model nutqni juda tez va tushunarsiz chiqaradi."""
    chars, prev_sp = [], True
    for ch in text:
        c = "\u2013" if ch in ",;:()\"\u2014-" else ch
        if c.isspace():
            if not prev_sp and chars:
                chars.append(" "); prev_sp = True
            continue
        if c in VOCAB:
            chars.append(c); prev_sp = False
    while chars and chars[-1] == " ":
        chars.pop()
    if not chars:
        return []
    out = [0]
    for c in chars:
        out.append(VOCAB[c]); out.append(0)
    return out


def clauses(text, limit=220):
    """Matnni gaplarga boʻladi — uzun matn bitta boʻlakda sintez qilinmaydi."""
    parts, cur = [], ""
    for chunk in re.split(r"(?<=[.!?\n])\s+", (text or "").strip()):
        if not chunk:
            continue
        if len(cur) + len(chunk) + 1 <= limit:
            cur = (cur + " " + chunk).strip()
        else:
            if cur:
                parts.append(cur)
            while len(chunk) > limit:            # juda uzun gap — vergul joyidan
                cut = chunk.rfind(",", 0, limit)
                cut = cut if cut > limit // 3 else limit
                parts.append(chunk[:cut].strip()); chunk = chunk[cut:].strip()
            cur = chunk
    if cur:
        parts.append(cur)
    return parts


class Engine:
    """ONNX sessiyalari — birinchi soʻrovda ochiladi va ochiq qoladi."""

    def __init__(self):
        self.txt = self.dec = None
        self.lock = threading.Lock()

    def ready(self):
        return (MODELS / "uz_text.onnx").exists() and (MODELS / "uz_dec_hq.onnx").exists()

    def _open(self):
        if self.txt is not None:
            return
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = int(os.environ.get("OVOZA_TTS_THREADS", "2"))
        o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.txt = ort.InferenceSession(str(MODELS / "uz_text.onnx"), o, providers=["CPUExecutionProvider"])
        self.dec = ort.InferenceSession(str(MODELS / "uz_dec_hq.onnx"), o, providers=["CPUExecutionProvider"])

    def wave(self, text, speed=1.0):
        """Matn → 24 kHz float32 toʻlqin (numpy massiv)."""
        import numpy as np
        if not self.ready():
            raise RuntimeError("TTS modellari topilmadi")
        with self.lock:
            self._open()
            outs, pause = [], np.zeros(int(SR * 0.18), dtype="float32")
            for part in clauses(to_cyr(text)) or [""]:
                ids = ids_of(part)
                if not ids:
                    continue
                a = np.array([ids], dtype="int64")
                m = np.ones_like(a)
                sp = np.array([max(0.5, min(2.0, float(speed)))], dtype="float32")
                z = self.txt.run(["z"], {"input_ids": a, "attention_mask": m, "speed": sp})[0]
                w = self.dec.run(None, {"z": z})[0]
                w = np.asarray(w, dtype="float32")
                w = w[0][0] if w.ndim == 3 else w[0]
                outs.append(w); outs.append(pause)
            if not outs:
                raise RuntimeError("oʻqiladigan matn yoʻq")
            y = np.concatenate(outs)
            peak = float(np.max(np.abs(y)) or 1.0)
            return (y / peak * 0.95).astype("float32")


ENG = Engine()


def _key(text, speed, fmt):
    return hashlib.sha256(("%s|%.2f|%s" % (text, speed, fmt)).encode()).hexdigest()[:32]


def synth(text, speed=1.0, fmt="mp3"):
    """Matn → (bayt, mime). Natija keshlanadi — bir xil matn qayta sintez qilinmaydi."""
    text = (text or "").strip()
    if not text:
        raise ValueError("matn boʻsh")
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    fmt = "mp3" if fmt == "mp3" else "wav"
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (_key(text, speed, fmt) + "." + fmt)
    mime = "audio/mpeg" if fmt == "mp3" else "audio/wav"
    if f.exists() and f.stat().st_size > 0:
        return f.read_bytes(), mime
    y = ENG.wave(text, speed)
    raw = y.tobytes()
    args = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0"]
    args += (["-c:a", "libmp3lame", "-b:a", "64k"] if fmt == "mp3" else ["-c:a", "pcm_s16le"])
    args += ["-y", str(f)]
    p = subprocess.run(args, input=raw, capture_output=True, timeout=180)
    if p.returncode != 0 or not f.exists():
        raise RuntimeError((p.stderr or b"").decode()[:200] or "kodlash xatosi")
    return f.read_bytes(), mime


def status():
    return {"tayyor": ENG.ready(), "modellar": str(MODELS), "sr": SR,
            "kesh": len(list(CACHE.glob("*"))) if CACHE.exists() else 0,
            "litsenziya": "CC-BY-NC — faqat bepul rejim"}
