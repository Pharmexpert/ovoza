"""Ovoza boshqaruv paneli va API.

Ishga tushirish:  uvicorn ovoza_admin.app:app --host 127.0.0.1 --port 8090 --root-path /ovoza
Sozlamalar (muhit oʻzgaruvchilari):
  OVOZA_DATA      — maʼlumotlar papkasi (SQLite, kontent fayllari), standart: /var/lib/ovoza
  OVOZA_KEY       — kod imzosi uchun yopiq kalit (PEM, EC P-256), standart: $OVOZA_DATA/grant_ec.pem
  OVOZA_SECRET    — sessiya kaliti (ixtiyoriy; boʻlmasa $OVOZA_DATA/session.key yaratiladi)
  OVOZA_PLAY_SA   — Google Play Developer API xizmat hisobi JSON fayli (ixtiyoriy; obunani server tomonda tekshirish)
  OVOZA_PACKAGE   — ilova paketi, standart uz.ovoza
"""
import base64, csv, hashlib, hmac, io, json, os, secrets, sqlite3, time
from contextlib import contextmanager
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI, Form, HTTPException, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

DATA = Path(os.environ.get("OVOZA_DATA", "/var/lib/ovoza"))
DATA.mkdir(parents=True, exist_ok=True)
(DATA / "content").mkdir(exist_ok=True)
DB = DATA / "ovoza.db"
PACKAGE = os.environ.get("OVOZA_PACKAGE", "uz.ovoza")
FEATURES = {"audiobook": "Kitobdan audiokitob (MP3)", "docaudio": "Hujjatdan audio (MP3)", "scan": "Hujjat skaneri",
            "pdf": "Qaydni PDF ga saqlash", "lock": "Qaydlarni qulflash",
            "onlinetts": "Microsoft Azure neyron ovozi (onlayn)"}
SUPER = os.environ.get("OVOZA_SUPERADMIN", "texnopharm@gmail.com").lower()  # bosh administrator (email)
DEFAULT_CFG = {"paywall": False, "premium": list(FEATURES), "min": "", "notice": {}, "terms": "https://ovoza.cloud/terms"}


def _secret():
    s = os.environ.get("OVOZA_SECRET")
    if s:
        return s
    f = DATA / "session.key"
    if not f.exists():
        f.write_text(secrets.token_hex(32)); f.chmod(0o600)
    return f.read_text().strip()


def _key():
    p = Path(os.environ.get("OVOZA_KEY", DATA / "grant_ec.pem"))
    return serialization.load_pem_private_key(p.read_bytes(), password=None)


@contextmanager
def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    try:
        yield c; c.commit()
    finally:
        c.close()


