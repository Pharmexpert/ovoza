"""10.1.6 · Dashboard 3.0: davr tanlash (7/30/90 kun), oldingi davrga nisbatan oʻzgarish, saqlanish (D1/D7), qurilma va hisob oqimi,
oʻquv faolligi, versiyalarga oʻtish ulushi, murojaatlarga javob tezligi, server salomatligi, integratsiyalar holati, ovoz modeli oʻqitilishi,
avtomatik ogohlantirishlar va tezkor amallar. /dashboard.json — xuddi shu maʼlumot JSON koʻrinishida (monitoring uchun)."""
import json, os, statistics, time
from html import escape
from pathlib import Path

from .app import DATA, db, get_cfg
from .control import day, smtp_ready

RANGES = (7, 30, 90)


def _q(c, s, *a):
    r = c.execute(s, a).fetchone()
    return (r[0] if r else 0) or 0


def delta(cur, prev):
    """Oldingi davrga nisbatan oʻzgarish: {'v': '+12%', 'cls': 'up'|'down'|''}."""
    if not prev:
        return {"v": "yangi" if cur else "", "cls": "up" if cur else ""}
    d = (cur - prev) * 100 / prev
    return {"v": f"{'+' if d >= 0 else ''}{d:.0f}%", "cls": "up" if d > 0.5 else "down" if d < -0.5 else ""}


def vkey(v):
    try:
        return tuple(int(x) for x in str(v).split("-")[0].split("."))
    except Exception:
        return (0,)


def series(c, r, t):
    """Kunlik qatorlar: faol qurilmalar, yangi qurilmalar, yangi hisoblar, XP va daqiqalar."""
    out = []
    for i in range(r - 1, -1, -1):
        d = day(t - i * 86400)
        a = int(time.mktime(time.strptime(d, "%Y-%m-%d"))); b = a + 86400
        out.append({"d": d[5:], "n": _q(c, "SELECT COUNT(*) FROM daily WHERE day=?", d),
                    "new": _q(c, "SELECT COUNT(*) FROM pings WHERE first>=? AND first<?", a, b),
                    "acc": _q(c, "SELECT COUNT(*) FROM accounts WHERE created>=? AND created<?", a, b),
                    "xp": _q(c, "SELECT COALESCE(SUM(xp),0) FROM stats WHERE day=?", d),
                    "min": _q(c, "SELECT COALESCE(SUM(min),0) FROM stats WHERE day=?", d)})
    return out


def retention(c, t, lookback=30):
    """D1/D7 saqlanish: oxirgi `lookback` kunda birinchi marta kelgan qurilmalarning necha foizi 1 / 7 kundan keyin qaytgan."""
    res = {}
    for k in (1, 7):
        coh = [dict(r) for r in c.execute("SELECT dev, first FROM pings WHERE first>? AND first<?", (int(t - lookback * 86400), int(t - k * 86400)))]
        if not coh:
            res[f"d{k}"] = None; res[f"n{k}"] = 0; continue
        back = 0
        for r in coh:
            if _q(c, "SELECT COUNT(*) FROM daily WHERE dev=? AND day>=?", r["dev"], day(r["first"] + k * 86400)):
                back += 1
        res[f"d{k}"] = round(back * 100 / len(coh)); res[f"n{k}"] = len(coh)
    return res


def support_sla(c, t):
    """Murojaatga birinchi javobgacha vaqt (median, soat) va 24 soatdan oshgan ochiq murojaatlar."""
    rows = c.execute("""SELECT t.at, MIN(r.at) FROM tickets t JOIN replies r ON r.tid=t.id AND r.who NOT IN ('user','tester')
                        WHERE t.at>? GROUP BY t.id""", (int(t - 90 * 86400),)).fetchall()
    hrs = [(b - a) / 3600 for a, b in rows if a and b and b >= a]
    return {"median_h": round(statistics.median(hrs), 1) if hrs else None, "answered": len(hrs),
            "stale": _q(c, "SELECT COUNT(*) FROM tickets WHERE status='open' AND at<?", int(t - 86400)),
            "bugs": _q(c, "SELECT COUNT(*) FROM tickets WHERE cat='bug' AND at>?", int(t - 7 * 86400))}


