"""11.14 · Yopiq test kuzatuvi — 4 ilova (Ovoza, Reader, English, Diary) boʻyicha. FastAPI siz (sof funksiyalar) — qa/t126_testers.py sinaydi.

Google Play talabi: har ilovada kamida 12 tester 14 kun uzluksiz (opt-in) — shundan keyin Production'ga ariza beriladi.
Bizdagi oʻlchov: tester (Play roʻyxatidagi yoki botda tasdiqlangan Gmail) ilovaga shu Gmail hisobi bilan kirgan va oʻsha kuni ilova
faollik belgisini (/api/ping) yuborgan. Qurilma ID (dev) har oʻrnatishda alohida (Pro.device — UUID), shuning uchun dev → ilova
bogʻlanishi oʻzgarmaydi: eski mijoz (app maydonisiz) yangilangach, uning oldingi kunlari ham toʻgʻri ilovaga yoziladi.
Maydoni yoʻq va hali yangilanmagan qurilmalar uz.ovoza hisoblanadi."""
import datetime as _dt
import html as _html
import re

# (id, paket, nom, belgi) — products/<id>.json dagi id va package bilan bir xil
APPS = (("ovoza", "uz.ovoza", "Ovoza", "🎙"), ("reader", "uz.ovoza.reader", "Ovoza Reader", "📖"),
        ("english", "uz.ovoza.english", "Ovoza English", "🇬🇧"), ("diary", "uz.ovoza.diary", "Ovoza Diary", "📔"))
APP_IDS = tuple(a[0] for a in APPS)
PKG = {a[0]: a[1] for a in APPS}
NAME = {a[0]: a[2] for a in APPS}
ICON = {a[0]: a[3] for a in APPS}
FAMILY = ("reader", "english", "diary")
NEED, WINDOW = 12, 14
# Yopiq test (Alpha) boshlangan sana; panel sozlamasi ct_start / ops_test_start ustun
START = {"ovoza": "2026-10-18", "reader": "2026-11-13", "english": "2026-11-13", "diary": "2026-11-13"}
PROD = {"ovoza": True}  # uz.ovoza allaqachon Production'da; qolganlari — yopiq testda
BOT_SITE = "https://t.me/Ovoza1_bot?start=site"
_SRC_RE = re.compile(r"^[a-z0-9-]{1,24}$")


def optin_url(app):
    return "https://play.google.com/apps/testing/" + PKG.get(app, "uz.ovoza")


def store_url(app):
    return "https://play.google.com/store/apps/details?id=" + PKG.get(app, "uz.ovoza")


# Gmail nuqtalarni va «+belgi» qoʻshimchasini eʼtiborga olmaydi:
# a.b@gmail.com, ab@gmail.com va ab+test@gmail.com — bitta hisob.
# Shuning uchun testerlar roʻyxati bilan solishtirishda shu shakl ishlatiladi.
# Nega kerak: tester botga «akmal.zaynidinov@gmail.com» deb yozadi, ilovaga
# esa Google orqali «akmalzaynidinov@gmail.com» boʻlib kiradi — oddiy
# .lower() bilan bu ikkisi mos kelmaydi va tester jim ravishda sanalmay
# qoladi (30.12.2026 da aniqlangan).
_GMAIL = ("gmail.com", "googlemail.com")


def canon_email(e):
    """Solishtirish uchun kanonik shakl. Saqlangan qiymat oʻzgarmaydi."""
    s = str(e or "").strip().lower()
    if "@" not in s:
        return s
    loc, _, dom = s.rpartition("@")
    if dom in _GMAIL:
        loc = loc.split("+", 1)[0].replace(".", "")
        dom = "gmail.com"
    return loc + "@" + dom


def norm_app(v):
    """Mijoz yuborgan ilova belgisi → id (ovoza|reader|english|diary) yoki '' (nomaʼlum / yoʻq)."""
    s = str(v or "").strip().lower()[:40]
    if s in APP_IDS:
        return s
    if s.endswith(".test"):
        s = s[:-5]
    for a, p in PKG.items():
        if s == p:
            return a
    return ""