def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS admins(user TEXT PRIMARY KEY, pw TEXT NOT NULL, created INTEGER);
        CREATE TABLE IF NOT EXISTS codes(code TEXT PRIMARY KEY, label TEXT, days INTEGER, max_dev INTEGER DEFAULT 1,
            created INTEGER, by TEXT, revoked INTEGER DEFAULT 0, note TEXT);
        CREATE TABLE IF NOT EXISTS redemptions(code TEXT, dev TEXT, at INTEGER, until INTEGER, last_check INTEGER, PRIMARY KEY(code, dev));
        CREATE TABLE IF NOT EXISTS purchases(token_hash TEXT PRIMARY KEY, dev TEXT, product TEXT, order_id TEXT, first INTEGER, last INTEGER,
            state TEXT, expiry INTEGER, token TEXT);
        CREATE TABLE IF NOT EXISTS config(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS releases(ver TEXT PRIMARY KEY, at INTEGER, notes TEXT);
        CREATE TABLE IF NOT EXISTS content(id TEXT PRIMARY KEY, title TEXT, kind TEXT, size INTEGER, sha TEXT, at INTEGER, active INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS audit(at INTEGER, who TEXT, what TEXT);
        CREATE TABLE IF NOT EXISTS sessions(sid TEXT PRIMARY KEY, user TEXT, ip TEXT, ua TEXT, at INTEGER, last INTEGER);
        """)
        # 10.0 migratsiyasi: TOTP ustunlari (ALTER TABLE — mavjud boʻlsa xatosiz oʻtadi)
        for col in ("totp TEXT", "totp_on INTEGER DEFAULT 0", "backup TEXT", "totp_last INTEGER DEFAULT 0"):
            try:
                c.execute(f"ALTER TABLE admins ADD COLUMN {col}")
            except sqlite3.OperationalError:
                pass


def audit(who, what):
    with db() as c:
        c.execute("INSERT INTO audit VALUES(?,?,?)", (int(time.time()), who, what))


# ---------------- parol ----------------
def hash_pw(pw: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=2 ** 15, r=8, p=1, maxmem=64 * 1024 * 1024)
    return "scrypt$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(h).decode()


def check_pw(pw: str, stored: str) -> bool:
    try:
        _, s, h = stored.split("$")
        got = hashlib.scrypt(pw.encode(), salt=base64.b64decode(s), n=2 ** 15, r=8, p=1, maxmem=64 * 1024 * 1024)
        return hmac.compare_digest(got, base64.b64decode(h))
    except Exception:
        return False


# ---------------- sozlamalar ----------------
def get_cfg():
    with db() as c:
        r = c.execute("SELECT v FROM config WHERE k='app'").fetchone()
    cfg = dict(DEFAULT_CFG)
    if r:
        cfg.update(json.loads(r["v"]))
    return cfg


def set_cfg(cfg):
    with db() as c:
        c.execute("INSERT OR REPLACE INTO config VALUES('app',?)", (json.dumps(cfg, ensure_ascii=False),))


# ---------------- kod imzosi ----------------
def sign_grant(code, label, dev, until):
    payload = json.dumps({"code": code, "label": label or "", "dev": dev, "until": until, "iat": int(time.time() * 1000)},
                         separators=(",", ":"), ensure_ascii=False)
    sig = _key().sign(payload.encode(), ec.ECDSA(hashes.SHA256()))
    return payload, base64.b64encode(sig).decode()


ALPH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # 0/O, 1/I yoʻq — xato oʻqilmaydi


def new_code():
    s = "".join(secrets.choice(ALPH) for _ in range(8))
    return f"OVZ-{s[:4]}-{s[4:]}"


# ---------------- ilova ----------------
app = FastAPI(title="Ovoza admin", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(SessionMiddleware, secret_key=_secret(), session_cookie="ovoza_admin", same_site="lax",
                   https_only=os.environ.get("OVOZA_HTTPS", "1") == "1", max_age=8 * 3600)


class _ProxyHttps:
    """Apache/nginx HTTPS ni 127.0.0.1:8090 ga oddiy HTTP bilan uzatadi — havolalar va formalar https boʻlishi uchun sxemani tiklaymiz."""
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope.get("type") in ("http", "websocket") and scope.get("scheme") in ("http", "ws") \
                and os.environ.get("OVOZA_HTTPS", "1") == "1":  # xizmat faqat 127.0.0.1 da tinglaydi — har bir soʻrov proksidan keladi
            scope = dict(scope, scheme="https" if scope["type"] == "http" else "wss")
        await self.inner(scope, receive, send)


app.add_middleware(_ProxyHttps)


class _SecHeaders:
    """Xavfsizlik sarlavhalari: HSTS, X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy;
    CSP faqat panel sahifalariga (API javoblariga kerak emas). Shablonlarda inline style/script bor — 'unsafe-inline'."""
    CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    # 11.17: /app — platforma sahifasi. Diktovka uchun mikrofon, Google bilan kirish uchun uning
    # kirish skripti, ovozni ijro etish uchun blob: manbalar kerak — shuning uchun kengroq sarlavhalar.
    GSI = "https://" + "accounts" + ".google.com"
    CSP_APP = ("default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob: data:; "
               "style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' " + GSI + "; "
               "connect-src 'self' " + GSI + "; frame-src " + GSI + "; "
               "worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
    # /app/word — Microsoft Word qoʻshimchasi. Office uni oʻz freymida ochadi va
    # office.js ni Microsoft serveridan yuklaydi, shuning uchun bu yoʻlda
    # X-Frame-Options qoʻyilmaydi va CSP kengroq. Sessiya kukisi SameSite=lax
    # boʻlgani uchun begona freymda yuborilmaydi — u yerda faqat X-Ovoza-Web
    # tokeni bilan kirinadi, demak freymga olish bilan hisobni ishlatib boʻlmaydi.
    MS = ("https://appsforoffice." + "microsoft.com https://*.officeapps.live.com "
          "https://*.office.com https://*.office.net https://*." + "microsoft.com "
          "https://*.sharepoint.com")
    CSP_WORD = ("default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob: data:; "
                "style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' " + MS + "; "
                "connect-src 'self' " + MS + "; base-uri 'self'; form-action 'self'")
    PERM = b"camera=(), microphone=(), geolocation=(), payment=(), usb=()"
    PERM_APP = b"camera=(), microphone=(self), geolocation=(), payment=(), usb=()"

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            return await self.inner(scope, receive, send)
        path = scope.get("path", "")

        async def _send(msg):
            if msg["type"] == "http.response.start":
                h = [(k, v) for k, v in msg.get("headers", []) if k.lower() not in
                     (b"strict-transport-security", b"x-frame-options", b"x-content-type-options", b"referrer-policy", b"permissions-policy", b"content-security-policy")]
                h += [(b"strict-transport-security", b"max-age=31536000; includeSubDomains"),
                      (b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"strict-origin-when-cross-origin")]
                # root_path ("/ovoza") tufayli yoʻl "/ovoza/app/" boʻlib kelishi mumkin — ikkala shaklni ham qabul qilamiz
                seg = [x for x in path.split("/") if x]
                if seg and seg[0] == "ovoza":
                    seg = seg[1:]
                app_page = bool(seg) and seg[0] == "app"
                word_page = app_page and len(seg) > 1 and seg[1] == "word"
                if not word_page:
                    h.append((b"x-frame-options", b"DENY"))
                h.append((b"permissions-policy", self.PERM_APP if app_page else self.PERM))
                if not (seg and seg[0] == "api"):
                    csp = self.CSP_WORD if word_page else (self.CSP_APP if app_page else self.CSP)
                    h.append((b"content-security-policy", csp.encode()))
                msg = dict(msg, headers=h)
            await send(msg)
        await self.inner(scope, receive, _send)


app.add_middleware(_SecHeaders)
TPL = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
TPL.env.filters["dt"] = lambda t: time.strftime("%Y-%m-%d %H:%M", time.localtime(t / 1000 if t and t > 1e11 else t)) if t else "—"
init_db()

_hits = {}


def limited(key, n, per):
    now = time.time(); q = [t for t in _hits.get(key, []) if now - t < per]
    if len(q) >= n:
        _hits[key] = q; return True
    q.append(now); _hits[key] = q; return False


def ip(req: Request):
    return req.headers.get("x-real-ip") or (req.client.host if req.client else "?")


def is_super(u):
    return bool(u) and u.lower() == SUPER


def admin(req: Request):
    u = req.session.get("u"); sid = req.session.get("sid")
    if not u:
        raise HTTPException(303, headers={"Location": str(req.url_for("login_page"))})
    if sid:  # sessiya /security sahifasidan bekor qilingan boʻlsa — chiqarib yuboriladi
        with db() as c:
            r = c.execute("SELECT last FROM sessions WHERE sid=?", (sid,)).fetchone()
            if not r:
                req.session.clear()
                raise HTTPException(303, headers={"Location": str(req.url_for("login_page"))})
            if time.time() - (r["last"] or 0) > 60:
                c.execute("UPDATE sessions SET last=? WHERE sid=?", (int(time.time()), sid))
    return u


def establish(req: Request, user: str):
    """Tasdiqlangan administrator uchun sessiya ochish (sessions jadvaliga yoziladi)."""
    sid = secrets.token_hex(16); now = int(time.time())
    req.session.clear(); req.session["u"] = user; req.session["sid"] = sid
    with db() as c:
        c.execute("INSERT INTO sessions VALUES(?,?,?,?,?,?)", (sid, user, ip(req), req.headers.get("user-agent", "")[:160], now, now))
        c.execute("DELETE FROM sessions WHERE last<?", (now - 9 * 3600,))


def login_ok(req: Request, user: str, how: str):
    """Parol / email kodi / Google tasdiqlangandan soʻng: TOTP yoqilgan boʻlsa ikkinchi qadamga, aks holda panelga."""
    with db() as c:
        r = c.execute("SELECT totp_on FROM admins WHERE lower(user)=?", (user.lower(),)).fetchone()
    if r and r["totp_on"]:
        req.session.clear(); req.session["pre"] = user; req.session["pre_at"] = int(time.time()); req.session["pre_how"] = how
        return RedirectResponse(str(req.url_for("login_totp")), 303)
    establish(req, user)
    audit(user, f"{how} · " + ip(req))
    return RedirectResponse(str(req.url_for("home")), 303)


def csrf(req: Request):
    t = req.session.get("csrf")
    if not t:
        t = secrets.token_urlsafe(24); req.session["csrf"] = t
    return t


def check_csrf(req: Request, token: str):
    if not token or not hmac.compare_digest(token, req.session.get("csrf", "")):
        raise HTTPException(400, "CSRF")


def page(req, name, **kw):
    ot = 0
    if req.session.get("u"):
        try:
            with db() as c:
                ot = c.execute("SELECT COUNT(*) FROM tickets WHERE status='open'").fetchone()[0]
        except Exception:
            ot = 0
    kw.update(request=req, user=req.session.get("u"), open_tickets=ot, csrf=csrf(req), features=FEATURES, superadmin=is_super(req.session.get("u")),
              google=bool(os.environ.get("GOOGLE_CLIENT_ID")))
    return TPL.TemplateResponse(req, name, kw)


# ======================= API (ilova uchun) =======================
CONFIG_EXTRA = []  # api2.py shu roʻyxatga funksiya qoʻshadi: cfg -> dict (qoʻshimcha maydonlar)


@app.get("/api/config")
def api_config(v: str = ""):
    cfg = get_cfg()
    with db() as c:
        rel = [dict(r) for r in c.execute("SELECT ver, at, notes FROM releases ORDER BY at DESC LIMIT 5")]
        cont = [dict(r) for r in c.execute("SELECT id, title, kind, size, sha, at FROM content WHERE active=1")]
    for r in rel:
        r["notes"] = json.loads(r["notes"] or "{}")
    out = {**cfg, "releases": rel, "content": cont}
    for fn in CONFIG_EXTRA:
        try:
            out.update(fn(cfg))
        except Exception as e:  # noqa — qoʻshimcha maydon xatosi asosiy konfiguratsiyani buzmasin
            out["extraErr"] = str(e)[:100]
    return out


@app.get("/api/content/{cid}")
def api_content(cid: str):
    with db() as c:
        r = c.execute("SELECT * FROM content WHERE id=? AND active=1", (cid,)).fetchone()
    if not r:
        raise HTTPException(404)
    return Response((DATA / "content" / cid).read_bytes(), media_type="application/json")


def eq_code(c, k):
    """10.1.6: hamkor kodi (masalan TEHNIKUM) asosiy kodga tenglashtiriladi — note='eq:OVZ-…': muddati va bekor qilinishi asosiy koddan olinadi,
    lekin faollashtirishlar alohida hisoblanadi (hamkor foydalanuvchilari alohida nazoratda)."""
    if not k or not str(k["note"] or "").startswith("eq:"):
        return k
    b = c.execute("SELECT * FROM codes WHERE code=?", (k["note"][3:].strip().upper(),)).fetchone()
    if not b:
        return k
    d = dict(k); d["days"] = b["days"]; d["revoked"] = 1 if (k["revoked"] or b["revoked"]) else 0
    return d


@app.post("/api/redeem")
async def api_redeem(req: Request):
    if limited("r:" + ip(req), 10, 3600):
        return JSONResponse({"ok": False, "err": "rate"}, 429)
    b = await req.json(); code = str(b.get("code", "")).strip().upper(); dev = str(b.get("dev", ""))[:64]
    if not code or len(dev) < 16:
        return {"ok": False, "err": "bad"}
    with db() as c:
        k = eq_code(c, c.execute("SELECT * FROM codes WHERE code=?", (code,)).fetchone())
        if not k or k["revoked"]:
            return {"ok": False, "err": "notfound"}
        prev = c.execute("SELECT * FROM redemptions WHERE code=? AND dev=?", (code, dev)).fetchone()
        if not prev:
            n = c.execute("SELECT COUNT(*) FROM redemptions WHERE code=?", (code,)).fetchone()[0]
            if n >= (k["max_dev"] or 1):
                return {"ok": False, "err": "used"}
            until = int((time.time() + k["days"] * 86400) * 1000) if k["days"] else 0
            c.execute("INSERT INTO redemptions VALUES(?,?,?,?,?)", (code, dev, int(time.time()), until, int(time.time())))
        else:
            until = prev["until"]
        if until and until < time.time() * 1000:
            return {"ok": False, "err": "expired"}
    payload, sig = sign_grant(code, k["label"], dev, until)
    audit("api", f"kod faollashtirildi {code} · {dev[:8]}")
    return {"ok": True, "grant": payload, "sig": sig, "until": until, "label": k["label"]}


@app.post("/api/check")
async def api_check(req: Request):
    if limited("c:" + ip(req), 60, 3600):
        return JSONResponse({"err": "rate"}, 429)
    b = await req.json(); code = str(b.get("code", "")).upper(); dev = str(b.get("dev", ""))[:64]
    with db() as c:
        k = eq_code(c, c.execute("SELECT * FROM codes WHERE code=?", (code,)).fetchone())
        r = c.execute("SELECT * FROM redemptions WHERE code=? AND dev=?", (code, dev)).fetchone()
        if not k or k["revoked"] or not r:
            return {"ok": False}
        c.execute("UPDATE redemptions SET last_check=? WHERE code=? AND dev=?", (int(time.time()), code, dev))
    payload, sig = sign_grant(code, k["label"], dev, r["until"])
    return {"ok": True, "grant": payload, "sig": sig}


def entitled(dev):
    """Qurilmada Premium bormi: amaldagi kod yoki Google Play obunasi (tekshirilgan holat yoki hali tekshirilmagan)."""
    now = time.time()
    with db() as c:
        r = c.execute("""SELECT 1 FROM redemptions r JOIN codes k ON k.code=r.code WHERE r.dev=? AND k.revoked=0
            AND (r.until=0 OR r.until>?) LIMIT 1""", (dev, int(now * 1000))).fetchone()
        if r:
            return True
        # Xizmat hisobi ulangan boʻlsa, faqat Google tasdiqlagan holat hisobga olinadi (soxta token bilan Premium olishning oldi olinadi)
        states = "('active','in_grace_period','canceled')" if play_sa() else "('active','in_grace_period','canceled','unverified')"
        p = c.execute(f"""SELECT 1 FROM purchases WHERE dev=? AND state IN {states}
            AND (expiry=0 OR expiry>?) AND last>? LIMIT 1""", (dev, int(now), int(now) - 40 * 86400)).fetchone()
        return bool(p)


_az = {"token": None, "exp": 0}


@app.post("/api/tts-token")
async def api_tts_token(req: Request):
    """Microsoft Azure AI Speech uchun 10 daqiqalik token (kalit faqat serverda). Faqat Premium qurilmalarga."""
    b = await req.json(); dev = str(b.get("dev", ""))[:64]
    key, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION")
    if not key or not region:
        return JSONResponse({"ok": False, "err": "off"}, 503)
    paid = get_cfg().get("paywall")
    if len(dev) < 16 or (paid and not entitled(dev)):
        return {"ok": False, "err": "premium"}
    # obuna oʻchiq paytda ham xarajat cheklanadi: bepul qurilmaga kuniga kamroq token
    lim = int(os.environ.get("OVOZA_TTS_TOKENS_DAY", "150")) if (paid or entitled(dev)) else int(os.environ.get("OVOZA_TTS_FREE_DAY", "40"))
    if limited("t:" + dev, lim, 86400) or limited("ti:" + ip(req), 600, 86400):
        return JSONResponse({"ok": False, "err": "rate"}, 429)
    if not _az["token"] or time.time() > _az["exp"]:
        import requests
        r = requests.post(f"https://{region}.api.cognitive.microsoft.com/sts/v1.0/issueToken", headers={"Ocp-Apim-Subscription-Key": key}, timeout=10)
        if r.status_code != 200:
            return JSONResponse({"ok": False, "err": f"azure{r.status_code}"}, 502)
        _az.update(token=r.text, exp=time.time() + 8 * 60)
    return {"ok": True, "token": _az["token"], "region": region, "ttl": int(_az["exp"] - time.time())}


@app.post("/api/purchase")
async def api_purchase(req: Request):
    if limited("p:" + ip(req), 30, 3600):
        return JSONResponse({"err": "rate"}, 429)
    b = await req.json(); token = str(b.get("token", "")); dev = str(b.get("dev", ""))[:64]
    if not token:
        return {"ok": False}
    th = hashlib.sha256(token.encode()).hexdigest()
    now = int(time.time())
    state, expiry = verify_play(str(b.get("product", "")), token)
    with db() as c:
        c.execute("""INSERT INTO purchases VALUES(?,?,?,?,?,?,?,?,?)
            ON CONFLICT(token_hash) DO UPDATE SET last=excluded.last, dev=excluded.dev, state=excluded.state, expiry=excluded.expiry""",
                  (th, dev, str(b.get("product", ""))[:64], str(b.get("order", ""))[:64], now, now, state, expiry, token))
    return {"ok": True, "state": state}


def play_sa():
    """10.1.6 · Play xizmat hisobi JSON fayli: OVOZA_PLAY_SA yoki panel orqali yuklangan $OVOZA_DATA/play_sa.json."""
    p = os.environ.get("OVOZA_PLAY_SA")
    if p and Path(p).exists():
        return p
    f = DATA / "play_sa.json"
    return str(f) if f.exists() else None


def verify_play(product, token):
    """Google Play Developer API (purchases.subscriptionsv2.get) orqali obuna holatini olish. Xizmat hisobi berilmasa — 'unverified'."""
    sa = play_sa()
    if not sa or not Path(sa).exists():
        return "unverified", 0
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import AuthorizedSession
        cred = service_account.Credentials.from_service_account_file(sa, scopes=["https://www.googleapis.com/auth/androidpublisher"])
        s = AuthorizedSession(cred)
        r = s.get(f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PACKAGE}/purchases/subscriptionsv2/tokens/{token}", timeout=15)
        if r.status_code != 200:
            return f"err{r.status_code}", 0
        j = r.json(); exp = 0
        for li in j.get("lineItems", []):
            t = li.get("expiryTime")
            if t:
                exp = max(exp, int(time.mktime(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S"))))
        return j.get("subscriptionState", "?").replace("SUBSCRIPTION_STATE_", "").lower(), exp
    except Exception as e:  # noqa
        return "err", 0


# ======================= Panel =======================
@app.get("/", response_class=HTMLResponse)
def home(req: Request):
    """Bosh sahifa — 10.0 dan boshlab dashboard (panel2.py)."""
    admin(req)
    return RedirectResponse(str(req.url_for("dashboard")), 303)


@app.get("/login", response_class=HTMLResponse, name="login_page")
def login_page(req: Request):
    return page(req, "login.html", err="")


@app.post("/login")
def login(req: Request, user: str = Form(...), pw: str = Form(...), token: str = Form("")):
    check_csrf(req, token)
    if limited("l:" + ip(req), 8, 900):
        return page(req, "login.html", err="Juda koʻp urinish — 15 daqiqadan soʻng qayta urinib koʻring")
    with db() as c:
        r = c.execute("SELECT * FROM admins WHERE lower(user)=?", (user.strip().lower(),)).fetchone()
    if not r or not check_pw(pw, r["pw"]):
        audit(user, "kirish rad etildi · " + ip(req))
        return page(req, "login.html", err="Login yoki parol notoʻgʻri")
    return login_ok(req, user.strip().lower(), "kirdi")


# ---------- Google bilan kirish (OAuth 2.0 / OpenID Connect) ----------
def _redirect_uri(req):
    return os.environ.get("OVOZA_BASE_URL", str(req.base_url).rstrip("/")) + "/auth/callback"


@app.get("/auth/google")
def auth_google(req: Request):
    cid = os.environ.get("GOOGLE_CLIENT_ID")
    if not cid:
        raise HTTPException(404)
    st = secrets.token_urlsafe(24); req.session["oauth"] = st
    from urllib.parse import urlencode
    q = urlencode({"client_id": cid, "redirect_uri": _redirect_uri(req), "response_type": "code", "scope": "openid email",
                   "state": st, "prompt": "select_account"})
    return RedirectResponse("https://accounts.google.com/o/oauth2/v2/auth?" + q, 303)


@app.get("/auth/callback")
def auth_callback(req: Request, code: str = "", state: str = ""):
    if not state or not hmac.compare_digest(state, req.session.pop("oauth", "")):
        return page(req, "login.html", err="Google bilan kirish muddati oʻtdi — qayta urinib koʻring")
    import requests
    r = requests.post("https://oauth2.googleapis.com/token", data={"code": code, "client_id": os.environ.get("GOOGLE_CLIENT_ID"),
        "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET"), "redirect_uri": _redirect_uri(req), "grant_type": "authorization_code"}, timeout=15)
    idt = r.json().get("id_token") if r.status_code == 200 else None
    info = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"id_token": idt}, timeout=15).json() if idt else {}
    email = str(info.get("email", "")).lower()
    if info.get("aud") != os.environ.get("GOOGLE_CLIENT_ID") or str(info.get("email_verified")) != "true" or not email:
        return page(req, "login.html", err="Google hisobini tasdiqlab boʻlmadi")
    with db() as c:
        known = c.execute("SELECT 1 FROM admins WHERE lower(user)=?", (email,)).fetchone()
    if not (known or email == SUPER):
        audit(email, "Google orqali kirish rad etildi · " + ip(req))
        return page(req, "login.html", err=f"{email} — administratorlar roʻyxatida yoʻq")
    return login_ok(req, email, "Google orqali kirdi")


@app.get("/admins", response_class=HTMLResponse)
def admins(req: Request):
    u = admin(req)
    if not is_super(u):
        raise HTTPException(403, "Faqat bosh administrator")
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT user, created FROM admins ORDER BY created")]
    return page(req, "admins.html", rows=rows, super_email=SUPER)


@app.post("/admins")
def admins_add(req: Request, email: str = Form(...), pw: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    email = email.strip().lower()
    if "@" not in email or (pw and len(pw) < 12):
        return RedirectResponse(str(req.url_for("admins")), 303)
    with db() as c:
        c.execute("INSERT INTO admins(user,pw,created) VALUES(?,?,?) ON CONFLICT(user) DO UPDATE SET pw=excluded.pw", (email, hash_pw(pw) if pw else "google-only", int(time.time())))
    audit(u, f"administrator qoʻshildi {email}")
    return RedirectResponse(str(req.url_for("admins")), 303)


@app.post("/admins/{email}/drop")
def admins_drop(req: Request, email: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u) or email.lower() == SUPER:
        raise HTTPException(403)
    with db() as c:
        c.execute("DELETE FROM admins WHERE lower(user)=?", (email.lower(),))
    audit(u, f"administrator olib tashlandi {email}")
    return RedirectResponse(str(req.url_for("admins")), 303)


@app.post("/logout")
def logout(req: Request, token: str = Form("")):
    check_csrf(req, token)
    if req.session.get("sid"):
        with db() as c:
            c.execute("DELETE FROM sessions WHERE sid=?", (req.session["sid"],))
    req.session.clear()
    return RedirectResponse(str(req.url_for("login_page")), 303)


@app.get("/codes", response_class=HTMLResponse)
def codes(req: Request, q: str = ""):
    admin(req)
    with db() as c:
        rows = [dict(r) for r in c.execute("""SELECT k.*, (SELECT COUNT(*) FROM redemptions r WHERE r.code=k.code) used,
            (SELECT MAX(at) FROM redemptions r WHERE r.code=k.code) last FROM codes k
            WHERE (?='' OR k.code LIKE ? OR k.label LIKE ?) ORDER BY k.created DESC LIMIT 500""", (q, f"%{q}%", f"%{q}%"))]
    return page(req, "codes.html", rows=rows, q=q, made=req.session.pop("made", None))


@app.post("/codes")
def codes_new(req: Request, label: str = Form(...), days: int = Form(0), count: int = Form(1), max_dev: int = Form(1),
              note: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    count = max(1, min(count, 200)); made = []
    with db() as c:
        for _ in range(count):
            k = new_code()
            c.execute("INSERT INTO codes(code,label,days,max_dev,created,by,note) VALUES(?,?,?,?,?,?,?)",
                      (k, label.strip()[:80], max(0, days), max(1, min(max_dev, 1000)), int(time.time()), u, note[:200]))
            made.append(k)
    audit(u, f"{count} ta kod yaratildi · «{label}» · {days or '∞'} kun")
    req.session["made"] = made
    return RedirectResponse(str(req.url_for("codes")), 303)


@app.post("/codes/{code}/limit")
def codes_limit(req: Request, code: str, max_dev: int = Form(...), token: str = Form("")):
    """10.1.4: mavjud kodning qurilmalar limitini oʻzgartirish (masalan, testerlar koʻpayganda 10 → 100)."""
    u = admin(req); check_csrf(req, token)
    n = max(1, min(max_dev, 1000))
    with db() as c:
        r = c.execute("SELECT max_dev FROM codes WHERE code=?", (code,)).fetchone()
        if not r:
            raise HTTPException(404)
        c.execute("UPDATE codes SET max_dev=? WHERE code=?", (n, code))
    audit(u, f"kod {code}: qurilmalar limiti {r['max_dev']} → {n}")
    return RedirectResponse(str(req.url_for("codes")), 303)


@app.post("/codes/{code}/revoke")
def codes_revoke(req: Request, code: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("UPDATE codes SET revoked=1 WHERE code=?", (code,))
    audit(u, f"kod bekor qilindi {code}")
    return RedirectResponse(str(req.url_for("codes")), 303)


@app.get("/codes.csv")
def codes_csv(req: Request):
    admin(req); out = io.StringIO(); w = csv.writer(out)
    w.writerow(["code", "label", "days", "max_dev", "created", "revoked", "used"])
    with db() as c:
        for r in c.execute("SELECT k.*, (SELECT COUNT(*) FROM redemptions r WHERE r.code=k.code) used FROM codes k ORDER BY created DESC"):
            w.writerow([r["code"], r["label"], r["days"], r["max_dev"], time.strftime("%Y-%m-%d", time.localtime(r["created"])), r["revoked"], r["used"]])
    return PlainTextResponse(out.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=ovoza-kodlar.csv"})


@app.get("/devices", response_class=HTMLResponse)
def devices(req: Request):
    """Kod bilan ulangan qurilmalar va Google Play obunalari (10.0 gacha /users edi; /users endi profillar — panel2.py)."""
    admin(req)
    with db() as c:
        red = [dict(r) for r in c.execute("SELECT r.*, k.label, k.revoked FROM redemptions r JOIN codes k ON k.code=r.code ORDER BY r.at DESC LIMIT 500")]
        pur = [dict(r) for r in c.execute("SELECT token_hash, dev, product, order_id, first, last, state, expiry FROM purchases ORDER BY last DESC LIMIT 500")]
    return page(req, "devices.html", active="devices", red=red, pur=pur, sa=bool(play_sa()))


@app.post("/users/{dev}/drop")
def users_drop(req: Request, dev: str, code: str = Form(...), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("DELETE FROM redemptions WHERE code=? AND dev=?", (code, dev))
    audit(u, f"qurilma koddan uzildi {code} · {dev[:8]}")
    return RedirectResponse(str(req.url_for("devices")), 303)


@app.get("/settings", response_class=HTMLResponse)
def settings(req: Request):
    admin(req)
    with db() as c:
        rel = [dict(r) for r in c.execute("SELECT * FROM releases ORDER BY at DESC")]
    for r in rel:
        r["notes"] = json.loads(r["notes"] or "{}")
    return page(req, "settings.html", cfg=get_cfg(), rel=rel)


@app.post("/settings")
async def settings_save(req: Request):
    u = admin(req); f = await req.form(); check_csrf(req, f.get("token", ""))
    if not is_super(u):
        raise HTTPException(403, "Ilova sozlamalari va obuna kalitini faqat bosh administrator oʻzgartiradi")
    cfg = get_cfg()
    cfg["paywall"] = bool(f.get("paywall"))
    cfg["premium"] = [k for k in FEATURES if f.get("f_" + k)]
    cfg["min"] = f.get("min", "").strip()[:20]
    cfg["terms"] = f.get("terms", "").strip()[:300]
    nid = f.get("n_id", "").strip()[:40]
    cfg["notice"] = {"id": nid, "uz": f.get("n_uz", "")[:500], "ru": f.get("n_ru", "")[:500], "en": f.get("n_en", "")[:500]} if nid else {}
    set_cfg(cfg); audit(u, "ilova sozlamalari oʻzgartirildi · obuna=" + ("YOQILGAN" if cfg["paywall"] else "oʻchiq") + " · premium=" + ",".join(cfg["premium"]))
    return RedirectResponse(str(req.url_for("settings")), 303)


@app.post("/releases")
async def releases_add(req: Request):
    u = admin(req); f = await req.form(); check_csrf(req, f.get("token", ""))
    ver = f.get("ver", "").strip()[:20]
    if ver:
        notes = {L: f.get("r_" + L, "")[:2000] for L in ("uz", "ru", "en")}
        with db() as c:
            c.execute("INSERT OR REPLACE INTO releases VALUES(?,?,?)", (ver, int(time.time()), json.dumps(notes, ensure_ascii=False)))
        audit(u, f"versiya eʼlon qilindi {ver}")
    return RedirectResponse(str(req.url_for("settings")), 303)


# GET /content — panel2.py (manbalar, paketlar, yangiliklar, onboarding, bayroqlar); quyidagi legacy «content» jadvali yuklash/oʻchirish shu yerda
@app.post("/content")
async def content_add(req: Request, title: str = Form(...), kind: str = Form("words"), file: UploadFile = File(...), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    raw = await file.read()
    if len(raw) > 5 * 1024 * 1024:
        req.session["cerr"] = "Fayl 5 MB dan katta"; return RedirectResponse(str(req.url_for("content")), 303)
    try:
        data = json.loads(raw.decode("utf-8"))
        if kind == "words" and not (isinstance(data, list) and all(isinstance(x, dict) and x.get("en") for x in data[:50])):
            raise ValueError("«words» uchun [{\"en\":…, \"uz\":…, \"ru\":…}] koʻrinishidagi roʻyxat kerak")
    except Exception as e:
        req.session["cerr"] = f"JSON xato: {e}"; return RedirectResponse(str(req.url_for("content")), 303)
    cid = secrets.token_hex(6); (DATA / "content" / cid).write_bytes(raw)
    with db() as c:
        c.execute("INSERT INTO content VALUES(?,?,?,?,?,?,1)", (cid, title[:120], kind[:20], len(raw), hashlib.sha256(raw).hexdigest()[:16], int(time.time())))
    audit(u, f"kontent yuklandi «{title}» ({len(raw)} bayt)")
    return RedirectResponse(str(req.url_for("content")), 303)


@app.post("/content/{cid}/toggle")
def content_toggle(req: Request, cid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("UPDATE content SET active=1-active WHERE id=?", (cid,))
    audit(u, f"kontent holati oʻzgartirildi {cid}")
    return RedirectResponse(str(req.url_for("content")), 303)


@app.get("/log", response_class=HTMLResponse)
def log(req: Request):
    admin(req)
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM audit ORDER BY at DESC LIMIT 1000")]
    return page(req, "log.html", rows=rows)


@app.get("/privacy", response_class=HTMLResponse)
def privacy():
    return HTMLResponse((Path(__file__).parent / "static" / "privacy.html").read_text("utf-8"))


@app.get("/terms", response_class=HTMLResponse)
def terms():
    return HTMLResponse((Path(__file__).parent / "static" / "terms.html").read_text("utf-8"))


@app.get("/healthz")
def healthz():
    return {"ok": True}


from . import control  # noqa: E402,F401 — boshqaruv markazi yoʻllari
from . import security  # noqa: E402,F401 — TOTP 2FA, sessiyalar, shifrlangan zaxira
from . import api2  # noqa: E402,F401 — 10.0 App API: config, profile, sources, packs, convert, ocr, stats
from . import panel2  # noqa: E402,F401 — Panel 2.0: dashboard, users, content
from . import ops  # noqa: E402,F401 — 10.1.4: boshqaruv markazi (vazifalar, salomatlik, yopiq test)
from . import tgbot  # noqa: E402,F401 — 10.1.4: testerlar uchun Telegram bot
from . import notices  # noqa: E402,F401 — 10.1.4: ilova bildirishnomalari (🔔)
from . import auth2  # noqa: E402,F401 — 10.1.4: email+parol, foydalanuvchilarni boshqarish
from . import testers  # noqa: E402,F401 — 10.1.6: testerlar markazi (bosh admin kabineti)
from . import playsa  # noqa: E402,F401 — 10.1.6: Play xizmat hisobi (obuna tekshiruvi), panel orqali yuklash
