"""Ovoza 10.0 App API: /api/config kengaytmasi, profil, manbalar, kontent paketlari, DjVu→PDF, OCR tessdata, haftalik statistika.

Jadvallar: sources, packs, news, stats; accounts.profile_json (migratsiya ALTER TABLE).
Fayllar: $OVOZA_DATA/packs/<id>.json, $OVOZA_DATA/tessdata/<lang>.traineddata (deploy skripti yuklaydi).
"""
import hashlib, json, os, re, secrets, shutil, subprocess, tempfile, time
from pathlib import Path

from fastapi import HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask

from .app import CONFIG_EXTRA, DATA, _secret, app, audit, db, get_cfg, ip, limited
from .control import DEV_RE, acct_of, now
from . import filesweb, libweb, netget, syncweb, webauth

PACKS = DATA / "packs"; PACKS.mkdir(exist_ok=True)
TESS = Path(os.environ.get("OVOZA_TESSDATA", DATA / "tessdata")); TESS.mkdir(exist_ok=True)
LANGS = ("uz", "ru", "en")
MODES = ("pro", "simple", "kids", "elder")
LEVELS = ("", "A1", "A2", "B1", "B2", "C1", "C2")
PACK_KINDS = ("dict", "course", "text", "news")
SOURCE_KINDS = ("web", "opds")
CONVERT_MAX = 100 * 1024 * 1024

# /api/config qoʻshimcha maydonlarining odatiy qiymatlari (panel → /content da tahrirlanadi, config jadvalida 'app' kaliti ostida saqlanadi)
DEFAULT_FEATURES = {"ocr": True, "sources": True, "djvu": True, "packs": True, "stats": True, "news": True, "google": True, "placement": True}
DEFAULT_ONBOARDING = {
    "purposes": [
        {"id": "study", "uz": "Oʻqish va taʼlim", "ru": "Учёба", "en": "Study"},
        {"id": "work", "uz": "Ish va hujjatlar", "ru": "Работа и документы", "en": "Work and documents"},
        {"id": "lang", "uz": "Til oʻrganish", "ru": "Изучение языка", "en": "Language learning"},
        {"id": "books", "uz": "Kitob oʻqish va tinglash", "ru": "Чтение и аудиокниги", "en": "Reading and audiobooks"},
        {"id": "notes", "uz": "Ovozli qaydlar", "ru": "Голосовые заметки", "en": "Voice notes"},
        {"id": "access", "uz": "Koʻrish/oʻqish qiyinligi", "ru": "Трудности со зрением/чтением", "en": "Vision or reading difficulty"},
    ],
    "modes": [
        {"id": "pro", "uz": "Professional", "ru": "Профессиональный", "en": "Professional", "min": 0, "max": 0},
        {"id": "simple", "uz": "Oddiy", "ru": "Простой", "en": "Simple", "min": 0, "max": 0},
        {"id": "kids", "uz": "Bolalar", "ru": "Детский", "en": "Kids", "min": 0, "max": 11},
        {"id": "elder", "uz": "Keksalar", "ru": "Для старшего возраста", "en": "Seniors", "min": 60, "max": 0},
    ],
}
# Odatiy manbalar (15.10.2026 da tekshirildi: library.ziyonet.uz 200, mutolaa.com 200, natlib.uz 200, Gutenberg OPDS 200,
# Standard Ebooks OPDS 401 (obunachilar uchun) → veb sahifa, Feedbooks jamoat-mulki feedi yoʻq → umumiy OPDS ildizi)
DEFAULT_SOURCES = [
    ("ziyonet", "ZiyoNET kutubxonasi", "Oʻzbekiston taʼlim portalining elektron kutubxonasi: darsliklar, badiiy va ilmiy adabiyot (PDF).",
     "https://library.ziyonet.uz", "web", "uz", "📚", 1),
    ("mutolaa", "Mutolaa", "Oʻzbek tilidagi audio va elektron kitoblar kutubxonasi.", "https://mutolaa.com/uz", "web", "uz", "🎧", 1),
    ("natlib", "Oʻzbekiston Milliy kutubxonasi", "Alisher Navoiy nomidagi Milliy kutubxona elektron resurslari va raqamli toʻplamlari.",
     "https://www.natlib.uz", "web", "uz", "🏛️", 1),
    ("gutenberg", "Project Gutenberg (OPDS)", "70 000 dan ortiq bepul jamoat-mulki kitoblar (EPUB) — ingliz, rus va boshqa tillarda.",
     "https://www.gutenberg.org/ebooks.opds/", "opds", "en", "📖", 1),
    ("standardebooks", "Standard Ebooks", "Sifatli bezatilgan bepul jamoat-mulki EPUB kitoblar (ingliz tilida).",
     "https://standardebooks.org/ebooks", "web", "en", "✒️", 1),
    ("feedbooks", "Feedbooks (OPDS)", "Feedbooks/Cantook OPDS katalogi — jamoat-mulki boʻlimi bepul.",
     "https://catalog.feedbooks.com/catalog/index.atom", "opds", "en", "🗂️", 1),
]


