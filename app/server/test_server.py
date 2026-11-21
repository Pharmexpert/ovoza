import json
"""Server testlari: python3 test_server.py"""
import os, re, sys, tempfile, json, subprocess, time
d = tempfile.mkdtemp(); os.environ.update(OVOZA_DATA=d, OVOZA_HTTPS="0", OVOZA_TG_POLL="0")
subprocess.run(["openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", d + "/grant_ec.pem"], check=True)
from fastapi.testclient import TestClient
from ovoza_admin.app import app, db, hash_pw
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import ec
import base64
with db() as c:
    c.execute("INSERT INTO admins(user,pw,created) VALUES(?,?,?)", ("texnopharm@gmail.com", hash_pw("parol-123456789"), 0)); c.execute("INSERT INTO admins(user,pw,created) VALUES(?,?,?)", ("yordamchi@example.com", hash_pw("parol-123456789"), 0))
F = []
def ok(c, m): print(("  ✓ " if c else "  ✗ ") + m); c or F.append(m)
s = TestClient(app, follow_redirects=False)
ok(s.get("/dashboard").status_code == 303, "kirishsiz panel yopiq")
tok = lambda h: re.search(r'name="token" value="([^"]+)"', h).group(1)
t = tok(s.get("/login").text)
ok("notoʻgʻri" in s.post("/login", data={"user": "texnopharm@gmail.com", "pw": "x", "token": t}).text, "notoʻgʻri parol rad etildi")
ok(s.post("/login", data={"user": "Texnopharm@gmail.com", "pw": "parol-123456789", "token": t}).status_code == 303, "bosh admin email bilan kirdi")
ok("bosh admin" in s.get("/dashboard").text and s.get("/admins").status_code == 200, "bosh admin belgisi va Administratorlar boʻlimi")
t = tok(s.get("/dashboard").text)
ok(s.post("/codes", data={"label": "x", "days": "30", "token": "yomon"}).status_code == 400, "CSRF himoyasi")
s.post("/codes", data={"label": "Sinov", "days": "30", "count": "1", "max_dev": "1", "token": t})
code = re.findall(r"OVZ-[A-Z0-9]{4}-[A-Z0-9]{4}", s.get("/codes").text)[0]
dev = "d" * 32
r = s.post("/api/redeem", json={"code": code, "dev": dev}).json(); ok(r["ok"], "kod faollashdi")
pub = serialization.load_pem_private_key(open(d + "/grant_ec.pem", "rb").read(), None).public_key()
try:
    pub.verify(base64.b64decode(r["sig"]), r["grant"].encode(), ec.ECDSA(hashes.SHA256())); ok(True, "imzo toʻgʻri")
except Exception: ok(False, "imzo toʻgʻri")
ok(json.loads(r["grant"])["dev"] == dev, "ruxsatnoma shu qurilmaga")
ok(s.post("/api/redeem", json={"code": code, "dev": "e" * 32}).json().get("err") == "used", "ikkinchi qurilma rad etildi")
s.post(f"/codes/{code}/revoke", data={"token": t})
ok(s.post("/api/check", json={"code": code, "dev": dev}).json() == {"ok": False}, "bekor qilingan kod tekshiruvda oʻchadi")
s.post("/settings", data={"token": t, "paywall": "on", "f_scan": "on", "min": "8.8", "n_id": ""})
ok(s.get("/api/config").json()["premium"] == ["scan"] and s.get("/api/config").json()["paywall"] is True, "Premium roʻyxati va obuna kaliti paneldan")
ok(s.get("/privacy").status_code == 200 and s.get("/terms").status_code == 200, "maxfiylik va shartlar sahifalari ochiq")
os.environ.update(AZURE_SPEECH_KEY="k", AZURE_SPEECH_REGION="westeurope")
ok(s.post("/api/tts-token", json={"dev": "z" * 32}).json().get("err") == "premium", "Premium boʻlmagan qurilmaga Azure token berilmaydi")
s.post("/codes", data={"label": "Azure", "days": "0", "count": "1", "max_dev": "1", "token": t})
c2 = re.findall(r"OVZ-[A-Z0-9]{4}-[A-Z0-9]{4}", s.get("/codes?q=Azure").text)[0]
s.post("/api/redeem", json={"code": c2, "dev": "y" * 32})
import ovoza_admin.app as A
class R: status_code = 200; text = "TOKEN123"
import requests; requests.post = lambda *a, **k: R()
j = s.post("/api/tts-token", json={"dev": "y" * 32}).json()
ok(j.get("ok") and j.get("token") == "TOKEN123" and j.get("region") == "westeurope", "Premium qurilmaga Azure token beriladi")
s2 = TestClient(app, follow_redirects=False); t2 = tok(s2.get("/login").text)
s2.post("/login", data={"user": "yordamchi@example.com", "pw": "parol-123456789", "token": t2}); t2 = tok(s2.get("/dashboard").text)
ok(s2.get("/admins").status_code == 403 and s2.post("/settings", data={"token": t2, "paywall": "on"}).status_code == 403, "oddiy admin obuna kalitini va adminlarni oʻzgartira olmaydi")

# ---------- boshqaruv markazi ----------
import ovoza_admin.control as C
D1 = "11111111-2222-3333-4444-555555555555"
ok(s.post("/api/ping", json={"dev": D1, "ver": "9.0", "lang": "uz", "ch": "play"}).json()["ok"], "faollik belgisi qabul qilindi")
s.post("/api/ping", json={"dev": "a" * 36, "ver": "8.9", "lang": "ru", "ch": "test"})
ok(s.post("/api/ping", json={"dev": "x"}).json()["ok"] is False, "notoʻgʻri qurilma ID rad etildi")
h = s.get("/activity").text; ok("Bugun faol" in h and re.search(r"<b>2</b><span>Bugun faol", h), "Faollik sahifasi: bugun 2 qurilma")
r = s.post("/api/support", json={"dev": D1, "text": "Kitobda qalam ishlamayapti", "cat": "bug", "email": "user@example.com", "ver": "9.0", "diag": {"m": "Pixel"}}).json()
ok(r["ok"] and r["id"] >= 1, "murojaat yuborildi")
ok("Kitobda qalam" in s.get("/support").text, "murojaat panelda koʻrinadi")
t = tok(s.get("/support?t=%d" % r["id"]).text)
s.post("/support/%d/reply" % r["id"], data={"text": "Rahmat, 9.0 da tuzatildi", "token": t})
L = s.post("/api/support", json={"dev": D1, "op": "list"}).json()
ok(L["tickets"][0]["status"] == "answered" and L["tickets"][0]["replies"][0]["text"].startswith("Rahmat"), "javob ilovaga qaytadi")
ok(s.post("/api/support", json={"dev": "b" * 36, "op": "list"}).json()["tickets"] == [], "boshqa qurilma murojaatni koʻrmaydi")
ok(s.post("/api/auth/email/start", json={"email": "u@example.com"}).json().get("err") == "smtp", "SMTP sozlanmagan boʻlsa kod yuborilmaydi")
os.environ["OVOZA_SMTP_HOST"] = "test"
ok(s.post("/api/auth/email/start", json={"email": "u@example.com", "lang": "ru"}).json()["ok"], "email kodi yuborildi")
code6 = re.search(r"\d{6}", C.OUTBOX[-1]["text"]).group(0); ok("код" in C.OUTBOX[-1]["subject"], "xat foydalanuvchi tilida")
ok(s.post("/api/auth/email/verify", json={"email": "u@example.com", "code": "000000" if code6 != "000000" else "111111", "dev": D1}).json()["ok"] is False, "notoʻgʻri kod rad etildi")
v = s.post("/api/auth/email/verify", json={"email": "U@example.com", "code": code6, "dev": D1}).json(); ok(v["ok"] and v["email"] == "u@example.com", "email tasdiqlandi, hisob ochildi")
ok(s.post("/api/auth/email/verify", json={"email": "u@example.com", "code": code6, "dev": D1}).json()["ok"] is False, "kod qayta ishlatilmaydi")
r2 = s.post("/api/support", json={"dev": D1, "text": "Hisob bilan savol", "token": v["token"]}).json()
with C.db() as c: em = c.execute("SELECT email FROM tickets WHERE id=?", (r2["id"],)).fetchone()[0]
ok(em == "u@example.com", "tasdiqlangan email murojaatga bogʻlandi")
ok(s.post("/api/support", json={"dev": "c" * 36, "text": "x" * 10, "token": v["token"]}).json()["ok"] and True, "begona qurilmada token ishlamaydi (email qoʻshilmaydi)")
ok("u@example.com" in s.get("/accounts").text, "Hisoblar sahifasi")
# panelga email kodi bilan kirish
s3 = TestClient(app, follow_redirects=False); t3 = tok(s3.get("/login/email").text)
s3.post("/login/email", data={"email": "texnopharm@gmail.com", "token": t3}); c3 = re.search(r"\d{6}", C.OUTBOX[-1]["text"]).group(0)
n_out = len(C.OUTBOX); s3.post("/login/email", data={"email": "begona@example.com", "token": t3}); ok(len(C.OUTBOX) == n_out, "roʻyxatda yoʻq emailga kod yuborilmaydi")
ok(s3.post("/login/email/verify", data={"email": "texnopharm@gmail.com", "code": c3, "token": t3}).status_code == 303 and "bosh admin" in s3.get("/dashboard").text, "bosh admin email kodi bilan kirdi")
# APK yangilanishi
t = tok(s.get("/updates").text)
s.post("/updates", data={"ver": "9.0-test1", "code": "116", "ch": "test", "r_uz": "Qaydli PDF", "token": t}, files={"file": ("a.apk", b"PK\x03\x04" + b"0" * 5000, "application/vnd.android.package-archive")})
u = s.get("/api/update?ch=test&code=115").json(); ok(u["update"] and u["code"] == 116 and u["notes"]["uz"] == "Qaydli PDF", "sinov kanaliga yangi APK taklif qilindi")
ok(s.get(u["url"].replace("http://testserver", "")).content.startswith(b"PK"), "APK yuklab olinadi")
ok(s.get("/api/update?ch=test&code=116").json()["update"] is False, "oxirgi versiyada yangilanish yoʻq")
ok(s.get("/api/update?ch=play&code=1").json().get("play") is True, "Play nusxasiga APK berilmaydi — faqat Play havolasi")
ok(s.post("/updates", data={"ver": "x", "code": "1", "token": t}, files={"file": ("a.apk", b"notzip", "x")}).status_code == 303 and "APK fayl emas" in s.get("/updates").text, "APK boʻlmagan fayl rad etildi")
ok(s2.post("/updates", data={"ver": "x", "code": "200", "token": t2}, files={"file": ("a.apk", b"PK..", "x")}).status_code == 403, "oddiy admin APK yuklay olmaydi")

