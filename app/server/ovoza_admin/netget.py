"""Google Drive / OneDrive havolasidan fayl olish (11.18).

Akmalning soʻrovi: «Google va Microsoft disk orqali fayllarni ulash». Hisobni toʻliq
ulash (OAuth) uchun Google Cloud va Azure da ilova roʻyxatdan oʻtishi kerak; bu yerda
undan oldingi qadam — **ulashish havolasi** bilan olib kelish: foydalanuvchi faylni
«havolasi bor har kim» qilib ulashadi va havolani kiritadi.

Xavfsizlik (SSRF ga qarshi):
  * faqat quyidagi xostlar ruxsat etiladi;
  * har bir qayta yoʻnaltirish (redirect) xosti qaytadan tekshiriladi;
  * xost IP ga aylantiriladi va **ichki tarmoq manzillari rad etiladi**;
  * hajm chegarasi 64 MB, vaqt chegarasi 90 soniya.
"""

import base64
import ipaddress
import re
import socket
import urllib.error
import urllib.parse
import urllib.request

MAX_BYTES = 64 * 1024 * 1024
TIMEOUT = 90
MAX_HOPS = 6

OK_HOSTS = (
    "drive.google.com", "docs.google.com", "drive.usercontent.google.com",
    "1drv.ms", "onedrive.live.com", "api.onedrive.com",
)
OK_SUFFIX = (".sharepoint.com", ".files.1drv.com", ".sharepoint.cn")

UA = "Mozilla/5.0 (compatible; OvozaBot/1.0; +https://ovoza.cloud)"
_GD_ID = re.compile(r"/d/([A-Za-z0-9_-]{10,})|[?&]id=([A-Za-z0-9_-]{10,})")


def host_ok(host):
    h = (host or "").lower().strip(".")
    if h in OK_HOSTS:
        return True
    return any(h.endswith(s) for s in OK_SUFFIX)


def _public_ip(host):
    """Xost ichki tarmoqqa qaramasligini tekshiradi."""
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except Exception:
        return False
    if not infos:
        return False
    for i in infos:
        try:
            ip = ipaddress.ip_address(i[4][0])
        except Exception:
            return False
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            return False
    return True


def check(url):
    """(xato, toʻgʻri url). Havolani tekshiradi va toʻgʻridan-toʻgʻri yuklash manziliga oʻgiradi."""
    u = (url or "").strip()
    if not u.lower().startswith("https://"):
        return "faqat https havola", None
    try:
        p = urllib.parse.urlparse(u)
    except Exception:
        return "havola notoʻgʻri", None
    if not host_ok(p.hostname):
        return "faqat Google Drive yoki OneDrive havolasi", None
    if not _public_ip(p.hostname):
        return "xost tekshiruvdan oʻtmadi", None

    h = (p.hostname or "").lower()
    # Google Drive: ulashish havolasidan fayl id sini olib, yuklash manzilini yasaymiz
    if h in ("drive.google.com", "docs.google.com", "drive.usercontent.google.com"):
        m = _GD_ID.search(u)
        fid = (m.group(1) or m.group(2)) if m else ""
        if not fid:
            return "havoladan fayl raqami topilmadi", None
        return None, ("https://drive.usercontent.google.com/download?id=%s&export=download" % fid)
    # OneDrive / SharePoint: rasmiy «shares» API orqali
    if h in ("1drv.ms", "onedrive.live.com") or h.endswith(".sharepoint.com"):
        b = base64.urlsafe_b64encode(u.encode("utf-8")).decode("ascii").rstrip("=")
        return None, ("https://api.onedrive.com/v1.0/shares/u!%s/root/content" % b)
    return None, u


def fetch(url, ochiq=False):
    """(xato, baytlar, nom, turi). Faylni olib keladi; har qadamda xost tekshiriladi.

    `ochiq=True` — OPDS kataloglari va ochiq kutubxonalar uchun: xostlar roʻyxati
    bilan cheklanmaydi, lekin https majburiy va har bir qadamda xost **ommaviy**
    IP ga qarashi tekshiriladi (ichki tarmoq, loopback va xususiy manzillar rad
    etiladi) — SSRF ga qarshi himoya shu bilan saqlanadi.
    """
    if ochiq:
        u = (url or "").strip()
        if not u.lower().startswith("https://"):
            return "faqat https havola", None, None, None
        try:
            if not _public_ip(urllib.parse.urlparse(u).hostname):
                return "ruxsat etilmagan manzil", None, None, None
        except Exception:
            return "manzilni oʻqib boʻlmadi", None, None, None
        direct = u
    else:
        err, direct = check(url)
        if err:
            return err, None, None, None

    cur, hops = direct, 0
    while hops < MAX_HOPS:
        p = urllib.parse.urlparse(cur)
        if (not ochiq and not host_ok(p.hostname)) or not _public_ip(p.hostname):
            return "ruxsat etilmagan manzilga yoʻnaltirildi", None, None, None
        req = urllib.request.Request(cur, headers={"User-Agent": UA, "Accept": "*/*"})
        op = urllib.request.build_opener(_NoRedirect())
        try:
            r = op.open(req, timeout=TIMEOUT)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                loc = e.headers.get("Location") or ""
                cur = urllib.parse.urljoin(cur, loc)
                hops += 1
                continue
            return "manba xatosi: HTTP %s" % e.code, None, None, None
        except Exception as e:
            return ("olishda xato: %s" % type(e).__name__), None, None, None

        ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        clen = r.headers.get("Content-Length")
        if clen and int(clen) > MAX_BYTES:
            return "fayl juda katta (eng koʻpi 64 MB)", None, None, None
        data = r.read(MAX_BYTES + 1)
        r.close()
        if len(data) > MAX_BYTES:
            return "fayl juda katta (eng koʻpi 64 MB)", None, None, None
        if not data:
            return "fayl boʻsh", None, None, None
        if ctype.startswith("text/html") and len(data) < 400000:
            return ("fayl ochiq emas — Google/OneDrive sahifasi qaytdi; faylni "
                    "«havolasi bor har kim koʻra oladi» qilib ulashing"), None, None, None

        name = ""
        cd = r.headers.get("Content-Disposition") or ""
        m = re.search(r"filename\*?=(?:UTF-8''|\")?([^\";]+)", cd)
        if m:
            name = urllib.parse.unquote(m.group(1)).strip('"')
        if not name:
            name = urllib.parse.unquote(urllib.parse.urlparse(cur).path.rsplit("/", 1)[-1]) or "fayl"
        return None, data, name, (ctype or "application/octet-stream")

    return "juda koʻp qayta yoʻnaltirish", None, None, None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Yoʻnaltirishni oʻzimiz boshqaramiz — har qadamda xostni tekshirish uchun."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None
