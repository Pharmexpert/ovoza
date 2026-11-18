"""Xavfsizlik (10.0): panel uchun TOTP 2FA (RFC 6238, tashqi kutubxonasiz), bir martalik zaxira kodlari,
faol sessiyalar, shifrlangan zaxira nusxa (AES-256-GCM, kalit OVOZA_BACKUP_KEY dan scrypt bilan) va uni emailga yuborish.

Muhit oʻzgaruvchilari:
  OVOZA_BACKUP_KEY — zaxira paroli (deploy skripti tasodifiy yaratadi, /root/ovoza-backup-key.txt da saqlanadi)
  OVOZA_SUPERADMIN — zaxira nusxa yuboriladigan email
CLI (manage.py):  backup-mail · backup-restore <fayl> [parol] · totp-reset <email>
"""
import base64, hashlib, hmac, io, json, os, re, secrets, smtplib, sqlite3, ssl, struct, tarfile, time
from email.message import EmailMessage
from pathlib import Path

from fastapi import Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from .app import DATA, DB, SUPER, admin, app, audit, check_csrf, check_pw, db, establish, ip, limited, page

ISSUER = "Ovoza panel"
STEP = 30          # TOTP qadam (soniya)
DIGITS = 6
WINDOW = 1         # ±1 qadam (soat farqi uchun)
PRE_TTL = 300      # parol tasdiqlangach TOTP qadamiga 5 daqiqa beriladi


# ======================= TOTP (RFC 6238 / HOTP RFC 4226) =======================
def totp_secret() -> str:
    """20 baytli tasodifiy sir, base32 (Google Authenticator / Aegis / 1Password qabul qiladi)."""
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _b32(s: str) -> bytes:
    s = re.sub(r"[^A-Z2-7]", "", s.upper())
    return base64.b32decode(s + "=" * (-len(s) % 8))


def hotp(secret: str, counter: int) -> str:
    h = hmac.new(_b32(secret), struct.pack(">Q", counter), hashlib.sha1).digest()
    o = h[-1] & 0x0F
    code = (struct.unpack(">I", h[o:o + 4])[0] & 0x7FFFFFFF) % (10 ** DIGITS)
    return f"{code:0{DIGITS}d}"


