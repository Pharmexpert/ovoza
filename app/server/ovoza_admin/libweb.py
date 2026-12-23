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
import pathlib
import shutil
import threading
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


def _run(cmd, path):
    """Tashqi dastur bilan matn olish (catdoc/catppt/xls2csv/djvutxt).

    Bu dasturlar alohida jarayon boʻlib ishlaydi (GPL-2), kodimizga bogʻlanmaydi.
    """
    import subprocess
    try:
        r = subprocess.run(cmd + [str(path)], capture_output=True, timeout=120)
    except FileNotFoundError:
        return "", "dastur oʻrnatilmagan: " + cmd[0]
    except subprocess.TimeoutExpired:
        return "", "juda uzoq davom etdi"
    out = (r.stdout or b"")
    for enc in ("utf-8", "cp1251", "latin-1"):
        try:
            return out.decode(enc), ""
        except Exception:
            continue
    return out.decode("utf-8", "ignore"), ""


def _doc(path):
    t, e = _run(["catdoc", "-w", "-d", "utf-8"], path)
    if e:
        raise RuntimeError(e)
    return t, 0


def _ppt(path):
    t, e = _run(["catppt", "-d", "utf-8"], path)
    if e:
        raise RuntimeError(e)
    return t, 0


def _xls(path):
    t, e = _run(["xls2csv", "-d", "utf-8"], path)
    if e:
        raise RuntimeError(e)
    return t, 0


def _djvu(path):
    t, e = _run(["djvutxt"], path)
    if e:
        raise RuntimeError(e)
    return t, 0


def _pptx(path):
    from pptx import Presentation
    pr = Presentation(str(path))
    parts, n = [], 0
    for i, sl in enumerate(pr.slides, 1):
        n += 1
        parts.append("— %d-slayd —" % i)
        for sh in sl.shapes:
            if getattr(sh, "has_text_frame", False):
                for para in sh.text_frame.paragraphs:
                    t = "".join(r.text for r in para.runs).strip()
                    if t:
                        parts.append(t)
            if getattr(sh, "has_table", False):
                for row in sh.table.rows:
                    parts.append("\t".join(c.text for c in row.cells))
        if sl.has_notes_slide and sl.notes_slide.notes_text_frame is not None:
            nt = (sl.notes_slide.notes_text_frame.text or "").strip()
            if nt:
                parts.append("(izoh) " + nt)
    return "\n".join(parts), n


def _xlsx(path):
    import openpyxl
    # openpyxl faylni kengaytmasi boʻyicha tekshiradi, bizda esa fayl id bilan
    # saqlanadi (kengaytmasiz) — shuning uchun xotiradagi nusxa beriladi.
    wb = openpyxl.load_workbook(io.BytesIO(open(str(path), "rb").read()),
                                read_only=True, data_only=True)
    parts, n = [], 0
    for ws in wb.worksheets:
        n += 1
        parts.append("— %s —" % ws.title)
        for row in ws.iter_rows(values_only=True):
            cells = ["" if v is None else str(v) for v in row]
            if any(c.strip() for c in cells):
                parts.append("\t".join(cells).rstrip())
            if sum(len(x) for x in parts) > MAX_CHARS:
                break
    try:
        wb.close()
    except Exception:
        pass
    return "\n".join(parts), n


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
    if n.endswith(".pptx") or "presentationml" in m:
        return "pptx"
    if n.endswith((".xlsx", ".xlsm")) or "spreadsheetml" in m:
        return "xlsx"
    if n.endswith(".doc") or m == "application/msword":
        return "doc"
    if n.endswith(".ppt") or m == "application/vnd.ms-powerpoint":
        return "ppt"
    if n.endswith(".xls") or m == "application/vnd.ms-excel":
        return "xls"
    if n.endswith((".djvu", ".djv")) or "djvu" in m:
        return "djvu"
    if n.endswith((".txt", ".md", ".markdown", ".csv", ".log", ".rtf")) or m.startswith("text/"):
        return "txt"
    return ""