def adoption(c, t):
    rows = [dict(r) for r in c.execute("SELECT ver AS k, COUNT(*) AS n FROM pings WHERE last>? AND ver IS NOT NULL AND ver!='' GROUP BY ver",
                                      (int(t - 7 * 86400),))]
    tot = sum(r["n"] for r in rows)
    if not tot:
        return {"latest": "", "pct": None, "rows": []}
    latest = max(rows, key=lambda r: vkey(r["k"]))["k"]
    rows.sort(key=lambda r: vkey(r["k"]), reverse=True)
    for r in rows:
        r["pct"] = round(r["n"] * 100 / tot)
    return {"latest": latest, "pct": round(sum(r["n"] for r in rows if r["k"] == latest) * 100 / tot), "rows": rows[:6]}


def training():
    """Ovoz modelini oʻqitish holati ($OVOZA_DATA/train/status.json, progress.jsonl)."""
    T = DATA / "train"; st = {}; best = None; last = None
    try:
        st = json.loads((T / "status.json").read_text())
    except Exception:
        pass
    try:
        for line in (T / "progress.jsonl").read_text().splitlines():
            try:
                j = json.loads(line)
            except Exception:
                continue
            if "P808" in j:
                last = j
                if best is None or j["P808"] > best["P808"]:
                    best = j
    except Exception:
        pass
    if not st and not best:
        return None
    age = (time.time() - st["t"]) / 3600 if st.get("t") else None
    return {"step": st.get("step"), "gpu": st.get("gpu"), "age_h": round(age, 1) if age is not None else None,
            "running": age is not None and age < 1, "best": best, "last": last, "target": 3.75,
            "pct": round(min(100, max(0, ((best or {}).get("P808", 0) - 3.29) * 100 / (3.75 - 3.29)))) if best else 0}


def _gid(cfg):
    try:
        from . import api2
        return api2.google_client_id(cfg)
    except Exception:
        return cfg.get("googleClientId")


def _sa():
    from .app import play_sa
    return play_sa()


def _sa_email():
    try:
        return json.loads(Path(_sa()).read_text()).get("client_email", "")
    except Exception:
        return "?"


def integrations():
    cfg = get_cfg()
    tg = False
    try:
        from . import tgbot
        tg = bool(tgbot.token())
    except Exception:
        pass
    ocr_best = DATA / "tessdata" / "best"
    items = [
        ("Email (SMTP)", smtp_ready(), "Kod va javob xatlari yuboriladi" if smtp_ready() else "Sozlanmagan — email kodlari ketmaydi"),
        ("Telegram bot", tg, "@Ovoza1_bot ulangan" if tg else "Token kiritilmagan"),
        ("Azure ovoz (RU/EN)", bool(os.environ.get("AZURE_SPEECH_KEY")), "Ulangan" if os.environ.get("AZURE_SPEECH_KEY") else "Kalit yoʻq — ruscha/inglizcha telefon ovozida"),
        ("OCR aniq modellari", ocr_best.is_dir() and any(ocr_best.glob("*.traineddata")),
         ", ".join(sorted(p.stem for p in ocr_best.glob("*.traineddata"))) if ocr_best.is_dir() else "yoʻq"),
        ("Google bilan kirish", bool(_gid(cfg)), "Client ID sozlangan" if _gid(cfg) else "Client ID yoʻq"),
        ("Play obuna tekshiruvi", bool(_sa()), ("Xizmat hisobi: " + _sa_email()) if _sa() else "Xizmat hisobi yoʻq (obunalar tekshirilmaydi)"),
    ]
    return [{"k": k, "ok": bool(o), "v": v} for k, o, v in items]


def backup_state():
    for d in (Path("/var/backups/ovoza/daily"), Path("/var/backups/ovoza")):
        try:
            fs = [p for p in d.iterdir() if p.is_file()]
        except Exception:
            continue
        if fs:
            f = max(fs, key=lambda p: p.stat().st_mtime)
            return {"name": f.name, "age_h": round((time.time() - f.stat().st_mtime) / 3600, 1), "n": len(fs)}
    return None


def alerts(st, sla, adop, tr, health, integ, bk):
    a = []
    if sla["stale"]:
        a.append(("warn", f"{sla['stale']} ta murojaat 24 soatdan beri javobsiz", "support"))
    if sla["bugs"]:
        a.append(("info", f"Oxirgi 7 kunda {sla['bugs']} ta xato haqida murojaat", "support"))
    for h in health:
        if not h["ok"]:
            a.append(("warn", f"Server: {h['k']} — {h['v']}", "ops"))
    if adop["pct"] is not None and adop["pct"] < 60 and len(adop["rows"]) > 1:
        a.append(("info", f"Faqat {adop['pct']}% qurilma eng yangi {adop['latest']} versiyada", "content"))
    if tr and not tr["running"] and (tr["best"] or {}).get("P808", 0) < tr["target"]:
        a.append(("info", f"Ovoz modeli oʻqitilishi toʻxtagan ({tr['age_h']} soat oldin, {tr['step']}-qadam) — Colab GPU kerak", "ops"))
    if bk is None:
        a.append(("warn", "Zaxira nusxa topilmadi (/var/backups/ovoza)", "security"))
    elif bk["age_h"] > 36:
        a.append(("warn", f"Oxirgi zaxira {bk['age_h']:.0f} soat oldin olingan", "security"))
    for i in integ:
        if not i["ok"] and i["k"] in ("Email (SMTP)", "Telegram bot"):
            a.append(("warn", f"{i['k']}: {i['v']}", "settings"))
    if st["dau"] == 0 and st["wau"] > 0:
        a.append(("info", "Bugun hali faol qurilma yoʻq", "activity"))
    return [{"lvl": l, "text": t, "to": to} for l, t, to in a]