def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY, title TEXT, desc TEXT, url TEXT, kind TEXT, lang TEXT, icon TEXT,
            free INTEGER DEFAULT 1, active INTEGER DEFAULT 1, ord INTEGER DEFAULT 0, upd INTEGER);
        CREATE TABLE IF NOT EXISTS packs(id TEXT PRIMARY KEY, title TEXT, kind TEXT, ver INTEGER DEFAULT 1, size INTEGER, lang TEXT, sha TEXT,
            at INTEGER, active INTEGER DEFAULT 1, n INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS news(id INTEGER PRIMARY KEY AUTOINCREMENT, t_uz TEXT, t_ru TEXT, t_en TEXT, b_uz TEXT, b_ru TEXT, b_en TEXT,
            url TEXT, at INTEGER, active INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS stats(devh TEXT, day TEXT, xp INTEGER, min INTEGER, words INTEGER, dict INTEGER, read INTEGER, err TEXT, at INTEGER,
            PRIMARY KEY(devh, day));
        """)
        for col in ("profile_json TEXT", "profile_upd INTEGER DEFAULT 0"):
            try:
                c.execute(f"ALTER TABLE accounts ADD COLUMN {col}")
            except Exception:
                pass
        if c.execute("SELECT COUNT(*) FROM sources").fetchone()[0] == 0:
            for i, (sid, t, d, u, k, l, ic, fr) in enumerate(DEFAULT_SOURCES):
                c.execute("INSERT INTO sources VALUES(?,?,?,?,?,?,?,?,1,?,?)", (sid, t, d, u, k, l, ic, fr, i, now()))


init()


# ======================= /api/config kengaytmasi =======================
def cfg_features(cfg):
    f = dict(DEFAULT_FEATURES); f.update(cfg.get("features") or {})
    return {k: bool(v) for k, v in f.items()}


def cfg_onboarding(cfg):
    o = cfg.get("onboarding") or {}
    return {"purposes": o.get("purposes") or DEFAULT_ONBOARDING["purposes"], "modes": o.get("modes") or DEFAULT_ONBOARDING["modes"]}


def google_client_id(cfg):
    if cfg.get("googleClientId"):
        return cfg["googleClientId"]
    auds = [a.strip() for a in os.environ.get("OVOZA_GOOGLE_AUDS", "").split(",") if a.strip()]
    if auds:
        return auds[0]
    from .control import GOOGLE_WEB_CLIENT
    return os.environ.get("GOOGLE_CLIENT_ID", "") or GOOGLE_WEB_CLIENT


def news_list(limit=10):
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM news WHERE active=1 ORDER BY at DESC LIMIT ?", (limit,))]
    return [{"id": r["id"], "at": r["at"], "url": r["url"] or "",
             "title": {"uz": r["t_uz"] or "", "ru": r["t_ru"] or "", "en": r["t_en"] or ""},
             "body": {"uz": r["b_uz"] or "", "ru": r["b_ru"] or "", "en": r["b_en"] or ""}} for r in rows]


def versions():
    with db() as c:
        q = lambda s: c.execute(s).fetchone()[0] or 0
        return {"sources": q("SELECT MAX(upd) FROM sources WHERE active=1"), "packs": q("SELECT MAX(at) FROM packs WHERE active=1"),
                "news": q("SELECT MAX(at) FROM news WHERE active=1")}


def config_extra(cfg):
    v = versions()
    out = {"googleClientId": google_client_id(cfg), "features": cfg_features(cfg),
            "minCode": int(cfg.get("minCode") or 0), "news": news_list(), "newsVer": v["news"], "sourcesVer": v["sources"], "packsVer": v["packs"],
            "versions": v}
    # 10.1.4: onboarding roʻyxati faqat administrator panelda oʻzi saqlagan boʻlsa yuboriladi — aks holda ilova oʻz
    # (toʻliq, ikonli, til bosqichlariga bogʻlangan) roʻyxatidan foydalanadi. Oldin standart roʻyxat ilovaniki ustiga yozilib, til/daraja bosqichlari tushib qolardi.
    o = cfg.get("onboarding") or {}
    if o.get("purposes") or o.get("modes"):
        out["onboarding"] = cfg_onboarding(cfg)
    return out


CONFIG_EXTRA.append(config_extra)


# ======================= Profil =======================
def clean_profile(p):
    """Ilovadan kelgan profilni tozalash: faqat ruxsat etilgan maydonlar, cheklangan uzunlik/qiymatlar."""
    p = p if isinstance(p, dict) else {}
    y = time.gmtime().tm_year
    by = p.get("birthYear"); by = int(by) if isinstance(by, (int, float)) and 1900 <= int(by) <= y else 0
    levels = p.get("levels") if isinstance(p.get("levels"), dict) else {}
    goal = p.get("goal") if isinstance(p.get("goal"), dict) else {}
    try:
        months = max(0, min(int(goal.get("months") or 0), 60))
    except Exception:
        months = 0
    return {
        "name": str(p.get("name") or "")[:60].strip(),
        "gender": p.get("gender") if p.get("gender") in ("m", "f") else "",
        "birthYear": by,
        "lang": p.get("lang") if p.get("lang") in LANGS else "uz",
        "purposes": [str(x)[:20] for x in p.get("purposes", []) if isinstance(x, str)][:10] if isinstance(p.get("purposes"), list) else [],
        "levels": {k: (levels.get(k) if levels.get(k) in LEVELS else "") for k in LANGS},
        "goal": {"lang": goal.get("lang") if goal.get("lang") in LANGS else "en", "level": goal.get("level") if goal.get("level") in LEVELS[1:] else "",
                 "months": months},
        "mode": p.get("mode") if p.get("mode") in MODES else "pro",
        "avatar": str(p.get("avatar") or "")[:200],
    }


@app.post("/api/profile")
async def api_profile(req: Request):
    j = await req.json(); dev = str(j.get("dev", "")); op = j.get("op", "get")
    if not DEV_RE.match(dev) or limited("pf:" + dev, 60, 3600):
        return {"ok": False, "err": "bad"}
    email = acct_of(j.get("token"), dev)
    if not email:
        return JSONResponse({"ok": False, "err": "auth"}, 401)
    with db() as c:
        r = c.execute("SELECT profile_json, profile_upd FROM accounts WHERE email=?", (email,)).fetchone()
        if not r:
            return JSONResponse({"ok": False, "err": "auth"}, 401)
        if op == "set":
            prof = clean_profile(j.get("profile")); upd = now()
            c.execute("UPDATE accounts SET profile_json=?, profile_upd=?, last=? WHERE email=?", (json.dumps(prof, ensure_ascii=False), upd, upd, email))
            return {"ok": True, "profile": prof, "updated": upd}
        prof = json.loads(r["profile_json"]) if r["profile_json"] else None
        return {"ok": True, "profile": prof, "updated": r["profile_upd"] or 0, "email": email}


# ======================= Manbalar =======================
def source_rows(lang="", only_active=True):
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM sources ORDER BY ord, title")]
    out = []
    for r in rows:
        if only_active and not r["active"]:
            continue
        if lang and r["lang"] not in (lang, "all", ""):
            continue
        out.append(r)
    return out


@app.get("/api/sources")
def api_sources(lang: str = ""):
    lang = lang if lang in LANGS else ""
    rows = source_rows(lang)
    return {"ok": True, "ver": versions()["sources"],
            "sources": [{"id": r["id"], "title": r["title"], "desc": r["desc"] or "", "url": r["url"], "kind": r["kind"], "lang": r["lang"],
                         "icon": r["icon"] or "", "free": bool(r["free"])} for r in rows]}


# ======================= Paketlar =======================
def validate_pack(data):
    """Paket JSON: {kind:'dict',entries:[...]} | {kind:'course',lessons:[...]} | {kind:'text'|'news',items:[...]} → (kind, n)."""
    if not isinstance(data, dict):
        raise ValueError("Paket JSON obyekti boʻlishi kerak")
    kind = data.get("kind")
    if kind not in PACK_KINDS:
        raise ValueError("kind faqat dict | course | text | news")
    key = {"dict": "entries", "course": "lessons", "text": "items", "news": "items"}[kind]
    lst = data.get(key)
    if not isinstance(lst, list) or not lst:
        raise ValueError(f"«{kind}» uchun «{key}» roʻyxati boʻsh boʻlmasligi kerak")
    if kind == "dict" and not all(isinstance(x, dict) and x.get("en") for x in lst[:100]):
        raise ValueError("dict: har yozuvda «en» maydoni kerak ({en,uz,ru,pos,lvl,t,ex})")
    if kind in ("text", "news") and not all(isinstance(x, dict) and x.get("title") for x in lst[:100]):
        raise ValueError(f"{kind}: har yozuvda «title» kerak")
    if kind == "course" and not all(isinstance(x, dict) and (x.get("title") or x.get("id")) for x in lst[:100]):
        raise ValueError("course: har darsda «title» yoki «id» kerak")
    return kind, len(lst)


@app.get("/api/packs")
def api_packs(req: Request, since: int = 0, lang: str = ""):
    with db() as c:
        # 10.1.4: har doim toʻliq faol roʻyxat (ilova id/ver boʻyicha solishtiradi) — «since» filtri oʻrnatilmagan eski paketlarni yoʻqotardi
        rows = [dict(r) for r in c.execute("SELECT * FROM packs WHERE active=1 ORDER BY at DESC")]
    return {"ok": True, "ver": versions()["packs"],
            "packs": [{"id": r["id"], "title": r["title"], "kind": r["kind"], "ver": r["ver"], "size": r["size"], "lang": r["lang"] or "",
                       "n": r["n"], "sha": r["sha"], "at": r["at"], "url": f"/pack/{r['id']}.json"} for r in rows
                      if not lang or r["lang"] in (lang, "all", "")]}


@app.get("/api/pack/{pid}.json")
def api_pack(pid: str):
    if not re.match(r"^[A-Za-z0-9_-]{1,40}$", pid):
        raise HTTPException(404)
    with db() as c:
        r = c.execute("SELECT * FROM packs WHERE id=? AND active=1", (pid,)).fetchone()
    f = PACKS / f"{pid}.json"
    if not r or not f.exists():
        raise HTTPException(404)
    return FileResponse(f, media_type="application/json", headers={"Cache-Control": "public, max-age=3600", "ETag": f'"{r["sha"]}"'})


# ======================= DjVu → PDF =======================
def ddjvu_path():
    return shutil.which("ddjvu")


@app.post("/api/convert")
async def api_convert(req: Request):
    """multipart: file (DjVu), dev → application/pdf. ddjvu (djvulibre-bin) boʻlmasa 503 {ok:false,err:'noconv'}."""
    exe = ddjvu_path()
    if not exe:
        return JSONResponse({"ok": False, "err": "noconv"}, 503)
    form = await req.form(); dev = str(form.get("dev", ""))
    if not DEV_RE.match(dev):
        return JSONResponse({"ok": False, "err": "dev"}, 400)
    if limited("cv:" + dev, 5, 3600) or limited("cvi:" + ip(req), 20, 3600):
        return JSONResponse({"ok": False, "err": "rate"}, 429)
    up = form.get("file")
    if up is None or not hasattr(up, "read"):
        return JSONResponse({"ok": False, "err": "file"}, 400)
    tmpdir = tempfile.mkdtemp(prefix="ovoza-djvu-")
    src = Path(tmpdir) / "in.djvu"; dst = Path(tmpdir) / "out.pdf"; n = 0
    try:
        with src.open("wb") as o:
            while True:
                b = await up.read(1 << 20)
                if not b:
                    break
                if n == 0 and not b.startswith(b"AT&TFORM"):
                    shutil.rmtree(tmpdir, ignore_errors=True)
                    return JSONResponse({"ok": False, "err": "format"}, 400)
                n += len(b); o.write(b)
                if n > CONVERT_MAX:
                    shutil.rmtree(tmpdir, ignore_errors=True)
                    return JSONResponse({"ok": False, "err": "size"}, 413)
        try:
            p = subprocess.run([exe, "-format=pdf", "-quality=80", str(src), str(dst)], capture_output=True, timeout=180)
        except subprocess.TimeoutExpired:
            shutil.rmtree(tmpdir, ignore_errors=True)
            return JSONResponse({"ok": False, "err": "timeout"}, 504)
        if p.returncode != 0 or not dst.exists():
            shutil.rmtree(tmpdir, ignore_errors=True)
            return JSONResponse({"ok": False, "err": "convert", "msg": p.stderr.decode(errors="replace")[-200:]}, 422)
        name = re.sub(r"[^A-Za-z0-9._-]", "_", (getattr(up, "filename", "") or "book.djvu").rsplit(".", 1)[0])[:60] + ".pdf"
        return FileResponse(dst, media_type="application/pdf", filename=name, background=BackgroundTask(shutil.rmtree, tmpdir, True))
    except Exception:
        shutil.rmtree(tmpdir, ignore_errors=True)
        raise


# ======================= OCR tessdata =======================
@app.get("/api/ocr/{lang}.traineddata")
def api_ocr(lang: str):
    if not re.match(r"^[a-z_]{2,20}$", lang):
        raise HTTPException(404)
    f = TESS / f"{lang}.traineddata"
    if not f.is_file():
        raise HTTPException(404)
    return FileResponse(f, media_type="application/octet-stream", filename=f"{lang}.traineddata", headers={"Cache-Control": "public, max-age=86400"})


TESS_BEST = TESS / "best"


@app.get("/api/ocr/best/{lang}.traineddata")
def api_ocr_best(lang: str):
    """10.1.5: aniq LSTM modellar (tessdata_best). Fayl boʻlmasa — 404 (ilova GitHub zaxirasiga oʻtadi)."""
    if not re.match(r"^[a-z_]{2,20}$", lang):
        raise HTTPException(404)
    f = TESS_BEST / f"{lang}.traineddata"
    if not f.is_file():
        raise HTTPException(404)
    return FileResponse(f, media_type="application/octet-stream", filename=f"{lang}.traineddata", headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/ocr")
def api_ocr_list():
    return {"ok": True, "langs": sorted(p.stem for p in TESS.glob("*.traineddata")),
            "best": sorted(p.stem for p in TESS_BEST.glob("*.traineddata")) if TESS_BEST.is_dir() else []}


# ======================= Haftalik statistika =======================
def dev_hash(dev):
    return hashlib.sha256((dev + "|" + _secret()).encode()).hexdigest()[:16]


@app.post("/api/stats")
async def api_stats(req: Request):
    """{dev, token?, week:{days:[{d:'YYYY-MM-DD', xp, min, words, dict, read, err:{...}}]}} → {ok}. Anonim: qurilma xeshlanadi."""
    j = await req.json(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev):
        return {"ok": False, "err": "dev"}
    if limited("st:" + dev, 24, 86400) or limited("sti:" + ip(req), 500, 86400):
        return JSONResponse({"ok": False, "err": "rate"}, 429)
    days = (j.get("week") or {}).get("days") if isinstance(j.get("week"), dict) else None
    if not isinstance(days, list):
        return {"ok": False, "err": "week"}
    h = dev_hash(dev); n = 0
    with db() as c:
        for d in days[:14]:
            if not isinstance(d, dict) or not re.match(r"^\d{4}-\d{2}-\d{2}$", str(d.get("d", ""))):
                continue
            num = lambda k: max(0, min(int(d.get(k) or 0), 10 ** 7)) if isinstance(d.get(k), (int, float)) else 0
            err = json.dumps(d.get("err"), ensure_ascii=False)[:2000] if isinstance(d.get("err"), dict) else "{}"
            c.execute("INSERT OR REPLACE INTO stats VALUES(?,?,?,?,?,?,?,?,?)", (h, d["d"], num("xp"), num("min"), num("words"), num("dict"), num("read"), err, now()))
            n += 1
        c.execute("DELETE FROM stats WHERE at<?", (now() - 400 * 86400,))
    return {"ok": True, "saved": n}


# ======================= Model roʻyxati (ilova yuklab olishdan oldin xesh/hajmni tekshiradi) =======================
MODELS_DEFAULT = {
    "nllb_enc": {"url": "https://huggingface.co/Xenova/nllb-200-distilled-600M/resolve/main/onnx/encoder_model_quantized.onnx",
                 "sha256": "5cde664eacba07a62f198857ec6c06e09572b1ebb77c8137f1fa99ac604a3a28", "size": 419120483},
    "nllb_dec": {"url": "https://huggingface.co/Xenova/nllb-200-distilled-600M/resolve/main/onnx/decoder_model_merged_quantized.onnx",
                 "sha256": "dd66608c2a4194e78f95548fa0e64f24302303698c5b09fa8e1f9e16ec00676b", "size": 475505771},
    "mms_uz": {"url": "https://huggingface.co/davron112/mms-tts-uzb-cyrl-onnx/resolve/main/onnx/model.onnx",
               "sha256": "13800c7f9d6abce31c7471e5677576a9cbd97e895825d42e0a716d28172d0a68", "size": 114291987},
    "uz_text": {"url": None, "sha256": "4de11dec69ea3eeb64fe02b62828d33f1824efea134ecb10fb8ce0b3fdb6259f", "size": 29066085},
    # 10.1.3: dekoder v3 (Colab 8000-qadam: DNSMOS P808 3,34→3,54, WER 16,3%→14,3%); eski fayl uz_dec_hq.onnx ham qoladi
    # 10.2: «Yangi ovoz (sinov)» — Ovoza bazaviy modeli (noldan oʻqitilgan; model yangilanganda shu yerda versiya almashtiriladi)
    "uz_base": {"url": "https://ovoza.cloud/ovoza/api/model/uz_base1.onnx", "sha256": "7e1f019aabfa8d7f45e48683252e33c428f3fd2fecb22e31407bbadc591fdd9d", "size": 61328067},
    "uz_dec_hq": {"url": "https://ovoza.cloud/ovoza/api/model/uz_dec_hq3.onnx", "sha256": "77484f74641298f70fce20b4669b213e8616b42a52d7d9c915b031032087c37c", "size": 28751064},
    # 10.3: Ovoza ayol ovozi (Navoiy oqituvchi-shogird, 24 kHz, f24 100k, fp16)
    "uz_fem": {"url": "https://ovoza.cloud/ovoza/api/model/uz_fem1.onnx", "sha256": "b2cd6d404e816ab29739a260fb4035db7d07265ffc48a7db195c5decc111a54e", "size": 57859184}, "uz_male": {"url": "https://ovoza.cloud/ovoza/api/model/uz_male1.onnx", "sha256": "ec38c94a425a79ad83c3dbb6d536a0bf8a1ad5b981ff291aa8d4491d911431d5", "size": 57859184},
    # 11.17: Ovoza ovozlari (Nilufar, Madina, Jasur, Bekzod) telefonda INTERNETSIZ — Lumo ONNX.
    # Ikkita fayl: enc (tokenlar → holat) va dec (kadrlar → toʻlqin). Jami 46 MB, toʻrttala ovoz birga.
    "lumo_enc": {"url": "https://ovoza.cloud/ovoza/api/model/lumo_enc.onnx",
                 "sha256": "2152cf76a4241abfcb0fb66c63f022bf9542372031f47eda7a4d87a011192881", "size": 15539476},
    "lumo_dec": {"url": "https://ovoza.cloud/ovoza/api/model/lumo_dec.onnx",
                 "sha256": "a9ab96feea3de56d3ab5cdfa97d66cc99b3df24c6d10c80fe8b9bdc17e1c17c6", "size": 30654758},
}


@app.get("/api/models.json")
def api_models():
    """Panel sozlamalaridagi `models` (JSON) ustunlik qiladi; boʻlmasa oʻrnatilgan roʻyxat."""
    out = dict(MODELS_DEFAULT)
    try:
        m = get_cfg().get("models")
        if isinstance(m, dict):
            for k, v in m.items():
                if isinstance(v, dict) and "size" in v:
                    out[k] = {"url": v.get("url"), "sha256": v.get("sha256"), "size": int(v["size"])}
    except Exception:
        pass
    return out


# ---------------- 10.0: ovoz modelini GPU bulutda (Colab) oʻqitish uchun fayl almashinuvi ----------------
# Faqat $OVOZA_DATA/train.token dagi token bilan (X-Train-Token sarlavhasi yoki ?t=). Nomlar: [A-Za-z0-9._-], ≤ 120 MB.
TRAIN = DATA / "train"; TRAIN.mkdir(exist_ok=True)
TRAIN_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$")
TRAIN_MAX = 120 * 1024 * 1024


def _train_ok(req: Request) -> bool:
    f = DATA / "train.token"
    if not f.exists():
        return False
    want = f.read_text().strip()
    got = req.headers.get("x-train-token") or req.query_params.get("t") or ""
    return bool(want) and secrets.compare_digest(want, got)


@app.put("/api/train/f/{name}")
async def train_put(name: str, req: Request):
    if not _train_ok(req) or not TRAIN_NAME.match(name):
        raise HTTPException(403, "ruxsat yoʻq")
    tmp = TRAIN / (name + ".part"); n = 0
    with open(tmp, "wb") as o:
        async for chunk in req.stream():
            n += len(chunk)
            if n > TRAIN_MAX:
                o.close(); tmp.unlink(missing_ok=True); raise HTTPException(413, "juda katta")
            o.write(chunk)
    tmp.replace(TRAIN / name)
    return {"ok": True, "name": name, "size": n, "sha256": hashlib.sha256((TRAIN / name).read_bytes()).hexdigest()}


@app.get("/api/train/f/{name}")
def train_get(name: str, req: Request):
    if not _train_ok(req) or not TRAIN_NAME.match(name) or not (TRAIN / name).is_file():
        raise HTTPException(404, "topilmadi")
    return FileResponse(TRAIN / name, media_type="application/octet-stream")


@app.get("/api/train/ls")
def train_ls(req: Request):
    if not _train_ok(req):
        raise HTTPException(403, "ruxsat yoʻq")
    return {"ok": True, "files": [{"name": p.name, "size": p.stat().st_size, "mtime": int(p.stat().st_mtime)} for p in sorted(TRAIN.iterdir()) if p.is_file() and not p.name.endswith(".part")],
            "disk_free": shutil.disk_usage(TRAIN).free, "cpu": os.cpu_count()}


@app.get("/api/train/tickets")
def train_tickets(req: Request, cat: str = "bug", n: int = 30):
    """Dasturchi uchun: oxirgi xato hisobotlari (diag bilan). Faqat train.token egasi."""
    if not _train_ok(req):
        raise HTTPException(403, "ruxsat yo'q")
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT id, cat, text, ver, lang, ch, diag, at, status FROM tickets WHERE cat=? ORDER BY id DESC LIMIT ?", (cat, max(1, min(n, 100))))]
    return {"ok": True, "tickets": rows}


# ======================= Bosh sahifa va SEO (17.10.2026) =======================
from fastapi.responses import HTMLResponse as _H, PlainTextResponse as _P, Response as _R
_STATIC = Path(__file__).parent / "static"


@app.get("/home", response_class=_H)
def site_home():
    return _H((_STATIC / "home.html").read_text("utf-8"), headers={"Cache-Control": "public, max-age=3600"})


# SEO (22.10.2026): «nusxa, kanonik tanlanmagan» — har bir sahifaga Link: rel=canonical sarlavhasi (soʻrov parametrlarisiz)
_CANON = {"/home": "https://ovoza.cloud/", "/privacy": "https://ovoza.cloud/privacy", "/terms": "https://ovoza.cloud/terms", "/delete-account": "https://ovoza.cloud/delete-account"}


@app.middleware("http")
async def _canon_hdr(request: Request, call_next):
    resp = await call_next(request)
    p, rp = request.scope.get("path", ""), request.scope.get("root_path", "")  # xizmat --root-path /ovoza bilan ishlaydi
    c = _CANON.get(p[len(rp):] if rp and p.startswith(rp) else p)
    if c and request.method in ("GET", "HEAD"):
        resp.headers["Link"] = f'<{c}>; rel="canonical"'
    return resp


@app.get("/robots.txt", response_class=_P)
def site_robots():
    return _P("User-agent: *\nAllow: /$\nAllow: /privacy\nAllow: /terms\nAllow: /delete-account\nDisallow: /ovoza/\nDisallow: /api/\nSitemap: https://ovoza.cloud/sitemap.xml\n")


@app.get("/sitemap.xml")
def site_map():
    d = time.strftime("%Y-%m-%d")
    urls = "".join(f"<url><loc>https://ovoza.cloud{p}</loc><lastmod>{d}</lastmod></url>" for p in ("/", "/privacy", "/terms", "/delete-account"))
    return _R('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>", media_type="application/xml")


# ======================= 10.1: oflayn ovoz modellari (ilova kerak boʻlganda yuklab oladi) =======================
_MODEL_NAMES = {"uz_text.onnx", "uz_dec_hq.onnx", "uz_dec_hq3.onnx", "uz_dec_fast.onnx"}


@app.get("/api/model/{name}")
def model_file(name: str, req: Request):
    if (name not in _MODEL_NAMES and not re.match(r"^uz_(base|fem|male)\d{1,4}\.onnx$", name)
            and not re.match(r"^tiny_[a-z]{2,8}\.tzf\.gz$", name)
            and not re.match(r"^lumo_(enc|dec)\.onnx$", name)):   # 11.17: oflayn Ovoza ovozlari  # 10.3: «Yangi ovoz (sinov)», ayol va erkak ovozlari versiyalari
        raise HTTPException(404, "topilmadi")
    for d in (DATA / "models", DATA / "lumo_dl", DATA / "train"):
        f = d / name
        if f.is_file():
            # 11.18: oldindan siqilgan nusxa (.gz) boʻlsa — yoʻqotishsiz, ≈15 % kam trafik.
            # Faqat mijoz gzip qabul qilsa va Range soʻramasa. HttpURLConnection ham,
            # brauzer ham uni shaffof ochadi: saqlangan faylning hajmi va sha256 oʻzgarmaydi,
            # protsessor esa band boʻlmaydi — siqish oldindan bir marta bajarilgan.
            gz = f.parent / (f.name + ".gz")
            ae = (req.headers.get("accept-encoding") or "").lower()
            if (not name.endswith(".gz") and "gzip" in ae
                    and not req.headers.get("range") and gz.is_file()):
                return FileResponse(gz, media_type="application/octet-stream", filename=name,
                                    headers={"Cache-Control": "public, max-age=86400",
                                             "Content-Encoding": "gzip",
                                             "Vary": "Accept-Encoding"})
            return FileResponse(f, media_type="application/octet-stream", filename=name, headers={"Cache-Control": "public, max-age=86400", "Vary": "Accept-Encoding"})
    raise HTTPException(404, "topilmadi")


@app.get("/delete-account", response_class=_H)
def site_delete_account():
    return _H((Path(__file__).parent / "static" / "delete-account.html").read_text("utf-8"))


# ======================= Hisobni o'chirish (Google Play talabi) =======================
@app.post("/api/account/delete")
async def api_account_delete(req: Request):
    """Ilova ichidan hisobni va unga bog'liq ma'lumotlarni o'chirish.
    O'chiriladi: hisob (email, profil), qurilma bog'lanishlari, statistika, murojaatlar va javoblar, ping/kunlik yozuvlar.
    Saqlanadi: to'lov yozuvlari (purchases) va kirish kodlari — qonun va Google Play talabi bo'yicha."""
    j = await req.json(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev) or limited("ad:" + dev, 5, 3600):
        return {"ok": False, "err": "bad"}
    email = acct_of(j.get("token"), dev)
    if not email:
        return JSONResponse({"ok": False, "err": "auth"}, 401)
    n, devs = purge_account(email, dev)
    audit("app", f"hisob o'chirildi (foydalanuvchi so'rovi) · qurilmalar {len(devs)} · murojaat {n['tickets']} · stat {n['stats']}")
    return {"ok": True, "deleted": n}


def purge_account(email, dev=None):
    """Hisob va unga bogʻliq serverdagi maʼlumotlarni oʻchirish (ilova soʻrovi yoki bosh admin). To'lov yozuvlari saqlanadi."""
    with db() as c:
        r = c.execute("SELECT devs FROM accounts WHERE email=?", (email,)).fetchone()
        devs = set(json.loads(r["devs"]) if r and r["devs"] else []) | ({dev} if dev else set())
        n = {"tickets": 0, "stats": 0}
        for d in devs:
            ids = [x["id"] for x in c.execute("SELECT id FROM tickets WHERE dev=?", (d,))]
            for i in ids:
                c.execute("DELETE FROM replies WHERE tid=?", (i,))
            n["tickets"] += c.execute("DELETE FROM tickets WHERE dev=?", (d,)).rowcount
            n["stats"] += c.execute("DELETE FROM stats WHERE devh=?", (dev_hash(d),)).rowcount
            c.execute("DELETE FROM pings WHERE dev=?", (d,))
            c.execute("DELETE FROM daily WHERE dev=?", (d,))
        ids = [x["id"] for x in c.execute("SELECT id FROM tickets WHERE lower(email)=?", (email,))]
        for i in ids:
            c.execute("DELETE FROM replies WHERE tid=?", (i,))
        n["tickets"] += c.execute("DELETE FROM tickets WHERE lower(email)=?", (email,)).rowcount
        c.execute("DELETE FROM otps WHERE email=?", (email,))
        c.execute("DELETE FROM accounts WHERE email=?", (email,))
    # 11.18: hisob oʻchirilsa, serverdagi fayllari ham qolib ketmasin
    try:
        n["fayllar"] = filesweb.remove_all(email)
        n["toplamlar"] = syncweb.remove_all(email)
    except Exception:
        pass
    return n, devs

# ======================= 10.2.1: «Xatoni belgilash» — diktovka tuzatishlari (faqat matn, rozilik bilan) =======================
def _stt_fix_init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS stt_fix(id INTEGER PRIMARY KEY AUTOINCREMENT, dev TEXT, lang TEXT, raw TEXT, fixed TEXT, ver TEXT, eng TEXT, at INTEGER)")


_stt_fix_init()


@app.post("/api/stt_fix")
async def api_stt_fix(req: Request):
    j = await req.json(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev):
        return {"ok": False, "err": "dev"}
    raw = str(j.get("raw", "")).strip()[:6000]; fixed = str(j.get("fixed", "")).strip()[:6000]
    lang = str(j.get("lang", ""))[:5]
    if len(raw) < 2 or len(fixed) < 2 or lang not in ("uz", "ru", "en"):
        return {"ok": False, "err": "text"}
    if limited("fx:" + dev, 30, 86400) or limited("fxi:" + ip(req), 100, 86400):
        return {"ok": False, "err": "rate"}
    with db() as c:
        c.execute("INSERT INTO stt_fix(dev,lang,raw,fixed,ver,eng,at) VALUES(?,?,?,?,?,?,?)",
                  (dev, lang, raw, fixed, str(j.get("ver", ""))[:20], str(j.get("eng", ""))[:20], int(time.time())))
    return {"ok": True}


@app.get("/api/train/stt_fix")
def train_stt_fix(req: Request, since: int = 0):
    """Dasturchi/oʻqitish uchun: tuzatish juftliklari (qurilma ID siz)."""
    if not _train_ok(req):
        raise HTTPException(403, "ruxsat yoʻq")
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT id, lang, raw, fixed, ver, eng, at FROM stt_fix WHERE id>? ORDER BY id LIMIT 5000", (since,))]
    return {"ok": True, "rows": rows}


# ======================= 11.11: lugʻat tarjimasini tuzatish (ext98) =======================
# Foydalanuvchi rozilik bilan yuboradi: faqat inglizcha soʻz, eski va yangi oʻzbekcha tarjima. Tekshirilgach lugʻat paketiga kiritiladi.
def _lex_fix_init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS lex_fix(id INTEGER PRIMARY KEY AUTOINCREMENT, dev TEXT, w TEXT, old TEXT, fixed TEXT, lang TEXT, ver TEXT, at INTEGER)")


_lex_fix_init()


@app.post("/api/lex_fix")
async def api_lex_fix(req: Request):
    j = await req.json(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev):
        return {"ok": False, "err": "dev"}
    w = str(j.get("w", "")).strip()[:80]; fixed = str(j.get("fixed", "")).strip()[:200]
    lang = str(j.get("lang", "uz"))[:5]
    if len(w) < 1 or len(fixed) < 1 or lang not in ("uz", "ru"):
        return {"ok": False, "err": "text"}
    if limited("lx:" + dev, 200, 86400) or limited("lxi:" + ip(req), 600, 86400):
        return {"ok": False, "err": "rate"}
    with db() as c:
        c.execute("INSERT INTO lex_fix(dev,w,old,fixed,lang,ver,at) VALUES(?,?,?,?,?,?,?)",
                  (dev, w, str(j.get("old", ""))[:300], fixed, lang, str(j.get("ver", ""))[:20], int(time.time())))
    return {"ok": True}


@app.get("/api/train/lex_fix")
def train_lex_fix(req: Request, since: int = 0):
    """Lugʻat tuzatishlari (qurilma ID siz); bir soʻzga bir nechta foydalanuvchi bir xil tuzatish bersa — ishonchli."""
    if not _train_ok(req):
        raise HTTPException(403, "ruxsat yoʻq")
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT id, w, old, fixed, lang, ver, at FROM lex_fix WHERE id>? ORDER BY id LIMIT 5000", (since,))]
        votes = [dict(r) for r in c.execute("SELECT lower(w) w, fixed, COUNT(DISTINCT dev) n FROM lex_fix GROUP BY lower(w), fixed HAVING n>=2 ORDER BY n DESC LIMIT 2000")]
    return {"ok": True, "rows": rows, "agreed": votes}


# ======================= 11.13: ixtiyoriy anonim foydalanish statistikasi (ilova ext125) =======================
# Faqat foydalanuvchi yoqsa (odatda oʻchiq): tasodifiy oʻrnatish ID (serverda xeshlanadi), ilova, versiya, kunlar boʻyicha
# funksiya nomi → son. Matn va shaxsiy maʼlumot qabul qilinmaydi (tekshiruv: usage.parse). 400 kundan eski yozuvlar oʻchiriladi.
from . import usage as _usage


def _usage_init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS usage_ev(h TEXT, app TEXT, ver TEXT, d TEXT, k TEXT, n INTEGER, at INTEGER, PRIMARY KEY(h, d, k))")


_usage_init()


@app.post("/api/usage")
async def api_usage(req: Request):
    try:
        j = await req.json()
    except Exception:
        return {"ok": False, "err": "json"}
    err, iid, app_id, ver, rows = _usage.parse(j)
    if err:
        return {"ok": False, "err": err}
    if limited("us:" + iid, 6, 86400) or limited("usi:" + ip(req), 300, 86400):
        return JSONResponse({"ok": False, "err": "rate"}, 429)
    h = dev_hash(iid)
    with db() as c:
        for d, k, n in rows:
            c.execute("INSERT OR REPLACE INTO usage_ev VALUES(?,?,?,?,?,?,?)", (h, app_id, ver, d, k, n, now()))
        c.execute("DELETE FROM usage_ev WHERE at<?", (now() - 400 * 86400,))
    return {"ok": True, "saved": len(rows)}


@app.get("/api/train/usage")
def train_usage(req: Request, days: int = 30):
    """Jamlanma (X-Train-Token): kun, ilova, funksiya → jami son va oʻrnatishlar soni. Oʻrnatish ID lari qaytarilmaydi."""
    if not _train_ok(req):
        raise HTTPException(403, "ruxsat yoʻq")
    since = time.strftime("%Y-%m-%d", time.gmtime(time.time() - max(1, min(int(days), 400)) * 86400))
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT d, app, k, SUM(n) n, COUNT(DISTINCT h) installs FROM usage_ev WHERE d>=? GROUP BY d, app, k ORDER BY d DESC, n DESC LIMIT 20000", (since,))]
    return {"ok": True, "rows": rows}


# ======================= 10.2.2: «Aniqlashtirish» — diktovkani serverda aniqroq qayta tanish (BuzzASR, bepul navbat) =======================
# Ilova diktovka MP3 ini (rozilik bilan) yuboradi; stt_worker.py (alohida xizmat, past ustuvorlik) navbat bilan qayta taniydi.
# Audio qayta ishlangach darhol oʻchiriladi; natija matni 24 soatdan soʻng oʻchiriladi.
STTJ = DATA / "stt_jobs"; STTJ.mkdir(exist_ok=True)
STT_MAX_B = 6 * 2**20      # ≈ 12 daqiqa (64 kbit/s MP3)
STT_QUEUE = 8


def _stt_jobs():
    out = []
    for f in STTJ.glob("*.json"):
        try:
            out.append(json.loads(f.read_text("utf-8")))
        except Exception:
            pass
    return out


def _refine_on():
    return (Path(os.environ.get("OVOZA_DATA", "/var/lib/ovoza")) / "stt_refine_on").exists()


@app.get("/api/stt_refine_on")
def api_stt_refine_on():
    """«Aniqlashtirish» yoqilganmi (fayl bayrogʻi; tez server ulanmaguncha oʻchiq)."""
    return {"ok": True, "on": _refine_on()}


@app.post("/api/stt_refine")
async def api_stt_refine(req: Request, dev: str = "", lang: str = "uz"):
    if not _refine_on():
        return {"ok": False, "err": "off"}
    if not DEV_RE.match(dev):
        return {"ok": False, "err": "dev"}
    if lang != "uz":
        return {"ok": False, "err": "lang"}
    body = await req.body()
    if len(body) < 2000:
        return {"ok": False, "err": "short"}
    if len(body) > STT_MAX_B:
        return {"ok": False, "err": "long"}
    if limited("sr:" + dev, 15, 86400) or limited("sri:" + ip(req), 40, 86400):
        return {"ok": False, "err": "rate"}
    jobs = _stt_jobs(); pend = [j for j in jobs if j.get("st") in ("queued", "run")]
    if len(pend) >= STT_QUEUE:
        return {"ok": False, "err": "busy"}
    jid = secrets.token_hex(8)
    (STTJ / f"{jid}.mp3").write_bytes(body)
    (STTJ / f"{jid}.json").write_text(json.dumps({"id": jid, "dev": dev, "lang": lang, "st": "queued", "at": int(time.time()), "bytes": len(body)}), "utf-8")
    return {"ok": True, "id": jid, "pos": len(pend) + 1}


@app.get("/api/stt_refine/{jid}")
def api_stt_refine_get(jid: str, dev: str = ""):
    if not re.match(r"^[0-9a-f]{16}$", jid):
        return {"ok": False, "err": "id"}
    f = STTJ / f"{jid}.json"
    if not f.exists():
        return {"ok": False, "err": "nf"}
    j = json.loads(f.read_text("utf-8"))
    if j.get("dev") != dev:
        return {"ok": False, "err": "nf"}
    pos = 0
    if j.get("st") == "queued":
        pos = 1 + sum(1 for x in _stt_jobs() if x.get("st") in ("queued", "run") and x.get("at", 0) < j.get("at", 0))
    return {"ok": True, "st": j.get("st"), "text": j.get("text", ""), "pos": pos, "err": j.get("err", ""), "sec": j.get("sec")}

# ——— 11.15 veb platforma: diktovka (2-bosqich) ———————————————————————————————
from . import asrweb  # noqa: E402

WEB_ASR_MAX = 25 * 1024 * 1024  # bitta soʻrovdagi eng katta audio


def _web_who(req: Request):
    """(rol, kim) — veb sessiyasidan: kirgan foydalanuvchi (roli bilan) yoki mehmon."""
    role, key, _email = webauth.who(req)
    return role, key


def _web_lim(req):
    """(rol, kalit, limitlar) — rol va hisobga qoʻyilgan kvotalar."""
    role, key, email = webauth.who(req)
    return role, key, webauth.limits_of(role, webauth.row_of(email) if email else None)


def _cap(v, dflt):
    """0 — cheksiz: katta songa aylantiriladi."""
    return float(v) if v else float(dflt)


def _web_usage(who, day=None, add_sec=0.0):
    """Kunlik sarfni oʻqiydi va (add_sec bilan) qoʻshadi; qaytadi: shu kungi soniyalar."""
    day = day or time.strftime("%Y-%m-%d")
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS web_usage(day TEXT, who TEXT, sec REAL DEFAULT 0,
                     n INTEGER DEFAULT 0, PRIMARY KEY(day, who))""")
        if add_sec:
            c.execute("INSERT INTO web_usage(day,who,sec,n) VALUES(?,?,?,1) "
                      "ON CONFLICT(day,who) DO UPDATE SET sec=sec+?, n=n+1", (day, who, add_sec, add_sec))
        r = c.execute("SELECT COALESCE(sec,0) s FROM web_usage WHERE day=? AND who=?", (day, who)).fetchone()
    return float(r["s"]) if r else 0.0


@app.get("/api/web/asr")
def web_asr_info(req: Request):
    """Brauzer uchun: xizmat tayyormi, qancha limit qoldi."""
    role, who, lim = _web_lim(req)
    used = _web_usage(who)
    st = asrweb.POOL.status()
    return {"ok": bool(st["bin_bor"] and st["modellar"] and st["vad"]),
            "rol": role, "rol_nomi": webauth.NAMES.get(role, role),
            "max_sec": _cap(lim["asr_sec"], 36000), "kun_sec": _cap(lim["asr_day"], 86400),
            "sarflangan": round(used, 1), "tillar": sorted(asrweb.LANGS)}


@app.post("/api/web/asr")
async def web_asr(req: Request):
    """Audio → matn. Brauzer MediaRecorder bilan yozib, shu yerga yuboradi.

    `?partial=1` — oraliq natija: foydalanuvchi hali gapirib turganda, boʻlak
    yopilmasdan oldin yuboriladi (brauzerda matn jonli koʻrinishi uchun).
    Bunday soʻrov kunlik hisobga qoʻshilmaydi — aks holda bitta diktovka
    chegarani bir necha barobar tez tugatib qoʻyardi."""
    role, who, lim = _web_lim(req)
    partial = req.query_params.get("partial") == "1"
    if limited("wasr%s:%s" % ("p" if partial else "", who), 150 if partial else 30, 60):
        raise HTTPException(429, "juda koʻp soʻrov")
    raw = await req.body()
    if not raw:
        raise HTTPException(400, "audio yoʻq")
    if len(raw) > WEB_ASR_MAX:
        raise HTTPException(413, "audio juda katta")
    lang = (req.query_params.get("lang") or "uz").lower()[:2]
    if lang not in asrweb.LANGS:
        lang = "uz"
    used = _web_usage(who)
    day_max = _cap(lim["asr_day"], 86400)
    if used >= day_max:
        raise HTTPException(429, "kunlik chegara tugadi")
    try:
        # Oraliq soʻrov yakuniysini kutib qoldirmasin: ishchi band boʻlsa 2 soniyada
        # voz kechadi va eng koʻpi 24 soniyalik audioni oʻqiydi.
        if partial:
            r = asrweb.recognise(raw, lang=lang, role=role, wait=2, max_sec=24)
        else:
            r = asrweb.recognise(raw, lang=lang, role=role)
    except Exception as e:
        if partial:                      # oraliq natija — jurnalni toʻldirmaydi
            return {"text": "", "partial": True}
        audit("web-asr", "xato: " + str(e)[:160])
        raise HTTPException(503, "tanish xizmati javob bermadi")
    if partial:
        return {"text": r.get("text", ""), "partial": True,
                "qolgan": max(0, round(day_max - used, 1))}
    _web_usage(who, add_sec=r.get("audio_sec", 0))
    r["qolgan"] = max(0, round(day_max - used - r.get("audio_sec", 0), 1))
    return r

# ——— 11.15 veb platforma: ovoz chiqarish (TTS) ———————————————————————————————
from . import ttsweb  # noqa: E402


@app.get("/api/web/tts")
def web_tts_info(req: Request):
    return ttsweb.status()


@app.post("/api/web/tts")
async def web_tts(req: Request):
    """Matn → ovoz. Natija keshlanadi, shuning uchun bir xil matn ikki marta sintez qilinmaydi."""
    role, who = _web_who(req)
    # 11.20: 40 → 120. Kengaytma va Word qoʻshimchasi matnni gap-gap yuboradi;
    # «MP3 qilib yuklab olish» esa ketma-ket soʻraydi — uzun maqolada 40 ta
    # soʻrov bir daqiqada tugardi. Asosiy himoya — kunlik belgi kvotasi.
    if limited("wtts:" + who, 120, 60):
        raise HTTPException(429, "juda koʻp soʻrov")
    try:
        body = await req.json()
    except Exception:
        body = {}
    text = (body.get("text") or "").strip()
    if not text:
        raise HTTPException(400, "matn yoʻq")
    lim = int(_cap(_web_lim(req)[2]["tts_chars"], ttsweb.MAX_CHARS))
    if len(text) > lim:
        text = text[:lim]
    try:
        speed = float(body.get("speed") or 1.0)
    except Exception:
        speed = 1.0
    fmt = "wav" if (body.get("fmt") == "wav") else "mp3"
    voice = (body.get("voice") or "").strip() or ttsweb.DEF_VOICE
    # 11.17 — «lang» berilsa, shu til uchun mos ovoz tanlanadi (ru/en → Piper, uz → oʻzimizniki)
    lang = (body.get("lang") or "").strip()[:5]
    if lang:
        v2 = ttsweb.voice_for(lang, voice if voice in ttsweb.VOICES else None)
        if not v2:
            raise HTTPException(501, "bu til uchun server ovozi yoʻq")
        voice = v2
    if voice not in ttsweb.VOICES:
        voice = ttsweb.DEF_VOICE
    try:
        data, mime = ttsweb.synth(text, speed=speed, fmt=fmt, voice=voice)
    except Exception as e:
        msg = str(e)
        audit("web-tts", "xato: " + msg[:160])
        # 11.21 — «oʻqiladigan matn yoʻq» serverning nosozligi emas: boʻlakda
        # faqat tinish belgisi, raqam yoki belgi boʻlgan. 503 «ovoz xizmati
        # javob bermadi» foydalanuvchiga server buzilgandek koʻrinardi
        # (28.12.2026, kengaytmada bitta haqiqiy holat qayd etilgan).
        # Tez (Lumo) ovozlar boshqacha xabar beradi va u wave_lumo ichida
        # «Lumo xatosi: …» deb oʻraladi — shuning uchun ikkala matn ham
        # tekshiriladi (29.12.2026 da serverda aniqlangan).
        if ("oʻqiladigan matn yoʻq" in msg
                or "nothing in the text could be read" in msg):
            raise HTTPException(422, "bu boʻlakda oʻqiladigan soʻz yoʻq")
        raise HTTPException(503, "ovoz xizmati javob bermadi")
    from fastapi.responses import Response
    return Response(content=data, media_type=mime,
                    headers={"Cache-Control": "public, max-age=86400"})


# ——— 11.17 veb platforma: tarjima (uz · ru · en) ————————————————————————————————
from . import trweb  # noqa: E402


@app.get("/api/web/tr")
def web_tr_info(req: Request):
    role, who, lim = _web_lim(req)
    st = trweb.state()
    st.update({"rol": role, "max_belgi": _cap(lim.get("tr_chars"), trweb.MAX_CHARS),
               "kun_belgi": _cap(lim.get("tr_day"), 10 ** 9)})
    return st


@app.post("/api/web/tr")
async def web_tr(req: Request):
    """Matnni tarjima qiladi. {text, src, dst} yoki {text, src, all:true} → uchala til.

    DIQQAT (23.12.2026, Akmal tasdiqlagan): tarjima **hamisha bepul** qoladi va
    hech qachon paywall orqasiga qoʻyilmaydi. Sabab: NLLB-200 — CC-BY-NC 4.0,
    ya'ni notijorat litsenziya; pullik mahsulotning bir qismiga aylansa buziladi.
    Quyidagi kvota rol boʻyicha berilади — bu suiisteʼmolga qarshi chora, sotuv emas.
    Batafsil: app/docs/LITSENZIYA.md va training/mt/README.md.
    """
    role, who, lim = _web_lim(req)
    if limited("wtr:" + who, 30, 60):
        raise HTTPException(429, "juda koʻp soʻrov")
    if not trweb.ready():
        raise HTTPException(503, "tarjima modeli serverga oʻrnatilmagan")
    try:
        body = await req.json()
    except Exception:
        body = {}
    text = (body.get("text") or "").strip()
    if not text:
        raise HTTPException(400, "matn yoʻq")
    one = int(_cap(lim.get("tr_chars"), trweb.MAX_CHARS))
    if len(text) > one:
        raise HTTPException(413, "matn juda uzun")
    src = (body.get("src") or "uz").strip()[:8]
    dst = (body.get("dst") or "").strip()[:8]
    allp = bool(body.get("all")) or not dst
    n_lang = (len(trweb.LANG) - 1) if allp else 1
    day_cap = _cap(lim.get("tr_day"), 10 ** 9)
    used = _web_tr_usage(who)
    if used + len(text) * n_lang > day_cap:
        raise HTTPException(429, "kunlik tarjima chegarasi tugadi")
    t0 = time.time()
    try:
        out = trweb.translate_all(text, src) if allp else {dst: trweb.translate(text, src, dst)}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        audit("web-tr", "xato: " + str(e)[:160])
        raise HTTPException(503, "tarjima xizmati javob bermadi")
    _web_tr_usage(who, add=len(text) * n_lang)
    return {"ok": True, "src": src, "out": out, "sec": round(time.time() - t0, 2)}


def _web_tr_usage(who, day=None, add=0):
    """Kunlik tarjima belgilari: oʻqiydi va (add bilan) qoʻshadi."""
    day = day or time.strftime("%Y-%m-%d")
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS web_tr(day TEXT, who TEXT, ch INTEGER DEFAULT 0,
                     n INTEGER DEFAULT 0, PRIMARY KEY(day, who))""")
        if add:
            c.execute("INSERT INTO web_tr(day,who,ch,n) VALUES(?,?,?,1) "
                      "ON CONFLICT(day,who) DO UPDATE SET ch=ch+?, n=n+1", (day, who, add, add))
        r = c.execute("SELECT ch FROM web_tr WHERE day=? AND who=?", (day, who)).fetchone()
    return float(r[0]) if r else 0.0


# ——— 11.15 veb platforma: kirish, rol va kvota ————————————————————————————————
from .control import acct_blocked, otp_check, otp_start  # noqa: E402

_WEB_SECURE = os.environ.get("OVOZA_HTTPS", "1") != "0"


@app.get("/api/web/me")
def web_me(req: Request):
    """Kim kirgan: rol, kvotalar va bugungi sarf."""
    out = webauth.info(req)
    _role, key, _em = webauth.who(req)
    out["bugun_sec"] = round(_web_usage(key), 1)
    return out


@app.post("/api/web/ext/token")
def web_ext_token(req: Request):
    """Kengaytma/qoʻshimcha uchun token.

    Word qoʻshimchasi Office freymida ochiladi — u yerda sessiya kukisi
    (SameSite=lax) yuborilmaydi. Shuning uchun saytga kirgan foydalanuvchi
    shu yoʻl orqali token oladi va uni `X-Ovoza-Web` sarlavhasida yuboradi.
    Token faqat kuki bilan (yaʼni saytning oʻzida kirgan holda) beriladi."""
    email = webauth.read(req.cookies.get(webauth.COOKIE))
    if not email:
        raise HTTPException(401, "Avval hisobga kiring")
    return {"token": webauth.sign(email), "email": email, "rol": webauth.role_of(email)}


@app.post("/api/web/auth/email/start")
async def web_auth_email_start(req: Request):
    """Pochtaga 6 xonali kod yuboradi (ilovadagi bilan bir xil mexanizm, maqsadi «web»)."""
    try:
        j = await req.json()
    except Exception:
        j = {}
    if limited("wae:" + ip(req), 10, 900):
        return {"ok": False, "err": "rate"}
    return otp_start(j.get("email"), "web", str(j.get("lang", "uz")), ip(req))


@app.post("/api/web/auth/email/verify")
async def web_auth_email_verify(req: Request):
    """Kod toʻgʻri boʻlsa — veb sessiyasi ochiladi."""
    try:
        j = await req.json()
    except Exception:
        j = {}
    email = str(j.get("email", "")).strip().lower()
    if limited("wav:" + ip(req), 20, 900) or not webauth.EMAIL_RE.match(email):
        return {"ok": False, "err": "bad"}
    if not otp_check(email, str(j.get("code", "")), "web"):
        return {"ok": False, "err": "code"}
    if acct_blocked(email):
        return {"ok": False, "err": "blocked"}
    webauth.web_upsert(email, "email")
    audit("web-kirish", email + " (pochta kodi)")
    r = JSONResponse({"ok": True, "email": email, "rol": webauth.role_of(email)})
    return webauth.set_cookie(r, email, secure=_WEB_SECURE)


@app.post("/api/web/auth/google")
async def web_auth_google(req: Request):
    """Google hisobi bilan kirish: brauzer `id_token` beradi, uni Google serverida tekshiramiz."""
    try:
        j = await req.json()
    except Exception:
        j = {}
    if limited("wag:" + ip(req), 20, 900):
        return {"ok": False, "err": "rate"}
    email = webauth.google_email(str(j.get("id_token", "") or j.get("idToken", "")))
    if not email:
        return {"ok": False, "err": "google"}
    if acct_blocked(email):
        return {"ok": False, "err": "blocked"}
    webauth.web_upsert(email, "google")
    audit("web-kirish", email + " (google)")
    r = JSONResponse({"ok": True, "email": email, "rol": webauth.role_of(email)})
    return webauth.set_cookie(r, email, secure=_WEB_SECURE)


@app.post("/api/web/auth/logout")
def web_auth_logout():
    return webauth.clear(JSONResponse({"ok": True}))


@app.post("/api/web/role")
async def web_role(req: Request):
    """Rol tayinlash — faqat ega yoki administrator. Oʻzidan yuqori rol berib boʻlmaydi."""
    role, _key, _em = webauth.who(req)
    if role not in ("owner", "admin"):
        raise HTTPException(403, "ruxsat yoʻq")
    try:
        j = await req.json()
    except Exception:
        j = {}
    want = str(j.get("rol", "")).strip().lower()
    if role == "admin" and want in ("admin", "owner"):
        raise HTTPException(403, "bu rolni faqat ega beradi")
    if not webauth.set_role(str(j.get("email", "")), want):
        raise HTTPException(400, "rol yoki hisob notoʻgʻri")
    audit("web-rol", "%s → %s" % (str(j.get("email", ""))[:64], want))
    return {"ok": True}


# ——— 11.18 veb platforma: foydalanuvchi fayllari ————————————————————————————
# Yuklash multipart emas, oddiy bayt oqimi bilan: `POST /api/web/files?nom=...` —
# tanasi faylning oʻzi. Shunda serverga qoʻshimcha kutubxona (python-multipart) kerak emas.


def _web_files_who(req: Request):
    role, _key, email = webauth.who(req)
    row = webauth.row_of(email) if email else None
    return role, (email or "").strip().lower(), row


# ——— 11.18 · qurilmalar orasida sinxronlash ———

@app.get("/api/web/sync")
def web_sync_list(req: Request):
    """Hisobdagi toʻplamlar holati (mazmunsiz)."""
    _role, email, _row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "avval kiring")
    return {"ok": True, "royxat": syncweb.listing(email)}