SUPPORTED = ("pdf", "epub", "docx", "fb2", "html", "txt",
             "pptx", "xlsx", "doc", "ppt", "xls", "djvu")


def text_path(email, fid):
    return filesweb._path(email, fid).with_suffix(".txt")



# ——— OCR: skanerlangan PDF va DjVu (11.18) ———
# Rasm koʻrinishidagi kitoblardan matn chiqmaydi — na oʻqib, na qidirib boʻladi.
# Tesseract (Apache-2.0) alohida jarayon boʻlib chaqiriladi; sahifalar avval
# rasmga aylantiriladi (pdftoppm / ddjvu), soʻng tanib olinadi.
#
# OCR sekin: bitta sahifa 2–6 soniya. Shuning uchun u HTTP javobini kutdirmaydi —
# fonda ishlaydi, mijoz esa roʻyxatdan holatni koʻradi. Bir vaqtda faqat bitta
# OCR ishlaydi (`_OCR_LOCK`), aks holda 4 yadro toʻlib qoladi.

OCR_LANG = "uzb+uzb_cyrl+rus+eng"
OCR_PAGES = 30                     # birinchi bosqich: shuncha sahifadan keyin kitob ochiladi
OCR_MAX = 600                      # bitta kitobdan eng koʻpi (11.19: avval 30 da toʻxtardi)
OCR_BOLAK = 10                     # keyingi bosqichlar: shuncha sahifadan soʻng navbat boʻshatiladi
OCR_DPI = 200
OCR_PAGE_SEC = 60                  # bitta sahifa uchun chegara
_OCR_LOCK = threading.Lock()
_OCR_BUSY = set()                  # hozir ishlanayotgan fayl id lari


def ocr_bormi():
    """Serverda OCR vositalari bormi."""
    return bool(shutil.which("tesseract"))


def _past():
    """Fon jarayoni diktovka va ovozga xalaqit bermasligi uchun past ustuvorlik."""
    return ["nice", "-n", "10"] if shutil.which("nice") else []


def _ocr_sahifa(img):
    """Bitta rasmdan matn."""
    import subprocess
    try:
        r = subprocess.run(_past() + ["tesseract", str(img), "-", "-l", OCR_LANG, "--psm", "1"],
                           capture_output=True, timeout=OCR_PAGE_SEC)
    except Exception:
        return ""
    return (r.stdout or b"").decode("utf-8", "replace")


def _ocr_soni(src, k):
    """Sahifalar soni (bilib boʻlmasa 0)."""
    import subprocess
    try:
        if k == "pdf":
            r = subprocess.run(["pdfinfo", str(src)], capture_output=True, timeout=30)
            m = re.search(rb"Pages:\s+(\d+)", r.stdout or b"")
            return int(m.group(1)) if m else 0
        r = subprocess.run(["djvused", "-e", "n", str(src)], capture_output=True, timeout=30)
        return int((r.stdout or b"0").strip() or 0)
    except Exception:
        return 0


def _ocr_bitta(src, ish, k, i):
    """i-sahifani rasmga chiqarib taniydi. None — bunday sahifa yoʻq (kitob tugadi)."""
    import subprocess
    try:
        if k == "pdf":
            img = ish / ("p%04d.png" % i)
            r = subprocess.run(_past() + ["pdftoppm", "-r", str(OCR_DPI), "-gray", "-png",
                                          "-f", str(i), "-l", str(i), "-singlefile",
                                          str(src), str(img)[:-4]],
                               capture_output=True, timeout=OCR_PAGE_SEC)
        else:
            img = ish / ("d%04d.pgm" % i)
            r = subprocess.run(_past() + ["ddjvu", "-format=pgm", "-page=%d" % i,
                                          "-scale=%d" % OCR_DPI, str(src), str(img)],
                               capture_output=True, timeout=OCR_PAGE_SEC)
    except Exception:
        return None
    if r.returncode != 0 or not img.exists():
        return None
    try:
        return _ocr_sahifa(img)
    finally:
        try:
            img.unlink()
        except Exception:
            pass