def parse_src(src):
    """Bot manbasi «<manba>_<ilova>» → (manba, ilova). Masalan instagram_reader → ('instagram', 'reader');
    tehnikum → ('tehnikum', ''); notoʻgʻri yoki boʻsh → ('', '')."""
    s = str(src or "").strip().lower()[:24]
    if not s or not re.match(r"^[a-z0-9_-]+$", s):
        return "", ""
    if "_" in s:
        base, _, suf = s.rpartition("_")
        if suf in APP_IDS and base and _SRC_RE.match(base):
            return base, suf
    return s, ""


def src_label(src, names):
    base, app = parse_src(src)
    k = base or "—"
    return names.get(k, k) + (" · " + NAME[app].replace("Ovoza ", "") if app else "")


def tester_apps(devs, dev_app):
    """Hisobga bogʻlangan qurilmalar → foydalanayotgan ilovalar (APPS tartibida). Pingi yoʻq qurilma hisobga olinmaydi."""
    have = {dev_app[d] or "ovoza" for d in devs or [] if d in dev_app}
    return [a for a in APP_IDS if a in have]


def _d(s):
    return _dt.date(*map(int, s.split("-")))


def progress(testers, acc_devs, dev_app, daily, today, need=NEED, window=WINDOW, starts=None, prod=None):
    """Har ilova boʻyicha yopiq test holati.
    testers  — testerlar Gmail'lari (kichik harf); acc_devs — {email: [dev, …]} (accounts.devs);
    dev_app  — {dev: ilova id yoki ''} (pings.app); daily — [(YYYY-MM-DD, dev, app), …] (daily); today — datetime.date (UTC)."""
    starts = dict(START, **(starts or {})); prod = dict(PROD, **(prod or {}))
    tset = {canon_email(e) for e in testers}
    owner = {}  # dev → tester email (kanonik shakl)
    for e, devs in acc_devs.items():
        ce = canon_email(e)
        if ce in tset:
            for d in devs or []:
                owner[d] = ce
    users = {a: set() for a in APP_IDS}
    for d, e in owner.items():
        if d in dev_app:
            users[dev_app[d] or "ovoza"].add(e)
    # TASHXIS (30.12.2026). Avval sahifada faqat «0/12» turardi va NEGA 0
    # ekani koʻrinmasdi — shu sababli muammo kunlab aniqlanmay qoldi.
    # Endi hisobga olinmagan qurilmalar sanab boriladi va sababi ajratiladi:
    #   kirilmagan — qurilma hech qaysi hisobga ulanmagan (ilovada kirilmagan)
    #   begona     — hisobga ulangan, lekin egasi testerlar roʻyxatida yoʻq
    dev2acc = {}
    for e, devs in acc_devs.items():
        for d in devs or []:
            dev2acc.setdefault(d, canon_email(e))
    nomos = {a: {"kirilmagan": set(), "begona": set()} for a in APP_IDS}
    days = [(today - _dt.timedelta(days=window - 1 - i)).isoformat() for i in range(window)]
    idx = {d: i for i, d in enumerate(days)}
    act = {a: [set() for _ in days] for a in APP_IDS}
    for day, dev, app in daily:
        i = idx.get(day); e = owner.get(dev)
        if i is None:
            continue
        if not e:
            a = dev_app.get(dev) or norm_app(app) or "ovoza"
            if a in nomos:
                nomos[a]["begona" if dev in dev2acc else "kirilmagan"].add(dev)
            continue
        a = dev_app.get(dev) or norm_app(app) or "ovoza"
        act[a][i].add(e)
        users[a].add(e)
    out = []
    for a, pkg, name, icon in APPS:
        cnt = [len(x) for x in act[a]]
        ok = [n >= need for n in cnt]
        # uzluksiz seriya: bugun (agar bugun ≥ need) yoki kechadan orqaga — bugun hali tugamagan
        j = window - 1 if ok[-1] else window - 2
        streak = 0
        while j >= 0 and ok[j]:
            streak += 1; j -= 1
        if streak:
            first = _d(days[j + 1])
        else:
            first = today
        earliest = (first + _dt.timedelta(days=window)).isoformat()
        try:
            st = _d(str(starts.get(a) or START[a]))
            since = max(0, (today - st).days)
        except Exception:
            st, since = None, 0
        out.append({"id": a, "pkg": pkg, "name": name, "icon": icon, "optin": optin_url(a), "store": store_url(a), "prod": bool(prod.get(a)),
                    "start": st.isoformat() if st else "", "since": since, "users": len(users[a]), "today": cnt[-1],
                    "days": [{"day": d, "d": d[5:], "n": n, "ok": o} for d, n, o in zip(days, cnt, ok)],
                    "ok_days": sum(ok), "streak": min(streak, window), "earliest": earliest, "ready": streak >= window,
                    "nomos_kirilmagan": len(nomos[a]["kirilmagan"]), "nomos_begona": len(nomos[a]["begona"]),
                    "nomos": len(nomos[a]["kirilmagan"]) + len(nomos[a]["begona"]),
                    "need": need, "window": window, "pct_t": min(100, round(len(users[a]) * 100 / max(need, 1))),
                    "pct_d": min(100, round(min(streak, window) * 100 / window))})
    return out


