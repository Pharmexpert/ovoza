"""10.1.6 · Google Play xizmat hisobi (obunalarni server tomonda tekshirish): bosh administrator JSON kalitni panelda oʻzi yuklaydi
(kalit chatga yoki boshqa joyga berilmaydi), server uni $OVOZA_DATA/play_sa.json (600) da saqlaydi; «Tekshirish» — Play Developer API ga ulanish
sinovi; «Oʻchirish». Kalitning maxfiy qismi hech qachon sahifada koʻrsatilmaydi va jurnalga yozilmaydi."""
import json, os, time

from fastapi import File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse

from .app import DATA, PACKAGE, admin, app, audit, check_csrf, is_super, page, play_sa

F = DATA / "play_sa.json"


def info():
    p = play_sa()
    if not p:
        return None
    try:
        j = json.loads(open(p).read())
        return {"email": j.get("client_email", ""), "project": j.get("project_id", ""), "key_id": (j.get("private_key_id") or "")[:8],
                "src": "env" if p != str(F) else "panel", "at": int(os.path.getmtime(p))}
    except Exception:
        return {"email": "?", "project": "", "key_id": "", "src": "?", "at": 0}


def check():
    """Play Developer API ga haqiqiy soʻrov: obuna mahsulotlari roʻyxati. 200 — ulanish va ruxsat bor."""
    p = play_sa()
    if not p:
        return {"ok": False, "msg": "Xizmat hisobi yuklanmagan"}
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import AuthorizedSession
    except Exception:
        return {"ok": False, "msg": "Serverda google-auth kutubxonasi yoʻq (pip install google-auth requests)"}
    try:
        cred = service_account.Credentials.from_service_account_file(p, scopes=["https://www.googleapis.com/auth/androidpublisher"])
        r = AuthorizedSession(cred).get(f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PACKAGE}/subscriptions", timeout=20)
    except Exception as e:
        return {"ok": False, "msg": "Ulanib boʻlmadi: " + str(e)[:160]}
    if r.status_code in (200, 204):  # 204 — muvaffaqiyatli, lekin obuna mahsuloti hali yoʻq (boʻsh javob)
        try:
            n = len((r.json() or {}).get("subscriptions", [])) if r.status_code == 200 and r.content else 0
        except Exception:
            n = 0
        return {"ok": True, "msg": "Ulanish ishlayapti — Google Play API ruxsati bor" + (f" · obuna mahsulotlari: {n}" if n else " · obuna mahsuloti hali yaratilmagan (Play Console → Monetizatsiya → Obunalar)")}
    try:
        m = r.json().get("error", {}).get("message", "")[:200]
    except Exception:
        m = r.text[:200]
    hint = " — Play Console → Foydalanuvchilar va ruxsatlar: shu xizmat hisobini taklif qilib, «Moliyaviy maʼlumotlar»/«Buyurtmalar» ruxsatini bering (kuchga kirishi 24 soatgacha)." if r.status_code in (401, 403) else ""
    return {"ok": False, "msg": f"HTTP {r.status_code}: {m}{hint}"}


@app.get("/play-sa", response_class=HTMLResponse)
def play_sa_page(req: Request, t: int = 0):
    admin(req)
    res = check() if t else None
    return page(req, "play_sa.html", active="settings", sa=info(), res=res, pkg=PACKAGE)


@app.post("/play-sa")
async def play_sa_upload(req: Request, token: str = Form(""), f: UploadFile = File(...)):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403, "Faqat bosh administrator")
    raw = await f.read(65536)
    try:
        j = json.loads(raw.decode("utf-8"))
    except Exception:
        raise HTTPException(400, "JSON fayl emas")
    if j.get("type") != "service_account" or not str(j.get("client_email", "")).endswith(".iam.gserviceaccount.com") or "private_key" not in j:
        raise HTTPException(400, "Bu Google xizmat hisobi kaliti emas (type=service_account, client_email, private_key boʻlishi kerak)")
    tmp = F.with_suffix(".part")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as o:
        o.write(raw)
    os.replace(tmp, F); os.chmod(F, 0o600)
    audit(u, f"Play xizmat hisobi yuklandi: {j['client_email']} (kalit {str(j.get('private_key_id', ''))[:8]}…)")
    return RedirectResponse(str(req.url_for("play_sa_page")) + "?t=1", 303)


@app.post("/play-sa/delete")
def play_sa_delete(req: Request, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403, "Faqat bosh administrator")
    if F.exists():
        F.unlink()
    audit(u, "Play xizmat hisobi kaliti oʻchirildi")
    return RedirectResponse(str(req.url_for("play_sa_page")), 303)
