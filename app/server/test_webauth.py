"""Veb platforma sessiyasi va rollari testi: python3 test_webauth.py"""
import os, tempfile, subprocess

d = tempfile.mkdtemp()
os.environ.update(OVOZA_DATA=d, OVOZA_HTTPS="0", OVOZA_TG_POLL="0", OVOZA_SMTP_HOST="test")
subprocess.run(["openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout",
                "-out", d + "/grant_ec.pem"], check=True)

from fastapi.testclient import TestClient              # noqa: E402
from ovoza_admin.app import app, db                    # noqa: E402
from ovoza_admin import control, webauth               # noqa: E402

F = []


def ok(c, m):
    print(("  ✓ " if c else "  ✗ ") + m)
    c or F.append(m)


s = TestClient(app, follow_redirects=False)

# ---------- mehmon ----------
me = s.get("/api/web/me").json()
ok(me["rol"] == "guest" and not me["kirgan"], "kirmagan foydalanuvchi — mehmon")
ok(me["limit"]["asr_sec"] == 120 and me["limit"]["tts_chars"] == 1200, "mehmon kvotasi")

# ---------- imzo ----------
t = webauth.sign("a@b.uz")
ok(webauth.read(t) == "a@b.uz", "sessiya imzosi oʻqildi")
ok(webauth.read(t[:-3] + "xyz") is None, "buzilgan imzo rad etildi")
ok(webauth.read(webauth.sign("a@b.uz", ttl=-5)) is None, "muddati oʻtgan sessiya rad etildi")

# ---------- pochta kodi bilan kirish ----------
control.OUTBOX.clear()
r = s.post("/api/web/auth/email/start", json={"email": "Test@Example.com", "lang": "uz"}).json()
ok(r.get("ok") and control.OUTBOX, "kod yuborildi")
code = "".join(ch for ch in control.OUTBOX[-1]["text"] if ch.isdigit())[:6]
ok(s.post("/api/web/auth/email/verify", json={"email": "test@example.com", "code": "000000"}).json().get("err") == "code",
   "notoʻgʻri kod rad etildi")

control.OUTBOX.clear()
s.post("/api/web/auth/email/start", json={"email": "test@example.com"})
code = "".join(ch for ch in control.OUTBOX[-1]["text"] if ch.isdigit())[:6]
r = s.post("/api/web/auth/email/verify", json={"email": "test@example.com", "code": code}).json()
ok(r.get("ok") and r["rol"] == "user", "kod bilan kirildi, roli — user")

me = s.get("/api/web/me").json()
ok(me["kirgan"] and me["email"] == "test@example.com", "sessiya kukisi ishladi")
ok(me["limit"]["asr_sec"] == 600 and me["limit"]["quota_mb"] == 500, "foydalanuvchi kvotasi")
with db() as c:
    ok(bool(c.execute("SELECT 1 FROM accounts WHERE email='test@example.com'").fetchone()), "hisob yaratildi")

# ---------- rol ----------
ok(s.post("/api/web/role", json={"email": "x@y.uz", "rol": "admin"}).status_code == 403,
   "oddiy foydalanuvchi rol bera olmaydi")

with db() as c:
    c.execute("UPDATE accounts SET role='author' WHERE email='test@example.com'")
ok(s.get("/api/web/me").json()["rol"] == "author", "accounts.role oʻqildi")
ok(s.get("/api/web/me").json()["limit"]["asr_sec"] == 1800, "muallif kvotasi")

with db() as c:
    c.execute("UPDATE accounts SET daily_sec=7200 WHERE email='test@example.com'")
ok(s.get("/api/web/me").json()["limit"]["asr_day"] == 7200, "hisobga alohida kunlik kvota")

# ---------- bloklangan hisob ----------
with db() as c:
    c.execute("UPDATE accounts SET blocked=1 WHERE email='test@example.com'")
ok(s.get("/api/web/me").json()["rol"] == "guest", "bloklangan hisob mehmonga tushdi")
with db() as c:
    c.execute("UPDATE accounts SET blocked=0 WHERE email='test@example.com'")

# ---------- ega ----------
webauth.OWNER = "ega@ovoza.cloud"
webauth.web_upsert("ega@ovoza.cloud", "email")
s2 = TestClient(app, follow_redirects=False)
s2.cookies.set("ovz_s", webauth.sign("ega@ovoza.cloud"))
ok(s2.get("/api/web/me").json()["rol"] == "owner", "ega roli sozlamadan")
ok(s2.post("/api/web/role", json={"email": "test@example.com", "rol": "moderator"}).json().get("ok"),
   "ega rol tayinladi")
ok(webauth.role_of("test@example.com") == "moderator", "rol saqlandi")
ok(s2.post("/api/web/role", json={"email": "test@example.com", "rol": "guest"}).status_code == 400,
   "«guest» rolini berib boʻlmaydi")

# ---------- chiqish ----------
ok(s.post("/api/web/auth/logout").json().get("ok"), "chiqish")
s.cookies.clear()
ok(s.get("/api/web/me").json()["rol"] == "guest", "chiqqandan keyin — mehmon")

print(("\nYIQILDI: " + ", ".join(F)) if F else "\nHammasi oʻtdi")
raise SystemExit(1 if F else 0)
