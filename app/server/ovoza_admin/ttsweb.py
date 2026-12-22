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
# 11.15: uchta ovoz — «base» (ikki bosqichli: uz_text + uz_dec_hq), «fem» va «male» (bitta model, APK dagi bilan bir xil)
LUMO_VOICES = ("nilufar", "madina", "jasur", "bekzod")   # Lumo (Apache-2.0) — protsessorda tez
# 11.17 — rus va ingliz nutqi serverda (Piper VITS). Avval brauzerning oʻz ovozi ishlatilardi,
# uning sifati har qurilmada boshqacha edi. Litsenziyalar: natasha CC BY 4.0 (manba koʻrsatiladi),
# denis CC0, mike CC0, linda (LJSpeech) — public domain. Hammasi tijoratga ruxsat etilgan.
PIPER = {
    "ru_natasha": ("ru_RU-natasha-medium", "ru"),
    "ru_denis":   ("ru_RU-denis-medium",   "ru"),
    "en_linda":   ("en_US-ljspeech-medium", "en"),
    "en_mike":    ("en_US-mike-medium",    "en"),
}
PIPER_DIR = Path(os.environ.get("OVOZA_PIPER", str(DATA / "piper")))
LANG_DEF = {"ru": "ru_natasha", "en": "en_linda"}      # til boʻyicha odatiy ovoz
VOICES = ("base", "fem", "male") + LUMO_VOICES + tuple(PIPER)
DEF_VOICE = os.environ.get("OVOZA_TTS_VOICE", "base")
LUMO_DIR = Path(os.environ.get("OVOZA_LUMO", DATA / "lumo"))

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


_C2L = [("ш", "sh"), ("ч", "ch"), ("нг", "ng"), ("ў", "o'"), ("ғ", "g'"), ("я", "ya"), ("ю", "yu"),
        ("ё", "yo"), ("ъ", "'"), ("ь", ""), ("ц", "s"), ("щ", "sh"), ("э", "e"), ("ж", "j"),
        ("а", "a"), ("б", "b"), ("в", "v"), ("г", "g"), ("д", "d"), ("е", "e"), ("з", "z"),
        ("и", "i"), ("й", "y"), ("к", "k"), ("л", "l"), ("м", "m"), ("н", "n"), ("о", "o"),
        ("п", "p"), ("р", "r"), ("с", "s"), ("т", "t"), ("у", "u"), ("ф", "f"), ("х", "x"),
        ("қ", "q"), ("ҳ", "h"), ("ы", "i")]


def to_lat(s):
    """Kirilldan lotinga (Lumo faqat lotin yozuvini biladi). Lotin matn oʻzgarmaydi."""
    s = (s or "")
    if not any("\u0400" <= ch <= "\u04ff" for ch in s):
        return s
    out = []
    for ch in s:
        low = ch.lower()
        rep = None
        for a, b in _C2L:
            if low == a:
                rep = b
                break
        if rep is None:
            out.append(ch)
        elif ch.isupper() and rep:
            out.append(rep[0].upper() + rep[1:])
        else:
            out.append(rep)
    return "".join(out)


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


