"""10.1.4 · Bildirishnomalar markazi: administrator ilova foydalanuvchilariga yangilik, eʼlon va ogohlantirish yuboradi.
Maʼlumot «news» jadvalida (eski «Yangiliklar» bilan bitta manba); qoʻshimcha ustunlar: tur, auditoriya (kanal/til/versiya), muddat,
tizim xabari (push), qadash. Ilova: GET /api/notices (ilova ichidagi 🔔 markazi va fon tekshiruvi — Notices.java)."""
import time

from fastapi import Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from .app import admin, app, audit, check_csrf, db, is_super, page

KINDS = {"news": "📣 Yangilik", "update": "⬆️ Yangilanish", "tip": "💡 Maslahat", "alert": "⚠️ Muhim"}
CHS = {"": "Hammasi", "play": "Google Play", "test": "Sinov ilovasi"}
LANGS = {"": "Barcha tillar", "uz": "Oʻzbekcha", "ru": "Ruscha", "en": "Inglizcha"}


def init():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS news(id INTEGER PRIMARY KEY AUTOINCREMENT, t_uz TEXT, t_ru TEXT, t_en TEXT, b_uz TEXT, b_ru TEXT, b_en TEXT,
            url TEXT, at INTEGER, active INTEGER DEFAULT 1)""")
        for col in ("kind TEXT DEFAULT 'news'", "ch TEXT DEFAULT ''", "lang TEXT DEFAULT ''", "min_code INTEGER DEFAULT 0", "max_code INTEGER DEFAULT 0",
                    "expires INTEGER DEFAULT 0", "push INTEGER DEFAULT 0", "pinned INTEGER DEFAULT 0", "by TEXT"):
            try:
                c.execute(f"ALTER TABLE news ADD COLUMN {col}")
            except Exception:
                pass


init()


def item(r):
    return {"id": r["id"], "at": r["at"], "url": r["url"] or "", "kind": r["kind"] or "news", "push": bool(r["push"]), "pinned": bool(r["pinned"]),
            "title": {"uz": r["t_uz"] or "", "ru": r["t_ru"] or "", "en": r["t_en"] or ""},
            "body": {"uz": r["b_uz"] or "", "ru": r["b_ru"] or "", "en": r["b_en"] or ""}}


@app.get("/api/notices")
def api_notices(since: int = 0, lang: str = "", ch: str = "", code: int = 0):
    """Ilova uchun: faol, muddati oʻtmagan, auditoriyaga mos bildirishnomalar (yangidan eskiga, 40 tagacha)."""
    t = int(time.time())
    with db() as c:
        rows = c.execute("""SELECT * FROM news WHERE active=1 AND (COALESCE(expires,0)=0 OR expires>?)
            AND (COALESCE(ch,'')='' OR ch=?) AND (COALESCE(lang,'')='' OR lang=?)
            AND (COALESCE(min_code,0)=0 OR ?>=min_code) AND (COALESCE(max_code,0)=0 OR ?<=max_code)
            ORDER BY pinned DESC, id DESC LIMIT 40""", (t, ch, lang, code or 0, code or 10**9)).fetchall()
    items = [item(r) for r in rows]
    return {"ok": True, "items": items, "max": max([i["id"] for i in items] + [0]), "new": sum(1 for i in items if i["id"] > since)}


@app.get("/notices", response_class=HTMLResponse)
def notices_page(req: Request, e: int = 0):
    admin(req)
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM news ORDER BY id DESC LIMIT 200")]
        cur = dict(c.execute("SELECT * FROM news WHERE id=?", (e,)).fetchone() or {}) if e else {}
        tg = c.execute("SELECT COUNT(*) FROM tg_users WHERE admin=0").fetchone()[0] if c.execute("SELECT name FROM sqlite_master WHERE name='tg_users'").fetchone() else 0
    t = int(time.time())
    for r in rows:
        r["expired"] = bool(r.get("expires")) and r["expires"] < t
    return page(req, "notices.html", active="notices", rows=rows, cur=cur, kinds=KINDS, chs=CHS, langs=LANGS, tg=tg)


@app.post("/notices")
async def notices_save(req: Request):
    u = admin(req); f = await req.form(); check_csrf(req, f.get("token", ""))
    g = lambda k, n: str(f.get(k, "") or "").strip()[:n]
    t_uz = g("t_uz", 200)
    if not t_uz:
        raise HTTPException(400, "Oʻzbekcha sarlavha kerak")
    url = g("url", 300)
    if url and not url.startswith("https://"):
        url = ""
    kind = g("kind", 10) if g("kind", 10) in KINDS else "news"
    ch = g("ch", 8) if g("ch", 8) in CHS else ""
    lang = g("lang", 2) if g("lang", 2) in LANGS else ""
    days = int(f.get("days") or 0) if str(f.get("days") or "0").isdigit() else 0
    exp = int(time.time()) + days * 86400 if days else 0
    num = lambda k: int(f.get(k)) if str(f.get(k) or "").isdigit() else 0
    vals = (t_uz, g("t_ru", 200), g("t_en", 200), g("b_uz", 4000), g("b_ru", 4000), g("b_en", 4000), url, kind, ch, lang,
            num("min_code"), num("max_code"), exp, 1 if f.get("push") else 0, 1 if f.get("pinned") else 0)
    nid = f.get("nid")
    with db() as c:
        if nid and str(nid).isdigit():
            c.execute("""UPDATE news SET t_uz=?,t_ru=?,t_en=?,b_uz=?,b_ru=?,b_en=?,url=?,kind=?,ch=?,lang=?,min_code=?,max_code=?,expires=?,push=?,pinned=?,at=? WHERE id=?""",
                      (*vals, int(time.time()), int(nid)))
            new_id = int(nid)
        else:
            new_id = c.execute("""INSERT INTO news(t_uz,t_ru,t_en,b_uz,b_ru,b_en,url,kind,ch,lang,min_code,max_code,expires,push,pinned,at,active,by)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)""", (*vals, int(time.time()), u)).lastrowid
    note = ""
    if f.get("tg") and is_super(u):  # Telegram bot foydalanuvchilariga ham
        try:
            from . import tgbot
            with db() as c:
                users = [dict(r) for r in c.execute("SELECT chat, lang FROM tg_users WHERE admin=0")]
            n = 0
            for us in users:
                L = us["lang"] if us["lang"] in ("uz", "ru", "en") else "uz"
                t = g("t_" + L, 200) or t_uz; b = g("b_" + L, 4000) or g("b_uz", 4000)
                if tgbot.call("sendMessage", chat_id=us["chat"], text=f"📣 {t}\n\n{b}" + (f"\n\n{url}" if url else ""), disable_web_page_preview=False).get("ok"):
                    n += 1
                time.sleep(0.05)
            note = f" · Telegram: {n}/{len(users)}"
        except Exception as e:
            note = " · Telegram xato: " + str(e)[:60]
    audit(u, f"bildirishnoma #{new_id} saqlandi «{t_uz[:40]}» ({KINDS[kind]}, {CHS[ch]}, {LANGS[lang]}{', push' if vals[13] else ''}){note}")
    return RedirectResponse(str(req.url_for("notices_page")), 303)


@app.post("/notices/{nid}/toggle")
def notices_toggle(req: Request, nid: int, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("UPDATE news SET active=1-active WHERE id=?", (nid,))
    audit(u, f"bildirishnoma #{nid}: holat oʻzgartirildi")
    return RedirectResponse(str(req.url_for("notices_page")), 303)


@app.post("/notices/{nid}/drop")
def notices_drop(req: Request, nid: int, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("DELETE FROM news WHERE id=?", (nid,))
    audit(u, f"bildirishnoma #{nid} oʻchirildi")
    return RedirectResponse(str(req.url_for("notices_page")), 303)