@app.get("/api/web/sync/{name}")
def web_sync_get(req: Request, name: str):
    """Bitta toʻplamni qaytaradi."""
    _role, email, _row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "avval kiring")
    if not syncweb.ok_name(name):
        raise HTTPException(400, "nomaʼlum toʻplam nomi")
    got = syncweb.get(email, name.strip().lower())
    if not got:
        return {"ok": True, "bor": False}
    return {"ok": True, "bor": True, "rev": got["rev"], "sana": got["at"],
            "hajm": got["hajm"], "data": got["data"]}


@app.put("/api/web/sync/{name}")
async def web_sync_put(req: Request, name: str):
    """Toʻplamni saqlaydi — tanasi JSON matni."""
    _role, email, _row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "avval kiring")
    if not syncweb.ok_name(name):
        raise HTTPException(400, "nomaʼlum toʻplam nomi")
    raw = await req.body()
    if len(raw) > syncweb.MAX_BLOB:
        raise HTTPException(400, "toʻplam juda katta (eng koʻpi 8 MB)")
    try:
        txt = raw.decode("utf-8")
    except Exception:
        raise HTTPException(400, "matn UTF-8 emas")
    r = syncweb.put(email, name.strip().lower(), txt)
    if not r.get("ok"):
        raise HTTPException(400, r.get("xato") or "saqlanmadi")
    return r


