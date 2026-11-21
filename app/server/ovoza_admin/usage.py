"""11.13: ixtiyoriy anonim foydalanish statistikasi (ilova ext125) — kiruvchi maʼlumotni tekshirish (fastapi siz, sinovlanadi).

Ilova (faqat foydalanuvchi Sozlamalar → Maxfiylik da yoqsa) kuniga bir marta yuboradi:
    {"iid": "<32 hex — tasodifiy oʻrnatish ID>", "app": "ovoza|reader|english|diary", "ver": "11.13.0",
     "days": [{"d": "YYYY-MM-DD", "ev": {"scr:kr": 3, "srs_known": 12, ...}}]}
Matn, soʻz, fayl nomi, hisob yoki qurilma ID si qabul qilinmaydi: kalitlar faqat qisqa lotin identifikatorlar (≤ 41 belgi),
qiymatlar — butun son (0…100 000); boshqa maydonlar tashlab yuboriladi.
"""
import re

APPS = ("ovoza", "reader", "english", "diary")
IID = re.compile(r"^[0-9a-f]{32}$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_:.-]{1,40}$")
MAX_DAYS, MAX_KEYS, MAX_N = 14, 200, 100000


def parse(j):
    """→ (xato yoki None, iid, app, ver, [(sana, kalit, son), …])."""
    if not isinstance(j, dict):
        return "json", None, None, None, []
    iid = str(j.get("iid", ""))
    if not IID.match(iid) or iid == "0" * 32:
        return "iid", None, None, None, []
    app = str(j.get("app", ""))
    if app not in APPS:
        return "app", None, None, None, []
    days = j.get("days")
    if not isinstance(days, list):
        return "days", None, None, None, []
    ver = re.sub(r"[^0-9A-Za-z.+-]", "", str(j.get("ver", "")))[:20]
    rows = []
    for d in days[:MAX_DAYS]:
        if not isinstance(d, dict) or not DAY.match(str(d.get("d", ""))) or not isinstance(d.get("ev"), dict):
            continue
        for k, v in list(d["ev"].items())[:MAX_KEYS]:
            if not isinstance(k, str) or not KEY.match(k) or isinstance(v, bool) or not isinstance(v, (int, float)):
                continue
            rows.append((d["d"], k, max(0, min(int(v), MAX_N))))
    return None, iid, app, ver, rows
