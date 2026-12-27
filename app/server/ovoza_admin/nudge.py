"""11.14.1 · Kundalik eslatma — faqat oʻsha kuni sinov ilovasini ochmagan testerlarga.

Google talabi: har ilovada 12 tester 14 kun UZLUKSIZ. Zanjir bir kun uzilsa hisob qaytadan boshlanadi,
shuning uchun kechqurun (standart 20:00, Toshkent) hali faollik belgisi kelmagan testerlarga bitta qisqa
xabar ketadi. Hammaga emas — bugun ochganlar bezovta qilinmaydi.

27.12.2026 dan: eslatma FAQAT yopiq sinovdagi oila ilovalariga (Reader, English, Diary) qaratilgan.
uz.ovoza 23.12 dan Production'da — uning kundalik zanjiri endi kerak emas, shuning uchun faqat Ovoza
ochilgani (yoki ochilmagani) eslatmaga sabab boʻlmaydi.

Sozlama: config.tg → {"nudge": {"on": 1, "hour": 20, "min": 0, "last": "YYYY-MM-DD"}}.
Qoʻlda sinash: botda «/nudge» (admin) — kimga ketishini koʻrsatadi, yubormaydi.
"""
import datetime as _dt
import json

from . import closedtest as CT
from .app import db

HOUR, MIN, STOP_HOUR = 20, 0, 22  # 20:00 dan 22:00 gacha yetkaziladi (server qayta ishga tushsa ham)
NONE_EVERY = 3  # hali hech narsa oʻrnatmaganlarga — necha kunda bir marta