@app.get("/api/web/files")
def web_files_list(req: Request, limit: int = 200, offset: int = 0):
    """Hisobdagi fayllar roʻyxati va kvota holati."""
    role, email, row = _web_files_who(req)
    st = filesweb.state(email, role, row)
    if not email:
        return {"ok": True, "royxat": [], "holat": st}
    return {"ok": True, "royxat": filesweb.listing(email, limit, offset), "holat": st}


@app.post("/api/web/files")
async def web_files_put(req: Request, nom: str = "fayl", turi: str = "", kind: str = ""):
    """Faylni saqlaydi. Tanasi — faylning oʻzi (bayt oqimi)."""
    role, email, row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "kirish kerak")
    if limited("wfu:" + (email or ip(req)), 60, 3600):
        raise HTTPException(429, "juda koʻp urinish")
    data = await req.body()
    err, info = filesweb.save(email, role, row, data, nom, turi, kind)
    if err:
        raise HTTPException(400, err)
    audit("web-fayl", "%s +%s (%d bayt)" % (email[:48], info["nom"][:40], info["hajm"]))
    return {"ok": True, "fayl": info, "holat": filesweb.state(email, role, row)}


@app.get("/api/web/files/{fid}")
def web_files_get(req: Request, fid: str):
    """Faylni qaytaradi — faqat egasiga."""
    _role, email, _row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "kirish kerak")
    r = filesweb.meta(email, fid)
    if not r:
        raise HTTPException(404, "fayl yoʻq")
    p = filesweb._path(email, fid)
    if not p.exists():
        raise HTTPException(404, "fayl yoʻq")
    return FileResponse(str(p), media_type=r["mime"] or "application/octet-stream",
                        filename=r["name"] or "fayl")


