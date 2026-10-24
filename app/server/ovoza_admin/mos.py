"""Koʻr-koʻrona ovoz sifati bahosi (MOS) — testerlar @Ovoza1_bot orqali (23.10.2026).
Toʻplam: $OVOZA_DATA/mos/<toʻplam>/set.json {"title", "systems": [...], "items": [{"id", "text"}]} va
         $OVOZA_DATA/mos/<toʻplam>/<tizim>/<item_id>.ogg|.mp3|.wav (hamma tizimda bir xil gaplar).
Tester: /baho — tasodifiy namuna (tizim nomi koʻrinmaydi, eng kam baholangani birinchi), 1–5 tugmalar; baholagach keyingisi.
Admin: «/baho_start <toʻplam>» — faol toʻplam va testerlarga taklif; «/baho_natija [toʻplam]» — tizimlar boʻyicha MOS ± 95 % ishonch oraligʻi.
Bir tester bir namunani bir marta baholaydi; har toʻplamda kishi boshiga ≤ MAXU namuna."""
import hashlib, json, math, random, time
from pathlib import Path

from .app import DATA, audit, db

MOS = DATA / "mos"; MOS.mkdir(exist_ok=True)
MAXU = 24
LABEL = {1: "1 — juda yomon", 2: "2 — yomon", 3: "3 — oʻrtacha", 4: "4 — yaxshi", 5: "5 — aʼlo (inson ovozidek)"}


def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS mos_votes(chat INTEGER, sset TEXT, clip TEXT, sys TEXT, item TEXT, score INTEGER, at INTEGER, PRIMARY KEY(chat, sset, clip))")
        c.execute("CREATE TABLE IF NOT EXISTS mos_fid(path TEXT PRIMARY KEY, file_id TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS mos_cfg(k TEXT PRIMARY KEY, v TEXT)")


init()


def active():
    with db() as c:
        r = c.execute("SELECT v FROM mos_cfg WHERE k='active'").fetchone()
    return r["v"] if r else ""


def set_active(s):
    with db() as c:
        c.execute("INSERT OR REPLACE INTO mos_cfg(k,v) VALUES('active',?)", (s,))


def load(s):
    p = MOS / s / "set.json"
    if not s or not p.exists(): return None
    d = json.loads(p.read_text("utf-8")); clips = {}
    for sy in d["systems"]:
        for it in d["items"]:
            f = next((q for q in (MOS / s / sy).glob(it["id"] + ".*")), None)
            if f: clips[cid(s, sy, it["id"])] = {"sys": sy, "item": it["id"], "text": it.get("text", ""), "path": str(f)}
    d["clips"] = clips
    return d


def cid(s, sy, item):
    return hashlib.sha1(f"{s}|{sy}|{item}|ovoza-mos".encode()).hexdigest()[:10]


def pick(chat, s, d):
    with db() as c:
        mine = {r["clip"] for r in c.execute("SELECT clip FROM mos_votes WHERE chat=? AND sset=?", (chat, s))}
        cnt = {r["clip"]: r["n"] for r in c.execute("SELECT clip, COUNT(*) n FROM mos_votes WHERE sset=? GROUP BY clip", (s,))}
        items_done = {r["item"] for r in c.execute("SELECT item FROM mos_votes WHERE chat=? AND sset=?", (chat, s))}
    if len(mine) >= MAXU: return None
    free = [k for k in d["clips"] if k not in mine]
    if not free: return None
    # bir kishiga bir gapning turli tizimdagi variantlari ketma-ket tushmasin: avval hali eshitilmagan gaplar
    fresh = [k for k in free if d["clips"][k]["item"] not in items_done] or free
    m = min(cnt.get(k, 0) for k in fresh)
    return random.choice([k for k in fresh if cnt.get(k, 0) == m])


def send_clip(T, chat, s=None):
    s = s or active(); d = load(s)
    if not d:
        T.call("sendMessage", chat_id=chat, text="Hozir baholash uchun namunalar yoʻq. Rahmat!"); return False
    k = pick(chat, s, d)
    if not k:
        with db() as c:
            n = c.execute("SELECT COUNT(*) FROM mos_votes WHERE chat=? AND sset=?", (chat, s)).fetchone()[0]
        T.call("sendMessage", chat_id=chat, text=f"🎉 Rahmat! Siz {n} ta namunani baholadingiz — bu ovoz sifatini oshirishga katta yordam."); return False
    with db() as c:
        n = c.execute("SELECT COUNT(*) FROM mos_votes WHERE chat=? AND sset=?", (chat, s)).fetchone()[0]
    cl = d["clips"][k]; total = min(MAXU, len(d["clips"]))
    kb = {"inline_keyboard": [[{"text": str(i), "callback_data": f"mos:{s}:{k}:{i}"} for i in range(1, 6)],
                              [{"text": "⏭ Oʻtkazib yuborish", "callback_data": f"mos:{s}:{k}:0"}]]}
    cap = (f"🎧 Namuna {n + 1}/{total}. Tinglang va ovozning tabiiyligini baholang:\n"
           "1 — juda yomon · 2 — yomon · 3 — oʻrtacha · 4 — yaxshi · 5 — aʼlo (inson ovozidek)\n\nMatn: «" + cl["text"][:600] + "»")
    with db() as c:
        fr = c.execute("SELECT file_id FROM mos_fid WHERE path=?", (cl["path"],)).fetchone()
    if fr:
        r = T.call("sendAudio", chat_id=chat, audio=fr["file_id"], caption=cap[:1024], reply_markup=kb, title=f"Namuna {n + 1}", performer="Ovoza")
    else:
        r = upload(T, chat, cl["path"], cap, kb, f"Namuna {n + 1}")
        fid = (((r or {}).get("result") or {}).get("audio") or {}).get("file_id") or (((r or {}).get("result") or {}).get("voice") or {}).get("file_id")
        if fid:
            with db() as c:
                c.execute("INSERT OR REPLACE INTO mos_fid(path,file_id) VALUES(?,?)", (cl["path"], fid))
    return bool((r or {}).get("ok"))


