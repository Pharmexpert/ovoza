"""Veb platforma uchun foydalanuvchi fayllari (11.18).

Akmalning qarori: «Foydalanuvchi fayllari serverda saqlansin» — shuning uchun
brauzerdagi ilova fayllarni shu modul orqali saqlaydi, roʻyxatlaydi va oʻchiradi.

Joy: `DATA/userfiles/<hisob papkasi>/<fayl id>` — fayl nomi diskda ishlatilmaydi,
shuning uchun nomdagi hech qanday belgi yoʻlga taʼsir qilmaydi.
Maʼlumot: `web_files` jadvali.

Kvota rolga bogʻliq (`webauth.LIMITS[...]['quota_mb']`):
  mehmon — umuman saqlay olmaydi; foydalanuvchi 500 MB; muallif 2 GB;
  moderator 4 GB; administrator 10 GB; ega — cheksiz (0).
Kirgan hisob uchun 0 «cheksiz» degani; mehmon esa rol boʻyicha rad etiladi.
"""

import hashlib
import os
import re
import time

from .app import DATA, db
from . import webauth

ROOT = DATA / "userfiles"
ROOT.mkdir(parents=True, exist_ok=True)

MAX_FILE = 64 * 1024 * 1024        # bitta fayl uchun eng koʻpi — 64 MB
MAX_NAME = 120
_BAD = re.compile(r"[^\w .,()\[\]\-\u0400-\u04FF\u00C0-\u024F]", re.U)


def ensure():
    """Jadval bor boʻlishini taʼminlaydi (har ishga tushganda chaqiriladi)."""
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS web_files(
            id TEXT PRIMARY KEY, email TEXT, name TEXT, size INTEGER,
            mime TEXT, created INTEGER, sha256 TEXT, kind TEXT DEFAULT '')""")
        try:
            c.execute("CREATE INDEX IF NOT EXISTS ix_web_files_email ON web_files(email)")
        except Exception:
            pass


ensure()


def _bucket(email):
    h = hashlib.sha1((email or "").strip().lower().encode("utf-8")).hexdigest()
    return ROOT / h[:2] / h[2:14]


def _path(email, fid):
    return _bucket(email) / fid


def clean_name(name):
    """Fayl nomini xavfsiz holga keltiradi (yoʻl diskda ishlatilmaydi, bu — koʻrinish uchun)."""
    n = os.path.basename(str(name or "")).strip()
    n = n.replace("\\", "").replace("/", "")
    n = _BAD.sub("", n).strip(" .")
    if not n:
        n = "fayl"
    return n[:MAX_NAME]


def quota_bytes(role, row=None):
    """Rolga tegishli kvota, baytda. 0 — cheksiz. Mehmon uchun -1 (ruxsat yoʻq)."""
    if role == "guest":
        return -1
    mb = int(webauth.limits_of(role, row).get("quota_mb") or 0)
    return mb * 1024 * 1024


def used(email):
    with db() as c:
        r = c.execute("SELECT COALESCE(SUM(size),0) s FROM web_files WHERE email=?",
                      (email,)).fetchone()
    return int(r["s"] or 0)


def listing(email, limit=200, offset=0):
    with db() as c:
        rows = c.execute(
            "SELECT id, name, size, mime, created, kind FROM web_files"
            " WHERE email=? ORDER BY created DESC LIMIT ? OFFSET ?",
            (email, max(1, min(int(limit), 500)), max(0, int(offset)))).fetchall()
    return [{"id": r["id"], "nom": r["name"], "hajm": r["size"], "turi": r["mime"],
             "sana": r["created"], "kind": r["kind"] or ""} for r in rows]


def meta(email, fid):
    with db() as c:
        r = c.execute("SELECT * FROM web_files WHERE id=? AND email=?", (fid, email)).fetchone()
    return r


def save(email, role, row, data, name, mime="", kind=""):
    """Faylni saqlaydi. Xatolik boʻlsa (sabab, None), boʻlmasa (None, maʼlumot) qaytaradi."""
    email = (email or "").strip().lower()
    if not email:
        return "kirish kerak", None
    q = quota_bytes(role, row)
    if q < 0:
        return "mehmon fayl saqlay olmaydi", None
    n = len(data or b"")
    if n <= 0:
        return "fayl boʻsh", None
    if n > MAX_FILE:
        return "fayl juda katta (eng koʻpi 64 MB)", None
    if q and used(email) + n > q:
        return "joy yetmaydi", None

    fid = hashlib.sha1(("%s|%s|%s|%s" % (email, name, n, time.time())).encode("utf-8")).hexdigest()[:24]
    d = _bucket(email)
    d.mkdir(parents=True, exist_ok=True)
    p = d / fid
    tmp = d / (fid + ".tmp")
    tmp.write_bytes(data)
    os.replace(str(tmp), str(p))

    info = {"id": fid, "nom": clean_name(name), "hajm": n,
            "turi": str(mime or "application/octet-stream")[:80],
            "sana": int(time.time()), "kind": str(kind or "")[:24]}
    with db() as c:
        c.execute("INSERT INTO web_files(id,email,name,size,mime,created,sha256,kind)"
                  " VALUES(?,?,?,?,?,?,?,?)",
                  (fid, email, info["nom"], n, info["turi"], info["sana"],
                   hashlib.sha256(data).hexdigest(), info["kind"]))
    return None, info


def remove(email, fid):
    r = meta(email, fid)
    if not r:
        return False
    try:
        p = _path(email, fid)
        if p.exists():
            p.unlink()
    except Exception:
        pass
    with db() as c:
        c.execute("DELETE FROM web_files WHERE id=? AND email=?", (fid, email))
    return True


def remove_all(email):
    """Hisob oʻchirilganda — barcha fayllarini ham oʻchiradi."""
    email = (email or "").strip().lower()
    if not email:
        return 0
    n = 0
    for r in listing(email, limit=500):
        if remove(email, r["id"]):
            n += 1
    try:
        d = _bucket(email)
        if d.exists() and not any(d.iterdir()):
            d.rmdir()
    except Exception:
        pass
    return n


def state(email, role, row=None):
    q = quota_bytes(role, row)
    u = used(email) if email else 0
    return {"band": u, "kvota": max(q, 0), "cheksiz": q == 0,
            "ruxsat": q >= 0, "max_fayl": MAX_FILE}