@app.delete("/api/web/files/{fid}")
def web_files_del(req: Request, fid: str):
    _role, email, row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "kirish kerak")
    libweb.remove_text(email, fid)
    if not filesweb.remove(email, fid):
        raise HTTPException(404, "fayl yoʻq")
    audit("web-fayl", "%s -%s" % (email[:48], fid))
    return {"ok": True, "holat": filesweb.state(email, _role, row)}


# ——— 11.18 Google Drive / OneDrive havolasidan olib kelish ————————————————————


@app.post("/api/web/import")
async def web_import(req: Request):
    """Ulashish havolasidan faylni olib, hisobga saqlaydi va matnini ajratadi."""
    role, email, row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "kirish kerak")
    if limited("wim:" + email, 20, 3600):
        raise HTTPException(429, "juda koʻp urinish")
    try:
        j = await req.json()
    except Exception:
        j = {}
    url = str(j.get("havola", "") or j.get("url", ""))
    # OPDS kataloglaridan kitob yuklash: xostlar roʻyxati bilan cheklanmaydi,
    # lekin https va ommaviy IP tekshiruvi saqlanadi.
    err, data, name, ctype = netget.fetch(url, ochiq=bool(j.get("ochiq")))
    if err:
        raise HTTPException(400, err)
    err, info = filesweb.save(email, role, row, data, name, ctype, "havola")
    if err:
        raise HTTPException(400, err)
    audit("web-import", "%s ← %s (%d bayt)" % (email[:40], (name or "")[:40], info["hajm"]))
    out = {"ok": True, "fayl": info, "holat": filesweb.state(email, role, row)}
    if libweb.kind_of(info["nom"], info["turi"]) in libweb.SUPPORTED:
        perr, pinfo = libweb.parse(email, info["id"])
        out["tahlil"] = pinfo if not perr else {"xato": perr}
    return out


