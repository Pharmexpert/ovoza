"""11.15: ovoza.cloud platformasi foydalanuvchilari — veb sessiya, rollar va kvotalar.

Kirish usullari ilovanikidan qayta ishlatiladi (`control.otp_start/otp_check`, Google `id_token`),
bu yerda faqat *veb sessiyasi* qoʻshiladi: imzolangan `ovz_s` kukisi (panel kukisidan alohida).

Rollar: mehmon → foydalanuvchi → muallif → moderator → admin → ega.
Kvota 0 boʻlsa — cheksiz. Har bir hisobga alohida kvota qoʻyish mumkin
(`accounts.quota_mb`, `accounts.daily_sec`), u rol kvotasidan ustun turadi.
"""
import base64
import hashlib
import hmac
import os
import re
import time

from .app import DATA, _secret, db  # noqa: F401 — DATA keyingi bosqichda (fayl kvotasi) kerak

COOKIE = "ovz_s"
TTL = 30 * 86400                     # sessiya umri: 30 kun
OWNER = (os.environ.get("OVOZA_WEB_OWNER") or "texnopharm@gmail.com").strip().lower()
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")

ROLES = ("guest", "user", "author", "moderator", "admin", "owner")
NAMES = {"guest": "Mehmon", "user": "Foydalanuvchi", "author": "Muallif",
         "moderator": "Moderator", "admin": "Administrator", "owner": "Ega"}

# asr_sec — bitta soʻrovdagi eng uzun audio; asr_day — kunlik diktovka; tts_chars — bitta soʻrovdagi belgi;
# tts_day — kunlik belgi; tr_chars/tr_day — tarjima (11.17); quota_mb — serverdagi fayllar uchun joy. 0 = cheksiz.
# 28.12.2026 (Akmal): mehmonga kunlik ovoz chegarasi 20 barobar, roʻyxatdan
# oʻtganlarga 50 barobar koʻtarildi. Ega (OWNER) va administratorda chegara yoʻq
# (0 = cheksiz) — bu avvaldan shunday edi.
# Diqqat: `asr_sec` — BITTA soʻrovdagi audio uzunligi. U kunlik chegara kabi
# koʻtarilmaydi: ASR hovuzida atigi ikkita ishchi bor, 40 daqiqalik bitta fayl
# ularni uzoq band qilib, boshqa foydalanuvchilarni kutishga majbur qilardi.
# Brauzer diktovkasi baribir boʻlaklab yuboradi (eng uzuni 13 soniya).
LIMITS = {
    "guest":     {"asr_sec": 600,  "asr_day": 12000,  "tts_chars": 6000,  "tts_day": 400000,    "tr_chars": 3000,  "tr_day": 400000,    "quota_mb": 0},
    "user":      {"asr_sec": 1800, "asr_day": 180000, "tts_chars": 20000, "tts_day": 10000000,  "tr_chars": 12000, "tr_day": 10000000,  "quota_mb": 500},
    "author":    {"asr_sec": 1800, "asr_day": 300000, "tts_chars": 20000, "tts_day": 20000000,  "tr_chars": 16000, "tr_day": 20000000,  "quota_mb": 2000},
    "moderator": {"asr_sec": 1800, "asr_day": 400000, "tts_chars": 20000, "tts_day": 30000000,  "tr_chars": 16000, "tr_day": 30000000,  "quota_mb": 4000},
    "admin":     {"asr_sec": 3600, "asr_day": 0,      "tts_chars": 20000, "tts_day": 0,         "tr_chars": 20000, "tr_day": 0,         "quota_mb": 10000},
    "owner":     {"asr_sec": 0,    "asr_day": 0,      "tts_chars": 20000, "tts_day": 0,         "tr_chars": 20000, "tr_day": 0,         "quota_mb": 0},
}

_COLS = ("role TEXT DEFAULT 'user'", "quota_mb INTEGER DEFAULT 0",
         "daily_sec INTEGER DEFAULT 0", "name TEXT DEFAULT ''")


def ensure_cols():
    """`accounts` jadvaliga rol ustunlarini qoʻshadi (bor boʻlsa — xatosiz oʻtadi)."""
    with db() as c:
        for col in _COLS:
            try:
                c.execute("ALTER TABLE accounts ADD COLUMN " + col)
            except Exception:
                pass


ensure_cols()


# ---------------- sessiya kukisi ----------------
def _sig(payload):
    return hmac.new(_secret().encode(), ("web|" + payload).encode(), hashlib.sha256).hexdigest()[:32]


def sign(email, ttl=TTL):
    p = "%s|%d" % (email.strip().lower(), int(time.time()) + int(ttl))
    return base64.urlsafe_b64encode(p.encode()).decode().rstrip("=") + "." + _sig(p)


def read(cookie):
    """Kuki → email (yoki None). Imzo va muddat tekshiriladi."""
    try:
        b64, sig = str(cookie or "").split(".", 1)
        p = base64.urlsafe_b64decode(b64 + "=" * (-len(b64) % 4)).decode()
        email, exp = p.rsplit("|", 1)
    except Exception:
        return None
    if not hmac.compare_digest(_sig(p), sig):
        return None
    if int(exp) < int(time.time()):
        return None
    return email.strip().lower() or None


def set_cookie(resp, email, secure=True):
    resp.set_cookie(COOKIE, sign(email), max_age=TTL, httponly=True,
                    samesite="lax", secure=secure, path="/")
    return resp


def clear(resp):
    resp.delete_cookie(COOKIE, path="/")
    return resp


