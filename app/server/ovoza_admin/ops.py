"""10.1.4 · Boshqaruv markazi (/ops): barcha ishlar roʻyxati (vazifalar taxtasi), server salomatligi, yopiq test kuzatuvi,
modellar va relizlar holati — bitta sahifada. Faqat administratorlar uchun; oʻzgartirishlar CSRF bilan va jurnalga yoziladi."""
import json, os, shutil, socket, ssl, time
from html import escape

from fastapi import Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from .app import DATA, DB, admin, app, audit, check_csrf, db, get_cfg, is_super, page, set_cfg
from . import api2

STATUS = {"todo": "Navbatda", "doing": "Jarayonda", "wait": "Kutilmoqda", "done": "Bajarildi"}
PRIO = {1: "🔴 Shoshilinch", 2: "🟠 Muhim", 3: "🟡 Oddiy", 4: "⚪ Keyinroq"}
OWNERS = ("Birgalikda", "Akmal", "Claude")
LINKS = [
    ("Play Console — yopiq test", "https://play.google.com/console/u/0/developers/6949011632100771675/app/4973830915821079144/tracks/4699023930897162136"),
    ("Play Console — nashr holati", "https://play.google.com/console/u/0/developers/6949011632100771675/app/4973830915821079144/publishing"),
    ("Play — Android vitals (xatolar)", "https://play.google.com/console/u/0/developers/6949011632100771675/app/4973830915821079144/vitals/crashes"),
    ("Play — App Bundle Explorer (mapping)", "https://play.google.com/console/u/0/developers/6949011632100771675/app/4973830915821079144/app-bundle-explorer"),
    ("Play — toʻlov profili", "https://play.google.com/console/u/0/developers/6949011632100771675/paymentssettings"),
    ("Testerlar havolasi", "https://play.google.com/apps/testing/uz.ovoza"),
    ("Google Cloud — OAuth mijozlari", "https://console.cloud.google.com/auth/clients?project=ovoza-511710"),
    ("Sayt", "https://ovoza.cloud/"),
]
SEED = [  # (sarlavha, yoʻnalish, masʼul, holat, muhimlik, muddat, havola, izoh)
    ("Sotuvchi akkaunti va toʻlov profili", "Monetizatsiya", "Akmal", "doing", 1, "2026-10-25",
     "https://play.google.com/console/u/0/developers/6949011632100771675/paymentssettings", "Hisob raqami va soliq ID ni Akmal kiritadi; W-8BEN; sinov toʻlovini tasdiqlash"),
    ("Mapping fayllarini yuklash (140, 141, 142)", "Play", "Akmal", "todo", 2, "2026-10-20",
     "https://play.google.com/console/u/0/developers/6949011632100771675/app/4973830915821079144/app-bundle-explorer", "Fayllar: Документы\\Ovozxat-APK\\Ovoza\\play\\*-mapping.txt"),
    ("Testerlar: 12+ kishi 14 kun faol", "Yopiq test", "Birgalikda", "doing", 1, "2026-11-01",
     "https://play.google.com/apps/testing/uz.ovoza", "Xat va muqova tayyor; har kuni faollikni kuzatish"),
    ("Production arizasi", "Play", "Birgalikda", "wait", 2, "2026-11-01", "", "Qoralama: store/production-application.md"),
    ("Sadriddinxoʻjani testerlarga qoʻshish (Gmail)", "Yopiq test", "Claude", "todo", 3, "2026-10-19", "", "Gmail manzilini aniqlash"),
    ("10.1.4: Google bilan kirish (Play imzosi + zaxira oqim)", "Ilova", "Claude", "doing", 1, "2026-10-20", "", "OAuth Android mijozi Play imzo SHA-1 bilan yaratildi"),
    ("10.1.4: lugʻat kartochkasini surish, kunlik eslatma, tungi rejim jadvali, bir qoʻl rejimi", "Ilova", "Claude", "todo", 3, "2026-10-27", "", ""),
    ("Train token almashtirish", "Xavfsizlik", "Claude", "wait", 2, "", "", "Colab ishi tugagach"),
    ("Obuna narxlari va ovoza_premium", "Monetizatsiya", "Birgalikda", "wait", 2, "", "", "Sotuvchi akkaunti tasdiqlangach"),
    ("Daromad: huquqiy shakl va soliq (davlat xizmatchisi cheklovlari)", "Huquq", "Akmal", "todo", 2, "", "", "Yurist/soliq maslahatchisi bilan"),
]