@app.get("/api/web/net")
def web_net(req: Request, url: str = ""):
    """OPDS kataloglari uchun oddiy vositachi: sahifani olib, matnini qaytaradi.

    Brauzer boshqa saytdan CORS tufayli oʻqiy olmaydi, shuning uchun soʻrov server
    orqali oʻtadi. Manzil `netget.check()` bilan tekshiriladi (ichki tarmoq va
    xususiy IP larga chiqish taqiqlangan)."""
    role, who = _web_who(req)
    if limited("wnet:" + who, 40, 60):
        raise HTTPException(429, "juda koʻp soʻrov")
    if not url:
        raise HTTPException(400, "manzil yoʻq")
    err, data, name, ctype = netget.fetch(url, ochiq=True)
    if err:
        return {"ok": False, "code": 0, "xato": err, "text": "", "url": url}
    if len(data or b"") > 4 * 1024 * 1024:
        return {"ok": False, "code": 0, "xato": "javob juda katta", "text": "", "url": url}
    try:
        txt = (data or b"").decode("utf-8")
    except Exception:
        txt = (data or b"").decode("utf-8", "replace")
    return {"ok": True, "code": 200, "text": txt, "turi": ctype or "", "url": url}


# ——— 11.18 kutubxona: serverda matn ajratish ————————————————————————————————


