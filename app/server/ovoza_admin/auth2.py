"""10.1.4 · Ilova hisoblari: Google yoki email + PAROL bilan kirish (email avval kod bilan tasdiqlanadi), parolni tiklash;
bosh administrator uchun foydalanuvchilarni boshqarish: kartochka (profil, qurilmalar, faollik, statistika, murojaatlar, Premium),
bloklash, barcha qurilmalardan chiqarish, parolni tiklash xati, izoh, hisobni oʻchirish."""
import hashlib, json, re, time

from fastapi import Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from .app import admin, app, audit, check_csrf, check_pw, db, hash_pw, ip, is_super, limited, page
from .control import (DEV_RE, EMAIL_RE, acct_blocked, acct_token, acct_upsert, otp_check, otp_start, smtp_ready)

PW_MIN = 8


def pw_ok(pw):
    """Kamida 8 belgi, harf va raqam boʻlsin."""
    pw = str(pw or "")
    return len(pw) >= PW_MIN and len(pw) <= 128 and re.search(r"[A-Za-zА-Яа-яЁё]", pw) and re.search(r"\d", pw)


def _acct(email):
    with db() as c:
        return c.execute("SELECT * FROM accounts WHERE email=?", (email,)).fetchone()


# ======================= Ilova API =======================
@app.post("/api/auth/email/register")
async def api_reg_start(req: Request):
    """1-qadam: email + parol → emailga tasdiqlash kodi. Hisob mavjud va paroli bor boʻlsa — «exists» (kirish yoki tiklash)."""
    j = await req.json(); email = str(j.get("email", "")).strip().lower()
    if not EMAIL_RE.match(email):
        return {"ok": False, "err": "email"}
    if not pw_ok(j.get("password")):
        return {"ok": False, "err": "weak"}
    r = _acct(email)
    if r and r["pw"]:
        return {"ok": False, "err": "exists"}
    if r and r["blocked"]:
        return {"ok": False, "err": "blocked"}
    return otp_start(email, "reg", j.get("lang", "uz"), ip(req))


@app.post("/api/auth/email/register/verify")
async def api_reg_verify(req: Request):
    """2-qadam: kod + parol → hisob yaratiladi (yoki eski kodli hisobga parol oʻrnatiladi), token qaytadi."""
    j = await req.json(); email = str(j.get("email", "")).strip().lower(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev) or limited("rv:" + ip(req), 20, 900):
        return {"ok": False, "err": "bad"}
    if not pw_ok(j.get("password")):
        return {"ok": False, "err": "weak"}
    if not otp_check(email, str(j.get("code", "")), "reg"):
        return {"ok": False, "err": "code"}
    if acct_blocked(email):
        return {"ok": False, "err": "blocked"}
    acct_upsert(email, dev, "email")
    with db() as c:
        c.execute("UPDATE accounts SET pw=?, pw_at=? WHERE email=?", (hash_pw(str(j["password"])), int(time.time()), email))
    audit("app", f"hisob roʻyxatdan oʻtdi (email+parol): {email}")
    return {"ok": True, "email": email, "token": acct_token(email, dev)}


@app.post("/api/auth/email/login")
async def api_login(req: Request):
    """Email + parol bilan kirish. Paroli hali yoʻq eski hisob — «nopw» (ilova kod bilan parol oʻrnatishni taklif qiladi)."""
    j = await req.json(); email = str(j.get("email", "")).strip().lower(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev) or not EMAIL_RE.match(email):
        return {"ok": False, "err": "bad"}
    if limited("lg:" + email, 8, 900) or limited("li:" + ip(req), 30, 900):
        return {"ok": False, "err": "rate"}
    r = _acct(email)
    if not r:
        return {"ok": False, "err": "nouser"}
    if r["blocked"]:
        return {"ok": False, "err": "blocked"}
    if not r["pw"]:
        return {"ok": False, "err": "nopw"}
    if not check_pw(str(j.get("password", "")), r["pw"]):
        return {"ok": False, "err": "pw"}
    acct_upsert(email, dev, r["via"] or "email")
    return {"ok": True, "email": email, "token": acct_token(email, dev)}


@app.post("/api/auth/email/reset")
async def api_reset_start(req: Request):
    j = await req.json(); email = str(j.get("email", "")).strip().lower()
    r = _acct(email)
    if not r:  # hisob borligini oshkor qilmaslik
        return {"ok": True}
    if r["blocked"]:
        return {"ok": False, "err": "blocked"}
    return otp_start(email, "reset", j.get("lang", "uz"), ip(req))