def bars_svg(p, w=280, h=64):
    """Soʻnggi 14 kun: kunlik faol testerlar ustunlari, 12 chizigʻi (server tomonda, tashqi kutubxonasiz)."""
    ds = p["days"]; n = len(ds) or 1; need = p["need"]
    top = max([need + 2] + [x["n"] for x in ds])
    bw = w / n; y = lambda v: h - 14 - (h - 18) * v / top
    parts = [f'<svg class="ctbar" viewBox="0 0 {w} {h}" width="100%" height="{h}" preserveAspectRatio="xMinYMid meet" role="img" aria-label="{_html.escape(p["name"])}: soʻnggi {n} kunda kunlik faol testerlar">']
    ly = y(need)
    parts.append(f'<line x1="0" x2="{w}" y1="{ly:.1f}" y2="{ly:.1f}" stroke="currentColor" stroke-opacity=".35" stroke-dasharray="3 3"/>')
    parts.append(f'<text x="{w - 2}" y="{ly - 3:.1f}" text-anchor="end" font-size="9" fill="currentColor" fill-opacity=".6">{need}</text>')
    for i, x in enumerate(ds):
        bh = max(1.5 if x["n"] else 0, (h - 18) * x["n"] / top)
        bx = i * bw + 1.5
        col = "#1f9d55" if x["ok"] else "#7aa7c7"
        parts.append(f'<rect x="{bx:.1f}" y="{h - 14 - bh:.1f}" width="{bw - 3:.1f}" height="{bh:.1f}" rx="2" fill="{col}"><title>{x["day"]}: {x["n"]}</title></rect>')
        if i % 2 == (n - 1) % 2:
            parts.append(f'<text x="{bx + (bw - 3) / 2:.1f}" y="{h - 3}" text-anchor="middle" font-size="8" fill="currentColor" fill-opacity=".6">{x["d"][3:]}</text>')
    parts.append("</svg>")
    return "".join(parts)


def public_stats(prog):
    """Ochiq sahifa uchun faqat sonlar (shaxsiy maʼlumotsiz)."""
    return [{"id": p["id"], "name": p["name"], "icon": p["icon"], "optin": p["optin"], "prod": p["prod"], "n": p["users"], "today": p["today"],
             "d": p["streak"], "need": p["need"], "window": p["window"], "pct": min(p["pct_t"], 100), "pct_d": p["pct_d"], "earliest": p["earliest"],
             "ready": p["ready"]} for p in prog]