def dash_data(r=30):
    r = r if r in RANGES else 30
    t = time.time()
    from .ops import health
    with db() as c:
        s = series(c, r, t)
        dau = s[-1]["n"]; dau_prev = s[-2]["n"] if len(s) > 1 else 0
        cur = lambda col, a, b: _q(c, f"SELECT COUNT(*) FROM {col} WHERE {'first' if col == 'pings' else 'created'}>=? AND {'first' if col == 'pings' else 'created'}<?", int(a), int(b))
        st = {"dau": dau, "dau_d": delta(dau, dau_prev),
              "wau": _q(c, "SELECT COUNT(DISTINCT dev) FROM daily WHERE day>?", day(t - 7 * 86400)),
              "wau_prev": _q(c, "SELECT COUNT(DISTINCT dev) FROM daily WHERE day>? AND day<=?", day(t - 14 * 86400), day(t - 7 * 86400)),
              "mau": _q(c, "SELECT COUNT(DISTINCT dev) FROM daily WHERE day>?", day(t - 30 * 86400)),
              "total": _q(c, "SELECT COUNT(*) FROM pings"),
              "new": cur("pings", t - r * 86400, t + 1), "new_prev": cur("pings", t - 2 * r * 86400, t - r * 86400),
              "acc": _q(c, "SELECT COUNT(*) FROM accounts"),
              "acc_new": cur("accounts", t - r * 86400, t + 1), "acc_prev": cur("accounts", t - 2 * r * 86400, t - r * 86400),
              "acc_pw": _q(c, "SELECT COUNT(*) FROM accounts WHERE pw IS NOT NULL"), "acc_blocked": _q(c, "SELECT COUNT(*) FROM accounts WHERE blocked=1"),
              "open": _q(c, "SELECT COUNT(*) FROM tickets WHERE status='open'"),
              "subs": _q(c, "SELECT COUNT(*) FROM purchases WHERE state IN ('active','in_grace_period','unverified')"),
              "codes": _q(c, "SELECT COUNT(*) FROM redemptions r JOIN codes k ON k.code=r.code WHERE k.revoked=0 AND (r.until IS NULL OR r.until=0 OR r.until>?)", int(t)),
              "xp": sum(x["xp"] for x in s), "min": sum(x["min"] for x in s),
              "tg": _q(c, "SELECT COUNT(*) FROM tg_users WHERE admin=0") if c.execute("SELECT name FROM sqlite_master WHERE name='tg_users'").fetchone() else 0}
        st["wau_d"] = delta(st["wau"], st["wau_prev"]); st["new_d"] = delta(st["new"], st["new_prev"]); st["acc_d"] = delta(st["acc_new"], st["acc_prev"])
        st["stick"] = round(st["dau"] * 100 / st["mau"]) if st["mau"] else 0
        ret = retention(c, t); sla = support_sla(c, t); adop = adoption(c, t)
        since = int(t - r * 86400)
        grp = lambda col: [dict(x) for x in c.execute(f"SELECT COALESCE({col},'') AS k, COUNT(*) AS n FROM pings WHERE last>? GROUP BY COALESCE({col},'') ORDER BY n DESC LIMIT 8", (since,))]
        dist = {"lang": grp("lang"), "ch": grp("ch")}
        try:
            dist["mode"] = grp("mode")
        except Exception:
            dist["mode"] = []
        tickets = [dict(x) for x in c.execute("SELECT id, cat, substr(text,1,90) AS text, at, status, COALESCE(ch,'') AS ch FROM tickets ORDER BY (status='open') DESC, id DESC LIMIT 8")] \
            if c.execute("SELECT 1 FROM pragma_table_info('tickets') WHERE name='ch'").fetchone() else \
            [dict(x) for x in c.execute("SELECT id, cat, substr(text,1,90) AS text, at, status, '' AS ch FROM tickets ORDER BY (status='open') DESC, id DESC LIMIT 8")]
        acc = [dict(x) for x in c.execute("SELECT email, via, created, profile_json FROM accounts ORDER BY created DESC LIMIT 8")]
        log = [dict(x) for x in c.execute("SELECT at, who, what FROM audit ORDER BY at DESC LIMIT 8")]
    for a in acc:
        p = json.loads(a.pop("profile_json") or "{}") if a.get("profile_json") else {}
        a["name"] = p.get("name", "")
    hl = health(); integ = integrations(); tr = training(); bk = backup_state()
    return {"r": r, "at": int(t), "st": st, "series": s, "ret": ret, "sla": sla, "adop": adop, "dist": dist, "tickets": tickets, "acc": acc,
            "log": log, "health": hl, "integ": integ, "train": tr, "backup": bk, "alerts": alerts(st, sla, adop, tr, hl, integ, bk)}


