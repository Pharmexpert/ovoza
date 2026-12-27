"""Veb platforma uchun diktovka xizmati (2-bosqich) — tinyasr serverda.

APK'da nutqni tanish telefonning oʻzida kechadi. Brauzerda bu imkoniyat yoʻq, shuning uchun audio
shu yerga yuboriladi: ffmpeg uni 16 kHz mono f32 ga oʻgiradi, doimiy ishlab turgan `tinyasrd`
ishchisi matnni qaytaradi. Model har soʻrovda emas, ishchi ishga tushganda bir marta yuklanadi.

Sozlash (muhit oʻzgaruvchilari yoki odatiy yoʻllar):
    OVOZA_ASRD        — tinyasrd ijro fayli (odatda $OVOZA_DATA/bin/tinyasrd)
    OVOZA_ASR_MODELS  — modellar papkasi (odatda $OVOZA_DATA/models)
    OVOZA_ASR_WORKERS — har model uchun ishchilar soni (odatda 2, yadrolarga qarab)
    OVOZA_ASR_THREADS — bitta ishchidagi oqimlar (odatda 2)

Modellar: tiny_uz.tzf.gz (oʻzbekcha), tiny_enruuk.tzf.gz (rus/ingliz/ukrain), silero_vad.onnx[.gz].
Ishchi protokoli: stdin ga «<lang>\\t<f32 fayl yoʻli>», stdout dan bitta JSON qator.
"""
import json
import os
import queue
import subprocess
import tempfile
import threading
import time
from pathlib import Path

DATA = Path(os.environ.get("OVOZA_DATA", "/var/lib/ovoza"))
BIN = Path(os.environ.get("OVOZA_ASRD", DATA / "bin" / "tinyasrd"))
MODELS = Path(os.environ.get("OVOZA_ASR_MODELS", DATA / "models"))
NWORK = int(os.environ.get("OVOZA_ASR_WORKERS", "2"))
NTHREAD = int(os.environ.get("OVOZA_ASR_THREADS", "2"))

# til → (model fayli, tinyasr til kodi)
LANGS = {
    "uz": ("tiny_uz", "uz-Latn"),
    "ru": ("tiny_enruuk", "ru"),
    "en": ("tiny_enruuk", "en"),
    "uk": ("tiny_enruuk", "uk"),
}
# bir soʻrovdagi eng uzun audio, soniyada
MAX_SEC = {"guest": 120, "user": 600}
# kunlik chegara, soniyada
DAY_SEC = {"guest": 600, "user": 3600}

# tinyasr oʻzbekchani ş/ç/ö/ğ bilan yozadi — ilovadagi TinyRec.java bilan bir xil tuzatamiz
UZFIX = str.maketrans({
    "\u015f": "sh", "\u015e": "Sh", "\u0163": "sh", "\u0162": "Sh",
    "\u00e7": "ch", "\u00c7": "Ch",
    "\u00f6": "o\u02bb", "\u00d6": "O\u02bb",
    "\u011f": "g\u02bb", "\u011e": "G\u02bb",
})


def uzfix(text):
    """Model chiqargan turkcha harflarni oʻzbek imlosiga keltiradi."""
    return (text or "").translate(UZFIX)


def _model_path(stem):
    for ext in (".tzf.gz", ".tzf"):
        p = MODELS / (stem + ext)
        if p.exists():
            return p
    return None


def _vad_path():
    for name in ("silero_vad.onnx.gz", "silero_vad.onnx"):
        p = MODELS / name
        if p.exists():
            return p
    return None


class Worker:
    """Bitta tinyasrd jarayoni. Model yuklangandan keyin qayta-qayta ishlatiladi."""

    def __init__(self, model, vad, threads=NTHREAD):
        self.p = subprocess.Popen(
            [str(BIN), str(model), str(vad), str(threads)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, bufsize=1,
        )
        line = self.p.stdout.readline()           # {"ready":true,...}
        if not line or '"ready"' not in line:
            raise RuntimeError("tinyasrd ishga tushmadi")
        self.lock = threading.Lock()

    def alive(self):
        return self.p.poll() is None

    def run(self, lang, f32path, timeout=180):
        with self.lock:
            self.p.stdin.write("%s\t%s\n" % (lang, f32path))
            self.p.stdin.flush()
            line = self.p.stdout.readline()
        if not line:
            raise RuntimeError("ishchi javob bermadi")
        return json.loads(line)

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=5)
        except Exception:
            try:
                self.p.kill()
            except Exception:
                pass