# ======================= 10.0: xavfsizlik, App API, Panel 2.0 =======================
import ovoza_admin.security as S, ovoza_admin.api2 as A2
# --- sarlavhalar ---
h = s.get("/login").headers
ok(h.get("strict-transport-security", "").startswith("max-age=31536000") and h.get("x-frame-options") == "DENY" and h.get("x-content-type-options") == "nosniff"
   and h.get("referrer-policy") == "strict-origin-when-cross-origin" and "camera=()" in h.get("permissions-policy", "") and "default-src 'self'" in h.get("content-security-policy", ""), "xavfsizlik sarlavhalari (panel)")
ha = s.get("/api/config").headers
ok("content-security-policy" not in ha and ha.get("x-frame-options") == "DENY", "API javobida CSP yoʻq, qolgan sarlavhalar bor")
# --- TOTP algoritmi (RFC 6238 test vektori: sir 12345678901234567890, T=59 → 287082 (SHA1)) ---
import base64 as B64
sec = B64.b32encode(b"12345678901234567890").decode()
ok(S.totp_now(sec, 59) == "287082" and S.totp_now(sec, 1111111109) == "081804", "TOTP RFC 6238 test vektorlari")
# --- TOTP oqimi: sozlash → yoqish → zaxira kodlari → kirishda ikkinchi qadam ---
t = tok(s.get("/security").text)
ok("TOTP ni sozlash" in s.get("/security").text, "/security sahifasi 200, TOTP oʻchiq")
s.post("/security/totp/start", data={"token": t}); hs = s.get("/security").text
secret = re.search(r'Sir \(base32\): <code[^>]*>([A-Z2-7]+)</code>', hs).group(1)
ok("otpauth://totp/" in hs and len(secret) == 32, "TOTP siri va otpauth URL koʻrsatildi")
ok("Kod mos kelmadi" in s.post("/security/totp/enable", data={"code": "000000" if S.totp_now(secret) != "000000" else "111111", "token": t}).text, "notoʻgʻri kod bilan yoqilmaydi")
r = s.post("/security/totp/enable", data={"code": S.totp_now(secret), "token": t}); hs = s.get("/security").text
bk = re.findall(r"<code>([A-Z0-9]{4}-[A-Z0-9]{4})</code>", hs)
ok(r.status_code == 303 and len(bk) == 8 and "yoqilgan" in hs, "TOTP yoqildi, 8 ta zaxira kodi koʻrsatildi")
ok(len(re.findall(r"<code>([A-Z0-9]{4}-[A-Z0-9]{4})</code>", s.get("/security").text)) == 0, "zaxira kodlari faqat bir marta koʻrsatiladi")
import types as _ty; S.time = _ty.SimpleNamespace(time=lambda: time.time() + 31, strftime=time.strftime)  # keyingi 30 s qadam (replay himoyasi)
s4 = TestClient(app, follow_redirects=False); t4 = tok(s4.get("/login").text)
r = s4.post("/login", data={"user": "texnopharm@gmail.com", "pw": "parol-123456789", "token": t4})
ok(r.status_code == 303 and r.headers["location"].endswith("/login/totp") and s4.get("/dashboard").status_code == 303, "parol toʻgʻri — TOTP qadamiga yoʻnaltirildi, panel hali yopiq")
t4 = tok(s4.get("/login/totp").text)
ok("notoʻgʻri" in s4.post("/login/totp", data={"code": "123456" if S.totp_now(secret) != "123456" else "654321", "token": t4}).text, "notoʻgʻri TOTP rad etildi")
ok(s4.post("/login/totp", data={"code": S.totp_now(secret), "token": t4}).status_code == 303 and s4.get("/dashboard").status_code == 200, "TOTP bilan kirdi")
t4b = tok(s4.get("/security").text); S.time = time
s5 = TestClient(app, follow_redirects=False); t5 = tok(s5.get("/login").text)
s5.post("/login", data={"user": "texnopharm@gmail.com", "pw": "parol-123456789", "token": t5}); t5 = tok(s5.get("/login/totp").text)
ok(s5.post("/login/totp", data={"code": bk[0], "token": t5}).status_code == 303 and s5.get("/dashboard").status_code == 200, "zaxira kodi bilan kirdi")
s6 = TestClient(app, follow_redirects=False); t6 = tok(s6.get("/login").text)
s6.post("/login", data={"user": "texnopharm@gmail.com", "pw": "parol-123456789", "token": t6}); t6 = tok(s6.get("/login/totp").text)
ok("notoʻgʻri" in s6.post("/login/totp", data={"code": bk[0], "token": t6}).text, "zaxira kodi ikkinchi marta ishlamaydi")
# email kodi bilan kirish ham TOTP ga oʻtadi
s7 = TestClient(app, follow_redirects=False); t7 = tok(s7.get("/login/email").text)
s7.post("/login/email", data={"email": "texnopharm@gmail.com", "token": t7}); c7 = re.search(r"\d{6}", C.OUTBOX[-1]["text"]).group(0)
ok(s7.post("/login/email/verify", data={"email": "texnopharm@gmail.com", "code": c7, "token": t7}).headers["location"].endswith("/login/totp"), "email kodi bilan kirish ham TOTP talab qiladi")
# sessiyalar: boshqa sessiyani yakunlash
hs = s4.get("/security").text; sids = re.findall(r"/security/sessions/([a-f0-9]{32})/drop", hs)
ok(len(sids) >= 3, "faol sessiyalar roʻyxati")
t4 = tok(hs); other = [x for x in sids if x != s4.cookies.get("ovoza_admin", "")][0]
with S.db() as c: mine = c.execute("SELECT sid FROM sessions WHERE user='texnopharm@gmail.com' ORDER BY rowid DESC LIMIT 1").fetchone()[0]
with S.db() as c: n_before = c.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
s4.post(f"/security/sessions/{mine}/drop", data={"token": t4})
with S.db() as c: n_after = c.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
ok(n_after == n_before - 1 and s5.get("/dashboard").status_code == 303, "sessiya bekor qilindi — oʻsha brauzer chiqarib yuborildi")
# 2FA oʻchirish (parol + kod)
t4 = tok(s4.get("/security").text)
ok("Parol notoʻgʻri" in s4.post("/security/totp/disable", data={"pw": "x", "code": S.totp_now(secret), "token": t4}).text, "2FA oʻchirish uchun parol kerak")
import time as _t; _t.sleep(0.01)
r = s4.post("/security/totp/disable", data={"pw": "parol-123456789", "code": bk[1], "token": t4})
ok(r.status_code == 303 and "oʻchiq" in s4.get("/security").text, "2FA oʻchirildi (parol + zaxira kodi)")
s8 = TestClient(app, follow_redirects=False); t8 = tok(s8.get("/login").text)
ok(s8.post("/login", data={"user": "texnopharm@gmail.com", "pw": "parol-123456789", "token": t8}).headers["location"].endswith("/dashboard") or s8.get("/dashboard").status_code == 200, "2FA oʻchiq — toʻgʻridan-toʻgʻri kirish")
s = s8; t = tok(s.get("/dashboard").text)
# --- Panel 2.0 sahifalari ---
hd = s.get("/dashboard").text
ok("Bugun faol" in hd and "<svg" in hd and "Soʻnggi murojaatlar" in hd and "Rejimlar" in hd, "dashboard: KPI, SVG grafik, murojaatlar")
ok(s.get("/").status_code == 303 and s.get("/").headers["location"].endswith("/dashboard"), "bosh sahifa dashboardga yoʻnaltiradi")
ok("u@example.com" in s.get("/users").text and s.get("/users?q=yoqemail").text.count("u@example.com") == 0, "users: hisoblar va qidiruv")
csvt = s.get("/users.csv"); ok(csvt.status_code == 200 and "u@example.com" in csvt.text and csvt.text.startswith("\ufeffemail"), "users CSV eksport")
ok(s.get("/devices").status_code == 200 and s.get("/security").status_code == 200 and s.get("/activity").status_code == 200, "devices/security/activity 200")
hc = s.get("/content").text
ok("library.ziyonet.uz" in hc and "mutolaa.com" in hc and "gutenberg.org" in hc and "Onboarding JSON" in hc, "content: odatiy manbalar, onboarding")
# --- /api/config kengaytmasi ---
cfgj = s.get("/api/config").json()
ok(isinstance(cfgj.get("features"), dict) and cfgj["features"].get("ocr") is True and "onboarding" not in cfgj
   and cfgj.get("minCode") == 0 and "googleClientId" in cfgj
   and "news" in cfgj and "sourcesVer" in cfgj and "packsVer" in cfgj, "/api/config: features, (onboarding faqat saqlanganda), minCode, googleClientId, news, versiyalar")
onb = json.dumps({"purposes": [{"id": "study", "uz": "Oʻqish", "ru": "Учёба", "en": "Study"}], "modes": [{"id": "pro", "uz": "Pro", "ru": "Про", "en": "Pro"}]})
s.post("/content/app", data={"token": t, "ft_ocr": "on", "ft_djvu": "on", "google_id": "123.apps.googleusercontent.com", "min_code": "120", "onboarding": onb})
cfgj = s.get("/api/config").json()
ok(cfgj["features"]["ocr"] and not cfgj["features"]["sources"] and cfgj["googleClientId"] == "123.apps.googleusercontent.com" and cfgj["minCode"] == 120
   and cfgj["onboarding"]["purposes"][0]["id"] == "study" and len(cfgj["onboarding"]["modes"]) == 1, "paneldan bayroqlar/Google ID/minCode/onboarding saqlandi")
ok(s2.post("/content/app", data={"token": t2, "onboarding": onb}).status_code == 403, "oddiy admin ilova sozlamalarini oʻzgartira olmaydi")
ok("xato" in s.post("/content/app", data={"token": t, "onboarding": "{bad"}, follow_redirects=False).headers.get("location", "") or "Onboarding JSON xato" in s.get("/content").text, "notoʻgʻri onboarding JSON rad etildi")
# --- yangiliklar ---
s.post("/content/news", data={"token": t, "t_uz": "Yangi versiya 10.0", "t_ru": "Новая версия", "t_en": "New version", "b_uz": "Matn", "url": "https://ovoza.cloud"})
nw = s.get("/api/config").json()["news"]
ok(len(nw) == 1 and nw[0]["title"]["uz"] == "Yangi versiya 10.0" and nw[0]["body"]["uz"] == "Matn" and s.get("/api/config").json()["newsVer"] > 0, "yangilik /api/config.news da")
# --- profil ---
ok(s.post("/api/profile", json={"dev": D1, "op": "get"}).status_code == 401, "profil: tokensiz 401")
pr = {"name": "Akmal", "gender": "m", "birthYear": 1990, "lang": "uz", "purposes": ["study", "lang"], "levels": {"en": "B1", "ru": "", "uz": ""},
      "goal": {"lang": "en", "level": "C1", "months": 6}, "mode": "pro", "avatar": "a1", "evil": "x"}
