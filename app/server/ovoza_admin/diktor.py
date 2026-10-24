"""Koʻngilli diktorlar: @Ovoza1_bot orqali yozuvlarni qabul qilish va avtomatik tekshirish (23.10.2026).
Admin: «/diktor <chat yoki @username> ayol|erkak» — roʻyxatga olish; «/diktor_off <chat>»; «/diktorlar» — holat.
Diktor: «/partiya» — navbatdagi 25 gap; audio/hujjat (izohda P001) — tekshiruv natijasi va qayta oʻqiladigan gaplar roʻyxati; «/holat».
Tekshiruv (qc_partiya.py: sifat, pauza boʻyicha boʻlaklash, nutqni tanish orqali gaplarga moslash) alohida jarayonda,
/opt/ovoza-train/venv dagi Python bilan ishlaydi (Vosk + soundfile); natijalar $OVOZA_DATA/diktor/<ovoz>/<partiya>/ da."""
import json, os, re, subprocess, threading, time
from pathlib import Path

from .app import DATA, audit, db

DIK = DATA / "diktor"; DIK.mkdir(exist_ok=True)
QC = Path(os.environ.get("OVOZA_QC_DIR", "/opt/ovoza/qc"))
QCPY = os.environ.get("OVOZA_QC_PY", "/opt/ovoza-train/venv/bin/python")
SCRIPT = DATA / "train" / "ssenariy1.json"
MAXB = 20 * 2**20  # Telegram bot API getFile chegarasi
AUDIO_EXT = (".m4a", ".mp3", ".wav", ".flac", ".ogg", ".oga", ".opus", ".aac", ".amr", ".3gp", ".mp4", ".webm")
_LOCK = threading.Lock()
_SCR = {}