def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, area TEXT, owner TEXT, status TEXT DEFAULT 'todo',
            prio INTEGER DEFAULT 3, due TEXT, link TEXT, note TEXT, created INTEGER, updated INTEGER);
        """)
        if not c.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] and not c.execute("SELECT v FROM config WHERE k='ops_seeded'").fetchone():
            t = int(time.time())
            for r in SEED:
                c.execute("INSERT INTO tasks(title,area,owner,status,prio,due,link,note,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?)", (*r, t, t))
            c.execute("INSERT OR REPLACE INTO config(k,v) VALUES('ops_seeded','1')")


init()


# ======================= Server salomatligi =======================
def _meminfo():
    m = {}
    try:
        for line in open("/proc/meminfo"):
            k, v = line.split(":", 1); m[k] = int(v.split()[0]) * 1024
    except Exception:
        pass
    return m


_ssl_cache = {"at": 0, "v": None}


def ssl_days(host="ovoza.cloud"):
    """Sertifikat tugashiga necha kun qolgan (1 soat keshlanadi)."""
    if time.time() - _ssl_cache["at"] < 3600:
        return _ssl_cache["v"]
    v = None
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=3) as s, ctx.wrap_socket(s, server_hostname=host) as w:
            na = w.getpeercert()["notAfter"]
            v = int((ssl.cert_time_to_seconds(na) - time.time()) // 86400)
    except Exception:
        v = None
    _ssl_cache.update(at=time.time(), v=v)
    return v


def health():
    m = _meminfo(); du = shutil.disk_usage(DATA)
    try:
        up = float(open("/proc/uptime").read().split()[0])
    except Exception:
        up = 0
    try:
        rss = next(int(l.split()[1]) * 1024 for l in open("/proc/self/status") if l.startswith("VmRSS"))
    except Exception:
        rss = 0
    la = os.getloadavg() if hasattr(os, "getloadavg") else (0, 0, 0)
    mem_used = 1 - m.get("MemAvailable", 0) / max(m.get("MemTotal", 1), 1)
    swap_used = (m.get("SwapTotal", 0) - m.get("SwapFree", 0))
    sd = ssl_days()
    items = [
        ("Disk (boʻsh)", f"{du.free / 2**30:.1f} GB / {du.total / 2**30:.0f} GB", du.free / du.total > 0.15),
        ("Xotira (band)", f"{mem_used * 100:.0f}% · {m.get('MemTotal', 0) / 2**30:.1f} GB", mem_used < 0.85),
        ("Swap", f"{swap_used / 2**20:.0f} MB", swap_used < 512 * 2**20),
        ("Yuklama (1/5/15 daq)", " / ".join(f"{x:.2f}" for x in la), la[1] < (os.cpu_count() or 1) * 1.5),
        ("Ishlash vaqti", f"{up / 86400:.1f} kun", True),
        ("Panel jarayoni (RSS)", f"{rss / 2**20:.0f} MB", rss < 900 * 2**20),
        ("Maʼlumotlar bazasi", f"{os.path.getsize(DB) / 2**20:.1f} MB" if os.path.exists(DB) else "—", True),
        ("SSL sertifikati", f"{sd} kun qoldi" if sd is not None else "tekshirib boʻlmadi", sd is None or sd > 14),
    ]
    return [{"k": k, "v": v, "ok": bool(okk)} for k, v, okk in items]


def models_state():
    out = []
    try:
        ms = api2.api_models()
    except Exception:
        ms = {}
    for name in ("uz_text", "uz_dec_hq"):
        e = ms.get(name) or {}
        fn = (e.get("url") or f"/{name}.onnx").rsplit("/", 1)[-1]
        f = None
        for d in (DATA / "models", DATA / "train"):
            if (d / fn).is_file():
                f = d / fn; break
        out.append({"name": name, "file": fn, "size": e.get("size"), "sha": (e.get("sha256") or "")[:12],
                    "present": bool(f), "size_ok": bool(f) and f.stat().st_size == e.get("size")})
    return out


def test_state():
    cfg = get_cfg()
    start = str(cfg.get("ops_test_start") or "2026-10-18"); need = int(cfg.get("ops_testers_target") or 12)
    try:
        st = time.mktime(time.strptime(start, "%Y-%m-%d"))
    except Exception:
        st = time.time()
    days = max(0, int((time.time() - st) // 86400)); t = time.time()
    with db() as c:
        q = lambda s, *a: c.execute(s, a).fetchone()[0]
        d1 = q("SELECT COUNT(*) FROM pings WHERE ch='play' AND last>?", int(t - 86400))
        d7 = q("SELECT COUNT(*) FROM pings WHERE ch='play' AND last>?", int(t - 7 * 86400))
        vers = [dict(r) for r in c.execute("SELECT ver AS k, COUNT(*) AS n FROM pings WHERE ch='play' AND last>? GROUP BY ver ORDER BY n DESC LIMIT 6", (int(t - 7 * 86400),))]
        opent = q("SELECT COUNT(*) FROM tickets WHERE status='open'")
        bugs7 = q("SELECT COUNT(*) FROM tickets WHERE cat='bug' AND at>?", int(t - 7 * 86400))
    ready = time.strftime("%Y-%m-%d", time.localtime(st + 14 * 86400))
    return {"start": start, "days": days, "need": need, "d1": d1, "d7": d7, "vers": vers, "ready": ready,
            "pct_days": min(100, round(days * 100 / 14)), "pct_testers": min(100, round(d1 * 100 / max(need, 1))), "open": opent, "bugs7": bugs7}


def tasks(show="open"):
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM tasks ORDER BY CASE status WHEN 'done' THEN 1 ELSE 0 END, prio, COALESCE(NULLIF(due,''),'9999'), id")]
    today = time.strftime("%Y-%m-%d")
    for r in rows:
        r["late"] = bool(r["due"]) and r["status"] != "done" and r["due"] < today
    if show == "open":
        rows = [r for r in rows if r["status"] != "done"]
    return rows


@app.get("/ops", response_class=HTMLResponse)
def ops(req: Request, show: str = "open"):
    admin(req)
    rows = tasks(show)
    with db() as c:
        cnt = {k: c.execute("SELECT COUNT(*) FROM tasks WHERE status=?", (k,)).fetchone()[0] for k in STATUS}
    h = health()
    return page(req, "ops.html", active="ops", tasks=rows, cnt=cnt, show=show, status=STATUS, prio=PRIO, owners=OWNERS,
                health=h, health_bad=sum(1 for x in h if not x["ok"]), models=models_state(), test=test_state(), links=LINKS)


@app.get("/ops.json")
def ops_json(req: Request):
    admin(req)
    return JSONResponse({"health": health(), "models": models_state(), "test": test_state(), "tasks": tasks("all")})


def _clean(s, n=300):
    return (s or "").strip()[:n]


@app.post("/ops/task")
def task_add(req: Request, token: str = Form(""), title: str = Form(...), area: str = Form(""), owner: str = Form("Birgalikda"),
             prio: int = Form(3), due: str = Form(""), link: str = Form(""), note: str = Form("")):
    u = admin(req); check_csrf(req, token)
    title = _clean(title, 200)
    if not title:
        raise HTTPException(400, "sarlavha kerak")
    if link and not link.startswith("https://"):
        link = ""
    t = int(time.time())
    with db() as c:
        c.execute("INSERT INTO tasks(title,area,owner,status,prio,due,link,note,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?)",
                  (title, _clean(area, 60), owner if owner in OWNERS else "Birgalikda", "todo", prio if prio in PRIO else 3, _clean(due, 10), _clean(link, 500), _clean(note, 1000), t, t))
    audit(u, f"vazifa qoʻshildi: {title}")
    return RedirectResponse(req.url_for("ops"), 303)


@app.post("/ops/task/{tid}")
def task_edit(req: Request, tid: int, token: str = Form(""), status: str = Form(""), owner: str = Form(""), prio: str = Form(""),
              due: str = Form(None), note: str = Form(None), drop: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        r = c.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
        if not r:
            raise HTTPException(404)
        if drop:
            c.execute("DELETE FROM tasks WHERE id=?", (tid,))
    if drop:
        audit(u, f"vazifa oʻchirildi: {r['title']}")
        return RedirectResponse(req.url_for("ops"), 303)
    with db() as c:
        st = status if status in STATUS else r["status"]; ow = owner if owner in OWNERS else r["owner"]
        pr = int(prio) if prio.isdigit() and int(prio) in PRIO else r["prio"]
        c.execute("UPDATE tasks SET status=?, owner=?, prio=?, due=?, note=?, updated=? WHERE id=?",
                  (st, ow, pr, _clean(due, 10) if due is not None else r["due"], _clean(note, 1000) if note is not None else r["note"], int(time.time()), tid))
    if st != r["status"]:
        audit(u, f"vazifa «{r['title']}»: {STATUS.get(r['status'])} → {STATUS.get(st)}")
    return RedirectResponse(req.url_for("ops"), 303)


@app.post("/ops/test")
def ops_test_cfg(req: Request, token: str = Form(""), start: str = Form(""), need: int = Form(12)):
    """Yopiq test boshlanish sanasi va tester soni maqsadi (Boshqaruv markazidagi hisoblagich uchun)."""
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    try:
        time.strptime(start, "%Y-%m-%d")
    except Exception:
        raise HTTPException(400, "sana YYYY-MM-DD")
    c = get_cfg(); c["ops_test_start"] = start; c["ops_testers_target"] = max(1, min(int(need), 2000)); set_cfg(c)
    audit(u, f"yopiq test sozlamasi: {start}, {need} tester")
    return RedirectResponse(req.url_for("ops"), 303)
