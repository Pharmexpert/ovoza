"""11.14.1 · Kundalik eslatma — faqat oʻsha kuni ilovani ochmagan testerlarga.

Google talabi: har ilovada 12 tester 14 kun UZLUKSIZ. Zanjir bir kun uzilsa hisob qaytadan boshlanadi,
shuning uchun kechqurun (standart 20:00, Toshkent) hali faollik belgisi kelmagan testerlarga bitta qisqa
xabar ketadi. Hammaga emas — bugun ochganlar bezovta qilinmaydi.

Sozlama: config.tg → {"nudge": {"on": 1, "hour": 20, "min": 0, "last": "YYYY-MM-DD"}}.
Qoʻlda sinash: botda «/nudge» (admin) — kimga ketishini koʻrsatadi, yubormaydi.
"""
import datetime as _dt
import json

from . import closedtest as CT
from .app import db

HOUR, MIN, STOP_HOUR = 20, 0, 22  # 20:00 dan 22:00 gacha yetkaziladi (server qayta ishga tushsa ham)

TXT = {
    "uz": {
        "miss": "⏰ <b>Bugun Ovoza ochilmadi</b>\n\nYopiq sinovda zanjir bir kun uzilsa, Googleʼning 14 kunlik hisobi qaytadan boshlanadi.\n\nIltimos, bugun ilovani oching va 10–15 soniya diktovka qilib koʻring — shu kifoya.",
        "none": "📲 <b>Ilova hali oʻrnatilmagan</b>\n\nSiz tester roʻyxatidasiz, lekin ilova hali ochilmagan. Quyidagi tugmadan oʻrnating va kuniga bir marta oching.",
        "left": "\n\nHali ochilmagan ilovalar: {apps}",
        "btn": "📲 Ochish",
    },
    "ru": {
        "miss": "⏰ <b>Сегодня Ovoza не открывали</b>\n\nВ закрытом тестировании перерыв даже на один день обнуляет 14-дневный отсчёт Google.\n\nПожалуйста, откройте приложение сегодня и продиктуйте 10–15 секунд — этого достаточно.",
        "none": "📲 <b>Приложение ещё не установлено</b>\n\nВы в списке тестировщиков, но приложение ещё не открывали. Установите по кнопке ниже и открывайте раз в день.",
        "left": "\n\nЕщё не открыты: {apps}",
        "btn": "📲 Открыть",
    },
    "en": {
        "miss": "⏰ <b>Ovoza wasn't opened today</b>\n\nIn closed testing, a single missed day resets Google's 14-day count.\n\nPlease open the app today and dictate for 10–15 seconds — that's enough.",
        "none": "📲 <b>App not installed yet</b>\n\nYou're on the tester list but haven't opened the app yet. Install it below and open it once a day.",
        "left": "\n\nNot opened yet: {apps}",
        "btn": "📲 Open",
    },
}


def cfg():
    from .tgbot import tg_cfg
    return tg_cfg().get("nudge") or {}


def set_cfg(**kw):
    from .tgbot import set_tg_cfg, tg_cfg
    c = tg_cfg(); d = c.get("nudge") or {}; d.update(kw); c["nudge"] = d; set_tg_cfg(c); return d


def _acc_devs():
    """{email(kichik): [dev, …]} — accounts.devs JSON."""
    out = {}
    with db() as c:
        for r in c.execute("SELECT email, COALESCE(devs,'[]') d FROM accounts"):
            try:
                out[(r["email"] or "").strip().lower()] = [str(x) for x in json.loads(r["d"] or "[]")]
            except Exception:
                out[(r["email"] or "").strip().lower()] = []
    return out


def _dev_app():
    """{dev: ilova id} — pings.app ('' = uz.ovoza)."""
    with db() as c:
        return {r["dev"]: (r["app"] or "ovoza") for r in c.execute("SELECT dev, COALESCE(app,'') app FROM pings")}


def _active_today(day):
    with db() as c:
        return {r["dev"] for r in c.execute("SELECT DISTINCT dev FROM daily WHERE day=?", (day,))}


def pending(today=None):
    """Bugun faollik belgisi kelmagan testerlar: [{chat, lang, email, apps, installed}].

    apps — hali birorta qurilmasi ochmagan oila ilovalari (reader/english/diary) nomlari."""
    from .tgbot import tester_chats
    day = (today or _dt.date.today()).isoformat()
    acc, dev_app, act = _acc_devs(), _dev_app(), _active_today(day)
    out = []
    for r in tester_chats():
        em = (r["email"] or "").strip().lower()
        devs = acc.get(em, [])
        if any(d in act for d in devs):
            continue  # bugun ochgan — tinch qoʻyamiz
        have = {dev_app.get(d, "ovoza") for d in devs if d in dev_app}
        left = [CT.NAME[a] for a in CT.FAMILY if a not in have]
        out.append({"chat": r["chat"], "lang": (r["lang"] or "uz"), "email": em,
                    "apps": left, "installed": bool(devs)})
    return out


def _msg(row):
    t = TXT.get(row["lang"]) or TXT["uz"]
    s = t["miss"] if row["installed"] else t["none"]
    if row["apps"]:
        s += t["left"].format(apps=", ".join(row["apps"]))
    return s


def _kb(row):
    t = TXT.get(row["lang"]) or TXT["uz"]
    b = [[{"text": "%s Ovoza" % t["btn"], "url": CT.store_url("ovoza")}]]
    row2 = [{"text": CT.ICON[a] + " " + CT.NAME[a].replace("Ovoza ", ""), "url": CT.optin_url(a)}
            for a in CT.FAMILY if CT.NAME[a] in (row["apps"] or [])]
    if row2:
        b.append(row2[:3])
    return {"inline_keyboard": b}


def tick(T, now=None):
    """Belgilangan soatda bir marta yuboradi. Yuborilgan xabarlar sonini qaytaradi."""
    d = cfg()
    if not d.get("on"):
        return 0
    now = now or T._tz_now()
    today = now.date().isoformat()
    if d.get("last") == today:
        return 0
    h, m = int(d.get("hour", HOUR)), int(d.get("min", MIN))
    if (now.hour, now.minute) < (h, m) or now.hour >= int(d.get("stop", STOP_HOUR)):
        return 0
    set_cfg(last=today)  # avval belgilaymiz — ikki marta ketmasin
    rows = pending(now.date())
    sent = 0
    for r in rows:
        x = T.call("sendMessage", chat_id=r["chat"], text=_msg(r), parse_mode="HTML",
                   reply_markup=_kb(r), link_preview_options={"is_disabled": True})
        if x.get("ok"):
            sent += 1
    from .app import audit
    audit("telegram", "kundalik eslatma (ochmaganlar): %s/%s" % (sent, len(rows)))
    return sent