# ======================= SVG =======================
def svg_multi(rows, keys, w=760, h=200, names=None):
    """Bir nechta qator (masalan: faol / yangi qurilma / yangi hisob) — chiziqlar, gridlar, nuqtalar title bilan."""
    if not rows:
        return ""
    px, py = 30, 12; iw, ih = w - px - 10, h - py - 28; n = len(rows)
    mx = max([max(r[k] for k in keys) for r in rows] + [4])
    X = lambda i: px + i * iw / max(n - 1, 1); Y = lambda v: py + ih - v * ih / mx
    out = [f'<line x1="{px}" x2="{w - 10}" y1="{Y(mx * k / 4):.1f}" y2="{Y(mx * k / 4):.1f}" class="g"/>'
           f'<text x="{px - 5}" y="{Y(mx * k / 4) + 4:.1f}" class="t" text-anchor="end">{round(mx * k / 4)}</text>' for k in range(5)]
    for j, k in enumerate(keys):
        pts = [(X(i), Y(r[k])) for i, r in enumerate(rows)]
        path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        if j == 0:
            out.append(f'<path d="{path} L{pts[-1][0]:.1f},{py + ih} L{pts[0][0]:.1f},{py + ih} Z" class="a"/>')
        out.append(f'<path d="{path}" class="l s{j}"/>')
        if n <= 31:
            out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" class="d s{j}"><title>{escape(r["d"])} · {escape((names or {}).get(k, k))}: {r[k]}</title></circle>'
                    for (x, y), r in zip(pts, rows)]
    step = max(1, n // 7)
    out += [f'<text x="{X(i):.1f}" y="{h - 8}" class="t" text-anchor="middle">{escape(rows[i]["d"])}</text>' for i in range(0, n, step)]
    return f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" aria-label="Kunlik dinamika">{"".join(out)}</svg>'


def svg_spark(vals, w=120, h=30):
    if not vals or max(vals) == 0:
        return ""
    mx = max(vals); n = len(vals)
    pts = " ".join(f"{i * w / max(n - 1, 1):.1f},{h - 2 - v * (h - 4) / mx:.1f}" for i, v in enumerate(vals))
    return f'<svg viewBox="0 0 {w} {h}" class="spark" aria-hidden="true"><polyline points="{pts}"/></svg>'


def svg_hbars(rows, names=None, w=340, pct=False):
    rows = rows[:8]
    if not rows:
        return '<p class="muted small">Hali maʼlumot yoʻq</p>'
    mx = max([r["n"] for r in rows] + [1]); tot = sum(r["n"] for r in rows) or 1; rh = 26; lw = 96; h = rh * len(rows) + 4
    out = []
    for i, r in enumerate(rows):
        k = (names or {}).get(r["k"], r["k"]) or "—"; y = i * rh + 2; bw = max(2, (w - lw - 56) * r["n"] / mx)
        lab = f'{r["n"]} · {round(r["n"] * 100 / tot)}%'
        out.append(f'<text x="{lw - 6}" y="{y + 17}" class="t" text-anchor="end">{escape(str(k))[:14]}</text>'
                   f'<rect x="{lw}" y="{y + 4}" width="{bw:.1f}" height="{rh - 10}" rx="5" class="b"><title>{escape(str(k))}: {lab}</title></rect>'
                   f'<text x="{lw + bw + 6:.1f}" y="{y + 17}" class="t">{lab}</text>')
    return f'<svg viewBox="0 0 {w} {h}" class="chart bars" role="img" aria-label="Taqsimot">{"".join(out)}</svg>'
