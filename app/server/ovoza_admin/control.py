"""Boshqaruv markazi: faollik, qoʻllab-quvvatlash, APK yangilanishlari, email tasdiqlash (OTP) va foydalanuvchi hisoblari.

Muhit oʻzgaruvchilari:
  OVOZA_SMTP_HOST, OVOZA_SMTP_PORT (465 = SSL, boshqasi STARTTLS), OVOZA_SMTP_USER, OVOZA_SMTP_PASS, OVOZA_SMTP_FROM
  OVOZA_GOOGLE_AUDS — ilovadagi Google bilan kirish uchun ruxsat etilgan OAuth client ID lar (vergul bilan)
  OVOZA_BASE_URL    — tashqi manzil (masalan https://ovoza.cloud/ovoza), APK havolalari shu asosda beriladi
"""
import hashlib, hmac, json, os, re, secrets, smtplib, ssl, time
from email.message import EmailMessage
from pathlib import Path

from fastapi import File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse

from .app import (DATA, SUPER, _secret, admin, app, audit, check_csrf, db, get_cfg, ip, is_super, limited, login_ok, page)

APK = DATA / "apk"; APK.mkdir(exist_ok=True)
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}$")
DEV_RE = re.compile(r"^[A-Za-z0-9-]{16,64}$")
CHANNELS = ("test", "side", "play")
OUTBOX = []  # sinov rejimida (OVOZA_SMTP_HOST=test) yuborilgan xatlar shu yerda qoladi