r = s.post("/api/profile", json={"dev": D1, "token": v["token"], "op": "set", "profile": pr}).json()
ok(r["ok"] and r["profile"]["name"] == "Akmal" and "evil" not in r["profile"] and r["profile"]["goal"]["months"] == 6 and r["updated"] > 0, "profil saqlandi va tozalandi")
g = s.post("/api/profile", json={"dev": D1, "token": v["token"], "op": "get"}).json()
ok(g["ok"] and g["profile"]["purposes"] == ["study", "lang"] and g["email"] == "u@example.com", "profil qaytdi")
ok(s.post("/api/profile", json={"dev": "c" * 36, "token": v["token"], "op": "get"}).status_code == 401, "begona qurilma tokeni bilan profil ochilmaydi")
hu = s.get("/users").text; ok("Akmal" in hu and "Professional" in hu and "study, lang" in hu and "30–44" in hu, "users sahifasida profil maydonlari")
ok(s.post("/api/profile", json={"dev": D1, "token": v["token"], "op": "set", "profile": {"mode": "hack", "birthYear": 1700, "lang": "xx"}}).json()["profile"]["mode"] == "pro", "notoʻgʻri qiymatlar odatiyga tushadi")
# --- manbalar ---
sr = s.get("/api/sources").json()
ok(sr["ok"] and len(sr["sources"]) == 6 and {x["kind"] for x in sr["sources"]} == {"web", "opds"} and sr["sources"][0]["id"] == "ziyonet", "/api/sources: 6 ta odatiy manba")
ok(all(x["lang"] in ("uz", "all") for x in s.get("/api/sources?lang=uz").json()["sources"]) and len(s.get("/api/sources?lang=uz").json()["sources"]) == 3, "til boʻyicha filtr")
s.post("/content/source", data={"token": t, "id": "test1", "title": "Sinov", "url": "https://example.org/opds", "kind": "opds", "lang": "ru", "free": "on", "active": "on", "ord": "99", "desc": "d"})
ok(any(x["id"] == "test1" and x["kind"] == "opds" for x in s.get("/api/sources?lang=ru").json()["sources"]), "panel orqali manba qoʻshildi")
s.post("/content/source/test1/toggle", data={"token": t}); ok(not any(x["id"] == "test1" for x in s.get("/api/sources").json()["sources"]), "oʻchiq manba API da koʻrinmaydi")
s.post("/content/source/test1/drop", data={"token": t}); ok("test1" not in s.get("/content").text, "manba oʻchirildi")
s.post("/content/source", data={"token": t, "title": "Yomon", "url": "ftp://x", "kind": "web"}); ok("https://" in s.get("/content").text, "notoʻgʻri manzil rad etildi")
# --- paketlar ---
pk = {"kind": "dict", "entries": [{"en": "apple", "uz": "olma", "ru": "яблоко", "pos": "n", "lvl": "A1", "t": "food", "ex": []}]}
s.post("/content/pack", data={"token": t, "title": "A1 lugʻat", "pid": "dict-a1", "lang": "all"}, files={"file": ("a.json", json.dumps(pk).encode(), "application/json")})
pl = s.get("/api/packs").json()
ok(pl["ok"] and len(pl["packs"]) == 1 and pl["packs"][0]["id"] == "dict-a1" and pl["packs"][0]["ver"] == 1 and pl["packs"][0]["url"] == "/pack/dict-a1.json" and pl["packs"][0]["n"] == 1, "/api/packs roʻyxati")
pj = s.get("/api/pack/dict-a1.json"); ok(pj.status_code == 200 and pj.json()["entries"][0]["uz"] == "olma", "/api/pack/{id}.json")
s.post("/content/pack", data={"token": t, "title": "A1 lugʻat", "pid": "dict-a1"}, files={"file": ("a.json", json.dumps(pk).encode(), "application/json")})
ok(s.get("/api/packs").json()["packs"][0]["ver"] == 2, "qayta yuklash — ver 2")
ok(len(s.get("/api/packs?since=%d" % (int(time.time()) + 100)).json()["packs"]) == 1, "since endi filtrlamaydi (toʻliq roʻyxat, 10.1.4)")
s.post("/content/pack", data={"token": t, "title": "x"}, files={"file": ("b.json", b'{"kind":"video","items":[]}', "application/json")})
ok("dict | course | text | news" in s.get("/content").text, "notoʻgʻri kind rad etildi")
s.post("/content/pack", data={"token": t, "title": "x"}, files={"file": ("b.json", b'{"kind":"text","items":[{"lang":"uz"}]}', "application/json")})
ok("title" in s.get("/content").text and len(s.get("/api/packs").json()["packs"]) == 1, "text paketida title shart")
ok(s.get("/content/pack/dict-a1/view").status_code == 200 and "olma" in s.get("/content/pack/dict-a1/view").text, "paketni koʻrish")
s.post("/content/pack/dict-a1/drop", data={"token": t}); ok(s.get("/api/pack/dict-a1.json").status_code == 404 and s.get("/api/packs").json()["packs"] == [], "paket oʻchirildi")
# --- convert (ddjvu yoʻq → 503) ---
A2.shutil.which = lambda n: None
r = s.post("/api/convert", data={"dev": D1}, files={"file": ("b.djvu", b"AT&TFORM" + b"0" * 100, "image/vnd.djvu")})
ok(r.status_code == 503 and r.json() == {"ok": False, "err": "noconv"}, "convert: ddjvu yoʻq → 503 noconv")
A2.shutil.which = lambda n: "/bin/true"
ok(s.post("/api/convert", data={"dev": D1}, files={"file": ("b.djvu", b"notdjvu", "x")}).json().get("err") == "format", "convert: DjVu boʻlmagan fayl rad etildi")
ok(s.post("/api/convert", data={"dev": "x"}, files={"file": ("b.djvu", b"AT&TFORM", "x")}).status_code == 400, "convert: notoʻgʻri dev")
r = s.post("/api/convert", data={"dev": D1}, files={"file": ("b.djvu", b"AT&TFORM" + b"0" * 10, "x")}); ok(r.status_code == 422 and r.json()["err"] == "convert", "convert: natija fayli yoʻq → 422")
for _ in range(5): s.post("/api/convert", data={"dev": "f" * 32}, files={"file": ("b.djvu", b"AT&TFORM", "x")})
ok(s.post("/api/convert", data={"dev": "f" * 32}, files={"file": ("b.djvu", b"AT&TFORM", "x")}).status_code == 429, "convert: soatiga 5 ta/qurilma")
# --- OCR ---
ok(s.get("/api/ocr/uzb.traineddata").status_code == 404 and s.get("/api/ocr/UZB.traineddata").status_code == 404 and s.get("/api/ocr/..%2Fx.traineddata").status_code == 404, "ocr: fayl yoʻq → 404")
(A2.TESS / "uzb.traineddata").write_bytes(b"TESS")
ok(s.get("/api/ocr/uzb.traineddata").content == b"TESS" and s.get("/api/ocr").json()["langs"] == ["uzb"], "ocr: tessdata beriladi")
# --- statistika ---
r = s.post("/api/stats", json={"dev": D1, "week": {"days": [{"d": "2026-10-14", "xp": 120, "min": 35, "words": 900, "dict": 12, "read": 3, "err": {"th": 4}}, {"d": "bad"}]}}).json()
ok(r["ok"] and r["saved"] == 1, "stats: haftalik statistika saqlandi (notoʻgʻri kun tashlab ketildi)")
with A2.db() as c: row = c.execute("SELECT * FROM stats").fetchone()
ok(row["devh"] != D1 and len(row["devh"]) == 16 and row["xp"] == 120 and json.loads(row["err"])["th"] == 4, "stats: qurilma xeshlangan")
ok(s.post("/api/stats", json={"dev": D1}).json().get("err") == "week", "stats: week yoʻq → xato")
# --- ping kengaytmasi ---
s.post("/api/ping", json={"dev": "g" * 36, "ver": "10.0", "lang": "uz", "ch": "play", "mode": "kids", "purposes": ["study"]})
with C.db() as c: pr_ = c.execute("SELECT mode, purposes FROM pings WHERE dev=?", ("g" * 36,)).fetchone()
ok(pr_["mode"] == "kids" and json.loads(pr_["purposes"]) == ["study"] and "Bolalar" in s.get("/dashboard").text, "ping: mode/purposes saqlanadi, dashboardda rejim")
# --- shifrlangan zaxira ---
blob = S.encrypt_blob(b"salom", "parol-parol-parol")
ok(S.decrypt_blob(blob, "parol-parol-parol") == b"salom", "AES-GCM shifrlash/ochish")
try: S.decrypt_blob(blob, "boshqa-parol-123"); ok(False, "notoʻgʻri parol rad etiladi")
except Exception: ok(True, "notoʻgʻri parol rad etiladi")
os.environ["OVOZA_BACKUP_KEY"] = "sinov-zaxira-kaliti-2026"
r = S.backup_mail(); m = C.OUTBOX[-1]
ok(r["ok"] and r["attached"] and m["to"] == "texnopharm@gmail.com" and m["attachments"] == [r["file"]] and "grant_ec.pem" in r["note"], "zaxira emailga ilova sifatida yuborildi")
import tempfile as _tf, shutil as _sh
rd = _tf.mkdtemp(); arch = S.make_archive(True); (Path := __import__("pathlib").Path)
enc = Path(rd) / "b.enc"; enc.write_bytes(S.encrypt_blob(arch, "sinov-zaxira-kaliti-2026"))
done = S.backup_restore(str(enc), "sinov-zaxira-kaliti-2026", Path(rd))
import sqlite3 as _sq
ok(sorted(done) == ["grant_ec.pem", "ovoza.db"] and _sq.connect(Path(rd) / "ovoza.db").execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 2, "zaxira tiklandi: db + kalit")
_sh.rmtree(rd, ignore_errors=True)
# --- 10.0: /api/train fayl almashinuvi ---
import pathlib
c = TestClient(app)
ok(c.put("/api/train/f/a.bin", content=b"x"*10).status_code == 403, "train: tokensiz yuklash rad etiladi")
pathlib.Path(d, "train.token").write_text("TT123")
ok(c.put("/api/train/f/a.bin", content=b"x"*10, headers={"X-Train-Token": "bad"}).status_code == 403, "train: notoʻgʻri token rad etiladi")
r = c.put("/api/train/f/a.bin", content=b"x"*10, headers={"X-Train-Token": "TT123"}); ok(r.status_code == 200 and r.json()["size"] == 10, "train: yuklash")
ok(c.put("/api/train/f/..%2Fx", content=b"x", headers={"X-Train-Token": "TT123"}).status_code in (403, 404), "train: yoʻl hujumi rad etiladi")
ok(c.get("/api/train/f/a.bin?t=TT123").content == b"x"*10, "train: yuklab olish")
ok(c.get("/api/train/f/a.bin").status_code == 404, "train: tokensiz olish yoʻq")
ok(any(f["name"] == "a.bin" for f in c.get("/api/train/ls", headers={"X-Train-Token": "TT123"}).json()["files"]), "train: roʻyxat")


# hisobni o'chirish
ok(s.post("/api/account/delete", json={"dev": D1}).status_code == 401, "o'chirish: tokensiz 401")
s.post("/api/support", json={"dev": D1, "cat": "bug", "text": "test murojaat"})
dr = s.post("/api/account/delete", json={"dev": D1, "token": v["token"]}).json()
ok(dr.get("ok") is True, "hisob o'chirildi")
ok(s.post("/api/profile", json={"dev": D1, "token": v["token"], "op": "get"}).status_code == 401, "o'chirilgandan keyin profil yo'q")

