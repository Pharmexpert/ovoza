"""Kutubxona: serverda kitob va hujjat matnini ajratib olish (11.18).

Brauzerda PDF yoki EPUB ni ochib boʻlmaydi (telefonda buni Java qiladi), shuning
uchun matn serverda ajratiladi va `web_files` yonida `<id>.txt` boʻlib saqlanadi.
Ilova matnni boʻlaklab oʻqiydi — `GET /api/web/lib/text/{id}?dan=&gacha=`.

Litsenziya jihati: EPUB uchun **EbookLib ishlatilmaydi** — u AGPL-3.0, ya'ni tarmoq
orqali xizmat koʻrsatishda alohida majburiyat yuklaydi. EPUB — oddiy ZIP, shuning
uchun standart `zipfile` va BSD/MIT litsenziyali `beautifulsoup4`/`lxml` yetarli.
Ishlatilganlar: pypdf (BSD-3), python-docx (MIT), beautifulsoup4 (MIT), lxml (BSD-3).
"""

import io
import os
import re
import zipfile

from .app import db
from . import filesweb

MAX_CHARS = 4 * 1024 * 1024          # bitta kitobdan olinadigan matn chegarasi
_WS = re.compile(r"[ \t\u00a0]+")
_NL = re.compile(r"\n{3,}")


def ensure():
    with db() as c:
        for col in ("text_chars INTEGER DEFAULT 0", "pages INTEGER DEFAULT 0",
                    "parsed INTEGER DEFAULT 0", "parse_err TEXT DEFAULT ''"):
            try:
                c.execute("ALTER TABLE web_files ADD COLUMN " + col)
            except Exception:
                pass


ensure()