class Pool:
    """Model boʻyicha ishchilar hovuzi. Birinchi soʻrovda ishga tushadi."""

    def __init__(self):
        self.pools = {}                 # stem → queue.Queue[Worker]
        self.lock = threading.Lock()

    def _pool(self, stem):
        with self.lock:
            q = self.pools.get(stem)
            if q is not None:
                return q
            model, vad = _model_path(stem), _vad_path()
            if not model or not vad:
                raise RuntimeError("model topilmadi: %s" % stem)
            q = queue.Queue()
            for _ in range(max(1, NWORK)):
                q.put(Worker(model, vad))
            self.pools[stem] = q
            return q

    def transcribe(self, lang, f32path, wait=30):
        stem, code = LANGS.get(lang, LANGS["uz"])
        q = self._pool(stem)
        w = q.get(timeout=wait)
        try:
            if not w.alive():                     # yiqilgan boʻlsa — yangisini tuzamiz
                w = Worker(_model_path(stem), _vad_path())
            r = w.run(code, f32path)
        finally:
            q.put(w)
        if not r.get("ok"):
            raise RuntimeError(r.get("err") or "tanish xatosi")
        text = r.get("text") or ""
        return {"text": uzfix(text) if lang == "uz" else text, "sec": r.get("sec", 0)}

    def status(self):
        return {
            "bin": str(BIN), "bin_bor": BIN.exists(),
            "modellar": sorted(p.name for p in MODELS.glob("tiny_*.tzf*")) if MODELS.exists() else [],
            "vad": bool(_vad_path()),
            "hovuzlar": {k: v.qsize() for k, v in self.pools.items()},
            "ishchi": NWORK, "oqim": NTHREAD,
        }


POOL = Pool()


def to_f32(raw, max_sec):
    """Brauzerdan kelgan audioni (webm/ogg/mp4/wav) 16 kHz mono f32le xom fayliga oʻgiradi."""
    fd, out = tempfile.mkstemp(suffix=".f32")
    os.close(fd)
    p = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
         "-i", "pipe:0", "-t", str(int(max_sec)), "-ac", "1", "-ar", "16000",
         "-af", "dynaudnorm=p=0.9", "-f", "f32le", "-y", out],
        input=raw, capture_output=True, timeout=120,
    )
    if p.returncode != 0 or not os.path.getsize(out):
        os.unlink(out)
        raise RuntimeError((p.stderr or b"").decode()[:200] or "audio oʻqilmadi")
    return out


def seconds_of(f32path):
    return os.path.getsize(f32path) / 4.0 / 16000.0


def recognise(raw, lang="uz", role="guest", wait=30, max_sec=None):
    """Audio baytlaridan matn. Chaqiruvchi limitlarni oldindan tekshiradi.

    `wait` — hovuzdan ishchi kutish vaqti. Oraliq (jonli) soʻrov uchun u qisqa
    boʻladi: ishchi band boʻlsa, oraliq natija kutmasdan boʻsh qaytadi va
    YAKUNIY soʻrovga yoʻl beradi. Aks holda oraliq soʻrovlar ikkala ishchini
    egallab, yakuniy soʻrov 30 soniya kutgach xato berardi (Akmal, 27.12).
    `max_sec` — shu soʻrov uchun audio uzunligi chegarasi.
    """
    lim = int(max_sec or MAX_SEC.get(role, MAX_SEC["guest"]))
    f32 = to_f32(raw, lim)
    try:
        sec = seconds_of(f32)
        t0 = time.time()
        r = POOL.transcribe(lang, f32, wait=wait)
        r["audio_sec"] = round(sec, 2)
        r["jami_sec"] = round(time.time() - t0, 3)
        return r
    finally:
        try:
            os.unlink(f32)
        except Exception:
            pass