def upload(T, chat, path, cap, kb, title):
    tk = T.token()
    if not tk: return {"ok": False}
    try:
        import requests
        data = {"chat_id": str(chat), "caption": cap[:1024], "reply_markup": json.dumps(kb), "title": title, "performer": "Ovoza"}
        ext = Path(path).suffix.lower(); mime = {".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4"}.get(ext, "audio/mpeg")
        with open(path, "rb") as f:
            r = requests.post(f"{T.API}/bot{tk}/sendAudio", data=data, files={"audio": ("namuna" + ext, f, mime)}, timeout=120)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)[:200]}


def on_cb(T, cq, data, chat, mid):
    try:
        _, s, k, sc = data.split(":")
        sc = int(sc)
    except Exception:
        return
    d = load(s)
    if not d or k not in d["clips"]: return
    cl = d["clips"][k]
    if sc:
        with db() as c:
            c.execute("INSERT OR IGNORE INTO mos_votes(chat,sset,clip,sys,item,score,at) VALUES(?,?,?,?,?,?,?)",
                      (chat, s, k, cl["sys"], cl["item"], sc, int(time.time())))
    else:  # oʻtkazib yuborildi — 0 ball sifatida belgilanadi (hisobga olinmaydi), qayta chiqmaydi
        with db() as c:
            c.execute("INSERT OR IGNORE INTO mos_votes(chat,sset,clip,sys,item,score,at) VALUES(?,?,?,?,?,0,?)", (chat, s, k, cl["sys"], cl["item"], int(time.time())))
    if mid:
        T.call("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup={"inline_keyboard": [[{"text": ("✅ " + LABEL[sc]) if sc else "⏭ Oʻtkazildi", "callback_data": "noop"}]]})
    send_clip(T, chat, s)


def results(s):
    d = load(s)
    if not d: return f"«{s}» toʻplami topilmadi."
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT sys, score, chat FROM mos_votes WHERE sset=? AND score>0", (s,))]
    out = [f"📊 MOS — «{d.get('title') or s}» ({len({r['chat'] for r in rows})} baholovchi, {len(rows)} baho):"]
    res = []
    for sy in d["systems"]:
        v = [r["score"] for r in rows if r["sys"] == sy]
        if not v: res.append((sy, None, 0, 0)); continue
        m = sum(v) / len(v); sd = math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v) - 1))
        res.append((sy, m, 1.96 * sd / math.sqrt(len(v)), len(v)))
    for sy, m, ci, n in sorted(res, key=lambda x: -(x[1] or 0)):
        out.append(f"• {sy}: " + (f"{m:.2f} ± {ci:.2f} (n={n})" if m is not None else "hali baho yoʻq"))
    return "\n".join(out)


def handle(T, m, chat, is_admin):
    text = (m.get("text") or "").strip()
    if text in ("/baho", "/start baho", "/mos"):
        send_clip(T, chat); return True
    if is_admin and text.startswith("/baho_natija"):
        p = text.split(); T.call("sendMessage", chat_id=chat, text=results(p[1] if len(p) > 1 else active())); return True
    if is_admin and text.startswith("/baho_start"):
        p = text.split()
        if len(p) < 2 or not load(p[1]):
            sets = sorted(x.name for x in MOS.iterdir() if (x / "set.json").exists())
            T.call("sendMessage", chat_id=chat, text="Toʻplam topilmadi. Mavjud: " + (", ".join(sets) or "yoʻq")); return True
        set_active(p[1]); d = load(p[1])
        msg = ("🎧 Ovoza ovozini baholashda yordam bering!\nBir necha qisqa audio namunani tinglab, har birini 1 dan 5 gacha baholang "
               f"(5–10 daqiqa). Bu oʻzbekcha ovozni yanada tabiiy qilishga yordam beradi.")
        kb = {"inline_keyboard": [[{"text": "🎧 Baholashni boshlash", "callback_data": "mosgo"}]]}
        n = 0
        for r in T.tester_chats():
            if T.call("sendMessage", chat_id=r["chat"], text=msg, reply_markup=kb).get("ok"): n += 1
            time.sleep(0.06)
        T.call("sendMessage", chat_id=chat, text=msg, reply_markup=kb)
        audit("mos", f"toʻplam faollashtirildi: {p[1]} ({len(d['clips'])} namuna)")
        T.call("sendMessage", chat_id=chat, text=f"✅ «{p[1]}» faol: {len(d['clips'])} namuna, {len(d['systems'])} tizim. Taklif yuborildi: {n}. Testerlar /baho buyrugʻi bilan boshlaydi.")
        return True
    return False