@app.post("/api/auth/email/reset/verify")
async def api_reset_verify(req: Request):
    """Kod + yangi parol → parol almashadi, boshqa qurilmalardagi sessiyalar bekor qilinadi, shu qurilmaga yangi token."""
    j = await req.json(); email = str(j.get("email", "")).strip().lower(); dev = str(j.get("dev", ""))
    if not DEV_RE.match(dev) or limited("pv:" + ip(req), 20, 900):
        return {"ok": False, "err": "bad"}
    if not pw_ok(j.get("password")):
        return {"ok": False, "err": "weak"}
    if not otp_check(email, str(j.get("code", "")), "reset"):
        return {"ok": False, "err": "code"}
    if not _acct(email) or acct_blocked(email):
        return {"ok": False, "err": "blocked"}
    t = int(time.time())
    with db() as c:
        c.execute("UPDATE accounts SET pw=?, pw_at=?, revoked_before=? WHERE email=?", (hash_pw(str(j["password"])), t, t, email))
    acct_upsert(email, dev, "email")
    audit("app", f"parol tiklandi: {email}")
    return {"ok": True, "email": email, "token": acct_token(email, dev)}


# ======================= Panel: foydalanuvchi kartochkasi =======================
def dev_hash(d):
    from .api2 import dev_hash as dh
    return dh(d)


@app.get("/users/{email}/card", response_class=HTMLResponse)
def user_card(req: Request, email: str):
    u = admin(req); email = email.strip().lower()
    with db() as c:
        a = c.execute("SELECT * FROM accounts WHERE email=?", (email,)).fetchone()
        if not a:
            raise HTTPException(404, "Hisob topilmadi")
        a = dict(a)
        prof = json.loads(a.get("profile_json") or "{}") if a.get("profile_json") else {}
        devs = json.loads(a.get("devs") or "[]")
        dl = []
        for d in devs:
            p = c.execute("SELECT * FROM pings WHERE dev=?", (d,)).fetchone()
            red = [dict(x) for x in c.execute("SELECT r.code, r.at, r.until, k.label FROM redemptions r LEFT JOIN codes k ON k.code=r.code WHERE r.dev=?", (d,))]
            pur = [dict(x) for x in c.execute("SELECT product, state, last FROM purchases WHERE dev=?", (d,))]
            days = c.execute("SELECT COUNT(*) FROM daily WHERE dev=?", (d,)).fetchone()[0]
            st = c.execute("SELECT COALESCE(SUM(xp),0) xp, COALESCE(SUM(min),0) mn, COALESCE(SUM(words),0) w FROM stats WHERE devh=?", (dev_hash(d),)).fetchone()
            dl.append({"dev": d, "p": dict(p) if p else {}, "red": red, "pur": pur, "days": days, "xp": st["xp"], "min": st["mn"], "words": st["w"]})
        ph = ",".join("?" * len(devs))
        q = "SELECT id, cat, substr(text,1,140) text, at, status FROM tickets WHERE lower(email)=?" + (f" OR dev IN ({ph})" if devs else "") + " ORDER BY id DESC LIMIT 30"
        tickets = [dict(x) for x in c.execute(q, (email, *devs))]
        log = [dict(x) for x in c.execute("SELECT at, who, what FROM audit WHERE what LIKE ? ORDER BY at DESC LIMIT 20", (f"%{email}%",))]
    return page(req, "user_card.html", active="users", a=a, prof=prof, devs=dl, tickets=tickets, log=log, smtp=smtp_ready())


def _back(req, email, msg=""):
    if msg:
        req.session["umsg"] = msg
    return RedirectResponse(str(req.url_for("user_card", email=email)), 303)


@app.post("/users/{email}/action")
def user_action(req: Request, email: str, act: str = Form(...), note: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token); email = email.strip().lower()
    if not is_super(u) and act != "note":
        raise HTTPException(403, "Faqat bosh administrator")
    if not _acct(email):
        raise HTTPException(404)
    t = int(time.time())
    with db() as c:
        if act == "block":
            c.execute("UPDATE accounts SET blocked=1, revoked_before=? WHERE email=?", (t, email))
        elif act == "unblock":
            c.execute("UPDATE accounts SET blocked=0 WHERE email=?", (email,))
        elif act == "logout":
            c.execute("UPDATE accounts SET revoked_before=? WHERE email=?", (t, email))
        elif act == "nopw":
            c.execute("UPDATE accounts SET pw=NULL, revoked_before=? WHERE email=?", (t, email))
        elif act == "note":
            c.execute("UPDATE accounts SET note=? WHERE email=?", (note.strip()[:500], email))
    if act == "reset":
        r = otp_start(email, "reset", "uz", ip(req))
        audit(u, f"foydalanuvchi {email}: parolni tiklash kodi yuborildi ({'ok' if r.get('ok') else r.get('err')})")
        return _back(req, email)
    if act == "delete":
        from .api2 import purge_account
        n, devs = purge_account(email)
        audit(u, f"foydalanuvchi {email} hisobi oʻchirildi (bosh admin) · qurilmalar {len(devs)} · murojaat {n['tickets']}")
        return RedirectResponse(str(req.url_for("users")), 303)
    names = {"block": "bloklandi", "unblock": "blokdan chiqarildi", "logout": "barcha qurilmalardan chiqarildi", "nopw": "paroli bekor qilindi", "note": "izoh"}
    audit(u, f"foydalanuvchi {email}: {names.get(act, act)}")
    return _back(req, email)