def _ocr_saqla(email, fid, qismlar, n):
    """Hozirgacha tanilgan matnni saqlaydi; True — saqlandi."""
    txt = _tidy("\n\n".join(qismlar))[:MAX_CHARS]
    if not txt:
        return False
    text_path(email, fid).write_text(txt, encoding="utf-8")
    with db() as c:
        c.execute("UPDATE web_files SET parsed=1, parse_err='', text_chars=?, pages=?"
                  " WHERE id=? AND email=?", (len(txt), n, fid, email))
    return True


def _ocr_ishla(email, fid, k):
    """Fonda ishlaydi. Ikki bosqich:
    1) birinchi OCR_PAGES sahifa — tugashi bilan matn saqlanadi va kitob ochiladi;
    2) qolgan sahifalar OCR_BOLAK tadan: har boʻlakdan keyin matn yangilanadi va
       navbat boʻshatiladi, shunda boshqa foydalanuvchining kitobi kutib qolmaydi.
    Server qayta ishga tushsa, tanilgan qismi saqlanib qoladi."""
    import tempfile
    src = filesweb._path(email, fid)
    ish = pathlib.Path(tempfile.mkdtemp(prefix="ovzocr_"))
    try:
        jami = _ocr_soni(src, k)
        oxir = min(jami, OCR_MAX) if jami else OCR_MAX
        qismlar, i, n, hajm, tugadi = [], 1, 0, 0, False
        while i <= oxir and not tugadi and hajm < MAX_CHARS:
            chek = min(oxir, (OCR_PAGES if i <= OCR_PAGES else i + OCR_BOLAK - 1))
            with _OCR_LOCK:                   # bir vaqtda bitta boʻlak
                while i <= chek:
                    if not src.exists():      # fayl oʻchirilgan — toʻxtaymiz
                        tugadi = True
                        break
                    t = _ocr_bitta(src, ish, k, i)
                    if t is None:
                        tugadi = True
                        break
                    n += 1
                    if t.strip():
                        qismlar.append(t)
                        hajm += len(t)
                    i += 1
            if qismlar and src.exists():
                _ocr_saqla(email, fid, qismlar, n)
        if not qismlar:
            with db() as c:
                c.execute("UPDATE web_files SET parsed=-1, parse_err=? WHERE id=? AND email=?",
                          ("OCR matn topa olmadi", fid, email))
    except Exception as e:
        with db() as c:
            c.execute("UPDATE web_files SET parsed=-1, parse_err=? WHERE id=? AND email=?"
                      " AND parsed<>1",
                      (("OCR xatosi: %s" % type(e).__name__)[:180], fid, email))
    finally:
        _OCR_BUSY.discard(fid)
        try:
            shutil.rmtree(str(ish), ignore_errors=True)
        except Exception:
            pass


def ocr_boshla(email, fid, k):
    """Fon ishini boshlaydi. True — boshlandi."""
    if not ocr_bormi() or k not in ("pdf", "djvu") or fid in _OCR_BUSY:
        return False
    _OCR_BUSY.add(fid)
    with db() as c:
        c.execute("UPDATE web_files SET parsed=0, parse_err=? WHERE id=? AND email=?",
                  ("OCR ishlayapti", fid, email))
    threading.Thread(target=_ocr_ishla, args=(email, fid, k), daemon=True).start()
    return True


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
        elif k == "pptx":
            txt, pages = _pptx(src)
        elif k == "xlsx":
            txt, pages = _xlsx(src)
        elif k == "doc":
            txt, pages = _doc(src)
        elif k == "ppt":
            txt, pages = _ppt(src)
        elif k == "xls":
            txt, pages = _xls(src)
        elif k == "djvu":
            txt, pages = _djvu(src)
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
    # Skan: matn qatlami yoʻq yoki juda oz — OCR ni fonda boshlaymiz
    oz = len(txt) < max(200, 40 * int(pages or 1))
    if (not txt or oz) and k in ("pdf", "djvu"):
        if ocr_boshla(email, fid, k):
            return None, {"id": fid, "kind": k, "belgilar": len(txt),
                          "sahifalar": int(pages or 0), "ocr": True}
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