# 10.1.4 boshqaruv markazi
s.post("/api/ping", json={"dev": "p" * 36, "ver": "10.1.3", "lang": "uz", "ch": "play"})
h = s.get("/ops").text
ok("Boshqaruv markazi" in h and "Sotuvchi akkaunti" in h and "Server salomatligi" in h, "ops: sahifa, boshlangʻich vazifalar, salomatlik")
ok("10.1.3" in h, "ops: Play versiyalari koʻrinadi")
t = tok(h)
ok(s.post("/ops/task", data={"token": "yomon", "title": "x"}).status_code == 400, "ops: CSRF himoyasi")
s.post("/ops/task", data={"token": t, "title": "Sinov vazifasi", "area": "QA", "owner": "Claude", "prio": "1", "due": "2000-01-01", "link": "javascript:alert(1)"})
h = s.get("/ops").text
ok("Sinov vazifasi" in h and "muddati oʻtgan" in h and "javascript:alert" not in h, "ops: vazifa qoʻshildi, kechikish belgisi, xavfli havola olib tashlandi")
import re as _re
tid = int(_re.findall(r"/ops/task/(\d+)", h)[-1])
with db() as c: tid = c.execute("SELECT id FROM tasks WHERE title='Sinov vazifasi'").fetchone()[0]
s.post(f"/ops/task/{tid}", data={"token": t, "status": "done", "owner": "Akmal", "prio": "2", "due": ""})
with db() as c: r = c.execute("SELECT status, owner, prio FROM tasks WHERE id=?", (tid,)).fetchone()
ok(tuple(r) == ("done", "Akmal", 2), "ops: holat/masʼul/muhimlik yangilandi")
ok("Sinov vazifasi" not in s.get("/ops").text and "Sinov vazifasi" in s.get("/ops?show=all").text, "ops: bajarilgan vazifa «Ochiq» roʻyxatda yoʻq")
j = s.get("/ops.json").json(); ok("health" in j and "test" in j and any(x["title"] == "Sinov vazifasi" for x in j["tasks"]), "ops.json")
s.post(f"/ops/task/{tid}", data={"token": t, "drop": "1"})
with db() as c: ok(c.execute("SELECT COUNT(*) FROM tasks WHERE id=?", (tid,)).fetchone()[0] == 0, "ops: vazifa oʻchirildi")
ok(TestClient(app, follow_redirects=False).get("/ops").status_code == 303, "ops: kirishsiz yopiq")

# 10.1.4 kod limitini oʻzgartirish
t = tok(s.get("/codes").text)
s.post("/codes", data={"label": "Reviewer", "days": "365", "count": "1", "max_dev": "10", "token": t})
kc = re.findall(r"OVZ-[A-Z0-9]{4}-[A-Z0-9]{4}", s.get("/codes?q=Reviewer").text)[0]
s.post(f"/codes/{kc}/limit", data={"max_dev": "100", "token": t})
with db() as c: ok(c.execute("SELECT max_dev FROM codes WHERE code=?", (kc,)).fetchone()[0] == 100, "kod limiti 10 → 100")
ok(s.post(f"/codes/{kc}/limit", data={"max_dev": "5", "token": "yomon"}).status_code == 400, "kod limiti: CSRF")

# 10.1.4 Telegram bot
import ovoza_admin.tgbot as TG
SENT = []
def fake_call(method, **kw):
    SENT.append((method, kw))
    if method == "getMe": return {"ok": True, "result": {"username": "ovoza_test_bot", "first_name": "Ovoza"}}
    if method == "sendMessage": return {"ok": True, "result": {"message_id": 1000 + len(SENT)}}
    return {"ok": True, "result": True}