# ---------------- ochiq sahifa /testlar ----------------
_TX = {
    "uz": {"title": "Ovoza — yopiq test holati", "h1": "Yopiq test holati", "lead": "Google Play har yangi ilovadan talab qiladi: kamida 12 tester 14 kun uzluksiz sinasin. Shundan keyin ilova hamma uchun ochiladi. Bizga qoʻshiling!",
           "tst": "tester", "day": "kun", "prod": "Google Play’da hamma uchun ochiq", "ready": "14 kun bajarildi — ariza berishga tayyor", "eta": "Eng erta ochilish sanasi",
           "join": "Qanday qoʻshilish mumkin", "s1h": "Botda roʻyxatdan oʻting", "s1p": "@Ovoza1_bot’ni oching va Play Market’ga ulangan Gmail’ingizni yozing.",
           "s2h": "Tasdiqni kuting", "s2p": "Gmail’ingizni Google Play testerlar roʻyxatiga qoʻshamiz va botda xabar beramiz (odatda 24 soat ichida).",
           "s3h": "Ilovalarni oʻrnating", "s3p": "Bot yuborgan havolalarni shu Gmail bilan oching → «Become a tester» → Google Play’dan oʻrnating va hisob bilan kiring.",
           "cta": "Botni ochish", "opt": "Test havolasi", "note": "Faqat umumiy sonlar koʻrsatiladi, shaxsiy maʼlumot yoʻq. Sahifa har daqiqada yangilanadi.",
           "upd": "Yangilangan", "home": "Bosh sahifa", "today": "bugun faol", "more": "Yana kerak testerlar"},
    "ru": {"title": "Ovoza — статус закрытого теста", "h1": "Статус закрытого теста", "lead": "Google Play требует от каждого нового приложения: не менее 12 тестировщиков 14 дней подряд. После этого приложение откроется для всех. Присоединяйтесь!",
           "tst": "тестировщ.", "day": "дн.", "prod": "Открыто для всех в Google Play", "ready": "14 дней выполнено — можно подавать заявку", "eta": "Самая ранняя дата открытия",
           "join": "Как присоединиться", "s1h": "Зарегистрируйтесь в боте", "s1p": "Откройте @Ovoza1_bot и напишите Gmail, привязанный к Play Маркету.",
           "s2h": "Дождитесь подтверждения", "s2p": "Мы добавим ваш Gmail в список тестировщиков Google Play и сообщим в боте (обычно в течение 24 часов).",
           "s3h": "Установите приложения", "s3p": "Откройте ссылки из бота под этим Gmail → «Стать тестировщиком» → установите из Google Play и войдите в аккаунт.",
           "cta": "Открыть бот", "opt": "Ссылка на тест", "note": "Показываются только общие числа, без личных данных. Страница обновляется каждую минуту.",
           "upd": "Обновлено", "home": "Главная", "today": "активны сегодня", "more": "Ещё нужно тестировщиков"},
    "en": {"title": "Ovoza — closed test status", "h1": "Closed test status", "lead": "Google Play requires every new app to have at least 12 testers for 14 days in a row. After that the app opens to everyone. Join us!",
           "tst": "testers", "day": "days", "prod": "Open to everyone on Google Play", "ready": "14 days done — ready to apply", "eta": "Earliest opening date",
           "join": "How to join", "s1h": "Register in the bot", "s1p": "Open @Ovoza1_bot and type the Gmail linked to your Play Store.",
           "s2h": "Wait for approval", "s2p": "We add your Gmail to the Google Play testers list and tell you in the bot (usually within 24 hours).",
           "s3h": "Install the apps", "s3p": "Open the links from the bot with that Gmail → “Become a tester” → install from Google Play and sign in.",
           "cta": "Open the bot", "opt": "Test link", "note": "Only totals are shown, no personal data. The page refreshes every minute.",
           "upd": "Updated", "home": "Home", "today": "active today", "more": "Testers still needed"},
}
_LOGO = '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#0B7A5F"/><g stroke="#fff" stroke-width="3.2" stroke-linecap="round"><line x1="43.0" y1="32.0" x2="55.0" y2="32.0"/><line x1="42.2" y1="36.2" x2="53.2" y2="40.8"/><line x1="39.8" y1="39.8" x2="48.3" y2="48.3"/><line x1="36.2" y1="42.2" x2="40.8" y2="53.2"/><line x1="32.0" y1="43.0" x2="32.0" y2="55.0"/><line x1="27.8" y1="42.2" x2="23.2" y2="53.2"/><line x1="24.2" y1="39.8" x2="15.7" y2="48.3"/><line x1="21.8" y1="36.2" x2="10.8" y2="40.8"/><line x1="21.0" y1="32.0" x2="9.0" y2="32.0"/><line x1="21.8" y1="27.8" x2="10.8" y2="23.2"/><line x1="24.2" y1="24.2" x2="15.7" y2="15.7"/><line x1="27.8" y1="21.8" x2="23.2" y2="10.8"/><line x1="32.0" y1="21.0" x2="32.0" y2="9.0"/><line x1="36.2" y1="21.8" x2="40.8" y2="10.8"/><line x1="39.8" y1="24.2" x2="48.3" y2="15.7"/><line x1="42.2" y1="27.8" x2="53.2" y2="23.2"/></g><circle cx="32" cy="32" r="6.5" fill="none" stroke="#FFC447" stroke-width="4.5"/></svg>'  # home.html logotipi
_CSS = """:root{--bg:#f7f8f6;--fg:#14211d;--muted:#55635e;--line:#dfe5e1;--card:#fff;--acc:#0B7A5F;--accbg:#e3f3ed;--onacc:#fff;--sun:#FFC447;--sunink:#3a2a00;--ok:#1f9d55}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f1513;--fg:#e8efec;--muted:#a3b2ac;--line:#24302c;--card:#151d1a;--acc:#5fd3b0;--accbg:#173029;--onacc:#06231b;--ok:#4ade80}}
:root[data-theme="dark"]{--bg:#0f1513;--fg:#e8efec;--muted:#a3b2ac;--line:#24302c;--card:#151d1a;--acc:#5fd3b0;--accbg:#173029;--onacc:#06231b;--ok:#4ade80}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--acc)}.wrap{max-width:960px;margin:0 auto;padding:0 16px}
header{position:sticky;top:0;z-index:10;background:var(--bg);border-bottom:1px solid var(--line)}header .wrap{display:flex;align-items:center;gap:10px;min-height:60px}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;font-size:1.15rem;color:var(--fg);text-decoration:none;margin-right:auto}.logo svg{width:34px;height:34px;border-radius:10px}
.lang{display:flex;gap:4px}.lang button{font:inherit;font-size:.82rem;background:none;border:1px solid var(--line);color:var(--fg);border-radius:999px;padding:4px 10px;cursor:pointer;min-height:32px}
.lang button[aria-pressed="true"]{background:var(--acc);border-color:var(--acc);color:var(--onacc)}
h1{font-size:clamp(1.7rem,4.5vw,2.5rem);line-height:1.1;margin:28px 0 10px;letter-spacing:-.02em}.lead{color:var(--muted);max-width:44em;margin:0 0 22px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px}
.card h2{font-size:1.05rem;margin:0 0 6px;display:flex;gap:8px;align-items:center}.num{font-size:1.5rem;font-weight:800}.num small{font-size:.85rem;font-weight:500;color:var(--muted)}
.bar{height:10px;border-radius:6px;background:var(--line);overflow:hidden;margin:8px 0 4px}.bar i{display:block;height:10px;border-radius:6px;background:var(--acc)}.bar.d i{background:var(--ok)}
.muted{color:var(--muted);font-size:.88rem}.pill{display:inline-block;background:var(--accbg);color:var(--acc);border-radius:999px;padding:2px 10px;font-size:.8rem;font-weight:700}
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:12px 0 0;padding:0;list-style:none}
.steps li{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 18px 18px 58px;position:relative}
.steps li:before{counter-increment:s;content:counter(s);position:absolute;left:18px;top:18px;width:28px;height:28px;border-radius:50%;background:var(--acc);color:var(--onacc);display:grid;place-items:center;font-weight:800}
.steps b{display:block}.btn{display:inline-flex;align-items:center;gap:8px;text-decoration:none;font-weight:700;border-radius:14px;padding:12px 20px;min-height:48px;background:var(--acc);color:var(--onacc);margin-top:18px}
footer{margin:36px 0 28px;color:var(--muted);font-size:.85rem}"""