TXT = {
    "uz": {
        "miss": "⏰ <b>Sinov ilovasi bugun ochilmadi</b>\n\nYopiq sinovda zanjir bir kun uzilsa, Googleʼning 14 kunlik hisobi qaytadan boshlanadi.\n\nIltimos, bugun ochib 10–15 soniya ishlatib koʻring — shu kifoya.",
        "open": "\n\nBugun ochilmagan: <b>{apps}</b>",
        "none": "📲 <b>Sinov ilovalari hali oʻrnatilmagan</b>\n\nSiz tester roʻyxatidasiz. Ovozaning oʻzi endi Google Playʼda hamma uchun ochiq — sinov faqat uchta yangi ilovaga tegishli.\n\nQuyidagi tugmalardan oʻrnating va kuniga bir marta oching.",
        "left": "\n\nHali oʻrnatilmagan: {apps}",
        "btn": "📲 Ochish",
    },
    "ru": {
        "miss": "⏰ <b>Тестовое приложение сегодня не открывали</b>\n\nВ закрытом тестировании перерыв даже на один день обнуляет 14-дневный отсчёт Google.\n\nПожалуйста, откройте его сегодня и поработайте 10–15 секунд — этого достаточно.",
        "open": "\n\nСегодня не открыты: <b>{apps}</b>",
        "none": "📲 <b>Тестовые приложения ещё не установлены</b>\n\nВы в списке тестировщиков. Сама Ovoza теперь открыта для всех в Google Play — тестирование касается только трёх новых приложений.\n\nУстановите их по кнопкам ниже и открывайте раз в день.",
        "left": "\n\nЕщё не установлены: {apps}",
        "btn": "📲 Открыть",
    },
    "en": {
        "miss": "⏰ <b>A test app wasn't opened today</b>\n\nIn closed testing, a single missed day resets Google's 14-day count.\n\nPlease open it today and use it for 10–15 seconds — that's enough.",
        "open": "\n\nNot opened today: <b>{apps}</b>",
        "none": "📲 <b>Test apps not installed yet</b>\n\nYou're on the tester list. Ovoza itself is now open to everyone on Google Play — testing applies only to the three new apps.\n\nInstall them with the buttons below and open them once a day.",
        "left": "\n\nNot installed yet: {apps}",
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
    """{(dev, ilova id)} — bugun faollik belgisi kelgan qurilma/ilova juftlari."""
    with db() as c:
        return {(r["dev"], (r["app"] or "ovoza"))
                for r in c.execute("SELECT DISTINCT dev, COALESCE(app,'') app FROM daily WHERE day=?", (day,))}


def split(devs, dev_app, opened):
    """(miss, left) — oila ilovalari id lari: oʻrnatilgan-bugun ochilmagan va umuman oʻrnatilmagan.

    devs — testerning qurilmalari; dev_app — {dev: ilova}; opened — bugun ochilgan ilovalar toʻplami.
    Sof funksiya (qa/t127_nudge.py sinaydi)."""
    have = {dev_app.get(d, "ovoza") for d in devs if d in dev_app}
    return ([a for a in CT.FAMILY if a in have and a not in opened],
            [a for a in CT.FAMILY if a not in have])


def pending(today=None):
    """Bugun sinov ilovasida faollik belgisi kelmagan testerlar:
    [{chat, lang, email, miss, apps, installed}].

    miss — oʻrnatilgan, lekin bugun ochilmagan oila ilovalari nomlari;
    apps — hali umuman oʻrnatilmagan oila ilovalari nomlari.
    uz.ovoza hisobga olinmaydi: u Production'da, kundalik zanjir talab qilmaydi."""
    from .tgbot import tester_chats
    day = (today or _dt.date.today()).isoformat()
    acc, dev_app, act = _acc_devs(), _dev_app(), _active_today(day)
    out = []
    for r in tester_chats():
        em = (r["email"] or "").strip().lower()
        devs = acc.get(em, [])
        miss, left = split(devs, dev_app, {a for (d, a) in act if d in devs})
        if not miss and not left:
            continue  # uchalasini ham bugun ochgan — tinch qoʻyamiz
        out.append({"chat": r["chat"], "lang": (r["lang"] or "uz"), "email": em,
                    "miss": [CT.NAME[a] for a in miss], "apps": [CT.NAME[a] for a in left],
                    "installed": bool(miss)})
    return out


def _msg(row):
    t = TXT.get(row["lang"]) or TXT["uz"]
    if row["installed"]:
        s = t["miss"] + t["open"].format(apps=", ".join(row["miss"]))
    else:
        s = t["none"]
    if row["apps"]:
        s += t["left"].format(apps=", ".join(row["apps"]))
    return s


def due_none(d, today):
    """Hali birorta sinov ilovasini oʻrnatmaganlarga bugun eslatma yuborilsinmi?

    Oʻrnatganga kundalik zanjir muhim — unga har kuni yoziladi. Oʻrnatmaganga esa
    bir xil «oʻrnating» xabarini har kuni yuborish bezovta qilish va bloklashga olib
    keladi, shuning uchun u `none_every` kunda bir marta (standart 3) ketadi.
    Sof funksiya (qa/t127_nudge.py sinaydi)."""
    every = int(d.get("none_every", NONE_EVERY) or 0)
    if every <= 1:
        return True
    last = d.get("last_none")
    if not last:
        return True
    try:
        prev = _dt.date.fromisoformat(str(last))
    except ValueError:
        return True
    return (today - prev).days >= every


def _kb(row):
    """Oʻrnatganlarga doʻkon havolasi (ochish uchun), oʻrnatmaganlarga opt-in havolasi."""
    b = []
    r1 = [{"text": CT.ICON[a] + " " + CT.NAME[a].replace("Ovoza ", ""), "url": CT.store_url(a)}
          for a in CT.FAMILY if CT.NAME[a] in (row["miss"] or [])]
    r2 = [{"text": CT.ICON[a] + " " + CT.NAME[a].replace("Ovoza ", ""), "url": CT.optin_url(a)}
          for a in CT.FAMILY if CT.NAME[a] in (row["apps"] or [])]
    if r1:
        b.append(r1[:3])
    if r2:
        b.append(r2[:3])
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
    none_day = due_none(d, now.date())  # hali oʻrnatmaganlarga bugun yuboriladimi
    send = [r for r in rows if r["installed"] or none_day]
    sent = 0
    for r in send:
        x = T.call("sendMessage", chat_id=r["chat"], text=_msg(r), parse_mode="HTML",
                   reply_markup=_kb(r), link_preview_options={"is_disabled": True})
        if x.get("ok"):
            sent += 1
    if none_day and any(not r["installed"] for r in send):
        set_cfg(last_none=today)
    from .app import audit
    audit("telegram", "kechki eslatma (sinov ilovalari): %s/%s%s" % (
        sent, len(send), "" if none_day else " (oʻrnatmaganlar bugun oʻtkazildi)"))
    return sent