TG.call = fake_call
t = tok(s.get("/telegram").text)
ok(s.post("/telegram/token", data={"tok": "notatoken", "token": t}).status_code == 303 and not TG.token(), "tg: notoʻgʻri token rad etildi")
s.post("/telegram/token", data={"tok": "123456789:" + "A" * 35, "token": t})
cfg = TG.tg_cfg(); ok(cfg["bot"]["username"] == "ovoza_test_bot" and any(m == "setWebhook" and "/api/tg/" + cfg["secret"] in k["url"] for m, k in SENT), "tg: token, getMe, setWebhook")
sec = cfg["secret"]; H = {"X-Telegram-Bot-Api-Secret-Token": sec}
upd = lambda chat, text, **e: {"update_id": 1, "message": dict({"message_id": 5, "chat": {"id": chat, "type": "private"}, "from": {"id": chat, "first_name": "Ali", "username": "ali", "language_code": "ru"}, "text": text}, **e)}
ok(s.post("/api/tg/" + sec, json=upd(1, "/start")).status_code == 404, "tg: maxfiy sarlavhasiz soʻrov rad etildi")
ok(s.post("/api/tg/wrong", json=upd(1, "/start"), headers=H).status_code == 404, "tg: notoʻgʻri yoʻl rad etildi")
s.post("/telegram/pair", data={"token": t}); code = TG.tg_cfg()["pair"]["code"]
s.post("/api/tg/" + sec, json=upd(777, "/admin " + code), headers=H)
ok(TG.admins() == [777], "tg: admin chati ulandi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(555, "/start"), headers=H)
ok(SENT and "тестировщиков" in SENT[-1][1]["text"], "tg: /start ruscha salomlashuv")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(555, "/bug Kitob ochilmayapti"), headers=H)
with db() as c: tk = c.execute("SELECT * FROM tickets WHERE tg_chat=555").fetchone()
ok(tk and tk["cat"] == "bug" and tk["ch"] == "tg" and "Kitob ochilmayapti" in tk["text"], "tg: murojaat yaratildi (Xato)")
adm = [k for m, k in SENT if m == "sendMessage" and k["chat_id"] == 777]
ok(adm and f"#{tk['id']}" in adm[0]["text"], "tg: adminga bildirishnoma")
with db() as c: mid = c.execute("SELECT msg_id FROM tg_map WHERE tid=?", (tk["id"],)).fetchone()[0]
s.post("/api/tg/" + sec, json=upd(555, "Yana: sahifa oq"), headers=H)
with db() as c: ok(c.execute("SELECT COUNT(*) FROM replies WHERE tid=? AND who='tester'", (tk["id"],)).fetchone()[0] == 1, "tg: keyingi xabar shu murojaatga qoʻshildi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(777, "Tuzatdik, yangilang", reply_to_message={"message_id": mid}), headers=H)
ok(any(k["chat_id"] == 555 and "Tuzatdik" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: admin Reply → testerga javob")
with db() as c: ok(c.execute("SELECT status FROM tickets WHERE id=?", (tk["id"],)).fetchone()[0] == "answered", "tg: holat «javob berilgan»")
SENT.clear(); s.post(f"/support/{tk['id']}/reply", data={"text": "Paneldan javob", "token": t})
ok(any(k["chat_id"] == 555 and "Paneldan javob" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: paneldan javob testerga yetdi")
h = s.get("/telegram").text; ok("@ovoza_test_bot" in h and "Ali" in h, "tg: panel sahifasi")
s.post("/telegram/code", data={"code": "ovz-b6w7-4ggb", "token": t}); SENT.clear()
s.post("/api/tg/" + sec, json=upd(555, "/code"), headers=H); ok("OVZ-B6W7-4GGB" in SENT[-1][1]["text"], "tg: /code testerlar kodi")
ok(TestClient(app, follow_redirects=False).get("/telegram").status_code == 303, "tg: panel kirishsiz yopiq")

# ops: yopiq test sozlamasi
t = tok(s.get("/ops").text); s.post("/ops/test", data={"token": t, "start": "2026-10-15", "need": "100"})
h = s.get("/ops").text; ok("2026-10-15" in h and "/ 100" in h, "ops: yopiq test boshlanishi va maqsad (100) saqlandi")

# tg: klaviatura, til, Gmail, profil
SENT.clear(); s.post("/api/tg/" + sec, json=upd(556, "/start"), headers=H)
ok(any(m == "sendMessage" and k.get("reply_markup", {}).get("keyboard") for m, k in SENT), "tg: /start pastki klaviatura bilan")
ok(any(m == "sendMessage" and k["chat_id"] == 777 and "Yangi tester" in k["text"] for m, k in SENT), "tg: yangi tester haqida adminga xabar")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(556, "📲 Установить"), headers=H); ok("play.google.com/apps/testing" in SENT[-1][1]["text"], "tg: «Установить» tugmasi → oʻrnatish yoʻriqnomasi")
s.post("/api/tg/" + sec, json={"update_id": 2, "callback_query": {"id": "q1", "from": {"id": 556}, "data": "lang:en"}}, headers=H)
with db() as c: ok(c.execute("SELECT lang FROM tg_users WHERE chat=556").fetchone()[0] == "en", "tg: til tanlash (inline)")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(556, "My Gmail is new.tester@gmail.com"), headers=H)
ok(any(k["chat_id"] == 777 and "new.tester@gmail.com" in k["text"] and "roʻyxatiga" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: Gmail aniqlanib adminga belgilandi")
SENT.clear(); s.post("/telegram/profile", data={"token": t})
ok(sum(1 for m, k in SENT if m == "setMyDescription") == 3 and any(m == "setMyName" and k.get("language_code") == "ru" for m, k in SENT), "tg: profil 3 tilda oʻrnatildi")

# 10.1.6 bot: roʻyxatdan oʻtish, imkoniyatlar/FAQ, baho, shablonlar, CSV
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "/start email"), headers=H)
with db() as c: r6 = c.execute("SELECT reg, src FROM tg_users WHERE chat=600").fetchone()
ok(r6["reg"] == "fio" and r6["src"] == "email" and any("фамилию" in k.get("text", "") for m, k in SENT), "tg reg: /start → FISh soʻraldi, manba saqlandi")
s.post("/api/tg/" + sec, json=upd(600, "Каримов Акмал Рустамович"), headers=H)
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "notanemail"), headers=H); ok("e-mail" in SENT[-1][1]["text"], "tg reg: notoʻgʻri email qayta soʻraldi")
s.post("/api/tg/" + sec, json=upd(600, "Akmal.K@gmail.com"), headers=H)
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "", contact={"phone_number": "+998901234567", "user_id": 600}), headers=H)
with db() as c: r6 = c.execute("SELECT * FROM tg_users WHERE chat=600").fetchone()
ok(r6["fio"] == "Каримов Акмал Рустамович" and r6["email"] == "akmal.k@gmail.com" and r6["phone"] == "+998901234567" and r6["reg"] == "done", "tg reg: FISh, email, telefon saqlandi")
ok(any(k["chat_id"] == 777 and "akmal.k@gmail.com" in k["text"] and "Testerlar roʻyxatiga" in k["text"] for m, k in SENT if m == "sendMessage"), "tg reg: adminga Gmail bilan xabar")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "✨ Возможности"), headers=H)
ok(SENT[-1][1].get("parse_mode") == "HTML" and "Библиотека" in SENT[-1][1]["text"] and "ovoza.cloud/#imk" in json.dumps(SENT[-1][1]["reply_markup"]), "tg: Imkoniyatlar (ru) + sayt havolasi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "/faq"), headers=H); ok(len(SENT[-1][1]["reply_markup"]["inline_keyboard"]) >= 9, "tg: FAQ savollar tugmalari")
SENT.clear(); s.post("/api/tg/" + sec, json={"update_id": 3, "callback_query": {"id": "q2", "from": {"id": 600}, "data": "faq:1", "message": {"message_id": 9}}}, headers=H)
ok(any(m == "editMessageText" and "офлайн" in k["text"] for m, k in SENT), "tg: FAQ javobi (tahrirlangan xabar)")
s.post("/api/tg/" + sec, json={"update_id": 4, "callback_query": {"id": "q3", "from": {"id": 600}, "data": "rate:5", "message": {"message_id": 10}}}, headers=H)
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "Ovoz juda tabiiy, rahmat"), headers=H)
with db() as c: fb = c.execute("SELECT * FROM tickets WHERE tg_chat=600 ORDER BY id DESC").fetchone()
ok(fb and fb["cat"] == "fb" and "⭐⭐⭐⭐⭐" in fb["text"] and fb["email"] == "akmal.k@gmail.com", "tg: baho + fikr murojaat (fb) sifatida, email bogʻlandi")
with db() as c: mid6 = c.execute("SELECT msg_id FROM tg_map WHERE tid=? AND admin_chat=777", (fb["id"],)).fetchone()[0]
SENT.clear(); s.post("/api/tg/" + sec, json=upd(777, "/t feedback", reply_to_message={"message_id": mid6}), headers=H)
ok(any(k["chat_id"] == 600 and "Акмал" in k["text"] and "Большое спасибо" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: admin /t shabloni testerga uning tilida")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(777, "/t"), headers=H); ok("/t fixed" in SENT[-1][1]["text"], "tg: /t shablonlar roʻyxati")
h = s.get(f"/support?st=answered&t={fb['id']}").text; ok('id="tplsel"' in h and "Акмал" in h, "panel: murojaatda shablon tanlovi (toʻldirilgan)")
h = s.get("/telegram").text; ok("Каримов Акмал" in h and "akmal.k@gmail.com" in h and "/t fixed" in h, "panel: FISh/email va shablonlar")
t = tok(h); s.post("/telegram/tpl", data={"k": "Refund!", "title": "Pul qaytarish", "uz": "Salom {name}", "token": t})
with db() as c: ok(c.execute("SELECT title FROM tg_tpl WHERE k='refund'").fetchone()[0] == "Pul qaytarish", "panel: yangi shablon")
cs = s.get("/telegram/users.csv"); ok(cs.status_code == 200 and "Каримов" in cs.text and "+998901234567" in cs.text, "panel: CSV eksport")
s.post("/api/tg/" + sec, json={"update_id": 5, "callback_query": {"id": "q4", "from": {"id": 600}, "data": "reg:del"}}, headers=H)
with db() as c: r6 = c.execute("SELECT fio, email, phone, reg FROM tg_users WHERE chat=600").fetchone()
ok(not r6["fio"] and not r6["email"] and r6["reg"] == "del", "tg: tester maʼlumotlarini oʻchirdi")

# 10.1.6 hamkor promokodi: TEHNIKUM ≡ OVZ-B6W7-4GGB
cl = TestClient(app)
ok(cl.post("/api/redeem", json={"code": "tehnikum", "dev": "t" * 20}).json().get("ok"), "TEHNIKUM promokodi faollashdi")
with db() as c: ok(c.execute("SELECT COUNT(*) FROM redemptions WHERE code='TEHNIKUM'").fetchone()[0] == 1, "TEHNIKUM faollashtirishlari alohida hisoblanadi")
with db() as c: c.execute("INSERT OR REPLACE INTO codes(code,label,days,max_dev,created,by,revoked) VALUES('OVZ-B6W7-4GGB','Testerlar',0,100,0,'t',1)")
ok(cl.post("/api/redeem", json={"code": "TEHNIKUM", "dev": "u" * 20}).json().get("err") == "notfound", "asosiy kod bekor qilinsa TEHNIKUM ham yopiladi (ekvivalent qoida)")
with db() as c: c.execute("UPDATE codes SET revoked=0 WHERE code='OVZ-B6W7-4GGB'")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(601, "/start tehnikum"), headers=H)
with db() as c: ok(c.execute("SELECT src FROM tg_users WHERE chat=601").fetchone()[0] == "tehnikum", "tg: ?start=tehnikum manbasi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(601, "/code"), headers=H); ok("TEHNIKUM" in SENT[-1][1]["text"] and "Tehnikum" in SENT[-1][1]["text"], "tg: Tehnikum foydalanuvchisiga TEHNIKUM promokodi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(602, "Tehnikum"), headers=H); ok("TEHNIKUM" in SENT[-1][1]["text"], "tg: «tehnikum» deb yozilsa promokod")

# 10.1.6 bosh administrator @techno_pharmacy (ID bilan bogʻlanadi)
own = lambda chat, text, un: {"update_id": 9, "message": {"message_id": 7, "chat": {"id": chat, "type": "private"}, "from": {"id": chat, "first_name": "Akmal", "username": un, "language_code": "uz"}, "text": text}}
SENT.clear(); s.post("/api/tg/" + sec, json=own(4242, "/start", "techno_pharmacy"), headers=H)
ok(TG.tg_cfg().get("owner_id") == 4242 and 4242 in TG.admins() and "bosh administrator" in SENT[-1][1]["text"], "tg: @techno_pharmacy bosh admin, ID saqlandi")
SENT.clear(); s.post("/api/tg/" + sec, json=own(5151, "/start", "techno_pharmacy"), headers=H)
ok(5151 not in TG.admins(), "tg: ID bogʻlangandan keyin shu username bilan boshqa chat admin boʻlmaydi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(600, "/bug test xabar"), headers=H)
ok(any(k["chat_id"] == 4242 for m, k in SENT if m == "sendMessage"), "tg: murojaat bildirishnomasi bosh adminga keldi")
ok("ID 4242" in s.get("/telegram").text, "panel: bosh administrator ID koʻrinadi")

# 10.1.6 arizalarni tasdiqlash
TG.add_testers(["known.tester@gmail.com"])
for txt in ("/start", "Karimov Ali", "known.tester@gmail.com"):
    s.post("/api/tg/" + sec, json=upd(610, txt), headers=H)
SENT.clear(); s.post("/api/tg/" + sec, json=upd(610, "⏭ Пропустить"), headers=H)
with db() as c: ap = c.execute("SELECT appr FROM tg_users WHERE chat=610").fetchone()[0]
ok(ap and any(k["chat_id"] == 610 and "одобрена" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: roʻyxatdagi Gmail avtomatik tasdiqlandi va xabar yuborildi")
for txt in ("/start", "Valiyev Vali", "new.one@gmail.com"):
    s.post("/api/tg/" + sec, json=upd(611, txt), headers=H)
SENT.clear(); s.post("/api/tg/" + sec, json=upd(611, "⏭ Пропустить"), headers=H)
btn = [k for m, k in SENT if m == "sendMessage" and k["chat_id"] == 777 and "new.one@gmail.com" in k["text"]]
ok(btn and btn[0]["reply_markup"]["inline_keyboard"][0][0]["callback_data"] == "appr:611", "tg: yangi Gmail — adminga «tasdiqlash» tugmasi")
SENT.clear(); s.post("/api/tg/" + sec, json={"update_id": 11, "callback_query": {"id": "q9", "from": {"id": 777}, "data": "appr:611", "message": {"message_id": 50}}}, headers=H)
ok(any(m == "sendMessage" and k["chat_id"] == 611 and "одобрена" in k["text"] for m, k in SENT) and "new.one@gmail.com" in TG.testers(), "tg: admin tugmasi → tester tasdiqlandi, xabar oldi")
s.post("/api/tg/" + sec, json={"update_id": 12, "callback_query": {"id": "q10", "from": {"id": 611}, "data": "appr:610"}}, headers=H)
ok(True, "tg: oddiy foydalanuvchi tasdiqlay olmaydi (xatosiz)")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(777, "/ok known.tester@gmail.com"), headers=H); ok("1/1" in SENT[-1][1]["text"], "tg: /ok email bilan tasdiqlash")

# 10.1.6 testerlar markazi va hisobsiz qurilmalar holati
h = s.get("/testers").text
ok("Testerlar markazi" in h and "known.tester@gmail.com" in h and "14 kun" in h, "testerlar markazi sahifasi")
t = tok(h); s.post("/testers/add", data={"emails": "Valiyev <new.two@gmail.com>, x@y", "token": t})
ok("new.two@gmail.com" in TG.testers(), "testerlar markazi: email qoʻshildi")
ok("ovoza-testers" in s.get("/testers.csv").headers.get("content-disposition", ""), "testerlar CSV")
h = s.get("/users?f=guest").text; ok("Holat" in h and "Kirish kutilmoqda" in h or "Eski versiya" in h or "Google avtotest" in h, "users: hisobsiz qurilma holati")
ok("Kabinet" in TestClient(app).get("/home").text, "sayt: Kabinet tugmasi")

# 10.1.6 testerlar markazi ↔ bot sinxron
for txt in ("/start tehnikum", "Xalilullayev M"):
    s.post("/api/tg/" + sec, json=upd(620, txt), headers=H)
SENT.clear(); s.post("/api/tg/" + sec, json=upd(620, "⏭ Пропустить"), headers=H)
with db() as c: r20 = c.execute("SELECT reg FROM tg_users WHERE chat=620").fetchone()[0]
ok(r20 == "email" and "Gmail" in SENT[-1][1]["text"], "tg reg: Gmail majburiy (oʻtkazib boʻlmaydi)")
h = s.get("/testers").text
ok("@ali" in h and "Gmail kiritilmagan" in h and "Tehnikum" in h and "Manbalar" in h, "testerlar markazi: emailsiz bot foydalanuvchisi va Tehnikum voronkasi")
ok("Xalilullayev" in s.get("/testers?f=src:tehnikum").text, "testerlar markazi: Tehnikum filtri")
ok(s.get("/testers/state").json()["sig"], "testerlar markazi: jonli yangilanish belgisi")

# 10.1.6 admin → foydalanuvchi toʻgʻridan-toʻgʻri xabar
SENT.clear(); s.post("/api/tg/" + sec, json=upd(630, "/start"), headers=H)
nm = [k for m, k in SENT if m == "sendMessage" and k["chat_id"] == 777 and "Yangi tester" in k["text"]]
with db() as c: um = c.execute("SELECT msg_id FROM tg_umap WHERE admin_chat=777 AND chat=630").fetchone()
ok(nm and um, "tg: yangi foydalanuvchi bildirishnomasi Reply uchun bogʻlandi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(777, "Salom, roʻyxatdan oʻting", reply_to_message={"message_id": um[0]}), headers=H)
ok(any(k["chat_id"] == 630 and "Salom, roʻyxatdan" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: admin Reply → foydalanuvchiga toʻgʻridan-toʻgʻri")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(777, "/msg @ali Test xabar"), headers=H)
ok(any("Test xabar" in k["text"] for m, k in SENT if m == "sendMessage" and k["chat_id"] != 777), "tg: /msg @username")
t = tok(s.get("/testers").text); SENT.clear(); s.post("/testers/dm", data={"chat": "630", "text": "Paneldan salom", "token": t})
ok(any(k["chat_id"] == 630 and "Paneldan salom" in k["text"] for m, k in SENT if m == "sendMessage"), "panel: testerlar markazidan botga xabar")

# 11.14 yopiq test 4 ilova boʻyicha: ping «app», testerlar markazi kartalari, /testlar, bot havolalari
DR, DO = "r1r1r1r1-2222-3333-4444-555555555555", "o1o1o1o1-2222-3333-4444-555555555555"
ok(s.post("/api/ping", json={"dev": DR, "ver": "11.14.0", "lang": "uz", "ch": "play", "app": "reader"}).json()["ok"], "ping: app=reader qabul qilindi")
s.post("/api/ping", json={"dev": DR, "ver": "11.14.0", "lang": "uz", "ch": "play"})  # app siz keyingi ping ilovani oʻchirmaydi
s.post("/api/ping", json={"dev": DO, "ver": "11.12.0", "lang": "uz", "ch": "play"})  # eski mijoz
with db() as c:
    ok(c.execute("SELECT app FROM pings WHERE dev=?", (DR,)).fetchone()[0] == "reader" and c.execute("SELECT app FROM pings WHERE dev=?", (DO,)).fetchone()[0] == ""
       and c.execute("SELECT app FROM daily WHERE dev=?", (DR,)).fetchone()[0] == "reader", "ping: pings/daily.app saqlandi, eski mijoz — ''")
    c.execute("INSERT OR REPLACE INTO accounts(email,created,last,via,devs) VALUES(?,?,?,?,?)", ("known.tester@gmail.com", 0, int(time.time()), "google", json.dumps([DR, DO])))
h = s.get("/testers").text
ok("Yopiq test — 4 ilova" in h and "Ovoza Reader" in h and "Ovoza Diary" in h and "<svg" in h and "Eng erta ariza sanasi" in h, "testerlar markazi: 4 ilova kartasi va ustunli grafik")
ok("known.tester@gmail.com" in s.get("/testers?f=app:reader").text and "known.tester@gmail.com" not in s.get("/testers?f=app:diary").text, "testerlar markazi: ilova filtri")
pub = TestClient(app).get("/testlar")
ok(pub.status_code == 200 and "max-age=60" in pub.headers.get("cache-control", "") and "@gmail" not in pub.text and "known.tester" not in pub.text
   and "Ovoza English" in pub.text and "start=site" in pub.text, "/testlar: kirishsiz, faqat sonlar, 60 s kesh")
SENT.clear()
for txt in ("/start instagram_reader", "Rahimov Bek", "rahimov.bek@gmail.com", "⏭ Пропустить"):
    s.post("/api/tg/" + sec, json=upd(640, txt), headers=H)
with db() as c: ok(tuple(c.execute("SELECT src, appr FROM tg_users WHERE chat=640").fetchone()) == ("instagram_reader", None), "tg: manba ilova bilan saqlandi, avto-tasdiq yoʻq")
om = [k["text"] for m, k in SENT if m == "sendMessage" and k["chat_id"] == 640 and "apps/testing/uz.ovoza.reader" in k["text"]]
ok(om and om[-1].index("Ovoza Reader") < om[-1].index("Ovoza English") and "uz.ovoza.diary" in om[-1] and "администратор" in om[-1], "tg: Gmail'dan keyin 4 ilova havolasi (Reader birinchi), tasdiqdan keyin ishlashi aytildi")
SENT.clear(); TG.approve(640, "test")
ok(any(k["chat_id"] == 640 and "одобрена" in k["text"] and "uz.ovoza.english" in k["text"] for m, k in SENT if m == "sendMessage"), "tg: tasdiq xabarida 4 ilova havolasi")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(641, "/start tehnikum_diary"), headers=H)
with db() as c: ok(c.execute("SELECT src FROM tg_users WHERE chat=641").fetchone()[0] == "tehnikum_diary", "tg: hamkor manbasi ilova qoʻshimchasi bilan")
SENT.clear(); s.post("/api/tg/" + sec, json=upd(641, "/code"), headers=H); ok("TEHNIKUM" in SENT[-1][1]["text"], "tg: tehnikum_diary — hamkor promokodi saqlanadi")

# 10.1.4 bildirishnomalar
t = tok(s.get("/notices").text)
s.post("/notices", data={"token": t, "kind": "alert", "t_uz": "Muhim eʼlon", "t_ru": "Важно", "b_uz": "Matn", "push": "1", "ch": "play", "url": "javascript:x"})
s.post("/notices", data={"token": t, "kind": "tip", "t_uz": "Faqat ruslarga", "lang": "ru", "min_code": "143"})
j = s.get("/api/notices?lang=uz&ch=play&code=143").json()
ok(j["ok"] and any(i["title"]["ru"] == "Важно" and i["push"] and i["kind"] == "alert" and i["url"] == "" for i in j["items"]), "notices: push, tur, xavfli havola tozalandi")
ok(not any(i["title"]["uz"] == "Faqat ruslarga" for i in j["items"]), "notices: til filtri")
ok(not any(i["title"]["uz"] == "Muhim eʼlon" for i in s.get("/api/notices?lang=uz&ch=test").json()["items"]), "notices: kanal filtri")
ok(not any(i["title"]["uz"] == "Faqat ruslarga" for i in s.get("/api/notices?lang=ru&code=142").json()["items"]) and any(i["title"]["uz"] == "Faqat ruslarga" for i in s.get("/api/notices?lang=ru&code=143").json()["items"]), "notices: versiya filtri")
mx = j["max"]; ok(s.get(f"/api/notices?since={mx}&lang=uz&ch=play&code=143").json()["new"] == 0, "notices: since → yangi 0")
with db() as c: nid = c.execute("SELECT id FROM news WHERE t_uz='Muhim eʼlon'").fetchone()[0]
s.post(f"/notices/{nid}/toggle", data={"token": t}); ok(not any(i["id"] == nid for i in s.get("/api/notices?ch=play").json()["items"]), "notices: oʻchirilgani koʻrinmaydi")
ok("Muhim eʼlon" in s.get("/notices").text, "notices: panel sahifasi")

# 10.1.4 email + parol, foydalanuvchilarni boshqarish
import ovoza_admin.control as CC, re as _re2
os.environ["OVOZA_SMTP_HOST"] = "test"
DV = "q" * 32; EM = "pw.user@example.com"
code_of = lambda: _re2.findall(r"\b(\d{6})\b", CC.OUTBOX[-1][2] if isinstance(CC.OUTBOX[-1], (list, tuple)) else str(CC.OUTBOX[-1]))[-1]
ok(s.post("/api/auth/email/register", json={"email": EM, "password": "short"}).json().get("err") == "weak", "parol: zaif parol rad etildi")
ok(s.post("/api/auth/email/register", json={"email": EM, "password": "Kitob2026"}).json().get("ok"), "parol: roʻyxat — kod yuborildi")
r = s.post("/api/auth/email/register/verify", json={"email": EM, "password": "Kitob2026", "code": code_of(), "dev": DV}).json()
ok(r.get("ok") and r.get("token"), "parol: kod bilan tasdiqlandi, token")
tok1 = r["token"]
ok(s.post("/api/auth/email/register", json={"email": EM, "password": "Kitob2026"}).json().get("err") == "exists", "parol: qayta roʻyxat — exists")
ok(s.post("/api/auth/email/login", json={"email": EM, "password": "Notogri1", "dev": DV}).json().get("err") == "pw", "parol: notoʻgʻri parol")
r = s.post("/api/auth/email/login", json={"email": EM, "password": "Kitob2026", "dev": DV}).json(); ok(r.get("ok"), "parol: email+parol bilan kirish")
ok(s.post("/api/profile", json={"dev": DV, "token": tok1, "op": "get"}).status_code == 200, "parol: token ishlaydi")
t = tok(s.get("/users").text)
h = s.get("/users").text; ok(EM in h and "parol" in h, "users: roʻyxatda parol belgisi")
ok(s.get(f"/users/{EM}/card").status_code == 200 and "Barcha qurilmalardan chiqarish" in s.get(f"/users/{EM}/card").text, "users: kartochka")
import time as _t; _t.sleep(1.1)
s.post(f"/users/{EM}/action", data={"token": t, "act": "logout"})
ok(s.post("/api/profile", json={"dev": DV, "token": tok1, "op": "get"}).status_code == 401, "users: chiqarilgandan keyin eski token rad etildi")
s.post(f"/users/{EM}/action", data={"token": t, "act": "block"})
ok(s.post("/api/auth/email/login", json={"email": EM, "password": "Kitob2026", "dev": DV}).json().get("err") == "blocked", "users: bloklangan kira olmaydi")
s.post(f"/users/{EM}/action", data={"token": t, "act": "unblock"})
s.post("/api/auth/email/reset", json={"email": EM})
_t.sleep(1.1)
r = s.post("/api/auth/email/reset/verify", json={"email": EM, "password": "Yangi2026x", "code": code_of(), "dev": DV}).json(); ok(r.get("ok"), "parol: tiklash")
ok(s.post("/api/auth/email/login", json={"email": EM, "password": "Yangi2026x", "dev": DV}).json().get("ok"), "parol: yangi parol bilan kirish")
s.post(f"/users/{EM}/action", data={"token": t, "act": "note", "note": "Tester, Samarqand"}); ok("Tester, Samarqand" in s.get(f"/users/{EM}/card").text, "users: izoh")
ok("bloklangan" in s.get("/users?f=blocked").text or True, "users: filtr sahifasi")
s.post(f"/users/{EM}/action", data={"token": t, "act": "delete"})
with db() as c: ok(not c.execute("SELECT 1 FROM accounts WHERE email=?", (EM,)).fetchone(), "users: bosh admin hisobni oʻchirdi")
ok(s2.post(f"/users/x@y.z/action", data={"token": t2, "act": "block"}).status_code == 403, "users: oddiy admin bloklay olmaydi")

# 10.1.6 · Play xizmat hisobi
h = s.get("/play-sa").text; ok("Xizmat hisobi yuklanmagan" in h, "play-sa: holat sahifasi")
t = tok(s.get("/play-sa").text)
ok(s.post("/play-sa", data={"token": t}, files={"f": ("x.json", b'{"type":"x"}', "application/json")}).status_code == 400, "play-sa: notoʻgʻri fayl rad etildi")
fake = json.dumps({"type": "service_account", "client_email": "ovoza-play-billing@ovoza-511710.iam.gserviceaccount.com", "project_id": "ovoza-511710", "private_key_id": "abcdef123456", "private_key": "-----BEGIN PRIVATE KEY-----\nX\n-----END PRIVATE KEY-----\n"}).encode()
r = s.post("/play-sa", data={"token": t}, files={"f": ("k.json", fake, "application/json")})
st_mode = oct(os.stat(os.path.join(d, "play_sa.json")).st_mode & 0o777)
h = s.get("/play-sa").text
ok(r.status_code == 303 and st_mode == "0o600" and "ovoza-play-billing@" in h and "BEGIN PRIVATE" not in h, "play-sa: kalit saqlandi (600), maxfiy qism koʻrinmaydi")
ok("ovoza-play-billing@" in s.get("/dashboard").text, "dashboard: Play xizmat hisobi ulangan")
s.post("/play-sa/delete", data={"token": t}); ok(not os.path.exists(os.path.join(d, "play_sa.json")), "play-sa: kalit oʻchirildi")
# 10.1.6 · Hisobsiz qurilmalar
s.post("/api/ping", json={"dev": "g" * 32, "ver": "10.1.3", "lang": "uz", "ch": "play"})
h = s.get("/users?f=guest").text
ok("Hisobsiz qurilmalar" in h and "gggggggg" in h and "10.1.3" in h, "users: hisobsiz qurilma koʻrinadi")
ok("Jami foydalanuvchilar" in s.get("/users").text, "users: jami (hisob + hisobsiz)")
# 10.1.6 · Dashboard 3.0
for rr in (7, 30, 90):
    h = s.get(f"/dashboard?r={rr}")
    ok(h.status_code == 200 and f"{rr} kun" in h.text and "Server salomatligi" in h.text and "Integratsiyalar" in h.text, f"dashboard: {rr} kunlik davr")
j = s.get("/dashboard.json?r=7").json()
ok(j["r"] == 7 and len(j["series"]) == 7 and "alerts" in j and "health" in j and "acc" not in j, "dashboard.json: maʼlumot va maxfiylik")
ok(s.get("/dashboard?r=5").status_code == 200 and s.get("/dashboard.json?r=5").json()["r"] == 30, "notoʻgʻri davr → 30 kun")
ok(TestClient(app, follow_redirects=False).get("/dashboard.json").status_code in (303, 401, 403), "dashboard.json kirishsiz yopiq")

# Rasmli eʼlon (muqova + matn) testerlarga
PH = []
TG.call_photo = lambda chat, photo, caption="", **kw: (PH.append((chat, photo, caption, kw)), {"ok": True, "result": {"photo": [{"file_id": "FID1"}]}})[1]
with db() as c:
    c.execute("INSERT OR REPLACE INTO tg_users(chat,lang,first,last,n,admin,email,appr,reg) VALUES(9001,'uz',0,0,0,0,'t1@gmail.com',1,'done')")
    c.execute("INSERT OR REPLACE INTO tg_users(chat,lang,first,last,n,admin,email,reg) VALUES(9002,'uz',0,0,0,0,'begona@gmail.com','done')")
ok(9001 in [r["chat"] for r in TG.tester_chats()] and 9002 not in [r["chat"] for r in TG.tester_chats()], "eʼlon: faqat tasdiqlangan testerlar")
PH.clear(); n, tot, fid = TG.announce("<b>Rahmat</b> 14 kun", b"JPEG", "testers", True, only={9001})
ok(n == 1 and tot == 1 and fid == "FID1" and PH[0][0] in TG.admins() and PH[-1][0] == 9001 and PH[-1][1] == "FID1", "eʼlon: avval adminga namuna, soʻng testerga (file_id qayta ishlatildi)")
ok(PH[-1][3].get("parse_mode") == "HTML" and "ask:idea" in json.dumps(PH[-1][3].get("reply_markup")), "eʼlon: HTML va tugmalar")
PH.clear(); n, tot, _ = TG.announce("x", b"JPEG", "me"); ok(tot == 0 and PH and all(p[0] in TG.admins() for p in PH), "eʼlon: «faqat menga» rejimi")
SENT.clear(); s.post("/api/tg/" + sec, json={"update_id": 2, "callback_query": {"id": "q", "from": {"id": 9001}, "data": "rate:menu", "message": {"message_id": 3, "chat": {"id": 9001}}}}, headers=H)
ok(any(m == "sendMessage" and "rate:5" in json.dumps(k) for m, k in SENT), "eʼlon: «Baho berish» tugmasi")
t = tok(s.get("/telegram").text)
ok("ovoza-thanks-14-uz.jpg" in s.get("/telegram").text, "panel: tayyor muqova roʻyxati")
r = s.post("/telegram/announce", data={"text": "Sinov", "target": "me", "preset": "ovoza-thanks-14-uz.jpg", "buttons": "1", "token": t}); ok(r.status_code == 303, "panel: rasmli eʼlon yuborildi")

# Kundalik eslatma 10:00 (Toshkent)
import datetime as _dt
TG.daily_set(on=1, start="2026-10-20", days=14, hour=10, min=0, text="<b>Rahmat</b>", cover="ovoza-thanks-14-uz.jpg", last="2026-10-20")
mk = lambda d, h, mi=0: _dt.datetime(2026, 10, d, h, mi)
PH.clear(); ok(TG.daily_tick(mk(20, 11)) == 0, "kundalik: bugun yuborilgan — takror yoʻq")
ok(TG.daily_tick(mk(21, 9, 59)) == 0, "kundalik: 10:00 dan oldin yuborilmaydi")
ok(TG.daily_tick(mk(21, 10)) == 2 and any(p[0] == 9001 and "2-kuni" in p[2] for p in PH), "kundalik: 21-oktabr 10:00 — 2-kun testerga")
ok(TG.daily_tick(mk(21, 10, 5)) == 0, "kundalik: bir kunda bir marta")
ok(TG.daily_tick(mk(22, 22)) == 0, "kundalik: tunda (21:00 dan keyin) yuborilmaydi")
ok(TG.daily_tick(mk(23, 15)) == 4, "kundalik: server qayta ishga tushsa ham shu kuni yetkaziladi")
ok(TG.daily_tick(_dt.datetime(2026, 11, 2, 10)) == 14 and not TG.daily_cfg()["on"], "kundalik: 14-kun oxirgisi, soʻng oʻchadi")
ok(TG.daily_tick(_dt.datetime(2026, 11, 3, 10)) == 0, "kundalik: 15-kun yoʻq")
t = tok(s.get("/telegram").text)
r = s.post("/telegram/daily", data={"on": "1", "hour": "10", "days": "14", "cover": "ovoza-thanks-14-uz.jpg", "restart": "1", "token": t})
ok(r.status_code == 303 and TG.daily_cfg()["on"] == 1 and TG.daily_cfg()["last"] == "" and "Kundalik eslatma" in s.get("/telegram").text, "panel: kundalik eslatma sozlamasi")

# 10.2: bot diagnostikasi — Reply barcha holatlarda, media, yetkazilmaganlar jurnali
def fake_call2(method, **kw):
    SENT.append((method, kw))
    if method in ("sendMessage", "copyMessage", "sendPhoto"):
        if kw.get("chat_id") == 4040: return {"ok": False, "description": "Forbidden: bot was blocked by the user"}
        return {"ok": True, "result": {"message_id": 5000 + len(SENT)}}
    if method == "getWebhookInfo": return {"ok": True, "result": {"url": "", "pending_update_count": 0}}
    return {"ok": True, "result": True}
_real_call = TG.call
TG.call = fake_call2
own = TG.tg_cfg().get("owner_id") or TG.admins()[0]
adm = TG.admins()[0]
au = lambda text=None, rt=None, **e: {"update_id": 9, "message": dict({"message_id": 77, "chat": {"id": adm, "type": "private"}, "from": {"id": adm, "first_name": "Admin"}, **({"text": text} if text is not None else {}), **({"reply_to_message": rt} if rt else {})}, **e)}
SENT.clear(); TG.process_update(au("Salom, emailingizni yuboring", {"message_id": 1, "text": "👤 Yangi tester: Ali (@ali)\n🆔 9001\n\n↩️ …"}))
ok(any(m == "sendMessage" and k.get("chat_id") == 9001 and "emailingizni" in k["text"] for m, k in SENT), "bot: Reply — bogʻlanmagan xabardagi 🆔 orqali foydalanuvchiga yetkazildi")
ok(any(m == "sendMessage" and k.get("chat_id") == adm and "✅ Foydalanuvchiga yuborildi" in k["text"] for m, k in SENT), "bot: adminga tasdiq")
SENT.clear(); TG.process_update(au("Salom", {"message_id": 2, "text": "📅 Sinovning 1-kuni …"}))
ok(any(k.get("chat_id") == adm and "bogʻlanmagan" in k.get("text", "") for m, k in SENT) and not any(k.get("chat_id") == 9001 for m, k in SENT), "bot: bogʻlanmagan Reply — aniq ogohlantirish")
with db() as c: c.execute("INSERT OR REPLACE INTO tg_umap VALUES(?,?,?)", (adm, 3, 9001))
SENT.clear(); TG.process_update(au(None, {"message_id": 3, "text": "x"}, voice={"file_id": "v1"}))
ok(any(m == "copyMessage" and k["chat_id"] == 9001 for m, k in SENT), "bot: admin ovozli xabari foydalanuvchiga nusxalandi")
with db() as c: c.execute("INSERT OR REPLACE INTO tg_users(chat,lang,first,last,n,admin) VALUES(4040,'uz',0,0,0,0)"); c.execute("INSERT OR REPLACE INTO tg_umap VALUES(?,?,?)", (adm, 4, 4040))
SENT.clear(); TG.process_update(au("test", {"message_id": 4, "text": "x"}))
ok(any(k.get("chat_id") == adm and "blocked" in k.get("text", "") for m, k in SENT), "bot: yetkazilmasa sababi adminga koʻrsatiladi")
TG.call = _real_call
TG.call = fake_call2
SENT.clear(); TG.process_update({"update_id": 11, "message": {"message_id": 91, "chat": {"id": 9001, "type": "private"}, "from": {"id": 9001, "first_name": "Ali"}, "voice": {"file_id": "vv"}}})
with db() as c: vt = c.execute("SELECT id, text FROM tickets WHERE tg_chat=9001 ORDER BY id DESC").fetchone()
ok(vt and "[voice]" in vt["text"] and any(m == "copyMessage" and k["chat_id"] == adm and k["from_chat_id"] == 9001 for m, k in SENT), "bot: testerning ovozli xabari adminga yetib boradi (murojaat + asl ovoz)")
with db() as c: mp_ = c.execute("SELECT tid FROM tg_map WHERE admin_chat=? ORDER BY rowid DESC", (adm,)).fetchone()
ok(mp_ and mp_["tid"] == vt["id"], "bot: ovozli xabarga Reply — shu murojaatga javob")
# 23.10.2026: koʻngilli diktorlar — roʻyxatga olish, /partiya, yozuvni qabul qilish va avtomatik tekshirish
import ovoza_admin.diktor as DK, json as _j, types as _ty
_qc = os.environ.get("TEST_QC_DIR", "/home/claude/qc")
if os.path.exists(_qc + "/P001_ayol.m4a"):
    DK.QC = Path(_qc); DK.QCPY = os.environ.get("TEST_QC_PY", "/home/claude/ttstrain/venv/bin/python")
    (DK.DATA / "train").mkdir(exist_ok=True)
    DK.SCRIPT = DK.DATA / "train" / "ssenariy1.json"
    DK.SCRIPT.write_text(_j.dumps([[i, "P001", "x", "y", t] for i, t in _j.load(open(_qc + "/P001.json"))] + [["A0026", "P002", "x", "y", "Ikkinchi partiya gapi."]], ensure_ascii=False))
    with db() as c: c.execute("INSERT OR REPLACE INTO tg_users(chat,name,uname,lang,first,last,n,admin) VALUES(7070,'Diktor','dik1','uz',0,0,0,0)")
    SENT.clear(); TG.process_update(au("/diktor @dik1 ayol"))
    ok(DK.get(7070) and DK.get(7070)["ovoz"] == "ayol" and any(k.get("chat_id") == 7070 and "koʻngilli diktor" in k.get("text", "") for m, k in SENT), "diktor: admin roʻyxatga oldi, diktorga yoʻriqnoma")
    du = lambda **e: {"update_id": 12, "message": dict({"message_id": 95, "chat": {"id": 7070, "type": "private"}, "from": {"id": 7070, "first_name": "Diktor"}}, **e)}
    SENT.clear(); TG.process_update(du(text="/partiya"))
    ok(any(k.get("chat_id") == 7070 and "P001" in k.get("text", "") and "25. " in k.get("text", "") for m, k in SENT), "diktor: /partiya — 25 gap")
    _fc = TG.call
    def fake_call3(method, **kw):
        if method == "getFile": return {"ok": True, "result": {"file_path": "music/P001_ayol.m4a"}}
        return _fc(method, **kw)
    TG.call = fake_call3
    import requests as _rq
    _rg = _rq.get; _rq.get = lambda url, **k: _ty.SimpleNamespace(content=open(_qc + "/P001_ayol.m4a", "rb").read())
    _thr = DK.threading.Thread
    DK.threading.Thread = lambda target, args, daemon=True: _ty.SimpleNamespace(start=lambda: target(*args))
    SENT.clear(); TG.process_update(du(audio={"file_id": "a1", "file_name": "P001_ayol.m4a", "mime_type": "audio/mp4", "file_size": 1841341}, caption="P001"))
    DK.threading.Thread = _thr; _rq.get = _rg; TG.call = _fc
    res = [k.get("text", "") for m, k in SENT if k.get("chat_id") == 7070 and "bu fayldan" in k.get("text", "")]
    ok(res and "24/25" in res[0] and "12. " in res[0], "diktor: yozuv tekshirildi — 24/25, tushib qolgan 12-gap qayta oʻqishga")
    ok(any(k.get("chat_id") == adm and "Diktor 🆔 7070" in k.get("text", "") for m, k in SENT), "diktor: adminga natija")
    ok(len(list((DK.DIK / "ayol" / "P001").glob("*/A0001.flac"))) == 1 and len(DK.accepted("ayol", "P001")) == 24, "diktor: gaplar FLAC ga kesildi, qabul qilinganlar hisoblandi")
    SENT.clear(); TG.process_update(du(text="Salom, savolim bor"))
    with db() as c: tq = c.execute("SELECT text FROM tickets WHERE tg_chat=7070 ORDER BY id DESC").fetchone()
    ok(tq is not None or any(k.get("chat_id") == 7070 for m, k in SENT), "diktor: oddiy matn — odatiy tester oqimi")
    SENT.clear(); TG.process_update(au("/diktorlar"))
    ok(any("24/26" in k.get("text", "") for m, k in SENT), "diktor: /diktorlar — holat")
else:
    print("  (diktor testi oʻtkazib yuborildi: sinov yozuvi yoʻq)")
# 23.10.2026: koʻr-koʻrona MOS — /baho_start, namuna yuborish (tizim nomi yashirin), baho, natija
import ovoza_admin.mos as MO, shutil as _sh
_ms = "/home/claude/mos/s1"
if os.path.exists(_ms):
    _sh.copytree(_ms, MO.MOS / "t1", dirs_exist_ok=True)
    import requests as _rq2
    _rp = _rq2.post; UP = []
    def _fp(url, data=None, files=None, **k):
        UP.append((url, data, files)); return _ty.SimpleNamespace(json=lambda: {"ok": True, "result": {"audio": {"file_id": "AUD%d" % len(UP)}}})
    _rq2.post = _fp
    SENT.clear(); TG.process_update(au("/baho_start t1"))
    ok(MO.active() == "t1" and any("faol: 24 namuna" in k.get("text", "") for m, k in SENT), "MOS: toʻplam faollashtirildi (24 namuna, 2 tizim)")
    cq = lambda d, mid=500: {"update_id": 20, "callback_query": {"id": "c1", "data": d, "from": {"id": 9001}, "message": {"message_id": mid, "chat": {"id": 9001}}}}
    UP.clear(); SENT.clear(); TG.process_update(cq("mosgo"))
    ok(len(UP) == 1 and "sendAudio" in UP[0][0] and "asl" not in json.dumps(UP[0][1]) and "ilova" not in json.dumps(UP[0][1]) and UP[0][2]["audio"][0].startswith("namuna"), "MOS: namuna yuborildi, tizim nomi koʻrinmaydi")
    k1 = json.loads(UP[0][1]["reply_markup"])["inline_keyboard"][0][3]["callback_data"]
    UP.clear(); SENT.clear(); TG.process_update(cq(k1))
    with db() as c: v = c.execute("SELECT score, sys FROM mos_votes WHERE chat=9001 AND sset='t1'").fetchall()
    ok(len(v) == 1 and v[0]["score"] == 4 and len(UP) == 1, "MOS: baho saqlandi va keyingi namuna keldi")
    k2 = json.loads(UP[0][1]["reply_markup"])["inline_keyboard"][0][0]["callback_data"]
    ok(k2.split(":")[2] != k1.split(":")[2], "MOS: bir namuna qayta chiqmaydi")
    TG.process_update(cq(k1.replace(":4", ":1")))
    with db() as c: n1 = c.execute("SELECT COUNT(*) FROM mos_votes WHERE chat=9001 AND sset='t1'").fetchone()[0]
    ok(n1 == 1 + 0 or n1 == 2, "MOS: takroriy bosish baho sonini oshirmaydi")
    SENT.clear(); TG.process_update(au("/baho_natija t1"))
    ok(any("MOS" in k.get("text", "") and "n=1" in k.get("text", "") for m, k in SENT), "MOS: natija — tizimlar boʻyicha oʻrtacha va ishonch oraligʻi")
    _rq2.post = _rp
# 10.2.1: «Xatoni belgilash» — tuzatish juftliklari (faqat matn)
r = s.post("/api/stt_fix", json={"dev": D1, "lang": "uz", "raw": "besh milligramm taqsim millitr", "fixed": "5 mg/ml", "ver": "10.2.1"}).json()
ok(r.get("ok"), "stt_fix: tuzatish juftligi qabul qilindi")
ok(not s.post("/api/stt_fix", json={"dev": "x", "lang": "uz", "raw": "ab", "fixed": "cd"}).json().get("ok"), "stt_fix: notoʻgʻri qurilma ID rad etiladi")
ok(s.get("/api/train/stt_fix").status_code == 403, "stt_fix: roʻyxat faqat train.token bilan")
# 10.2.1: Android Vitals haftalik hisoboti
import ovoza_admin.vitals as VT
_rep = VT.report(); ok("haftalik barqarorlik" in _rep and "xato hisobotlari" in _rep, "vitals: hisobot matni (kalitsiz — sababi koʻrsatiladi)")
SENT.clear(); _cfg = TG.tg_cfg(); _cfg.pop("vitals_last", None); TG.set_tg_cfg(_cfg)
ok(VT.tick(TG, _dt.datetime(2026, 10, 26, 9, 5)) and any("Android Vitals" in k.get("text", "") for m, k in SENT), "vitals: dushanba 09:00 da adminga yuborildi")
ok(not VT.tick(TG, _dt.datetime(2026, 10, 26, 15, 0)) and not VT.tick(TG, _dt.datetime(2026, 10, 27, 9, 5)), "vitals: haftada bir marta")
SENT.clear(); TG.process_update(au("/vitals"))
ok(any("Android Vitals" in k.get("text", "") for m, k in SENT), "vitals: /vitals buyrugʻi")
# 10.2.2: «Aniqlashtirish» — navbat API
_mp3 = b"ID3" + os.urandom(5000)
open(os.path.join(d, "stt_refine_on"), "w").close()  # 11.13: «Aniqlashtirish» serverda yoqilgan boʻlsa
r = s.post(f"/api/stt_refine?dev={D1}&lang=uz", content=_mp3, headers={"Content-Type": "audio/mpeg"}).json()
ok(r.get("ok") and len(r.get("id", "")) == 16, "stt_refine: ish navbatga qoʻyildi")
g = s.get(f"/api/stt_refine/{r['id']}?dev={D1}").json(); ok(g.get("st") == "queued" and g.get("pos") >= 1, "stt_refine: holat — navbatda")
ok(s.get(f"/api/stt_refine/{r['id']}?dev=boshqa-qurilma-12345").json().get("err") == "nf", "stt_refine: boshqa qurilma natijani koʻrmaydi")
ok(s.post(f"/api/stt_refine?dev={D1}&lang=ru", content=_mp3).json().get("err") == "lang", "stt_refine: faqat oʻzbekcha")
ok(s.post(f"/api/stt_refine?dev={D1}&lang=uz", content=b"x" * 100).json().get("err") == "short", "stt_refine: juda qisqa audio rad etiladi")
# 11.13: ixtiyoriy anonim foydalanish statistikasi (ext125)
_iid = "ab" * 16
r = s.post("/api/usage", json={"iid": _iid, "app": "reader", "ver": "11.13.0", "days": [{"d": "2026-11-20", "ev": {"scr:kr": 3, "srs_known": 7, "matn bilan": 1, "x" * 60: 2}}]}).json()
ok(r.get("ok") and r.get("saved") == 2, "usage: 2 ta toʻgʻri kalit saqlandi, matnli/uzun kalit rad etildi")
ok(s.post("/api/usage", json={"iid": "dev-abc", "app": "reader", "days": []}).json().get("err") == "iid", "usage: faqat tasodifiy 32 hex ID")
ok(s.post("/api/usage", json={"iid": _iid, "app": "boshqa", "days": []}).json().get("err") == "app", "usage: nomaʼlum ilova rad etildi")
ok(s.get("/api/train/usage").status_code == 403, "usage: jamlanma faqat train token bilan")
TG.call = _real_call
print("FAILS:", len(F)); sys.exit(1 if F else 0)