def render_public(stats, at=None):
    """/testlar sahifasi (oʻzbekcha server tomonda; RU/EN — sahifadagi tugmalar, home.html kabi data-t va localStorage 'lang')."""
    import json as _json
    u = _TX["uz"]; e = _html.escape
    at = at or _dt.datetime.utcnow()
    cards = []
    for s in stats:
        if s["prod"]:
            st = f'<span class="pill" data-t="prod">{e(u["prod"])}</span>'
        elif s["ready"]:
            st = f'<span class="pill" data-t="ready">{e(u["ready"])}</span>'
        elif s["n"] < s["need"]:
            st = f'<div class="muted"><span data-t="more">{e(u["more"])}</span>: <b>{s["need"] - s["n"]}</b></div>'
        else:
            st = f'<div class="muted"><span data-t="eta">{e(u["eta"])}</span>: <b>{e(s["earliest"])}</b></div>'
        cards.append(f'<section class="card" data-app="{e(s["id"])}"><h2><span aria-hidden="true">{s["icon"]}</span>{e(s["name"])}</h2>'
                     f'<div class="num">{s["n"]}<small> / {s["need"]} <span data-t="tst">{e(u["tst"])}</span></small> · {s["d"]}<small> / {s["window"]} <span data-t="day">{e(u["day"])}</span></small></div>'
                     f'<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="{s["need"]}" aria-valuenow="{min(s["n"], s["need"])}"><i style="width:{s["pct"]}%"></i></div>'
                     f'<div class="bar d" role="progressbar" aria-valuemin="0" aria-valuemax="{s["window"]}" aria-valuenow="{s["d"]}"><i style="width:{s["pct_d"]}%"></i></div>'
                     f'<div class="muted">{s["today"]} <span data-t="today">{e(u["today"])}</span></div>{st}'
                     + ("" if s["prod"] else f'<div class="muted"><a href="{e(s["optin"])}" rel="noopener" data-t="opt">{e(u["opt"])}</a></div>') + '</section>')
    tr = {k: v for k, v in _TX.items() if k != "uz"}
    return ("<!doctype html><html lang=\"uz\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{e(u['title'])}</title><meta name=\"description\" content=\"{e(u['lead'])}\"><meta name=\"theme-color\" content=\"#0B7A5F\">"
            "<meta http-equiv=\"refresh\" content=\"300\">"
            f"<style>{_CSS}</style></head><body>"
            "<header><div class=\"wrap\"><a class=\"logo\" href=\"https://ovoza.cloud/\">" + _LOGO + "Ovoza</a>"
            "<div class=\"lang\" role=\"group\" aria-label=\"Til / Язык / Language\"><button data-l=\"uz\">UZ</button><button data-l=\"ru\">RU</button><button data-l=\"en\">EN</button></div></div></header>"
            f"<main class=\"wrap\"><h1 data-t=\"h1\">{e(u['h1'])}</h1><p class=\"lead\" data-t=\"lead\">{e(u['lead'])}</p>"
            f"<div class=\"grid\">{''.join(cards)}</div>"
            f"<h2 data-t=\"join\" style=\"margin-top:32px\">{e(u['join'])}</h2><ol class=\"steps\">"
            f"<li><b data-t=\"s1h\">{e(u['s1h'])}</b><span data-t=\"s1p\">{e(u['s1p'])}</span></li>"
            f"<li><b data-t=\"s2h\">{e(u['s2h'])}</b><span data-t=\"s2p\">{e(u['s2p'])}</span></li>"
            f"<li><b data-t=\"s3h\">{e(u['s3h'])}</b><span data-t=\"s3p\">{e(u['s3p'])}</span></li></ol>"
            f"<a class=\"btn\" href=\"{BOT_SITE}\" rel=\"noopener\">✈️ <span data-t=\"cta\">{e(u['cta'])}</span></a>"
            f"<footer><p data-t=\"note\">{e(u['note'])}</p><p><span data-t=\"upd\">{e(u['upd'])}</span>: {at.strftime('%Y-%m-%d %H:%M')} UTC · "
            f"<a href=\"https://ovoza.cloud/\" data-t=\"home\">{e(u['home'])}</a></p></footer></main>"
            "<script>(function(){var T=" + _json.dumps(tr, ensure_ascii=False).replace("</", "<\\/") + ";"
            "var UZ={title:document.title};document.querySelectorAll('[data-t]').forEach(function(e){UZ[e.dataset.t]=e.textContent});"
            "function set(l){var d=l==='uz'?UZ:T[l];if(!d)return;document.documentElement.lang=l;document.title=d.title||UZ.title;"
            "document.querySelectorAll('[data-t]').forEach(function(e){if(d[e.dataset.t])e.textContent=d[e.dataset.t]});"
            "document.querySelectorAll('.lang button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.l===l?'true':'false')});"
            "try{localStorage.setItem('lang',l)}catch(e){}}"
            "var q=(location.search.match(/[?&]lang=(uz|ru|en)/)||[])[1],s=null;try{s=localStorage.getItem('lang')}catch(e){}"
            "var nav=(navigator.language||'uz').slice(0,2);set(q||s||(nav==='ru'||nav==='en'?nav:'uz'));"
            "document.querySelectorAll('.lang button').forEach(function(b){b.onclick=function(){set(b.dataset.l)}});})();</script>"
            "</body></html>")