@app.post("/api/web/lib/parse/{fid}")
def web_lib_parse(req: Request, fid: str):
    """Yuklangan kitob/hujjat matnini ajratadi (PDF, EPUB, DOCX, FB2, HTML, TXT)."""
    _role, email, _row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "kirish kerak")
    if limited("wlp:" + email, 40, 3600):
        raise HTTPException(429, "juda koʻp urinish")
    err, info = libweb.parse(email, fid)
    if err:
        raise HTTPException(400, err)
    return {"ok": True, "fayl": info}


@app.get("/api/web/lib/text/{fid}")
def web_lib_text(req: Request, fid: str, dan: int = 0, gacha: int = 0):
    """Ajratilgan matnni boʻlaklab beradi (oʻqish rejimi uchun)."""
    _role, email, _row = _web_files_who(req)
    if not email:
        raise HTTPException(401, "kirish kerak")
    d = libweb.text(email, fid, dan, gacha or None)
    if d is None:
        raise HTTPException(404, "matn yoʻq — avval tahlil qiling")
    return {"ok": True, **d}


@app.get("/api/web/lib")
def web_lib_list(req: Request):
    """Kutubxona: faqat matni ajratilgan yoki ajratish mumkin boʻlgan fayllar."""
    _role, email, _row = _web_files_who(req)
    if not email:
        return {"ok": True, "royxat": []}
    out = []
    for f in filesweb.listing(email, limit=300):
        k = libweb.kind_of(f["nom"], f["turi"])
        if k not in libweb.SUPPORTED:
            continue
        r = filesweb.meta(email, f["id"])
        try:
            parsed = int(r["parsed"] or 0)
            chars = int(r["text_chars"] or 0)
            pages = int(r["pages"] or 0)
            perr = r["parse_err"] or ""
        except Exception:
            parsed, chars, pages, perr = 0, 0, 0, ""
        out.append({**f, "kind": k, "tahlil": parsed, "belgilar": chars,
                    "sahifalar": pages, "xato": perr})
    return {"ok": True, "royxat": out, "turlar": list(libweb.SUPPORTED)}