def _tidy(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    s = _WS.sub(" ", s)
    s = _NL.sub("\n\n", s)
    return s.strip()


def _html_text(data):
    """HTML/XHTML dan matn: skript va uslublar tashlanadi, xatboshlar saqlanadi."""
    from bs4 import BeautifulSoup
    try:
        soup = BeautifulSoup(data, "lxml")
    except Exception:
        soup = BeautifulSoup(data, "html.parser")
    for t in soup(["script", "style", "head", "noscript"]):
        t.decompose()
    return soup.get_text("\n")


def _pdf(path):
    from pypdf import PdfReader
    r = PdfReader(str(path))
    out, n = [], 0
    for pg in r.pages:
        try:
            t = pg.extract_text() or ""
        except Exception:
            t = ""
        out.append(t)
        n += 1
        if sum(len(x) for x in out) > MAX_CHARS:
            break
    return "\n\n".join(out), n


def _epub(path):
    """EPUB — ZIP. container.xml → OPF → spine tartibida XHTML fayllar."""
    with zipfile.ZipFile(str(path)) as z:
        names = z.namelist()
        opf = None
        try:
            cont = z.read("META-INF/container.xml").decode("utf-8", "ignore")
            m = re.search(r'full-path="([^"]+)"', cont)
            if m:
                opf = m.group(1)
        except Exception:
            pass
        if not opf:
            cand = [n for n in names if n.lower().endswith(".opf")]
            opf = cand[0] if cand else None

        order = []
        if opf:
            try:
                x = z.read(opf).decode("utf-8", "ignore")
                base = os.path.dirname(opf)
                ids = dict(re.findall(r'<item\b[^>]*id="([^"]+)"[^>]*href="([^"]+)"', x))
                ids2 = dict(re.findall(r'<item\b[^>]*href="([^"]+)"[^>]*id="([^"]+)"', x))
                for href, i in ids2.items():
                    ids.setdefault(i, href)
                for idref in re.findall(r'<itemref\b[^>]*idref="([^"]+)"', x):
                    href = ids.get(idref)
                    if not href:
                        continue
                    p = os.path.normpath(os.path.join(base, href)).replace("\\", "/")
                    if p in names:
                        order.append(p)
            except Exception:
                order = []
        if not order:
            order = [n for n in names
                     if n.lower().endswith((".xhtml", ".html", ".htm"))]

        parts, n = [], 0
        for p in order:
            try:
                parts.append(_html_text(z.read(p)))
            except Exception:
                continue
            n += 1
            if sum(len(x) for x in parts) > MAX_CHARS:
                break
    return "\n\n".join(parts), n


def _docx(path):
    import docx
    d = docx.Document(str(path))
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts.append("\t".join(c.text for c in row.cells))
    return "\n".join(parts), len(d.paragraphs)


def _fb2(path):
    data = open(str(path), "rb").read()
    return _html_text(data), 0


def _plain(path):
    data = open(str(path), "rb").read(MAX_CHARS + 1)
    for enc in ("utf-8", "cp1251", "latin-1"):
        try:
            return data.decode(enc), 0
        except Exception:
            continue
    return data.decode("utf-8", "ignore"), 0


def kind_of(name, mime=""):
    n = (name or "").lower()
    m = (mime or "").lower()
    if n.endswith(".pdf") or "pdf" in m:
        return "pdf"
    if n.endswith(".epub") or "epub" in m:
        return "epub"
    if n.endswith(".docx") or "wordprocessingml" in m:
        return "docx"
    if n.endswith(".fb2"):
        return "fb2"
    if n.endswith((".htm", ".html", ".xhtml")) or "html" in m:
        return "html"
    if n.endswith((".txt", ".md", ".csv", ".log")) or m.startswith("text/"):
        return "txt"
    return ""


SUPPORTED = ("pdf", "epub", "docx", "fb2", "html", "txt")


def text_path(email, fid):
    return filesweb._path(email, fid).with_suffix(".txt")


def parse(email, fid):
    """Faylning matnini ajratadi va `<id>.txt` boʻlib saqlaydi. (xato, maʼlumot)."""
    r = filesweb.meta(email, fid)
    if not r:
        return "fayl yoʻq", None
    src = filesweb._path(email, fid)
    if not src.exists():
        return "fayl yoʻq", None
    k = kind_of(r["name"], r["mime"])
    if k not in SUPPORTED:
        return "bu turdagi fayl oʻqilmaydi", None
    try:
        if k == "pdf":
            txt, pages = _pdf(src)
        elif k == "epub":
            txt, pages = _epub(src)
        elif k == "docx":
            txt, pages = _docx(src)
        elif k == "fb2":
            txt, pages = _fb2(src)
        elif k == "html":
            txt, pages = _html_text(open(str(src), "rb").read()), 0
        else:
            txt, pages = _plain(src)
    except Exception as e:                       # buzuq fayl ham xizmatni toʻxtatmasin
        msg = ("%s: %s" % (type(e).__name__, e))[:180]
        with db() as c:
            c.execute("UPDATE web_files SET parsed=-1, parse_err=? WHERE id=? AND email=?",
                      (msg, fid, email))
        return "oʻqib boʻlmadi", None

    txt = _tidy(txt)[:MAX_CHARS]
    if not txt:
        with db() as c:
            c.execute("UPDATE web_files SET parsed=-1, parse_err=? WHERE id=? AND email=?",
                      ("matn topilmadi (skan boʻlishi mumkin)", fid, email))
        return "matn topilmadi — fayl skan boʻlishi mumkin", None

    tp = text_path(email, fid)
    tp.write_text(txt, encoding="utf-8")
    with db() as c:
        c.execute("UPDATE web_files SET parsed=1, parse_err='', text_chars=?, pages=?, kind=?"
                  " WHERE id=? AND email=?", (len(txt), int(pages or 0), k, fid, email))
    return None, {"id": fid, "kind": k, "belgilar": len(txt), "sahifalar": int(pages or 0)}


def text(email, fid, dan=0, gacha=None):
    r = filesweb.meta(email, fid)
    if not r:
        return None
    tp = text_path(email, fid)
    if not tp.exists():
        return None
    dan = max(0, int(dan or 0))
    size = tp.stat().st_size
    gacha = int(gacha) if gacha else dan + 40000
    gacha = max(dan, min(gacha, dan + 200000))
    with io.open(str(tp), "r", encoding="utf-8", errors="ignore") as f:
        f.seek(0)
        s = f.read()
    return {"id": fid, "nom": r["name"], "jami": len(s), "dan": dan,
            "matn": s[dan:gacha], "tugadi": gacha >= len(s), "bayt": size}


def remove_text(email, fid):
    try:
        tp = text_path(email, fid)
        if tp.exists():
            tp.unlink()
    except Exception:
        pass
