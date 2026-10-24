"""10.1.6 · Testerlar markazi (bosh admin kabineti): har bir tester boʻyicha yagona koʻrinish —
Google Play roʻyxatida bormi, botda roʻyxatdan oʻtganmi (FISh, tasdiq), ilovada hisob bilan kirganmi, qaysi versiya, oxirgi faollik;
yopiq test talabi (12 tester × 14 kun) boʻyicha holat va tezkor amallar."""
import csv, io, json, time

from fastapi import Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from .app import admin, app, audit, check_csrf, db, is_super, page

PLAY_TESTERS = "https://play.google.com/console/u/0/developers/6949011632100771675/app/4973830915821079144/tracks/4699023930897162136?tab=testers"


def tester_rows():
    """Barcha manbalarni birlashtiradi (har safar bazadan — real vaqt): Play roʻyxati, bot foydalanuvchilari (emailsiz ham), ilova hisoblari."""
    from . import tgbot
    from .ops import test_state
    t = time.time()
    play = tgbot.testers()
    with db() as c:
        botall = [dict(r) for r in c.execute("SELECT chat, name, fio, uname, email, reg, appr, src, rate, n, lang, first, last FROM tg_users WHERE admin=0")]
        acc = {r["email"].lower(): dict(r) for r in c.execute("SELECT email, via, devs, last, created FROM accounts")}
        pings = {r["dev"]: dict(r) for r in c.execute("SELECT dev, ver, ch, last FROM pings")}
        days = {r["dev"]: r["n"] for r in c.execute("SELECT dev, COUNT(*) n FROM daily GROUP BY dev")}
        tick = {r["e"]: r["n"] for r in c.execute("SELECT lower(email) e, COUNT(*) n FROM tickets WHERE email<>'' GROUP BY lower(email)")}
    bot = {}
    for b in botall:
        bot[(b["email"] or "").lower() or f"tg:{b['chat']}"] = b
    rows = []
    for e in sorted(play | set(bot) | set(acc), key=lambda k: (k.startswith("tg:"), k)):
        b = bot.get(e); a = acc.get(e) if not e.startswith("tg:") else None
        devs = json.loads(a["devs"] or "[]") if a else []
        pv = [pings[d] for d in devs if d in pings]
        last = max([a["last"] or 0 for _ in [0] if a] + [p["last"] or 0 for p in pv] + [0])
        ver = max((p["ver"] or "" for p in pv), default="")
        if a and last > t - 86400:
            step = 4
        elif a:
            step = 3
        elif b and b["appr"]:
            step = 2
        elif b and (b["reg"] or "") == "done" and not b["email"]:
            step = -2
        elif b and (b["reg"] or "") not in ("done",):
            step = -3
        elif b:
            step = 1
        elif e in play:
            step = 0
        else:
            step = -1
        rows.append({"email": e, "noemail": e.startswith("tg:"), "play": e in play, "bot": b, "acc": a, "ver": ver, "last": last,
                     "days": sum(days.get(d, 0) for d in devs), "ndev": len(devs), "tickets": tick.get(e, 0), "act24": last > t - 86400,
                     "step": step, "src": (b or {}).get("src") or ""})
    ts = test_state()
    kpi = {"play": len(play), "bot": len(botall), "botreg": sum(1 for b in botall if (b["reg"] or "") == "done"),
           "appr": sum(1 for b in botall if b["appr"]),
           "acc": sum(1 for r in rows if r["acc"] and r["play"]), "act24": sum(1 for r in rows if r["act24"] and r["play"]),
           "pending": sum(1 for b in botall if not b["appr"] and (b["reg"] or "") == "done" and b["email"]),
           "noemail": sum(1 for r in rows if r["step"] in (-2, -3))}
    # manbalar boʻyicha voronka (Tehnikum, email, tg, ilova…): botni ochgan → roʻyxatdan oʻtgan → Gmail → tasdiqlangan → ilovada hisob → 24 soatda faol
    src = {}
    for r in rows:
        if not r["bot"]:
            continue
        k = r["src"] or "—"
        d = src.setdefault(k, {"start": 0, "reg": 0, "email": 0, "appr": 0, "acc": 0, "act": 0})
        d["start"] += 1; b = r["bot"]
        d["reg"] += (b["reg"] or "") == "done"; d["email"] += bool(b["email"]); d["appr"] += bool(b["appr"])
        d["acc"] += bool(r["acc"]); d["act"] += r["act24"]
    kpi["src"] = dict(sorted(src.items(), key=lambda kv: -kv[1]["start"]))
    kpi["at"] = int(t)
    return rows, kpi, ts


STEPS = {-3: ("Botni ochgan · roʻyxatdan oʻtmagan", "warn"), -2: ("Botda · Gmail kiritmagan", "warn"), -1: ("Play roʻyxatida yoʻq", "warn"),
         0: ("Faqat Play roʻyxatida", ""), 1: ("Botda · tasdiq kutmoqda", "warn"),
         2: ("Tasdiqlangan · ilovaga kirmagan", ""), 3: ("Ilovada hisob bor", "ok"), 4: ("Bugun faol", "ok")}
