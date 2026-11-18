"""Panel 2.0 (10.0): /dashboard (KPI + serverda chizilgan SVG grafiklar), /users (hisoblar + profillar, CSV),
/content (manbalar CRUD, paketlar, yangiliklar, onboarding, funksiya bayroqlari, Google client ID, minCode)."""
import csv, hashlib, io, json, re, time
from html import escape

from fastapi import File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse

from .app import DATA, admin, app, audit, check_csrf, db, get_cfg, is_super, page, set_cfg
from .control import CATS, activity_stats, day, now
from . import api2

MODE_NAMES = {"pro": "Professional", "simple": "Oddiy", "kids": "Bolalar", "elder": "Keksalar", "": "—"}


# ======================= SVG grafiklar =======================
def svg_line(days, w=720, h=180):
    """30 kunlik faollik chizigʻi: days=[{d,n}] → inline SVG (shablonda |safe)."""
    if not days:
        return ""
    px, py = 28, 14; iw, ih = w - px - 8, h - py - 26
    mx = max([x["n"] for x in days] + [1]); n = len(days)
    pts = [(px + i * iw / max(n - 1, 1), py + ih - x["n"] * ih / mx) for i, x in enumerate(days)]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    area = path + f" L{pts[-1][0]:.1f},{py + ih} L{pts[0][0]:.1f},{py + ih} Z"
    grid = "".join(f'<line x1="{px}" x2="{w - 8}" y1="{py + ih - k * ih / 4:.1f}" y2="{py + ih - k * ih / 4:.1f}" class="g"/>'
                   f'<text x="{px - 4}" y="{py + ih - k * ih / 4 + 4:.1f}" class="t" text-anchor="end">{round(mx * k / 4)}</text>' for k in range(5))
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" class="d"><title>{escape(d["d"])}: {d["n"]}</title></circle>' for (x, y), d in zip(pts, days))
    labels = "".join(f'<text x="{pts[i][0]:.1f}" y="{h - 8}" class="t" text-anchor="middle">{escape(days[i]["d"])}</text>' for i in range(0, n, max(1, n // 6)))
    return (f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" aria-label="30 kunlik faollik">{grid}'
            f'<path d="{area}" class="a"/><path d="{path}" class="l"/>{dots}{labels}</svg>')


def svg_bars(rows, names=None, w=320):
    """Taqsimot (versiyalar/tillar/rejimlar/kanallar): rows=[{k,n}] → gorizontal barlar SVG."""
    rows = rows[:8]
    if not rows:
        return '<p class="muted">Hali maʼlumot yoʻq</p>'
    mx = max([r["n"] for r in rows] + [1]); rh = 26; h = rh * len(rows) + 4; lw = 92
    out = []
    for i, r in enumerate(rows):
        k = (names or {}).get(r["k"], r["k"]) if names else r["k"]
        y = i * rh + 2; bw = max(2, (w - lw - 44) * r["n"] / mx)
        out.append(f'<text x="{lw - 6}" y="{y + 17}" class="t" text-anchor="end">{escape(str(k or "—"))[:14]}</text>'
                   f'<rect x="{lw}" y="{y + 4}" width="{bw:.1f}" height="{rh - 10}" rx="5" class="b"><title>{escape(str(k or "—"))}: {r["n"]}</title></rect>'
                   f'<text x="{lw + bw + 6:.1f}" y="{y + 17}" class="t">{r["n"]}</text>')
    return f'<svg viewBox="0 0 {w} {h}" class="chart bars" role="img" aria-label="Taqsimot">{"".join(out)}</svg>'


# ======================= Dashboard =======================
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(req: Request, r: int = 30):
    """10.1.6 · Dashboard 3.0 (dash.py): davr, oʻzgarishlar, saqlanish, salomatlik, integratsiyalar, ogohlantirishlar, tezkor amallar."""
    admin(req)
    from . import dash
    D = dash.dash_data(r)
    return page(req, "dashboard.html", active="dashboard", D=D, st=D["st"], ranges=dash.RANGES,
                main=dash.svg_multi(D["series"], ["n", "new", "acc"], names={"n": "faol", "new": "yangi qurilma", "acc": "yangi hisob"}),
                study=dash.svg_multi(D["series"], ["min"], w=380, h=170, names={"min": "daqiqa"}),
                spark={k: dash.svg_spark([x[k] for x in D["series"]]) for k in ("n", "new", "acc", "xp", "min")},
                dist=[("Tillar", dash.svg_hbars(D["dist"]["lang"], {"uz": "Oʻzbekcha", "ru": "Ruscha", "en": "Inglizcha"})),
                      ("Kanallar", dash.svg_hbars(D["dist"]["ch"], {"play": "Google Play", "test": "Sinov ilovasi", "apk": "APK"})),
                      ("Rejimlar", dash.svg_hbars(D["dist"]["mode"], MODE_NAMES))],
                cats=CATS)


@app.get("/dashboard.json")
def dashboard_json(req: Request, r: int = 30):
    admin(req)
    from . import dash
    D = dash.dash_data(r)
    return JSONResponse({k: v for k, v in D.items() if k not in ("acc", "log")})


# ======================= Foydalanuvchilar =======================
def age_group(by):
    if not by:
        return ""
    a = time.gmtime().tm_year - by
    return "<12" if a < 12 else "12–17" if a < 18 else "18–29" if a < 30 else "30–44" if a < 45 else "45–59" if a < 60 else "60+"


def user_rows(q=""):
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM accounts ORDER BY last DESC LIMIT 2000")]
        last = {r["dev"]: r["last"] for r in c.execute("SELECT dev, last FROM pings")}
        pv = {r["dev"]: (r["ver"], r["ch"]) for r in c.execute("SELECT dev, ver, ch FROM pings")}
    out = []
    for r in rows:
        p = json.loads(r["profile_json"]) if r.get("profile_json") else {}
        devs = json.loads(r["devs"] or "[]")
        row = {"email": r["email"], "via": r["via"], "created": r["created"], "ndev": len(devs),
               "last": max([r["last"] or 0] + [last.get(d, 0) for d in devs]),
               "name": p.get("name", ""), "lang": p.get("lang", ""), "age": age_group(p.get("birthYear") or 0), "gender": p.get("gender", ""),
               "mode": MODE_NAMES.get(p.get("mode", ""), ""), "purposes": ", ".join(p.get("purposes", [])),
               "level": ", ".join(f"{k}:{v}" for k, v in (p.get("levels") or {}).items() if v),
               "goal": (lambda g: f"{g.get('lang','')} {g.get('level','')} · {g.get('months',0)} oy" if g and g.get("level") else "")(p.get("goal")),
               "has_profile": bool(p), "pw": bool(r.get("pw")), "blocked": bool(r.get("blocked")), "note": r.get("note") or "",
               "ver": next((pv[d][0] for d in reversed(devs) if d in pv), ""), "ch": next((pv[d][1] for d in reversed(devs) if d in pv), "")}
        if q and q.lower() not in (row["email"] + " " + row["name"] + " " + row["purposes"] + " " + row["mode"]).lower():
            continue
        out.append(row)
    return out


def _purp(v):
    v = (v or "").strip()
    if v.startswith("["):
        try:
            v = ",".join(str(x) for x in json.loads(v))
        except Exception:
            v = ""
    return ", ".join(x.strip() for x in v.split(",") if x.strip())


def _vt(v):
    import re as _re
    m = _re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", v or "")
    return tuple(int(x or 0) for x in m.groups()) if m else (0, 0, 0)


def guest_state(r, ndays):
    """Hisobsiz qurilma holati: «old» — kirish majburiy boʻlmagan eski versiya (yangilash kerak);
    «robot» — 10.1.4+ da 1 kun, 1–3 marta ochilgan, rejim tanlanmagan: Google Play pre-launch avtotest qurilmasi boʻlishi ehtimoli yuqori;
    «wait» — yangi versiya, lekin hali hisob bilan kirmagan (kirish oynasida)."""
    if _vt(r.get("ver")) < (10, 1, 4):
        return "old"
    if not (r.get("mode") or "") and (r.get("n") or 0) <= 3 and ndays <= 1 and (r.get("ch") or "") == "play":
        return "robot"
    return "wait"


GUEST_ST = {"old": ("Eski versiya — yangilash kerak", "warn"), "robot": ("Google avtotest (ehtimol)", "off"), "wait": ("Kirish kutilmoqda", "")}


def guest_rows(q=""):
    """10.1.6 · Hisobsiz qurilmalar: ilovadan foydalangan, lekin hisob bilan kirmagan (10.1.4 gacha kirish ixtiyoriy edi)."""
    t = time.time()
    with db() as c:
        owned = set()
        for r in c.execute("SELECT devs FROM accounts"):
            owned.update(json.loads(r["devs"] or "[]"))
        rows = [dict(r) for r in c.execute("SELECT * FROM pings ORDER BY last DESC LIMIT 3000")]
        days = {r["dev"]: r["n"] for r in c.execute("SELECT dev, COUNT(*) AS n FROM daily GROUP BY dev")}
        tick = {r["dev"]: r["n"] for r in c.execute("SELECT dev, COUNT(*) AS n FROM tickets GROUP BY dev")}
        red = {r["dev"] for r in c.execute("SELECT dev FROM redemptions")}
        st = {r["devh"]: (r["xp"], r["mn"]) for r in c.execute("SELECT devh, COALESCE(SUM(xp),0) xp, COALESCE(SUM(min),0) mn FROM stats GROUP BY devh")}
    out = []
    for r in rows:
        if r["dev"] in owned:
            continue
        xp, mn = st.get(api2.dev_hash(r["dev"]), (0, 0))
        row = {"dev": r["dev"], "short": r["dev"][:8], "ver": r.get("ver") or "", "ch": r.get("ch") or "", "lang": r.get("lang") or "",
               "st": guest_state(r, days.get(r["dev"], 0)),
               "mode": MODE_NAMES.get(r.get("mode") or "", r.get("mode") or ""), "purposes": _purp(r.get("purposes")),
               "first": r.get("first"), "last": r.get("last"), "days": days.get(r["dev"], 0), "n": r.get("n") or 0,
               "xp": xp, "min": mn, "tickets": tick.get(r["dev"], 0), "premium": r["dev"] in red,
               "act7": (r.get("last") or 0) > t - 7 * 86400}
        if q and q.lower() not in " ".join(str(row[k]) for k in ("dev", "ver", "ch", "lang", "mode", "purposes")).lower():
            continue
        out.append(row)
    return out


@app.get("/users", response_class=HTMLResponse)
def users(req: Request, q: str = "", f: str = ""):
    admin(req); t = time.time(); q = q.strip()[:60]
    all0 = user_rows(); g0 = guest_rows()  # KPI har doim toʻliq maʼlumotdan (qidiruvdan qatʼi nazar)
    allr = user_rows(q) if q else all0; guests = guest_rows(q) if q else g0
    g = req.query_params.get("g", "")
    if g in GUEST_ST:
        guests = [x for x in guests if x["st"] == g]
    gst = {k: sum(1 for x in g0 if x["st"] == k) for k in GUEST_ST}
    real_g = [x for x in g0 if x["st"] != "robot"]
    kpi = {"all": len(all0), "google": sum(1 for r in all0 if r["via"] == "google"), "email": sum(1 for r in all0 if r["via"] == "email"),
           "pw": sum(1 for r in all0 if r["pw"]), "blocked": sum(1 for r in all0 if r["blocked"]), "act7": sum(1 for r in all0 if (r["last"] or 0) > t - 7 * 86400),
           "guests": len(real_g), "guests_all": len(g0), "guest7": sum(1 for x in real_g if x["act7"]), "gst": gst}
    if f == "guest":
        return page(req, "users.html", active="users", rows=[], guests=guests, q=q, f=f, kpi=kpi, total=len(guests), guest_view=True, g=g, GST=GUEST_ST)
    flt = {"google": lambda r: r["via"] == "google", "email": lambda r: r["via"] == "email", "nopw": lambda r: r["via"] == "email" and not r["pw"],
           "blocked": lambda r: r["blocked"], "act7": lambda r: (r["last"] or 0) > t - 7 * 86400}.get(f)
    rows = [r for r in allr if flt(r)] if flt else allr
    return page(req, "users.html", active="users", rows=rows, guests=[], q=q, f=f, kpi=kpi, total=len(rows), guest_view=False, g="", GST=GUEST_ST)


@app.get("/users.csv")
def users_csv(req: Request, q: str = ""):
    admin(req); out = io.StringIO(); w = csv.writer(out)
    cols = ["email", "name", "via", "lang", "age", "gender", "mode", "purposes", "level", "goal", "ndev", "created", "last"]
    w.writerow(cols)
    for r in user_rows(q.strip()[:60]):
        w.writerow([time.strftime("%Y-%m-%d %H:%M", time.localtime(r[k])) if k in ("created", "last") and r[k] else r[k] for k in cols])
    return PlainTextResponse("﻿" + out.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=ovoza-foydalanuvchilar.csv"})


# ======================= Kontent =======================
def _back(req, tab=""):
    return RedirectResponse(str(req.url_for("content")) + (f"#{tab}" if tab else ""), 303)


@app.get("/content", response_class=HTMLResponse)
def content(req: Request):
    admin(req); cfg = get_cfg()
    with db() as c:
        sources = [dict(r) for r in c.execute("SELECT * FROM sources ORDER BY ord, title")]
        packs = [dict(r) for r in c.execute("SELECT * FROM packs ORDER BY at DESC")]
        news = [dict(r) for r in c.execute("SELECT * FROM news ORDER BY at DESC LIMIT 100")]
        legacy = [dict(r) for r in c.execute("SELECT * FROM content ORDER BY at DESC")]
    feats = api2.cfg_features(cfg); onb = api2.cfg_onboarding(cfg)
    return page(req, "content.html", active="content", sources=sources, packs=packs, news=news, rows=legacy, err=req.session.pop("cerr", ""),
                feats=feats, onboarding_json=json.dumps(onb, ensure_ascii=False, indent=1), google_id=cfg.get("googleClientId", ""),
                google_env=api2.google_client_id({}), min_code=int(cfg.get("minCode") or 0), kinds=api2.SOURCE_KINDS, pack_kinds=api2.PACK_KINDS,
                langs=api2.LANGS, versions=api2.versions())


# ---------- manbalar ----------
@app.post("/content/source")
async def source_save(req: Request):
    u = admin(req); f = await req.form(); check_csrf(req, f.get("token", ""))
    sid = re.sub(r"[^a-z0-9_-]", "", str(f.get("id", "")).lower())[:30] or ("s" + hashlib.sha1(str(f.get("url", "")).encode()).hexdigest()[:8])
    title = str(f.get("title", "")).strip()[:120]; url = str(f.get("url", "")).strip()[:500]
    if not title or not re.match(r"^https?://", url):
        req.session["cerr"] = "Manba: nomi va https:// bilan boshlanadigan manzil kerak"; return _back(req, "sources")
    kind = f.get("kind") if f.get("kind") in api2.SOURCE_KINDS else "web"; lang = f.get("lang") if f.get("lang") in api2.LANGS + ("all",) else "all"
    try:
        ordn = int(f.get("ord") or 0)
    except ValueError:
        ordn = 0
    with db() as c:
        c.execute("""INSERT INTO sources VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET title=excluded.title, desc=excluded.desc, url=excluded.url,
            kind=excluded.kind, lang=excluded.lang, icon=excluded.icon, free=excluded.free, active=excluded.active, ord=excluded.ord, upd=excluded.upd""",
                  (sid, title, str(f.get("desc", ""))[:500], url, kind, lang, str(f.get("icon", ""))[:8], 1 if f.get("free") else 0, 1 if f.get("active") else 0, ordn, now()))
    audit(u, f"manba saqlandi «{title}» ({sid})"); return _back(req, "sources")


@app.post("/content/source/{sid}/drop")
def source_drop(req: Request, sid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("DELETE FROM sources WHERE id=?", (sid,))
    audit(u, f"manba oʻchirildi {sid}"); return _back(req, "sources")


@app.post("/content/source/{sid}/toggle")
def source_toggle(req: Request, sid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("UPDATE sources SET active=1-active, upd=? WHERE id=?", (now(), sid))
    audit(u, f"manba holati {sid}"); return _back(req, "sources")


# ---------- paketlar ----------
@app.post("/content/pack")
async def pack_add(req: Request, title: str = Form(...), pid: str = Form(""), lang: str = Form("all"), file: UploadFile = File(...), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    raw = await file.read()
    if len(raw) > 20 * 1024 * 1024:
        req.session["cerr"] = "Paket 20 MB dan katta"; return _back(req, "packs")
    try:
        data = json.loads(raw.decode("utf-8")); kind, n = api2.validate_pack(data)
    except Exception as e:
        req.session["cerr"] = f"Paket JSON xato: {e}"; return _back(req, "packs")
    pid = re.sub(r"[^A-Za-z0-9_-]", "", pid)[:40] or (kind + "-" + hashlib.sha256(raw).hexdigest()[:8])
    sha = hashlib.sha256(raw).hexdigest()[:16]; lang = lang if lang in api2.LANGS + ("all",) else "all"
    with db() as c:
        prev = c.execute("SELECT ver FROM packs WHERE id=?", (pid,)).fetchone()
        ver = (prev["ver"] + 1) if prev else 1
        (api2.PACKS / f"{pid}.json").write_bytes(raw)
        c.execute("INSERT OR REPLACE INTO packs VALUES(?,?,?,?,?,?,?,?,1,?)", (pid, title.strip()[:120], kind, ver, len(raw), lang, sha, now(), n))
    audit(u, f"paket yuklandi «{title}» {pid} v{ver} ({kind}, {n} ta, {len(raw) // 1024} KB)"); return _back(req, "packs")


@app.post("/content/pack/{pid}/drop")
def pack_drop(req: Request, pid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if re.match(r"^[A-Za-z0-9_-]{1,40}$", pid):
        with db() as c:
            c.execute("DELETE FROM packs WHERE id=?", (pid,))
        (api2.PACKS / f"{pid}.json").unlink(missing_ok=True)
    audit(u, f"paket oʻchirildi {pid}"); return _back(req, "packs")


@app.post("/content/pack/{pid}/toggle")
def pack_toggle(req: Request, pid: str, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("UPDATE packs SET active=1-active, at=? WHERE id=?", (now(), pid))
    audit(u, f"paket holati {pid}"); return _back(req, "packs")


@app.get("/content/pack/{pid}/view", response_class=HTMLResponse)
def pack_view(req: Request, pid: str):
    """Paketni koʻrish: birinchi 50 ta yozuv jadval koʻrinishida."""
    admin(req)
    if not re.match(r"^[A-Za-z0-9_-]{1,40}$", pid):
        raise HTTPException(404)
    f = api2.PACKS / f"{pid}.json"
    with db() as c:
        r = c.execute("SELECT * FROM packs WHERE id=?", (pid,)).fetchone()
    if not r or not f.exists():
        raise HTTPException(404)
    data = json.loads(f.read_text("utf-8")); key = {"dict": "entries", "course": "lessons", "text": "items", "news": "items"}[r["kind"]]
    items = data.get(key, [])[:50]
    cols = sorted({k for x in items if isinstance(x, dict) for k in x.keys()})[:10]
    return page(req, "pack_view.html", active="content", p=dict(r), items=items, cols=cols, total=len(data.get(key, [])))


# ---------- yangiliklar ----------
@app.post("/content/news")
async def news_save(req: Request):
    u = admin(req); f = await req.form(); check_csrf(req, f.get("token", ""))
    t_uz = str(f.get("t_uz", "")).strip()[:200]
    if not t_uz:
        req.session["cerr"] = "Yangilik: oʻzbekcha sarlavha kerak"; return _back(req, "news")
    g = lambda k, n: str(f.get(k, ""))[:n]
    nid = f.get("nid")
    with db() as c:
        if nid and str(nid).isdigit():
            c.execute("UPDATE news SET t_uz=?,t_ru=?,t_en=?,b_uz=?,b_ru=?,b_en=?,url=?,at=? WHERE id=?",
                      (t_uz, g("t_ru", 200), g("t_en", 200), g("b_uz", 4000), g("b_ru", 4000), g("b_en", 4000), g("url", 300), now(), int(nid)))
        else:
            c.execute("INSERT INTO news(t_uz,t_ru,t_en,b_uz,b_ru,b_en,url,at,active) VALUES(?,?,?,?,?,?,?,?,1)",
                      (t_uz, g("t_ru", 200), g("t_en", 200), g("b_uz", 4000), g("b_ru", 4000), g("b_en", 4000), g("url", 300), now()))
    audit(u, f"yangilik saqlandi «{t_uz[:40]}»"); return _back(req, "news")


@app.post("/content/news/{nid}/toggle")
def news_toggle(req: Request, nid: int, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("UPDATE news SET active=1-active, at=? WHERE id=?", (now(), nid))
    audit(u, f"yangilik holati #{nid}"); return _back(req, "news")


@app.post("/content/news/{nid}/drop")
def news_drop(req: Request, nid: int, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("DELETE FROM news WHERE id=?", (nid,))
    audit(u, f"yangilik oʻchirildi #{nid}"); return _back(req, "news")


# ---------- onboarding / bayroqlar / Google / minCode ----------
@app.post("/content/app")
async def content_app_save(req: Request):
    u = admin(req); f = await req.form(); check_csrf(req, f.get("token", ""))
    if not is_super(u):
        raise HTTPException(403, "Ilova sozlamalarini faqat bosh administrator oʻzgartiradi")
    cfg = get_cfg()
    try:
        onb = json.loads(f.get("onboarding") or "{}")
        if not isinstance(onb, dict) or not isinstance(onb.get("purposes"), list) or not isinstance(onb.get("modes"), list):
            raise ValueError("purposes va modes roʻyxatlari kerak")
        for x in onb["purposes"] + onb["modes"]:
            if not isinstance(x, dict) or not x.get("id") or not x.get("uz"):
                raise ValueError("har elementda id va uz kerak")
    except Exception as e:
        req.session["cerr"] = f"Onboarding JSON xato: {e}"; return _back(req, "app")
    cfg["onboarding"] = {"purposes": onb["purposes"][:20], "modes": onb["modes"][:8]}
    cfg["features"] = {k: bool(f.get("ft_" + k)) for k in api2.DEFAULT_FEATURES}
    cfg["googleClientId"] = str(f.get("google_id", "")).strip()[:200]
    try:
        cfg["minCode"] = max(0, int(f.get("min_code") or 0))
    except ValueError:
        cfg["minCode"] = 0
    set_cfg(cfg); audit(u, "ilova sozlamalari (10.0): bayroqlar=" + ",".join(k for k, v in cfg["features"].items() if v) + f" · minCode={cfg['minCode']}")
    return _back(req, "app")
