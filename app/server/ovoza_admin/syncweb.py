"""Qurilmalar orasida sinxronlash (11.18).

Muammo: platformada ham, ilovada ham qaydlar brauzer/telefon xotirasida saqlanadi
(`N.save` → localStorage). Shuning uchun telefonda yozilgan qayd kompyuterda
koʻrinmasdi.

Yechim: hisobga bogʻlangan kichik kalit-qiymat ombori. Brauzer ilovaning oʻz
`qdPack()` toʻplamini shu yerga qoʻyadi, boshqa qurilma esa uni olib
`qdMerge()` bilan birlashtiradi — birlashtirish mantigʻi ilovaning oʻzida,
har bir qayd vaqt belgisi boʻyicha solishtiriladi va oʻchirilganlari qaytmaydi.

Server faqat saqlaydi: mazmunini ochmaydi, tahlil qilmaydi.
Maʼlumot: `web_state` jadvali (hisob × nom).
"""

import json
import time

from .app import db

MAX_BLOB = 8 * 1024 * 1024         # bitta toʻplam uchun eng koʻpi — 8 MB
MAX_NAMES = 20                     # bitta hisobda nechta nom boʻlishi mumkin
OK_NAMES = ("qaydlar", "kutubxona", "sozlamalar", "lugat", "audio")


def ensure():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS web_state(
            email TEXT NOT NULL, name TEXT NOT NULL, data TEXT NOT NULL,
            rev INTEGER DEFAULT 1, at INTEGER DEFAULT 0, size INTEGER DEFAULT 0,
            PRIMARY KEY(email, name))""")


ensure()


def ok_name(name):
    return (name or "").strip().lower() in OK_NAMES


def get(email, name):
    """Bitta toʻplam: {data, rev, at} yoki None."""
    with db() as c:
        r = c.execute("SELECT data, rev, at, size FROM web_state WHERE email=? AND name=?",
                      (email.lower(), name)).fetchone()
    if not r:
        return None
    return {"data": r["data"], "rev": r["rev"], "at": r["at"], "hajm": r["size"]}


def listing(email):
    """Hisobdagi barcha toʻplamlar — mazmunsiz, faqat holat."""
    with db() as c:
        rows = c.execute("SELECT name, rev, at, size FROM web_state WHERE email=? ORDER BY name",
                         (email.lower(),)).fetchall()
    return [{"nom": r["name"], "rev": r["rev"], "sana": r["at"], "hajm": r["size"]} for r in rows]


def put(email, name, data):
    """Toʻplamni saqlaydi. Qaytadi: {ok, rev, at} yoki xato matni bilan {ok: False}."""
    email = email.lower()
    if not ok_name(name):
        return {"ok": False, "xato": "nomaʼlum toʻplam nomi"}
    if not isinstance(data, str):
        data = json.dumps(data, ensure_ascii=False)
    n = len(data.encode("utf-8"))
    if n > MAX_BLOB:
        return {"ok": False, "xato": "toʻplam juda katta (eng koʻpi 8 MB)"}
    if n < 2:
        return {"ok": False, "xato": "boʻsh toʻplam saqlanmaydi"}
    try:
        json.loads(data)                       # faqat toʻgʻri JSON saqlanadi
    except Exception:
        return {"ok": False, "xato": "JSON notoʻgʻri"}
    now = int(time.time())
    with db() as c:
        cnt = c.execute("SELECT COUNT(*) n FROM web_state WHERE email=?", (email,)).fetchone()["n"]
        cur = c.execute("SELECT rev FROM web_state WHERE email=? AND name=?",
                        (email, name)).fetchone()
        if not cur and cnt >= MAX_NAMES:
            return {"ok": False, "xato": "toʻplamlar soni chegarasi"}
        rev = (cur["rev"] + 1) if cur else 1
        c.execute("INSERT INTO web_state(email,name,data,rev,at,size) VALUES(?,?,?,?,?,?) "
                  "ON CONFLICT(email,name) DO UPDATE SET data=excluded.data, rev=excluded.rev, "
                  "at=excluded.at, size=excluded.size",
                  (email, name, data, rev, now, n))
    return {"ok": True, "rev": rev, "at": now, "hajm": n}


def remove_all(email):
    """Hisob oʻchirilganda uning toʻplamlari ham oʻchadi."""
    with db() as c:
        cur = c.execute("DELETE FROM web_state WHERE email=?", (email.lower(),))
        return cur.rowcount or 0