def totp_now(secret: str, t: float | None = None) -> str:
    return hotp(secret, int((t or time.time()) // STEP))


def totp_verify(secret: str, code: str, last_counter: int = 0) -> int:
    """Kod toʻgʻri boʻlsa — foydalanilgan hisoblagich (replay himoyasi uchun saqlanadi), aks holda 0."""
    code = re.sub(r"\D", "", code or "")
    if len(code) != DIGITS or not secret:
        return 0
    c0 = int(time.time() // STEP)
    for d in range(-WINDOW, WINDOW + 1):
        c = c0 + d
        if c > last_counter and hmac.compare_digest(hotp(secret, c), code):
            return c
    return 0


def otpauth_url(secret: str, user: str) -> str:
    from urllib.parse import quote
    return f"otpauth://totp/{quote(ISSUER)}:{quote(user)}?secret={secret}&issuer={quote(ISSUER)}&algorithm=SHA1&digits={DIGITS}&period={STEP}"


def qr_svg(text: str) -> str:
    """`qrcode` moduli oʻrnatilgan boʻlsa SVG QR; boʻlmasa boʻsh satr (otpauth URL va sir matn sifatida koʻrsatiladi)."""
    try:
        import qrcode, qrcode.image.svg  # type: ignore
        img = qrcode.make(text, image_factory=qrcode.image.svg.SvgPathImage, box_size=6, border=2)
        b = io.BytesIO(); img.save(b)
        return re.sub(r"^<\?xml[^>]*>\s*", "", b.getvalue().decode())
    except Exception:
        return ""


# ---------- zaxira kodlari ----------
def _bk_hash(code: str) -> str:
    salt = secrets.token_bytes(8)
    h = hashlib.scrypt(code.encode(), salt=salt, n=2 ** 14, r=8, p=1, maxmem=64 * 1024 * 1024)
    return base64.b64encode(salt).decode() + "$" + base64.b64encode(h).decode()


def _bk_check(code: str, stored: str) -> bool:
    try:
        s, h = stored.split("$")
        got = hashlib.scrypt(code.encode(), salt=base64.b64decode(s), n=2 ** 14, r=8, p=1, maxmem=64 * 1024 * 1024)
        return hmac.compare_digest(got, base64.b64decode(h))
    except Exception:
        return False


def new_backup_codes():
    """8 ta bir martalik kod (XXXX-XXXX); ochiq koʻrinishda bir marta koʻrsatiladi, bazada faqat scrypt."""
    alph = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    codes = ["".join(secrets.choice(alph) for _ in range(8)) for _ in range(8)]
    return [c[:4] + "-" + c[4:] for c in codes], json.dumps([_bk_hash(c) for c in codes])


def use_backup_code(user: str, code: str) -> bool:
    code = re.sub(r"[^A-Z0-9]", "", (code or "").upper())
    if len(code) != 8:
        return False
    with db() as c:
        r = c.execute("SELECT backup FROM admins WHERE lower(user)=?", (user.lower(),)).fetchone()
        lst = json.loads(r["backup"] or "[]") if r else []
        for i, h in enumerate(lst):
            if _bk_check(code, h):
                del lst[i]
                c.execute("UPDATE admins SET backup=? WHERE lower(user)=?", (json.dumps(lst), user.lower()))
                return True
    return False


def admin_row(user: str):
    with db() as c:
        return c.execute("SELECT * FROM admins WHERE lower(user)=?", (user.lower(),)).fetchone()


# ======================= Kirish: TOTP qadami =======================
@app.get("/login/totp", response_class=HTMLResponse, name="login_totp")
def login_totp(req: Request):
    pre = req.session.get("pre")
    if not pre or time.time() - req.session.get("pre_at", 0) > PRE_TTL:
        return RedirectResponse(str(req.url_for("login_page")), 303)
    return page(req, "login_totp.html", err="", pre=pre)


@app.post("/login/totp")
def login_totp_post(req: Request, code: str = Form(...), token: str = Form("")):
    check_csrf(req, token)
    pre = req.session.get("pre"); how = req.session.get("pre_how", "kirdi")
    if not pre or time.time() - req.session.get("pre_at", 0) > PRE_TTL:
        return RedirectResponse(str(req.url_for("login_page")), 303)
    if limited("totp:" + ip(req), 10, 900) or limited("totpu:" + pre, 10, 900):
        return page(req, "login_totp.html", err="Juda koʻp urinish — 15 daqiqadan soʻng qayta urinib koʻring", pre=pre)
    r = admin_row(pre)
    if not r or not r["totp_on"]:
        return RedirectResponse(str(req.url_for("login_page")), 303)
    cnt = totp_verify(r["totp"], code, r["totp_last"] or 0)
    if cnt:
        with db() as c:
            c.execute("UPDATE admins SET totp_last=? WHERE lower(user)=?", (cnt, pre.lower()))
        establish(req, pre); audit(pre, f"{how} + TOTP · " + ip(req))
        return RedirectResponse(str(req.url_for("home")), 303)
    if use_backup_code(pre, code):
        establish(req, pre); audit(pre, f"{how} + zaxira kodi · " + ip(req))
        return RedirectResponse(str(req.url_for("home")), 303)
    audit(pre, "TOTP kodi rad etildi · " + ip(req))
    return page(req, "login_totp.html", err="Kod notoʻgʻri yoki muddati oʻtgan", pre=pre)


# ======================= /security sahifasi =======================
def _sec_page(req, u, **kw):
    r = admin_row(u)
    with db() as c:
        sess = [dict(x) for x in c.execute("SELECT * FROM sessions WHERE user=? ORDER BY last DESC LIMIT 20", (u,))]
        log = [dict(x) for x in c.execute("SELECT * FROM audit WHERE who=? OR what LIKE ? ORDER BY at DESC LIMIT 50", (u, "%" + u + "%"))]
    nbk = len(json.loads(r["backup"] or "[]")) if r and r["backup"] else 0
    setup = req.session.get("totp_setup")
    kw.setdefault("err", ""); kw.setdefault("codes", None)
    return page(req, "security.html", active="security", totp_on=bool(r and r["totp_on"]), nbk=nbk, sess=sess, log=log,
                cur_sid=req.session.get("sid"), setup=setup, otpauth=otpauth_url(setup, u) if setup else "",
                qr=qr_svg(otpauth_url(setup, u)) if setup else "", has_pw=bool(r and r["pw"] and r["pw"] != "google-only"), **kw)


@app.get("/security", response_class=HTMLResponse)
def security(req: Request):
    u = admin(req)
    return _sec_page(req, u, codes=req.session.pop("bk_show", None))


@app.post("/security/totp/start")
def totp_start(req: Request, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    req.session["totp_setup"] = totp_secret()
    return RedirectResponse(str(req.url_for("security")), 303)


@app.post("/security/totp/enable")
def totp_enable(req: Request, code: str = Form(...), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    sec = req.session.get("totp_setup")
    if not sec:
        return RedirectResponse(str(req.url_for("security")), 303)
    if limited("totpe:" + u, 10, 900):
        return _sec_page(req, u, err="Juda koʻp urinish — 15 daqiqadan soʻng")
    cnt = totp_verify(sec, code)
    if not cnt:
        return _sec_page(req, u, err="Kod mos kelmadi — ilovadagi vaqt toʻgʻriligini tekshiring va qayta kiriting")
    shown, stored = new_backup_codes()
    with db() as c:
        c.execute("UPDATE admins SET totp=?, totp_on=1, backup=?, totp_last=? WHERE lower(user)=?", (sec, stored, cnt, u.lower()))
    req.session.pop("totp_setup", None); req.session["bk_show"] = shown
    audit(u, "TOTP 2FA yoqildi · " + ip(req))
    return RedirectResponse(str(req.url_for("security")), 303)


@app.post("/security/totp/cancel")
def totp_cancel(req: Request, token: str = Form("")):
    admin(req); check_csrf(req, token); req.session.pop("totp_setup", None)
    return RedirectResponse(str(req.url_for("security")), 303)


@app.post("/security/totp/disable")
def totp_disable(req: Request, code: str = Form(""), pw: str = Form(""), token: str = Form("")):
    """Oʻchirish uchun joriy TOTP kodi (yoki zaxira kodi) va, parol boʻlsa, parol talab qilinadi."""
    u = admin(req); check_csrf(req, token); r = admin_row(u)
    if not r or not r["totp_on"]:
        return RedirectResponse(str(req.url_for("security")), 303)
    if limited("totpd:" + u, 10, 900):
        return _sec_page(req, u, err="Juda koʻp urinish — 15 daqiqadan soʻng")
    if r["pw"] and r["pw"] != "google-only" and not check_pw(pw, r["pw"]):
        return _sec_page(req, u, err="Parol notoʻgʻri")
    if not (totp_verify(r["totp"], code, r["totp_last"] or 0) or use_backup_code(u, code)):
        return _sec_page(req, u, err="TOTP kodi notoʻgʻri")
    with db() as c:
        c.execute("UPDATE admins SET totp=NULL, totp_on=0, backup=NULL, totp_last=0 WHERE lower(user)=?", (u.lower(),))
    audit(u, "TOTP 2FA oʻchirildi · " + ip(req))
    return RedirectResponse(str(req.url_for("security")), 303)


@app.post("/security/totp/codes")
def totp_codes(req: Request, code: str = Form(...), token: str = Form("")):
    """Zaxira kodlarini yangilash (joriy TOTP kodi bilan); eskilari bekor boʻladi."""
    u = admin(req); check_csrf(req, token); r = admin_row(u)
    if not r or not r["totp_on"] or limited("totpc:" + u, 10, 900):
        return RedirectResponse(str(req.url_for("security")), 303)
    cnt = totp_verify(r["totp"], code, r["totp_last"] or 0)
    if not cnt:
        return _sec_page(req, u, err="TOTP kodi notoʻgʻri")
    shown, stored = new_backup_codes()
    with db() as c:
        c.execute("UPDATE admins SET backup=?, totp_last=? WHERE lower(user)=?", (stored, cnt, u.lower()))
    req.session["bk_show"] = shown; audit(u, "zaxira kodlari yangilandi")
    return RedirectResponse(str(req.url_for("security")), 303)


@app.post("/security/sessions/{sid}/drop")
def session_drop(req: Request, sid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("DELETE FROM sessions WHERE sid=? AND user=?", (sid, u))
    audit(u, f"sessiya yakunlandi {sid[:6]}…")
    if sid == req.session.get("sid"):
        req.session.clear()
        return RedirectResponse(str(req.url_for("login_page")), 303)
    return RedirectResponse(str(req.url_for("security")), 303)


# ======================= Shifrlangan zaxira nusxa =======================
MAGIC = b"OVZB1"   # fayl boshi: MAGIC + salt(16) + nonce(12) + AES-GCM shifrmatn
MAIL_LIMIT = 20 * 1024 * 1024


def _kdf(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2 ** 17, r=8, p=1, maxmem=256 * 1024 * 1024, dklen=32)


def encrypt_blob(data: bytes, password: str) -> bytes:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt = secrets.token_bytes(16); nonce = secrets.token_bytes(12)
    return MAGIC + salt + nonce + AESGCM(_kdf(password, salt)).encrypt(nonce, data, MAGIC)


def decrypt_blob(blob: bytes, password: str) -> bytes:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if not blob.startswith(MAGIC):
        raise ValueError("Bu Ovoza zaxira fayli emas")
    salt, nonce, ct = blob[5:21], blob[21:33], blob[33:]
    return AESGCM(_kdf(password, salt)).decrypt(nonce, ct, MAGIC)


def make_archive(with_key=True) -> bytes:
    """ovoza.db (izchil nusxa — sqlite backup API) + grant_ec.pem (bor boʻlsa) → tar.gz baytlari."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        tmp = DATA / f".backup-{secrets.token_hex(4)}.db"   # izchil nusxa (yozuv paytida ham buzilmaydi)
        try:
            src = sqlite3.connect(DB); out = sqlite3.connect(tmp)
            src.backup(out); out.close(); src.close()
            t.add(tmp, arcname="ovoza.db")
        finally:
            tmp.unlink(missing_ok=True)
        key = Path(os.environ.get("OVOZA_KEY", DATA / "grant_ec.pem"))
        if with_key and key.exists():
            t.add(key, arcname="grant_ec.pem")
    return buf.getvalue()


def _smtp_send(msg: EmailMessage):
    host = os.environ.get("OVOZA_SMTP_HOST", "")
    if not host:
        raise RuntimeError("SMTP sozlanmagan (OVOZA_SMTP_HOST)")
    if host == "test":
        from . import control
        control.OUTBOX.append({"to": msg["To"], "subject": msg["Subject"], "text": msg.get_body(("plain",)).get_content() if msg.get_body(("plain",)) else "",
                               "attachments": [p.get_filename() for p in msg.iter_attachments()]})
        return
    port = int(os.environ.get("OVOZA_SMTP_PORT", "465")); user = os.environ.get("OVOZA_SMTP_USER"); pw = os.environ.get("OVOZA_SMTP_PASS")
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(), timeout=60) as s:
            if user: s.login(user, pw)
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=60) as s:
            s.starttls(context=ssl.create_default_context())
            if user: s.login(user, pw)
            s.send_message(msg)


def backup_mail(password: str | None = None, to: str | None = None) -> dict:
    """Shifrlangan zaxirani emailga yuborish. ≤20 MB boʻlsa db+kalit, katta boʻlsa faqat db; u ham sigʻmasa — faqat xabar."""
    password = password or os.environ.get("OVOZA_BACKUP_KEY", "")
    if len(password) < 12:
        raise RuntimeError("OVOZA_BACKUP_KEY kamida 12 belgi boʻlishi kerak")
    to = to or SUPER
    stamp = time.strftime("%Y%m%d-%H%M")
    blob = encrypt_blob(make_archive(True), password); note = "ovoza.db + grant_ec.pem"
    if len(blob) > MAIL_LIMIT:
        blob = encrypt_blob(make_archive(False), password); note = "faqat ovoza.db (kalit alohida saqlanadi)"
    name = f"ovoza-backup-{stamp}.tar.gz.enc"
    m = EmailMessage(); m["From"] = os.environ.get("OVOZA_SMTP_FROM") or os.environ.get("OVOZA_SMTP_USER", "no-reply@ovoza.cloud")
    m["To"] = to; m["Subject"] = f"Ovoza zaxira nusxa {stamp}"
    body = (f"Ovoza serverining shifrlangan zaxira nusxasi ({note}), {len(blob) // 1024} KB.\n"
            f"Shifr: AES-256-GCM, kalit OVOZA_BACKUP_KEY paroli (serverda /root/ovoza-backup-key.txt) dan scrypt bilan.\n\n"
            f"Tiklash:  cd /opt/ovoza && OVOZA_DATA=/var/lib/ovoza venv/bin/python -m ovoza_admin.manage backup-restore {name} <parol>\n")
    attached = len(blob) <= MAIL_LIMIT
    if attached:
        m.set_content(body)
        m.add_attachment(blob, maintype="application", subtype="octet-stream", filename=name)
    else:
        bk = Path(os.environ.get("OVOZA_BACKUP_DIR", "/var/backups/ovoza")); bk.mkdir(parents=True, exist_ok=True)
        (bk / name).write_bytes(blob)
        m.set_content(body + f"\nFayl 20 MB dan katta — emailga qoʻshilmadi, serverda saqlandi: {bk / name}\n")
    _smtp_send(m)
    audit("backup", f"zaxira nusxa yuborildi {to} · {len(blob) // 1024} KB · {'ilova' if attached else 'faqat xabar'}")
    return {"ok": True, "file": name, "size": len(blob), "attached": attached, "note": note}


def backup_restore(path: str, password: str, dest: Path | None = None) -> list:
    """Shifrlangan zaxirani ochib, ovoza.db (+ grant_ec.pem) ni OVOZA_DATA ga qaytaradi; mavjud fayllar .bak-<vaqt> nomi bilan qoladi."""
    dest = dest or DATA
    raw = decrypt_blob(Path(path).read_bytes(), password)
    done = []
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as t:
        for m in t.getmembers():
            if m.name not in ("ovoza.db", "grant_ec.pem") or not m.isfile():
                continue
            target = dest / m.name
            if target.exists():
                target.rename(dest / f"{m.name}.bak-{int(time.time())}")
            f = t.extractfile(m); target.write_bytes(f.read()); target.chmod(0o600); done.append(m.name)
    return done