SRCN = {"tehnikum": "🎓 Tehnikum", "email": "📧 Email xat", "tg": "✈️ Telegram post", "app": "📱 Ilova", "site": "🌐 Sayt", "—": "Toʻgʻridan-toʻgʻri"}


@app.get("/testers", response_class=HTMLResponse)
def testers_page(req: Request, f: str = ""):
    admin(req)
    rows, kpi, ts = tester_rows()
    flt = {"noapp": lambda r: r["play"] and not r["acc"], "pending": lambda r: r["bot"] and not r["bot"]["appr"],
           "noplay": lambda r: not r["play"], "act": lambda r: r["act24"], "bot": lambda r: bool(r["bot"]),
           "noemail": lambda r: r["step"] in (-2, -3)}.get(f)
    if f.startswith("src:"):
        k = f[4:]; flt = lambda r: bool(r["bot"]) and (r["src"] or "—") == k
    view = [r for r in rows if flt(r)] if flt else rows
    return page(req, "testers.html", active="testers", rows=view, kpi=kpi, ts=ts, f=f, STEPS=STEPS, SRCN=SRCN, play_url=PLAY_TESTERS,
                msg=req.session.pop("tmsg", ""))


@app.post("/testers/add")
def testers_add(req: Request, emails: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    from . import tgbot
    import re
    em = [e.lower() for e in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", emails)]
    before = tgbot.testers(); tgbot.add_testers(em); new = [e for e in em if e not in before]
    with db() as c:
        chats = [r[0] for r in c.execute("SELECT chat FROM tg_users WHERE admin=0 AND reg='done' AND appr IS NULL AND lower(email) IN (%s)" % ",".join("?" * len(new)), new)] if new else []
    ok = sum(1 for ch in chats if tgbot.approve(ch, u))
    audit(u, f"testerlar roʻyxatiga qoʻshildi: {', '.join(new) or '—'} · botda tasdiqlandi {ok}")
    req.session["tmsg"] = f"Qoʻshildi: {len(new)} ta. Botdagi arizasi tasdiqlanib, xabar yuborildi: {ok}. Eslatma: shu manzillarni Play Console'dagi «Ovoza testers» roʻyxatiga ham qoʻshing."
    return RedirectResponse(req.url_for("testers_page"), 303)


@app.post("/testers/approve")
def testers_approve(req: Request, chat: int = Form(0), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    from . import tgbot
    with db() as c:
        chats = [chat] if chat else [r[0] for r in c.execute("SELECT chat FROM tg_users WHERE admin=0 AND reg='done' AND email IS NOT NULL AND appr IS NULL")]
    ok = sum(1 for ch in chats if tgbot.approve(ch, u))
    req.session["tmsg"] = f"Tasdiqlandi va botda xabar yuborildi: {ok}/{len(chats)}"
    return RedirectResponse(req.url_for("testers_page"), 303)


@app.get("/testers.csv")
def testers_csv(req: Request):
    u = admin(req)
    rows, _, _ = tester_rows()
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["email", "Play roʻyxati", "FISh", "Telegram", "bot tasdiq", "ilova hisobi", "versiya", "faol kunlar", "oxirgi faollik", "holat"])
    for r in rows:
        b = r["bot"] or {}
        w.writerow([r["email"], "ha" if r["play"] else "yoʻq", b.get("fio") or "", ("@" + b["uname"]) if b.get("uname") else "", "ha" if b.get("appr") else "",
                    (r["acc"] or {}).get("via", ""), r["ver"], r["days"], time.strftime("%Y-%m-%d %H:%M", time.localtime(r["last"])) if r["last"] else "", STEPS[r["step"]][0]])
    audit(u, "testerlar CSV eksporti")
    return Response("﻿" + out.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=ovoza-testers.csv"})


@app.get("/testers/state")
def testers_state(req: Request):
    """Jonli yangilanish uchun: oʻzgarish belgisi (bot/hisob/ping/tasdiq soni va oxirgi vaqt)."""
    admin(req)
    with db() as c:
        sig = c.execute("""SELECT (SELECT COUNT(*)||':'||COALESCE(MAX(last),0)||':'||COALESCE(SUM(appr IS NOT NULL),0)||':'||COALESCE(SUM(reg='done'),0) FROM tg_users)
                        ||'|'||(SELECT COUNT(*)||':'||COALESCE(MAX(last),0) FROM accounts)||'|'||(SELECT COALESCE(MAX(last),0) FROM pings)""").fetchone()[0]
    from . import tgbot
    return {"sig": sig + "|" + str(len(tgbot.testers()))}


@app.post("/testers/dm")
def testers_dm(req: Request, chat: int = Form(0), text: str = Form(""), token: str = Form("")):
    """Paneldan bot foydalanuvchisiga toʻgʻridan-toʻgʻri xabar."""
    u = admin(req); check_csrf(req, token)
    from . import tgbot
    ok = bool(chat and text.strip()) and tgbot.dm_user(chat, text.strip()[:3500], u)
    req.session["tmsg"] = "Xabar yuborildi ✅" if ok else "Xabar yetkazilmadi"
    return RedirectResponse(str(req.url_for("testers_page")) + "?f=bot", 303)