# ---------------- bot matnlari: yopiq test havolalari ----------------
_OPT = {
    "head": {"uz": "📲 Ovoza ilovalari oilasi — yopiq testga qoʻshilish havolalari (Play Market’dagi Gmail bilan oching → «Become a tester / Стать тестировщиком»):",
             "ru": "📲 Семейство приложений Ovoza — ссылки для входа в закрытый тест (откройте под Gmail из Play Маркета → «Стать тестировщиком»):",
             "en": "📲 The Ovoza app family — closed-test opt-in links (open with your Play Store Gmail → “Become a tester”):"},
    "wait": {"uz": "⏳ Havolalar faqat administrator Gmail’ingizni Google Play testerlar roʻyxatiga qoʻshgandan keyin ishlaydi — tasdiq haqida shu yerga xabar keladi. Ungacha «App not available» chiqishi tabiiy.",
             "ru": "⏳ Ссылки заработают только после того, как администратор добавит ваш Gmail в список тестировщиков Google Play — о подтверждении сообщим здесь. До этого «App not available» — это нормально.",
             "en": "⏳ The links work only after an admin adds your Gmail to the Google Play testers list — you will be told here once approved. Until then “App not available” is expected."},
    "go": {"uz": "✅ Gmail’ingiz roʻyxatda — havolalar ishlaydi. Har ilovani oʻrnatib, shu Google hisobi bilan kiring va 14 kun davomida har kuni bir marta oching 🙏",
           "ru": "✅ Ваш Gmail в списке — ссылки работают. Установите каждое приложение, войдите под этим аккаунтом Google и открывайте его раз в день 14 дней 🙏",
           "en": "✅ Your Gmail is on the list — the links work. Install each app, sign in with this Google account and open it once a day for 14 days 🙏"},
    "pick": {"uz": "⭐ siz kelgan havola", "ru": "⭐ по вашей ссылке", "en": "⭐ from your link"},
}
_DESC = {"ovoza": {"uz": "diktovka, ovozli kitob, lugʻat", "ru": "диктовка, аудиокниги, словарь", "en": "dictation, audiobooks, dictionary"},
         "reader": {"uz": "kitob oʻqish va tinglash", "ru": "чтение и прослушивание книг", "en": "read and listen to books"},
         "english": {"uz": "ingliz tili, IELTS lugʻati", "ru": "английский, словарь IELTS", "en": "English, IELTS vocabulary"},
         "diary": {"uz": "kundalik, qaydlar, kalendar", "ru": "дневник, заметки, календарь", "en": "diary, notes, calendar"}}


def optin_text(lang="uz", approved=False, first=""):
    """Bot xabari: 4 ilovaning yopiq test havolalari. first — manba havolasidagi ilova (birinchi qoʻyiladi)."""
    L = lang if lang in ("uz", "ru", "en") else "uz"
    order = ([first] if first in APP_IDS else []) + [a for a in APP_IDS if a != first]
    lines = [_OPT["head"][L], ""]
    for a in order:
        lines.append(f"{ICON[a]} {NAME[a]} — {_DESC[a][L]}" + (f" ({_OPT['pick'][L]})" if a == first else "") + f"\n{optin_url(a)}")
    lines += ["", _OPT["go" if approved else "wait"][L]]
    return "\n".join(lines)