# ——— 11.18 veb boshqaruv paneli: hisoblar va rollar ————————————————————————
# Sahifa: /app/admin.html (WEB_DIR ichida). Bu yerda faqat maʼlumot beriladi.
# Ruxsat: faqat «admin» va «owner». Administrator oʻzidan yuqori rol bera olmaydi.


def _web_admin(req: Request):
    role, key, email = webauth.who(req)
    if role not in ("owner", "admin"):
        raise HTTPException(403, "ruxsat yoʻq")
    return role, email


@app.get("/api/web/admin/users")
def web_admin_users(req: Request, q: str = "", limit: int = 50, offset: int = 0):
    """Hisoblar roʻyxati: pochta, rol, qoʻshilgan va oxirgi faollik sanasi, blok holati."""
    _role, _em = _web_admin(req)
    q = (q or "").strip().lower()[:80]
    lim = max(1, min(int(limit or 50), 200))
    off = max(0, int(offset or 0))
    where, args = "", []
    if q:
        where = " WHERE email LIKE ?"
        args.append("%" + q + "%")
    with db() as c:
        total = c.execute("SELECT COUNT(*) n FROM accounts" + where, args).fetchone()["n"]
        rows = c.execute(
            "SELECT email, created, last, via, role, blocked, quota_mb, daily_sec"
            " FROM accounts" + where + " ORDER BY COALESCE(last, created) DESC LIMIT ? OFFSET ?",
            args + [lim, off]).fetchall()
    out = []
    for r in rows:
        em = r["email"]
        out.append({
            "email": em,
            "rol": webauth.role_of(em, r),
            "rol_nomi": webauth.NAMES.get(webauth.role_of(em, r), ""),
            "qoshilgan": r["created"] or 0,
            "oxirgi": r["last"] or 0,
            "usul": r["via"] or "",
            "bloklangan": bool(r["blocked"]),
            "ega": em == webauth.OWNER,
        })
    return {"ok": True, "jami": total, "rollar": list(webauth.ROLES), "nomlar": webauth.NAMES,
            "royxat": out, "limit": lim, "offset": off}


@app.post("/api/web/admin/block")
async def web_admin_block(req: Request):
    """Hisobni bloklash yoki blokdan chiqarish. Egani va oʻzini bloklab boʻlmaydi."""
    _role, me = _web_admin(req)
    try:
        j = await req.json()
    except Exception:
        j = {}
    email = str(j.get("email", "")).strip().lower()
    on = 1 if j.get("blok") else 0
    if not webauth.EMAIL_RE.match(email):
        raise HTTPException(400, "pochta notoʻgʻri")
    if email == webauth.OWNER or email == (me or "").strip().lower():
        raise HTTPException(400, "bu hisobni bloklab boʻlmaydi")
    with db() as c:
        n = c.execute("UPDATE accounts SET blocked=? WHERE email=?", (on, email)).rowcount
    if not n:
        raise HTTPException(404, "hisob topilmadi")
    audit("web-blok", "%s → %s" % (email[:64], "blok" if on else "ochiq"))
    return {"ok": True, "bloklangan": bool(on)}


# ——— 11.16 veb platforma: ilovaning oʻzi (brauzerda) ————————————————————————
WEB_DIR = DATA / "web"
WEB_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/api/web/holat")
def web_holat():
    """Platforma holati: sahifa bormi, qaysi xizmatlar tayyor."""
    f = WEB_DIR / "index.html"
    out = {"sahifa": f.is_file(), "hajm": f.stat().st_size if f.is_file() else 0}
    try:
        out["tts"] = ttsweb.status()
    except Exception as e:
        out["tts"] = {"xato": str(e)[:120]}
    try:
        st = asrweb.POOL.status()
        out["asr"] = {"ok": bool(st["bin_bor"] and st["modellar"] and st["vad"]), "modellar": st["modellar"]}
    except Exception as e:
        out["asr"] = {"xato": str(e)[:120]}
    return out


# ——— 11.19.8: har boʻlim uchun alohida manzil ———————————————————————————————
# Akmal: «alohida menyular alohida sahifada ochilishi kerak, hozir hammasi
# /app/ adresda». Ilova bitta sahifa (SPA), shuning uchun bu manzillarning
# hammasi oʻsha index.html ni beradi — boʻlimni esa sahifaning oʻzi ochadi.
# Bu yoʻl StaticFiles mount'idan OLDIN eʼlon qilinadi, aks holda u 404 qaytarardi.
_APP_SLUGS = {
    "daftar", "bosh", "kutubxona", "lugat", "qaydlar", "profil", "audiolar",
    "katta-lugat", "suhbat", "subtitr", "oqib-ber", "sozlamalar", "oquvchi",
}


# Sahifa va uning yordamchi fayllari (js/, pdf/, *.json) — /app/ ostida.
# Boʻlim manzillari (/app/kutubxona) alohida yoʻl bilan emas, StaticFiles ning
# oʻzida ushlanadi: alohida yoʻl qoʻyilsa, u bir boʻgʻinli HAMMA manzilni
# (lx_idx.json, sw.js …) ushlab, lugʻat fayllarini 404 qilib qoʻyardi.
try:
    from fastapi.staticfiles import StaticFiles as _SF
    from starlette.exceptions import HTTPException as _StarHTTP

    class _AppSF(_SF):
        async def get_response(self, path, scope):
            try:
                return await super().get_response(path, scope)
            except _StarHTTP as e:
                if e.status_code == 404 and str(path).strip("/") in _APP_SLUGS:
                    return await super().get_response("index.html", scope)
                raise

    app.mount("/app", _AppSF(directory=str(WEB_DIR), html=True), name="ovoza-web")
except Exception as _e:  # papka yoʻq boʻlsa ham server koʻtarilaveradi
    pass