def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS diktor(chat INTEGER PRIMARY KEY, ovoz TEXT, added INTEGER, active INTEGER DEFAULT 1, note TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS diktor_files(id INTEGER PRIMARY KEY AUTOINCREMENT, chat INTEGER, ovoz TEXT, partiya TEXT, at INTEGER, "
                  "path TEXT, ok INTEGER, jami INTEGER, status TEXT, qc TEXT)")


init()


def script():
    """{partiya: [[ID, matn], ...]} — oʻqish ssenariysi (train/ssenariy1.json)."""
    try:
        mt = SCRIPT.stat().st_mtime
    except Exception:
        return {}
    if _SCR.get("mt") != mt:
        rows = json.loads(SCRIPT.read_text("utf-8")); d = {}
        for r in rows:
            d.setdefault(r[1], []).append([r[0], r[4]])
        _SCR.update(mt=mt, d=d)
    return _SCR["d"]


def get(chat):
    with db() as c:
        r = c.execute("SELECT * FROM diktor WHERE chat=? AND active=1", (chat,)).fetchone()
    return dict(r) if r else None


def accepted(ovoz, partiya):
    """Shu ovoz va partiya boʻyicha qabul qilingan gap ID lari (barcha fayllar birlashmasi)."""
    ok = set()
    pd = DIK / ovoz / partiya
    for q in sorted(pd.glob("*/qc.json")) if pd.exists() else []:
        try:
            for g in json.loads(q.read_text("utf-8"))["gaplar"]:
                if g["holat"] == "ok": ok.add(g["id"])
        except Exception:
            pass
    return ok


def next_partiya(ovoz):
    S = script()
    for p in sorted(S):
        if len(accepted(ovoz, p)) < len(S[p]): return p
    return None


def progress(ovoz):
    S = script(); tot = sum(len(v) for v in S.values()); n = 0; full = 0
    for p in S:
        a = len(accepted(ovoz, p)); n += a; full += a >= len(S[p])
    return n, tot, full, len(S)


def partiya_text(ovoz, p, only_missing=True):
    S = script().get(p) or []
    ok = accepted(ovoz, p) if only_missing else set()
    lines = [f"{i + 1}. {t}" for i, (sid, t) in enumerate(S) if sid not in ok]
    head = (f"📄 {p} ({ovoz} ovozi) — " + (f"{len(lines)} ta gap qoldi" if ok else f"{len(S)} ta gap") +
            f". Fayl nomi yoki izoh: {p}_{ovoz}. Har gapdan keyin ~1 soniya pauza; xato boʻlsa butun gapni qayta oʻqing.")
    return head + "\n\n" + "\n".join(lines)


def _send_long(T, chat, text):
    while text:
        part = text[:3900]
        if len(text) > 3900: part = part[:part.rfind("\n")] or part
        T.call("sendMessage", chat_id=chat, text=part, disable_web_page_preview=True); text = text[len(part):].lstrip("\n")


def _media(m):
    for k in ("audio", "voice", "document", "video", "video_note"):
        x = m.get(k)
        if not x: continue
        name = (x.get("file_name") or "").lower(); mime = str(x.get("mime_type") or "")
        if k == "document" and not (mime.startswith(("audio/", "video/")) or name.endswith(AUDIO_EXT)): return None
        return k, x
    return None


def handle(T, m, chat, is_admin):
    """True — xabar diktor moduli tomonidan qayta ishlandi."""
    text = (m.get("text") or "").strip(); cap = (m.get("caption") or "").strip()
    if is_admin and text.startswith("/diktor"):
        return admin_cmd(T, chat, text)
    d = get(chat)
    md = _media(m)
    if not d and not (is_admin and md and re.search(r"\bP\d{3}\b", cap, re.I)):
        return False
    ovoz = (d or {}).get("ovoz") or ("erkak" if re.search(r"erkak", cap, re.I) else "ayol")
    if text in ("/partiya", "/start diktor") or text.lower() in ("partiya", "keyingi"):
        p = next_partiya(ovoz)
        _send_long(T, chat, partiya_text(ovoz, p) if p else "🎉 Barcha partiyalar yozib boʻlindi. Katta rahmat!")
        return True
    if text == "/holat":
        n, tot, full, P = progress(ovoz)
        T.call("sendMessage", chat_id=chat, text=f"📊 {ovoz} ovozi: {n}/{tot} gap qabul qilindi, {full}/{P} partiya toʻliq. Navbatdagi: {next_partiya(ovoz) or '—'}. /partiya")
        return True
    if not md:
        return False  # oddiy matn — tester oqimi (savol, murojaat)
    k, x = md
    mm = re.search(r"\bP(\d{3})\b", cap + " " + (x.get("file_name") or ""), re.I)
    p = f"P{mm.group(1)}" if mm else next_partiya(ovoz)
    if not p or p not in script():
        T.call("sendMessage", chat_id=chat, text="Partiya aniqlanmadi. Faylga izoh yozing, masalan: P001"); return True
    if (x.get("file_size") or 0) > MAXB:
        T.call("sendMessage", chat_id=chat, text="⚠️ Fayl 20 MB dan katta — Telegram bot uni qabul qila olmaydi. M4A (AAC 256 kbit/s) formatda yuboring yoki Google Drive papkasiga yuklang.")
        return True
    T.call("sendMessage", chat_id=chat, text=f"⏳ {p} ({ovoz}) qabul qilindi, tekshirilmoqda (1–2 daqiqa)…")
    threading.Thread(target=_process, args=(T, chat, ovoz, p, x), daemon=True).start()
    return True


def _help(T, chat):
    T.call("sendMessage", chat_id=chat, text="🎙 Diktor rejimi: /partiya — navbatdagi gaplar; yozuvni audio yoki fayl qilib yuboring (izohda P001); /holat — natijalar.")
    return True


def _process(T, chat, ovoz, p, x):
    try:
        r = T.call("getFile", file_id=x["file_id"])
        fp = (r.get("result") or {}).get("file_path", "")
        if not fp: raise RuntimeError("faylni olib boʻlmadi: " + str(r.get("description", ""))[:100])
        import requests
        b = requests.get(f"{T.API}/file/bot{T.token()}/{fp}", timeout=300).content
        ts = time.strftime("%Y%m%d-%H%M%S"); out = DIK / ovoz / p / ts; out.mkdir(parents=True, exist_ok=True)
        ext = Path(x.get("file_name") or fp).suffix.lower() or ".ogg"
        src = out / ("orig" + ext); src.write_bytes(b)
        sc = out / "script.json"; sc.write_text(json.dumps(script()[p], ensure_ascii=False), "utf-8")
        with _LOCK:
            pr = subprocess.run([QCPY, str(QC / "qc_partiya.py"), str(src), "--script", str(sc), "--out", str(out), "--label", f"{p} {ovoz}",
                                 "--model", str(QC / "vosk-model-small-uz-0.22")], capture_output=True, text=True, timeout=900)
        q = out / "qc.json"
        if not q.exists(): raise RuntimeError((pr.stderr or pr.stdout)[-400:])
        rep = json.loads(q.read_text("utf-8"))
        ok = accepted(ovoz, p); S = script()[p]
        miss = [(i + 1, t) for i, (sid, t) in enumerate(S) if sid not in ok]
        qs = rep["sifat"]
        msg = [f"🎙 {p} ({ovoz}): bu fayldan {rep['ok']}/{rep['jami']} gap, jami qabul qilingan {len(S) - len(miss)}/{len(S)}.",
               f"Sifat: {qs['sekund']} s, {qs['chastota']} Hz, ovoz {qs['nutq_dBFS']} dBFS, SNR {qs['SNR_dB']} dB, kesilish {qs['kesilish_%']} %."]
        msg += ["⚠️ " + w for w in qs["ogohlantirish"]]
        if miss:
            msg.append("Qayta oʻqing (faqat shu gaplar, izohda yana " + p + "):")
            msg += [f"• {n}. {t}" for n, t in miss]
        else:
            nx = next_partiya(ovoz)
            msg.append("✅ Partiya toʻliq qabul qilindi, rahmat!" + (f" Navbatdagi: {nx} — /partiya" if nx else " 🎉 Barcha partiyalar tugadi!"))
        _send_long(T, chat, "\n".join(msg))
        with db() as c:
            c.execute("INSERT INTO diktor_files(chat,ovoz,partiya,at,path,ok,jami,status,qc) VALUES(?,?,?,?,?,?,?,?,?)",
                      (chat, ovoz, p, int(time.time()), str(out), rep["ok"], rep["jami"], "ok", json.dumps(qs, ensure_ascii=False)))
        for a in T.admins():
            if int(a) != int(chat):
                T.call("sendMessage", chat_id=a, text=f"🎙 Diktor 🆔 {chat}: {p} ({ovoz}) — {rep['ok']}/{rep['jami']}, SNR {qs['SNR_dB']} dB, jami {len(S) - len(miss)}/{len(S)}.")
        audit("diktor", f"{chat} {p} {ovoz}: {rep['ok']}/{rep['jami']}")
    except Exception as e:
        T.call("sendMessage", chat_id=chat, text="⚠️ Faylni tekshirib boʻlmadi. Boshqa formatda (M4A yoki WAV) qayta yuboring. Muammo davom etsa, administrator bilan bogʻlanamiz.")
        audit("diktor", f"{chat} {p}: xato {str(e)[:300]}")
        for a in T.admins():
            T.call("sendMessage", chat_id=a, text=f"⚠️ Diktor 🆔 {chat} {p}: tekshiruv xatosi — {str(e)[:300]}")


def admin_cmd(T, chat, text):
    parts = text.split()
    if parts[0] == "/diktorlar":
        with db() as c:
            rows = [dict(r) for r in c.execute("SELECT d.*, u.name, u.uname FROM diktor d LEFT JOIN tg_users u ON u.chat=d.chat WHERE d.active=1")]
        if not rows:
            T.call("sendMessage", chat_id=chat, text="Diktorlar yoʻq. Qoʻshish: /diktor <chat yoki @username> ayol|erkak"); return True
        out = []
        for r in rows:
            n, tot, full, P = progress(r["ovoz"])
            out.append(f"• {r['name'] or ''} @{r['uname'] or '-'} 🆔 {r['chat']} — {r['ovoz']}: {n}/{tot} gap, {full}/{P} partiya")
        T.call("sendMessage", chat_id=chat, text="🎙 Diktorlar:\n" + "\n".join(out)); return True
    if parts[0] == "/diktor_off" and len(parts) > 1 and parts[1].lstrip("-").isdigit():
        with db() as c:
            c.execute("UPDATE diktor SET active=0 WHERE chat=?", (int(parts[1]),))
        T.call("sendMessage", chat_id=chat, text=f"Diktor 🆔 {parts[1]} oʻchirildi."); return True
    if parts[0] == "/diktor" and len(parts) >= 3 and parts[2].lower() in ("ayol", "erkak"):
        who = parts[1]; target = None
        if who.lstrip("-").isdigit(): target = int(who)
        else:
            with db() as c:
                r = c.execute("SELECT chat FROM tg_users WHERE lower(uname)=?", (who.lstrip("@").lower(),)).fetchone()
            target = r["chat"] if r else None
        if not target:
            T.call("sendMessage", chat_id=chat, text="Foydalanuvchi topilmadi: u avval botga /start yozishi kerak."); return True
        with db() as c:
            c.execute("INSERT INTO diktor(chat,ovoz,added,active) VALUES(?,?,?,1) ON CONFLICT(chat) DO UPDATE SET ovoz=excluded.ovoz, active=1",
                      (target, parts[2].lower(), int(time.time())))
        audit("diktor", f"qoʻshildi {target} ({parts[2].lower()})")
        T.call("sendMessage", chat_id=chat, text=f"✅ Diktor qoʻshildi: 🆔 {target}, {parts[2].lower()} ovozi.")
        T.call("sendMessage", chat_id=target, text="🎙 Siz Ovoza loyihasiga koʻngilli diktor sifatida qoʻshildingiz. Rahmat!\n"
               "1) /partiya — navbatdagi 25 gap.\n2) Gaplarni tartib bilan, har biridan keyin ~1 soniya pauza qilib yozing.\n"
               "3) Faylni shu yerga yuboring, izohga partiya raqamini yozing (masalan, P001).\n4) Bot 1–2 daqiqada natijani va qayta oʻqiladigan gaplarni yuboradi.\n/holat — natijalaringiz.")
        return True
    T.call("sendMessage", chat_id=chat, text="Buyruqlar: /diktor <chat yoki @username> ayol|erkak · /diktor_off <chat> · /diktorlar")
    return True