# ---------------- rol va kvota ----------------
def row_of(email):
    if not email:
        return None
    with db() as c:
        try:
            return c.execute("SELECT * FROM accounts WHERE email=?", (email,)).fetchone()
        except Exception:
            return None


def role_of(email, row=None):
    """Hisobning roli. Ega — sozlamadagi pochta; qolganlari `accounts.role` dan, odatiy «user»."""
    email = (email or "").strip().lower()
    if not email:
        return "guest"
    if email == OWNER:
        return "owner"
    r = row if row is not None else row_of(email)
    try:
        v = (r["role"] or "").strip().lower() if r else ""
    except Exception:
        v = ""
    return v if v in ROLES and v != "guest" else "user"


def limits_of(role, row=None):
    """Rol kvotasi; hisobda alohida qiymat boʻlsa — oʻsha ustun turadi."""
    out = dict(LIMITS.get(role, LIMITS["user"]))
    if role == "owner":
        return out            # egaga chegara yoʻq: hisobdagi qiymat ham ustun turmaydi
    if row is not None:
        try:
            if row["quota_mb"]:
                out["quota_mb"] = int(row["quota_mb"])
            if row["daily_sec"]:
                out["asr_day"] = int(row["daily_sec"])
        except Exception:
            pass
    return out


def set_role(email, role):
    email = (email or "").strip().lower()
    if role not in ROLES or role == "guest" or not EMAIL_RE.match(email):
        return False
    if email == OWNER:
        return False                      # ega rolini oʻzgartirib boʻlmaydi
    with db() as c:
        n = c.execute("UPDATE accounts SET role=? WHERE email=?", (role, email)).rowcount
    return bool(n)


def who(req):
    """(rol, kalit, email) — kirgan foydalanuvchi yoki mehmon. Kalit kunlik sarfni hisoblash uchun.

    Ilova (APK) kuki ishlatmaydi: u `X-Ovoza-Acct` (hisob tokeni) va `X-Ovoza-Dev` (qurilma)
    sarlavhalarini yuboradi — shunda ham foydalanuvchi sifatida tanilaveradi."""
    email = read(req.cookies.get(COOKIE))
    if not email:
        # Chrome kengaytmasi: kuki SameSite=lax boʻlgani uchun kengaytmadan
        # yuborilmasligi mumkin — oʻsha kukining qiymati sarlavhada keladi.
        email = read((req.headers.get("x-ovoza-web") or "").strip())
    if not email:
        tok = (req.headers.get("x-ovoza-acct") or "").strip()
        dev = (req.headers.get("x-ovoza-dev") or "").strip()
        if tok and dev:
            try:
                from .control import acct_of
                email = (acct_of(tok, dev) or "").strip().lower() or None
            except Exception:
                email = None
    if email:
        r = row_of(email)
        try:
            blocked = bool(r and r["blocked"])
        except Exception:
            blocked = False
        if not blocked:
            return role_of(email, r), email, email
    g = (req.cookies.get("ovz_g") or "").strip()
    try:
        from .app import ip
        fallback = "ip:" + ip(req)
    except Exception:
        fallback = "ip:?"
    return "guest", ("g:" + g if g else fallback), ""


def info(req):
    """`/api/web/me` uchun: rol, kvotalar va hisob maʼlumoti."""
    role, key, email = who(req)
    row = row_of(email) if email else None
    lim = limits_of(role, row)
    out = {"rol": role, "rol_nomi": NAMES.get(role, role), "email": email,
           "kirgan": bool(email), "limit": lim, "ega": role == "owner"}
    if row is not None:
        try:
            out["nom"] = row["name"] or ""
            out["qoshilgan"] = row["created"]
            out["usul"] = row["via"]
        except Exception:
            pass
    return out


def web_upsert(email, via):
    """Veb orqali kirganda hisobni yaratadi yoki `last` ni yangilaydi (qurilma roʻyxatiga tegmaydi)."""
    email = (email or "").strip().lower()
    t = int(time.time())
    with db() as c:
        r = c.execute("SELECT email FROM accounts WHERE email=?", (email,)).fetchone()
        if r:
            c.execute("UPDATE accounts SET last=?, via=? WHERE email=?", (t, via, email))
        else:
            c.execute("INSERT INTO accounts(email,created,last,via,devs) VALUES(?,?,?,?,'[]')",
                      (email, t, t, via))
    return email


def google_auds():
    """Qabul qilinadigan Google client ID lar."""
    auds = [a.strip() for a in (os.environ.get("OVOZA_GOOGLE_AUDS", "") + "," +
                                os.environ.get("GOOGLE_CLIENT_ID", "")).split(",") if a.strip()]
    try:
        from .control import GOOGLE_WEB_CLIENT
        auds.append(GOOGLE_WEB_CLIENT)
    except Exception:
        pass
    try:
        from .app import get_cfg
        c = get_cfg().get("googleClientId")
        if c:
            auds.append(str(c))
    except Exception:
        pass
    return [a for a in auds if a]


def google_email(id_token):
    """Google `id_token` → tasdiqlangan pochta (yoki None). Tekshiruv Google serverida."""
    auds = google_auds()
    if not id_token or not auds:
        return None
    import requests
    try:
        info = requests.get("https://oauth2.googleapis.com/tokeninfo",
                            params={"id_token": id_token}, timeout=15).json()
    except Exception:
        return None
    email = str(info.get("email", "")).strip().lower()
    if info.get("aud") not in auds or str(info.get("email_verified")) != "true" or not email:
        return None
    return email