def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS pings(dev TEXT PRIMARY KEY, first INTEGER, last INTEGER, ver TEXT, lang TEXT, ch TEXT, n INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS daily(day TEXT, dev TEXT, ver TEXT, PRIMARY KEY(day, dev));
        CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY AUTOINCREMENT, dev TEXT, email TEXT, cat TEXT, text TEXT, ver TEXT, lang TEXT,
            ch TEXT, diag TEXT, at INTEGER, status TEXT DEFAULT 'open', seen INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS replies(tid INTEGER, at INTEGER, who TEXT, text TEXT);
        CREATE TABLE IF NOT EXISTS apks(id TEXT PRIMARY KEY, ver TEXT, code INTEGER, ch TEXT, size INTEGER, sha TEXT, at INTEGER, notes TEXT, active INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS otps(email TEXT PRIMARY KEY, h TEXT, exp INTEGER, tries INTEGER DEFAULT 0, purpose TEXT);
        CREATE TABLE IF NOT EXISTS accounts(email TEXT PRIMARY KEY, created INTEGER, last INTEGER, via TEXT, devs TEXT DEFAULT '[]');
        """)
        # 10.0: ping belgisiga rejim/maqsadlar (dashboard taqsimoti uchun)
        for col in ("mode TEXT", "purposes TEXT"):
            try:
                c.execute(f"ALTER TABLE pings ADD COLUMN {col}")
            except Exception:
                pass
        # 11.14: qaysi ilova (mahsulot: ovoza|reader|english|diary) — yopiq test har ilova boʻyicha; eski yozuvlar '' = uz.ovoza
        for tb in ("pings", "daily"):
            try:
                c.execute(f"ALTER TABLE {tb} ADD COLUMN app TEXT DEFAULT ''")
            except Exception:
                pass
        # 10.1.4: parol, bloklash, sessiyalarni bekor qilish, admin izohi
        for col in ("pw TEXT", "blocked INTEGER DEFAULT 0", "revoked_before INTEGER DEFAULT 0", "note TEXT", "pw_at INTEGER"):
            try:
                c.execute(f"ALTER TABLE accounts ADD COLUMN {col}")
            except Exception:
                pass


init()


def now():
    return int(time.time())


def day(t=None):
    return time.strftime("%Y-%m-%d", time.gmtime(t or time.time()))


def body(req_json, *keys):
    return {k: req_json.get(k) for k in keys}


# ======================= Email =======================
def smtp_ready():
    return bool(os.environ.get("OVOZA_SMTP_HOST"))


def send_mail(to, subject, text):
    host = os.environ.get("OVOZA_SMTP_HOST", "")
    if not host:
        raise RuntimeError("SMTP sozlanmagan")
    m = EmailMessage(); m["From"] = os.environ.get("OVOZA_SMTP_FROM") or os.environ.get("OVOZA_SMTP_USER", "no-reply@ovoza.cloud")
    m["To"] = to; m["Subject"] = subject; m.set_content(text)
    if host == "test":
        OUTBOX.append({"to": to, "subject": subject, "text": text}); return
    port = int(os.environ.get("OVOZA_SMTP_PORT", "465")); user = os.environ.get("OVOZA_SMTP_USER"); pw = os.environ.get("OVOZA_SMTP_PASS")
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(), timeout=20) as s:
            if user: s.login(user, pw)
            s.send_message(m)
    else:
        with smtplib.SMTP(host, port, timeout=20) as s:
            s.starttls(context=ssl.create_default_context())
            if user: s.login(user, pw)
            s.send_message(m)


def _h(email, code):
    return hmac.new(_secret().encode(), (email + "|" + code).encode(), hashlib.sha256).hexdigest()


OTP_TXT = {
    "uz": ("Ovoza: tasdiqlash kodi", "Tasdiqlash kodingiz: {code}\n\nKod 10 daqiqa amal qiladi. Agar siz soʻramagan boʻlsangiz, bu xatni eʼtiborsiz qoldiring.\n\nOvoza"),
    "ru": ("Ovoza: код подтверждения", "Ваш код подтверждения: {code}\n\nКод действует 10 минут. Если вы его не запрашивали, просто проигнорируйте это письмо.\n\nOvoza"),
    "en": ("Ovoza: verification code", "Your verification code: {code}\n\nThe code is valid for 10 minutes. If you did not request it, ignore this email.\n\nOvoza"),
}


def otp_start(email, purpose, lang, who_ip):
    email = (email or "").strip().lower()
    if not EMAIL_RE.match(email):
        return {"ok": False, "err": "email"}
    if limited("os:" + email, 3, 900) or limited("oi:" + who_ip, 12, 3600):
        return {"ok": False, "err": "rate"}
    if not smtp_ready():
        return {"ok": False, "err": "smtp"}
    code = f"{secrets.randbelow(1000000):06d}"
    with db() as c:
        c.execute("INSERT OR REPLACE INTO otps VALUES(?,?,?,?,?)", (email, _h(email, code), now() + 600, 0, purpose))
    sub, txt = OTP_TXT.get(lang if lang in OTP_TXT else "uz")
    try:
        send_mail(email, sub, txt.format(code=code))
    except Exception as e:
        return {"ok": False, "err": "send", "msg": str(e)[:200]}
    return {"ok": True}


def otp_check(email, code, purpose):
    email = (email or "").strip().lower(); code = re.sub(r"\D", "", code or "")
    with db() as c:
        r = c.execute("SELECT * FROM otps WHERE email=?", (email,)).fetchone()
        if not r or r["purpose"] != purpose or r["exp"] < now() or r["tries"] >= 5:
            return False
        if not hmac.compare_digest(r["h"], _h(email, code)):
            c.execute("UPDATE otps SET tries=tries+1 WHERE email=?", (email,)); return False
        c.execute("DELETE FROM otps WHERE email=?", (email,))
    return True


# ---------- foydalanuvchi hisobi (ilova) ----------
def acct_token(email, dev):
    p = f"{email}|{dev}|{now()}"
    return p + "|" + hmac.new(_secret().encode(), ("acct|" + p).encode(), hashlib.sha256).hexdigest()[:32]


def acct_of(token, dev):
    try:
        email, d, t, sig = str(token).rsplit("|", 3)
        good = hmac.new(_secret().encode(), ("acct|" + f"{email}|{d}|{t}").encode(), hashlib.sha256).hexdigest()[:32]
        if not (hmac.compare_digest(sig, good) and d == dev):
            return None
        # 10.1.4: bosh admin bloklagan yoki «barcha qurilmalardan chiqarish» qilgan hisob tokeni rad etiladi
        with db() as c:
            r = c.execute("SELECT blocked, revoked_before FROM accounts WHERE email=?", (email,)).fetchone()
        if r and (r["blocked"] or int(t) < int(r["revoked_before"] or 0)):
            return None
        return email
    except Exception:
        return None


def acct_blocked(email):
    with db() as c:
        r = c.execute("SELECT blocked FROM accounts WHERE email=?", (email,)).fetchone()
    return bool(r and r["blocked"])


def acct_upsert(email, dev, via):
    with db() as c:
        r = c.execute("SELECT devs FROM accounts WHERE email=?", (email,)).fetchone()
        devs = json.loads(r["devs"]) if r else []
        if dev not in devs:
            devs = (devs + [dev])[-10:]
        if r:
            c.execute("UPDATE accounts SET last=?, via=?, devs=? WHERE email=?", (now(), via, json.dumps(devs), email))
        else:
            c.execute("INSERT INTO accounts(email,created,last,via,devs) VALUES(?,?,?,?,?)", (email, now(), now(), via, json.dumps(devs)))


@app.post("/api/auth/email/start")
async def api_email_start(req: Request):
    j = await req.json()
    return otp_start(j.get("email"), "app", j.get("lang", "uz"), ip(req))


@app.post("/api/auth/email/verify")
async def api_email_verify(req: Request):
    j = await req.json(); email = str(j.get("email", "")).strip().lower(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev) or limited("ov:" + ip(req), 20, 900):
        return {"ok": False, "err": "bad"}
    if not otp_check(email, str(j.get("code", "")), "app"):
        return {"ok": False, "err": "code"}
    if acct_blocked(email):
        return {"ok": False, "err": "blocked"}
    acct_upsert(email, dev, "email")
    return {"ok": True, "email": email, "token": acct_token(email, dev)}


# Google Cloud loyihasi «Ovoza» (ovoza-511710) — Web client (Android ilova serverClientId sifatida ishlatadi)
GOOGLE_WEB_CLIENT = "498232726322-05dk6p2l85dotvifctecueqe8r6hi85q.apps.googleusercontent.com"


@app.post("/api/auth/google")
async def api_google(req: Request):
    j = await req.json(); dev = str(j.get("dev", "")); idt = str(j.get("id_token", "") or j.get("idToken", ""))
    auds = [a.strip() for a in (os.environ.get("OVOZA_GOOGLE_AUDS", "") + "," + os.environ.get("GOOGLE_CLIENT_ID", "") + "," + GOOGLE_WEB_CLIENT).split(",") if a.strip()]
    try:
        c = get_cfg().get("googleClientId")
        if c: auds.append(str(c))
    except Exception:
        pass
    if not DEV_RE.match(dev) or not idt or not auds or limited("og:" + ip(req), 20, 900):
        return {"ok": False, "err": "bad"}
    import requests
    info = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"id_token": idt}, timeout=15).json()
    email = str(info.get("email", "")).lower()
    if info.get("aud") not in auds or str(info.get("email_verified")) != "true" or not email:
        return {"ok": False, "err": "google"}
    if acct_blocked(email):
        return {"ok": False, "err": "blocked"}
    acct_upsert(email, dev, "google")
    return {"ok": True, "email": email, "token": acct_token(email, dev)}


# ---------- panelga email kodi bilan kirish ----------
@app.get("/login/email", response_class=HTMLResponse, name="login_email")
def login_email(req: Request, email: str = ""):
    return page(req, "login_email.html", email=email, sent=bool(email), err="", smtp=smtp_ready())


@app.post("/login/email")
def login_email_send(req: Request, email: str = Form(...), token: str = Form("")):
    check_csrf(req, token); email = email.strip().lower()
    with db() as c:
        known = c.execute("SELECT 1 FROM admins WHERE lower(user)=?", (email,)).fetchone()
    if known or email == SUPER:
        r = otp_start(email, "admin", "uz", ip(req))
        if not r["ok"] and r["err"] != "rate":
            return page(req, "login_email.html", email="", sent=False, smtp=smtp_ready(), err={"smtp": "Pochta serveri (SMTP) hali sozlanmagan", "send": "Xat yuborilmadi: " + r.get("msg", "")}.get(r["err"], "Xato"))
        if not r["ok"]:
            return page(req, "login_email.html", email="", sent=False, smtp=True, err="Juda koʻp urinish — 15 daqiqadan soʻng")
    audit(email, "email kodi soʻraldi · " + ip(req))
    # roʻyxatda boʻlmasa ham bir xil javob — kim admin ekanini oshkor qilmaymiz
    return page(req, "login_email.html", email=email, sent=True, err="", smtp=True)


@app.post("/login/email/verify")
def login_email_verify(req: Request, email: str = Form(...), code: str = Form(...), token: str = Form("")):
    check_csrf(req, token); email = email.strip().lower()
    if limited("lv:" + ip(req), 10, 900) or not otp_check(email, code, "admin"):
        audit(email, "email kodi rad etildi · " + ip(req))
        return page(req, "login_email.html", email=email, sent=True, smtp=True, err="Kod notoʻgʻri yoki muddati oʻtgan")
    return login_ok(req, email, "email kodi bilan kirdi")


# ======================= Faollik =======================
@app.post("/api/ping")
async def api_ping(req: Request):
    j = await req.json(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev) or limited("p:" + dev, 6, 3600):
        return {"ok": False}
    ver = str(j.get("ver", ""))[:20]; lang = str(j.get("lang", ""))[:5]; ch = str(j.get("ch", ""))[:8]
    mode = str(j.get("mode", ""))[:8] if j.get("mode") in ("pro", "simple", "kids", "elder") else ""  # 10.0: ixtiyoriy
    purposes = json.dumps([str(x)[:20] for x in j.get("purposes", [])][:10]) if isinstance(j.get("purposes"), list) else "[]"
    from .closedtest import norm_app
    appid = norm_app(j.get("app"))  # 11.14: ilova (mahsulot); eski mijozlarda yoʻq → '' (= uz.ovoza)
    with db() as c:
        c.execute("""INSERT INTO pings(dev,first,last,ver,lang,ch,n,mode,purposes,app) VALUES(?,?,?,?,?,?,1,?,?,?)
            ON CONFLICT(dev) DO UPDATE SET last=excluded.last, ver=excluded.ver, lang=excluded.lang, ch=excluded.ch, n=n+1,
            mode=CASE WHEN excluded.mode<>'' THEN excluded.mode ELSE mode END,
            purposes=CASE WHEN excluded.purposes<>'[]' THEN excluded.purposes ELSE purposes END,
            app=CASE WHEN excluded.app<>'' THEN excluded.app ELSE app END""",
                  (dev, now(), now(), ver, lang, ch, mode, purposes, appid))
        c.execute("INSERT INTO daily(day,dev,ver,app) VALUES(?,?,?,?) ON CONFLICT(day,dev) DO UPDATE SET ver=excluded.ver, "
                  "app=CASE WHEN excluded.app!='' THEN excluded.app ELSE daily.app END", (day(), dev, ver, appid))
        if secrets.randbelow(200) == 0:
            c.execute("DELETE FROM daily WHERE day<?", (day(time.time() - 400 * 86400),))
    unread = 0
    with db() as c:
        # 10.1.4: javob yozilib, darhol yopilgan murojaatlar ham «yangi javob» hisoblanadi
        unread = c.execute("SELECT COUNT(*) FROM tickets t WHERE dev=? AND status IN ('answered','closed') AND seen=0 AND EXISTS(SELECT 1 FROM replies r WHERE r.tid=t.id AND r.who<>'tester')", (dev,)).fetchone()[0]
    return {"ok": True, "support_unread": unread}


def activity_stats():
    t = time.time()
    with db() as c:
        q = lambda s, *a: c.execute(s, a).fetchone()[0]
        st = {"dau": q("SELECT COUNT(*) FROM daily WHERE day=?", day()),
              "wau": q("SELECT COUNT(DISTINCT dev) FROM daily WHERE day>?", day(t - 7 * 86400)),
              "mau": q("SELECT COUNT(DISTINCT dev) FROM daily WHERE day>?", day(t - 30 * 86400)),
              "total": q("SELECT COUNT(*) FROM pings"),
              "new7": q("SELECT COUNT(*) FROM pings WHERE first>?", int(t - 7 * 86400))}
        days = []
        for i in range(29, -1, -1):
            d = day(t - i * 86400); days.append({"d": d[5:], "n": q("SELECT COUNT(*) FROM daily WHERE day=?", d)})
        mx = max([x["n"] for x in days] + [1])
        for x in days:
            x["h"] = round(100 * x["n"] / mx)
        since = int(t - 30 * 86400)
        grp = lambda col: [dict(r) for r in c.execute(f"SELECT {col} AS k, COUNT(*) AS n FROM pings WHERE last>? GROUP BY {col} ORDER BY n DESC LIMIT 12", (since,))]
        return st, days, grp("ver"), grp("lang"), grp("ch")


@app.get("/activity", response_class=HTMLResponse)
def activity(req: Request):
    admin(req); st, days, vers, langs, chs = activity_stats()
    return page(req, "activity.html", active="activity", st=st, days=days, vers=vers, langs=langs, chs=chs)


# ======================= Qoʻllab-quvvatlash =======================
CATS = {"bug": "Xato", "idea": "Taklif", "pay": "Toʻlov / Premium", "q": "Savol", "fb": "Fikr / baho", "other": "Boshqa"}


@app.post("/api/support")
async def api_support(req: Request):
    j = await req.json(); dev = str(j.get("dev", "")); op = j.get("op", "new")
    if not DEV_RE.match(dev):
        return {"ok": False, "err": "dev"}
    if op == "list":
        with db() as c:
            ts = [dict(r) for r in c.execute("SELECT id, cat, text, at, status FROM tickets WHERE dev=? ORDER BY id DESC LIMIT 30", (dev,))]
            for t in ts:
                t["replies"] = [dict(r) for r in c.execute("SELECT at, text FROM replies WHERE tid=? ORDER BY at", (t["id"],))]
            c.execute("UPDATE tickets SET seen=1 WHERE dev=? AND status IN ('answered','closed')", (dev,))
        return {"ok": True, "tickets": ts}
    text = str(j.get("text", "")).strip()
    if len(text) < 3:
        return {"ok": False, "err": "text"}
    if limited("s:" + dev, 5, 3600) or limited("si:" + ip(req), 20, 3600):
        return {"ok": False, "err": "rate"}
    email = acct_of(j.get("token"), dev) or ""
    if not email:
        e = str(j.get("email", "")).strip().lower()
        email = e if EMAIL_RE.match(e) else ""
    cat = j.get("cat") if j.get("cat") in CATS else "other"
    diag = json.dumps(j.get("diag"), ensure_ascii=False)[:20000] if j.get("diag") else ""
    with db() as c:
        cur = c.execute("INSERT INTO tickets(dev,email,cat,text,ver,lang,ch,diag,at) VALUES(?,?,?,?,?,?,?,?,?)",
                        (dev, email, cat, text[:5000], str(j.get("ver", ""))[:20], str(j.get("lang", ""))[:5], str(j.get("ch", ""))[:8], diag, now()))
        tid = cur.lastrowid
    return {"ok": True, "id": tid}


@app.get("/support", response_class=HTMLResponse)
def support(req: Request, st: str = "open", t: int = 0):
    admin(req)
    with db() as c:
        cnt = {k: c.execute("SELECT COUNT(*) FROM tickets WHERE status=?", (k,)).fetchone()[0] for k in ("open", "answered", "closed")}
        rows = [dict(r) for r in c.execute("SELECT id, email, cat, substr(text,1,140) AS text, ver, lang, ch, at, status FROM tickets WHERE status=? ORDER BY id DESC LIMIT 300", (st,))]
        cur = None
        if t:
            r = c.execute("SELECT * FROM tickets WHERE id=?", (t,)).fetchone()
            if r:
                cur = dict(r); cur["replies"] = [dict(x) for x in c.execute("SELECT * FROM replies WHERE tid=? ORDER BY at", (t,))]
                cur["others"] = c.execute("SELECT COUNT(*) FROM tickets WHERE dev=? AND id<>?", (cur["dev"], t)).fetchone()[0]
    tpls = []
    if cur:  # 10.1.6: standart javob shablonlari — murojaat egasining tilida, {name}/{id}/{ver} toʻldirilgan
        try:
            from . import tgbot
            tpls = [{"k": t["k"], "title": t["title"], "text": tgbot.tpl_text(t["k"], cur["id"], count=False)} for t in tgbot.templates()]
        except Exception:
            tpls = []
    return page(req, "support.html", active="support", rows=rows, st=st, cnt=cnt, cur=cur, cats=CATS, smtp=smtp_ready(), tpls=tpls)


@app.post("/support/{tid}/reply")
def support_reply(req: Request, tid: int, text: str = Form(""), mail: str = Form(""), close: str = Form(""), tpl: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token); text = text.strip()
    if tpl and text:
        try:
            with db() as c:
                c.execute("UPDATE tg_tpl SET used=used+1 WHERE k=?", (tpl,))
        except Exception:
            pass
    with db() as c:
        r = c.execute("SELECT * FROM tickets WHERE id=?", (tid,)).fetchone()
        if not r:
            raise HTTPException(404)
        if text:
            c.execute("INSERT INTO replies VALUES(?,?,?,?)", (tid, now(), u, text[:5000]))
        c.execute("UPDATE tickets SET status=?, seen=0 WHERE id=?", ("closed" if close else ("answered" if text else r["status"]), tid))
    note = ""
    if text and r["ch"] == "tg":  # 10.1.4: Telegram bot orqali kelgan murojaat — javob testerga Telegram'da boradi
        try:
            from . import tgbot
            note = " · Telegram'ga yuborildi" if tgbot.deliver_reply(tid, text, u) else " · Telegram'ga yetkazilmadi"
        except Exception as e:
            note = " · Telegram xato: " + str(e)[:80]
    if text and mail and r["email"] and smtp_ready():
        try:
            send_mail(r["email"], f"Ovoza: murojaatingizga javob (#{tid})", text + "\n\n— Ovoza qoʻllab-quvvatlash xizmati"); note = " · emailga yuborildi"
        except Exception as e:
            note = " · email yuborilmadi: " + str(e)[:80]
    audit(u, f"murojaat #{tid}: " + ("javob" if text else "") + (" · yopildi" if close else "") + note)
    return RedirectResponse(str(req.url_for("support")) + f"?st={'closed' if close else 'answered' if text else r['status']}&t={tid}", 303)


# ======================= APK yangilanishlari =======================
def base_url(req):
    return os.environ.get("OVOZA_BASE_URL", str(req.base_url).rstrip("/"))


@app.get("/api/update")
def api_update(req: Request, ch: str = "test", code: int = 0):
    if ch == "play":
        with db() as c:
            r = c.execute("SELECT ver, notes FROM releases ORDER BY at DESC LIMIT 1").fetchone()
        return {"ok": True, "play": True, "ver": r["ver"] if r else "", "notes": json.loads(r["notes"]) if r else {}, "min": get_cfg().get("min", "")}
    if ch not in CHANNELS:
        ch = "side"
    with db() as c:
        r = c.execute("SELECT * FROM apks WHERE active=1 AND ch IN (?, 'all') ORDER BY code DESC LIMIT 1", (ch,)).fetchone()
    if not r or r["code"] <= code:
        return {"ok": True, "update": False}
    return {"ok": True, "update": True, "ver": r["ver"], "code": r["code"], "size": r["size"], "sha256": r["sha"],
            "url": base_url(req) + f"/api/apk/{r['id']}.apk", "notes": json.loads(r["notes"] or "{}"), "min": get_cfg().get("min", "")}


@app.get("/api/apk/{aid}.apk")
def api_apk(aid: str):
    if not re.match(r"^[a-f0-9]{12}$", aid):
        raise HTTPException(404)
    with db() as c:
        r = c.execute("SELECT * FROM apks WHERE id=? AND active=1", (aid,)).fetchone()
    f = APK / f"{aid}.apk"
    if not r or not f.exists():
        raise HTTPException(404)
    return FileResponse(f, media_type="application/vnd.android.package-archive", filename=f"Ovoza-{r['ver']}.apk")


@app.get("/updates", response_class=HTMLResponse)
def updates(req: Request):
    admin(req)
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM apks ORDER BY code DESC")]
    for r in rows:
        r["url"] = base_url(req) + f"/api/apk/{r['id']}.apk"
    return page(req, "updates.html", active="updates", rows=rows, err=req.session.pop("uerr", ""))


@app.post("/updates")
async def updates_add(req: Request, ver: str = Form(...), code: int = Form(...), ch: str = Form("test"), file: UploadFile = File(...),
                      r_uz: str = Form(""), r_ru: str = Form(""), r_en: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403, "Faqat bosh administrator")
    aid = secrets.token_hex(6); f = APK / f"{aid}.apk"; h = hashlib.sha256(); n = 0
    with f.open("wb") as o:
        while True:
            b = await file.read(1 << 20)
            if not b:
                break
            if n == 0 and not b.startswith(b"PK"):
                o.close(); f.unlink(); req.session["uerr"] = "Bu APK fayl emas"; return RedirectResponse(str(req.url_for("updates")), 303)
            n += len(b); h.update(b); o.write(b)
            if n > 400 * 1024 * 1024:
                o.close(); f.unlink(); req.session["uerr"] = "Fayl 400 MB dan katta"; return RedirectResponse(str(req.url_for("updates")), 303)
    ch = ch if ch in ("test", "side", "all") else "test"
    with db() as c:
        c.execute("INSERT INTO apks VALUES(?,?,?,?,?,?,?,?,1)", (aid, ver.strip()[:20], int(code), ch, n, h.hexdigest(), now(),
                  json.dumps({"uz": r_uz[:2000], "ru": r_ru[:2000], "en": r_en[:2000]}, ensure_ascii=False)))
    audit(u, f"APK yuklandi {ver} ({code}, {ch}, {n // 1048576} MB)")
    return RedirectResponse(str(req.url_for("updates")), 303)


@app.post("/updates/{aid}/toggle")
def updates_toggle(req: Request, aid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    with db() as c:
        c.execute("UPDATE apks SET active=1-active WHERE id=?", (aid,))
    audit(u, f"APK holati oʻzgartirildi {aid}")
    return RedirectResponse(str(req.url_for("updates")), 303)


@app.get("/accounts", response_class=HTMLResponse)
def accounts(req: Request):
    admin(req)
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM accounts ORDER BY last DESC LIMIT 1000")]
    for r in rows:
        r["ndev"] = len(json.loads(r["devs"] or "[]"))
    return page(req, "accounts.html", active="accounts", rows=rows)
