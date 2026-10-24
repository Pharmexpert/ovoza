"""10.2.1 · Barqarorlik: Google Play Android Vitals (Play Developer Reporting API) — haftalik hisobot Telegram orqali.
Har dushanba 09:00 (Toshkent) bosh administratorga: oxirgi 7 kunlik ilova qulashi (crash) va «javob bermayapti» (ANR) ulushi,
Google «yomon xulq» chegaralari bilan solishtiruv, oʻtgan hafta bilan farq, shuningdek ilovadan kelgan xato hisobotlari soni.
Kalit: panelda yuklangan xizmat hisobi (play_sa.json). Play Console da shu hisobga «Ilova maʼlumotlarini koʻrish» ruxsati va
Google Cloud loyihasida «Google Play Developer Reporting API» yoqilgan boʻlishi kerak; boʻlmasa hisobotda aniq sabab chiqadi.
Qoʻlda: botda «/vitals» (admin)."""
import datetime as _dt, json, time

from .app import PACKAGE, audit, db, play_sa

API = "https://playdeveloperreporting.googleapis.com/v1beta1/apps/" + PACKAGE
BAD = {"userPerceivedCrashRate": 0.0109, "userPerceivedAnrRate": 0.0047}  # Google Play «yomon xulq» chegaralari


def _session():
    p = play_sa()
    if not p:
        raise RuntimeError("Play xizmat hisobi yuklanmagan (panel → Play xizmat hisobi)")
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    cred = service_account.Credentials.from_service_account_file(p, scopes=["https://www.googleapis.com/auth/playdeveloperreporting"])
    return AuthorizedSession(cred)


def _err(r):
    try:
        m = r.json().get("error", {}).get("message", "")[:200]
    except Exception:
        m = r.text[:200]
    hint = ""
    if r.status_code == 403 and "has not been used" in m or "disabled" in m:
        hint = " — Google Cloud Console da «Google Play Developer Reporting API» ni yoqing."
    elif r.status_code in (401, 403):
        hint = " — Play Console → Foydalanuvchilar va ruxsatlar: xizmat hisobiga «Ilova maʼlumotlarini koʻrish» ruxsatini bering."
    elif r.status_code == 404:
        hint = " — maʼlumot hali yoʻq (ilova yangi yoki foydalanuvchilar kam)."
    return f"HTTP {r.status_code}: {m}{hint}"


def _query(S, metric_set, metrics, days=14):
    r = S.get(f"{API}/{metric_set}", timeout=30)
    if r.status_code != 200:
        raise RuntimeError(_err(r))
    fr = next((f for f in r.json().get("freshnessInfo", {}).get("freshnesses", []) if f.get("aggregationPeriod") == "DAILY"), None)
    if not fr:
        raise RuntimeError("kunlik maʼlumot yoʻq")
    e = fr["latestEndTime"]; end = _dt.date(e["year"], e["month"], e["day"]); start = end - _dt.timedelta(days=days)
    d = lambda x: {"year": x.year, "month": x.month, "day": x.day, "timeZone": e.get("timeZone", {"id": "America/Los_Angeles"})}
    body = {"timelineSpec": {"aggregationPeriod": "DAILY", "startTime": d(start), "endTime": d(end)}, "metrics": metrics, "pageSize": 100}
    r = S.post(f"{API}/{metric_set}:query", json=body, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(_err(r))
    rows = []
    for row in r.json().get("rows", []):
        st = row.get("startTime", {}); day = _dt.date(st.get("year", 1970), st.get("month", 1), st.get("day", 1))
        vals = {m["metric"]: float((m.get("decimalValue") or {}).get("value") or 0) for m in row.get("metrics", [])}
        rows.append((day, vals))
    return sorted(rows), end


def _avg(rows, key, wkey="distinctUsers"):
    num = sum(v.get(key, 0) * max(1.0, v.get(wkey, 1)) for _, v in rows); den = sum(max(1.0, v.get(wkey, 1)) for _, v in rows)
    return num / den if den else 0.0


def report():
    """Hisobot matni (xato boʻlsa — sababi bilan)."""
    lines = ["📊 Ovoza — haftalik barqarorlik hisoboti (Android Vitals)"]
    try:
        S = _session()
        for ms, mk, label in (("crashRateMetricSet", "userPerceivedCrashRate", "Qulash (crash)"), ("anrRateMetricSet", "userPerceivedAnrRate", "Javob bermaslik (ANR)")):
            rows, end = _query(S, ms, [mk, mk.replace("userPerceived", "").replace("CrashRate", "crashRate").replace("AnrRate", "anrRate"), "distinctUsers"])
            cur = [r for r in rows if r[0] > end - _dt.timedelta(days=7)]; prev = [r for r in rows if r[0] <= end - _dt.timedelta(days=7)]
            a, b = _avg(cur, mk), _avg(prev, mk); users = int(sum(v.get("distinctUsers", 0) for _, v in cur))
            flag = "🔴" if a >= BAD[mk] else ("🟠" if a >= BAD[mk] / 2 else "🟢")
            delta = (f", oldingi hafta {b * 100:.2f} %" if prev else "")
            lines.append(f"{flag} {label}: {a * 100:.2f} % (chegara {BAD[mk] * 100:.2f} %){delta}; foydalanuvchi-kun: {users}")
        lines.append(f"Davr: {end - _dt.timedelta(days=6)} … {end}")
    except Exception as e:
        lines.append("⚠️ Play maʼlumotini olib boʻlmadi: " + str(e)[:300])
    try:
        since = int(time.time()) - 7 * 86400
        with db() as c:
            nb = c.execute("SELECT COUNT(*) FROM tickets WHERE cat='bug' AND at>=?", (since,)).fetchone()[0]
            nf = c.execute("SELECT COUNT(*) FROM stt_fix WHERE at>=?", (since,)).fetchone()[0] if c.execute("SELECT name FROM sqlite_master WHERE name='stt_fix'").fetchone() else 0
        lines.append(f"Ilovadan xato hisobotlari (7 kun): {nb}; diktovka tuzatishlari: {nf}")
    except Exception:
        pass
    lines.append("Batafsil: https://play.google.com/console → Ovoza → Android vitals")
    return "\n".join(lines)


def tick(T, now=None):
    """Har daqiqada chaqiriladi; dushanba 09:00 dan keyin, haftada bir marta yuboradi."""
    now = now or T._tz_now()
    if now.weekday() != 0 or now.hour < 9:
        return False
    cfg = T.tg_cfg(); wk = now.strftime("%G-W%V")
    if cfg.get("vitals_last") == wk:
        return False
    cfg["vitals_last"] = wk; T.set_tg_cfg(cfg)
    txt = report()
    for a in T.admins():
        T.call("sendMessage", chat_id=a, text=txt, disable_web_page_preview=True)
    audit("vitals", "haftalik hisobot yuborildi " + wk)
    return True
