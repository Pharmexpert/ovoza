"""10.2.2 · «Aniqlashtirish» navbat ishchisi (alohida xizmat: ovoza-stt.service, past ustuvorlik).
$OVOZA_DATA/stt_jobs/<id>.mp3 + <id>.json (st=queued) → faster-whisper (BuzzASR/uzbek, CTranslate2 int8, 2 oqim) → st=done, text.
Audio qayta ishlangach oʻchiriladi; 24 soatdan eski natijalar oʻchiriladi. Model xotirada faqat ish boʻlganda turadi (10 daqiqa boʻsh — boʻshatiladi)."""
import gc, json, os, subprocess, time
from pathlib import Path
import numpy as np

D = Path(os.environ.get("OVOZA_DATA", "/var/lib/ovoza")) / "stt_jobs"; D.mkdir(exist_ok=True)
MODEL = os.environ.get("OVOZA_STT_MODEL", "/opt/ovoza/stt/buzz_ct2")
THREADS = int(os.environ.get("OVOZA_STT_THREADS", "2"))
_m = None; _last = 0


def model():
    global _m, _last
    if _m is None:
        from faster_whisper import WhisperModel
        _m = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=THREADS, num_workers=1)
    _last = time.time(); return _m


def decode(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, stdin=subprocess.DEVNULL)
    if r.returncode != 0: raise RuntimeError("audio: " + r.stderr.decode()[:200])
    return np.frombuffer(r.stdout, np.float32)


def save(j):
    f = D / f"{j['id']}.json"; t = f.with_suffix(".tmp"); t.write_text(json.dumps(j, ensure_ascii=False), "utf-8"); os.replace(t, f)


def once():
    global _m
    now = time.time()
    for f in D.glob("*.json"):  # tozalash
        try:
            if now - f.stat().st_mtime > 86400: f.unlink(); (D / (f.stem + ".mp3")).unlink(missing_ok=True)
        except Exception: pass
    q = []
    for f in D.glob("*.json"):
        try:
            j = json.loads(f.read_text("utf-8"))
            if j.get("st") == "queued": q.append(j)
            elif j.get("st") == "run" and now - j.get("t0", now) > 3600: j["st"] = "error"; j["err"] = "vaqt tugadi"; save(j)
        except Exception: pass
    if not q:
        if _m is not None and now - _last > 600: _m = None; gc.collect()
        return False
    j = min(q, key=lambda x: x.get("at", 0)); a = D / f"{j['id']}.mp3"
    j["st"] = "run"; j["t0"] = int(now); save(j)
    try:
        x = decode(a); t0 = time.time()
        segs, info = model().transcribe(x, language="uz", beam_size=1, vad_filter=True, condition_on_previous_text=False, no_repeat_ngram_size=3)
        text = " ".join(s.text.strip() for s in segs).strip()
        try:  # 10.2.3: BuzzASR oʻ/gʻ va tutuq belgisini tushirib qoldiradi — lugʻat bilan tiklash
            import sys; sys.path.insert(0, os.path.dirname(MODEL)); import uzfix; text = uzfix.fix(text)
        except Exception: pass
        j.update(st="done", text=text, sec=round(time.time() - t0, 1), dur=round(len(x) / 16000, 1))
    except Exception as e:
        j.update(st="error", err=str(e)[:200])
    finally:
        a.unlink(missing_ok=True)
    save(j); return True


if __name__ == "__main__":
    while True:
        try:
            if not once(): time.sleep(3)
        except Exception as e:
            print("xato", e, flush=True); time.sleep(10)