def trim(w, sr):
    """Boʻlak boshidagi/oxiridagi ortiqcha jimlikni kesish (UzTts.trim bilan bir xil mantiq)."""
    import numpy as np
    f = max(1, sr // 100); n = len(w) // f
    if n < 8:
        return w
    mx = float(np.max(np.abs(w)) or 0.0)
    thr = max(0.004, mx * 0.03)
    lo = np.max(np.abs(w[:n * f].reshape(n, f)), axis=1) > thr
    idx = np.nonzero(lo)[0]
    if idx.size == 0:
        return w
    a, b = int(idx[0]), int(idx[-1])
    s0, e0 = max(0, (a - 3) * f), min(len(w), (b + 7) * f)
    o = np.array(w[s0:e0], dtype="float32")
    g = np.linspace(0.0, 1.0, min(f, len(o)), dtype="float32")
    o[:len(g)] *= g
    if len(g):
        o[len(o) - len(g):] *= g[::-1]
    return o


def _ver(name):
    m = re.search(r"(\d+)\.onnx$", name)
    return int(m.group(1)) if m else 0


def _pick(pat):
    """Eng yangi versiyali model fayli (uz_fem1.onnx → uz_fem2.onnx) — models/ yoki train/ papkasidan."""
    best = None
    for d in (MODELS, MODELS.parent / "train"):
        try:
            fs = list(d.glob(pat))
        except Exception:
            continue
        for f in fs:
            if f.is_file() and (best is None or _ver(f.name) > _ver(best.name)):
                best = f
    return best


def lumo_files():
    """(model.pt, kod papkasi) yoki None — Lumo oʻrnatilganmi."""
    m = MODELS / "lumo.pt"
    code = LUMO_DIR / "code"
    if m.is_file() and (code / "infer.py").is_file():
        return m, code
    return None


def files_of(voice):
    """Ovoz uchun model fayllari: «base» — ikki bosqichli, «fem»/«male» — bitta model,
    Lumo ovozlari — bitta `lumo.pt` va kod papkasi. Yoʻq boʻlsa None."""
    if voice in LUMO_VOICES:
        return lumo_files()
    if voice in PIPER:
        base = PIPER_DIR / PIPER[voice][0]
        m, c = base.with_suffix(".onnx"), Path(str(base) + ".onnx.json")
        return (m, c) if m.is_file() and c.is_file() else None
    if voice == "base":
        t, d = MODELS / "uz_text.onnx", MODELS / "uz_dec_hq.onnx"
        return (t, d) if t.is_file() and d.is_file() else None
    f = _pick("uz_fem*.onnx" if voice == "fem" else "uz_male*.onnx") if voice in ("fem", "male") else None
    return (f,) if f else None


class Engine:
    """ONNX sessiyalari — har bir ovoz birinchi soʻrovda ochiladi va ochiq qoladi."""

    def __init__(self):
        self.ses = {}                 # ovoz -> (matn/mono sessiya, dekoder|None, chastota)
        self.lock = threading.Lock()

    def ready(self, voice=DEF_VOICE):
        return files_of(voice) is not None

    def voices(self):
        return [v for v in VOICES if files_of(v)]

    def _sr(self, s, dflt=SR):
        try:
            v = (s.get_modelmeta().custom_metadata_map or {}).get("sample_rate")
            return int(str(v).strip()) if v else dflt
        except Exception:
            return dflt

    def _open(self, voice):
        if voice in self.ses:
            return self.ses[voice]
        fs = files_of(voice)
        if not fs:
            raise RuntimeError("«%s» ovozi uchun model topilmadi" % voice)
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = int(os.environ.get("OVOZA_TTS_THREADS", "2"))
        o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        s0 = ort.InferenceSession(str(fs[0]), o, providers=["CPUExecutionProvider"])
        if len(fs) == 2:
            dec = ort.InferenceSession(str(fs[1]), o, providers=["CPUExecutionProvider"])
            got = (s0, dec, self._sr(dec))
        else:
            got = (s0, None, self._sr(s0))
        self.ses[voice] = got
        return got

    def _lumo(self):
        """Lumo modelini bir marta yuklaydi (tiny-voca, Apache-2.0)."""
        if "lumo" in self.ses:
            return self.ses["lumo"]
        fs = lumo_files()
        if not fs:
            raise RuntimeError("Lumo modeli topilmadi")
        model, code = fs
        import sys
        if str(code) not in sys.path:
            sys.path.insert(0, str(code))
        import torch
        torch.set_num_threads(int(os.environ.get("OVOZA_TTS_THREADS", "2")))
        # Ayrim VPS protsessorlarida oneDNN ishlamaydi («could not create a primitive») —
        # bunda torch oʻzining oddiy amallariga oʻtadi: sekinroq, lekin ishlaydi.
        if os.environ.get("OVOZA_LUMO_NOMKL") == "1":
            try:
                torch.backends.mkldnn.enabled = False
            except Exception:
                pass
        import infer as lumo_infer
        got = (lumo_infer, lumo_infer.load(str(model)))
        self.ses["lumo"] = got
        return got

    def _lumo_nomkl(self):
        """oneDNN ni oʻchirib, modelni qaytadan yuklaydi."""
        import torch
        try:
            torch.backends.mkldnn.enabled = False
        except Exception:
            return False
        self.ses.pop("lumo", None)
        os.environ["OVOZA_LUMO_NOMKL"] = "1"
        return True

    def wave_lumo(self, text, speed=1.0, voice="nilufar"):
        """Lumo ovozi: matn → 24 kHz float32 toʻlqin."""
        import numpy as np
        with self.lock:
            mod, m = self._lumo()
            sr = int(m.config.sample_rate)
            outs, pause = [], np.zeros(int(sr * 0.14), dtype="float32")
            for part in clauses(to_lat(text)) or [""]:
                if not part.strip():
                    continue
                sp = max(0.5, min(2.0, float(speed)))
                try:
                    w = np.asarray(mod.synthesize(m, part, voice, speed=sp), dtype="float32")
                except Exception as e:
                    if "primitive" in str(e) and self._lumo_nomkl():
                        mod, m = self._lumo()
                        w = np.asarray(mod.synthesize(m, part, voice, speed=sp), dtype="float32")
                    else:
                        raise RuntimeError("Lumo xatosi: " + str(e)[:120])
                if w.size:
                    outs.append(w)
                    outs.append(pause)
            if not outs:
                raise RuntimeError("oʻqiladigan matn yoʻq")
            y = np.concatenate(outs)
            peak = float(np.max(np.abs(y)) or 1.0)
            return (y / peak * 0.95).astype("float32"), sr

    def wave_piper(self, text, speed=1.0, voice="ru_natasha"):
        """Rus/ingliz nutqi — Piper VITS (22 050 Hz). Model bir marta ochiladi va ochiq qoladi."""
        import numpy as np
        f = files_of(voice)
        if not f:
            raise RuntimeError("ovoz modeli yoʻq: " + voice)
        with self.lock:
            key = "piper:" + voice
            v = self.ses.get(key)
            if v is None:
                from piper import PiperVoice, SynthesisConfig
                v = (PiperVoice.load(str(f[0]), config_path=str(f[1])), SynthesisConfig)
                self.ses[key] = v
            pv, SC = v
            # Piper tezligi: length_scale — kichrayganda tezlashadi
            cfg = SC(length_scale=max(0.5, min(2.0, 1.0 / max(0.25, float(speed)))))
            outs, sr = [], 22050
            for ch in pv.synthesize(text, syn_config=cfg):
                sr = ch.sample_rate
                a = np.frombuffer(ch.audio_int16_bytes, dtype="int16").astype("float32") / 32768.0
                outs.append(a)
            if not outs:
                raise RuntimeError("oʻqiladigan matn yoʻq")
            y = np.concatenate(outs)
            peak = float(np.max(np.abs(y)) or 1.0)
            return (y / peak * 0.95).astype("float32"), sr

    def wave(self, text, speed=1.0, voice=DEF_VOICE):
        """Matn → float32 toʻlqin (numpy massiv) va uning chastotasi: (y, sr)."""
        import numpy as np
        voice = voice if voice in VOICES else DEF_VOICE
        if voice in LUMO_VOICES:
            return self.wave_lumo(text, speed, voice)
        if voice in PIPER:
            return self.wave_piper(text, speed, voice)
        with self.lock:
            s0, dec, sr = self._open(voice)
            names = {i.name: i for i in s0.get_inputs()}
            sp_t = names["speed"].type if "speed" in names else ""
            sp_dt = "float16" if "float16" in sp_t else "float32"
            outs, pause = [], np.zeros(int(sr * 0.18), dtype="float32")
            for part in clauses(to_cyr(text)) or [""]:
                ids = ids_of(part)
                if not ids:
                    continue
                a = np.array([ids], dtype="int64")
                feed = {"input_ids": a, "attention_mask": np.ones_like(a)}
                if "speed" in names:
                    feed["speed"] = np.array([max(0.5, min(2.0, float(speed)))], dtype=sp_dt)
                if dec is None:
                    w = s0.run(["waveform"], feed)[0]
                else:
                    z = s0.run(["z"], feed)[0]
                    w = dec.run(None, {"z": z})[0]
                w = np.asarray(w, dtype="float32")
                w = w[0][0] if w.ndim == 3 else w[0]
                outs.append(trim(w, sr)); outs.append(pause)
            if not outs:
                raise RuntimeError("oʻqiladigan matn yoʻq")
            y = np.concatenate(outs)
            peak = float(np.max(np.abs(y)) or 1.0)
            return (y / peak * 0.95).astype("float32"), sr


ENG = Engine()


def _key(text, speed, fmt, voice):
    return hashlib.sha256(("%s|%.2f|%s|%s" % (text, speed, fmt, voice)).encode()).hexdigest()[:32]


def synth(text, speed=1.0, fmt="mp3", voice=DEF_VOICE):
    """Matn → (bayt, mime). Natija keshlanadi — bir xil matn qayta sintez qilinmaydi."""
    text = (text or "").strip()
    if not text:
        raise ValueError("matn boʻsh")
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
    fmt = "mp3" if fmt == "mp3" else "wav"
    voice = voice if voice in VOICES else DEF_VOICE
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (_key(text, speed, fmt, voice) + "." + fmt)
    mime = "audio/mpeg" if fmt == "mp3" else "audio/wav"
    if f.exists() and f.stat().st_size > 0:
        return f.read_bytes(), mime
    y, sr = ENG.wave(text, speed, voice)
    raw = y.tobytes()
    args = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0"]
    args += (["-c:a", "libmp3lame", "-b:a", "64k"] if fmt == "mp3" else ["-c:a", "pcm_s16le"])
    args += ["-y", str(f)]
    p = subprocess.run(args, input=raw, capture_output=True, timeout=300)
    if p.returncode != 0 or not f.exists():
        raise RuntimeError((p.stderr or b"").decode()[:200] or "kodlash xatosi")
    return f.read_bytes(), mime


NAMES = {"base": "Ovoza bazaviy ovozi", "fem": "Ovoza ayol ovozi", "male": "Ovoza erkak ovozi",
         "nilufar": "Nilufar (ayol)", "madina": "Madina (ayol)",
         "jasur": "Jasur (erkak)", "bekzod": "Bekzod (erkak)",
         "ru_natasha": "Natasha (ruscha, ayol)", "ru_denis": "Denis (ruscha, erkak)",
         "en_linda": "Linda (inglizcha, ayol)", "en_mike": "Mike (inglizcha, erkak)"}
TEZ = set(LUMO_VOICES) | set(PIPER)   # jonli oʻqishga yetadigan ovozlar


def voice_for(lang, voice=None):
    """Til (uz/ru/en) va ixtiyoriy ovoz boʻyicha mos ovozni tanlaydi."""
    lang = (lang or "uz")[:2]
    if voice in PIPER and PIPER[voice][1] == lang:
        return voice
    if lang in LANG_DEF:
        av = ENG.voices()
        for v in ([voice] if voice in PIPER else []) + [LANG_DEF[lang]] + list(PIPER):
            if v and v in av and PIPER.get(v, ("", ""))[1] == lang:
                return v
        return None
    return voice if voice in VOICES else DEF_VOICE


def status():
    av = ENG.voices()
    return {"tayyor": bool(av), "modellar": str(MODELS), "sr": SR,
            "ovozlar": [{"id": v, "nom": NAMES.get(v, v), "tez": v in TEZ,
                         "til": PIPER[v][1] if v in PIPER else "uz"} for v in av],
            "odatiy": DEF_VOICE if DEF_VOICE in av else (av[0] if av else None),
            "kesh": len(list(CACHE.glob("*"))) if CACHE.exists() else 0,
            "litsenziya": ("base — CC-BY-NC (faqat bepul rejim); fem/male — tijorat ruxsatli; "
                           "Lumo — Apache-2.0; Piper: natasha CC BY 4.0, denis/mike CC0, "
                           "linda (LJSpeech) public domain")}
