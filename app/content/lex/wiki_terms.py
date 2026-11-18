#!/usr/bin/env python3
"""Oʻzbek Vikipediyasining tillararo havolalaridan en→uz atamalar lugʻatini yigʻadi (CC BY-SA 4.0).

uzwiki-page.sql.gz      — sahifa raqami → oʻzbekcha nom
uzwiki-langlinks.sql.gz — sahifa raqami → inglizcha nom (ll_lang='en')
Natija: wiki_uz.json  {"photosynthesis": ["fotosintez"], …}

Faqat ishonchli juftliklar qoladi: bir-ikki soʻzli nomlar, raqamsiz va qavssiz,
atoqli ot emas (ingliz nomi kichik harf bilan ham uchraydigan soʻz) — shu bois
chiqish `lexcore` bosh soʻzlari bilan kesishtirib filtrlanadi.
"""
import gzip, json, re, sys

ROW = re.compile(r"\((\d+),(\d+),'((?:[^'\\]|\\.)*)'")          # page: id, ns, title
LL = re.compile(r"\((\d+),'([a-z-]{2,12})','((?:[^'\\]|\\.)*)'")  # langlinks: from, lang, title
UNESC = {"\\'": "'", '\\"': '"', "\\\\": "\\", "\\n": " ", "\\r": " ", "\\t": " "}
BAD = re.compile(r"[0-9()/:]|^List |^Category|^Template")


def unesc(s):
    for k, v in UNESC.items():
        s = s.replace(k, v)
    return s.replace("_", " ").strip()


def read_pages(path):
    titles = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:                      # qiymatlar INSERT qatoridan keyin alohida satrlarda keladi
            for pid, ns, t in ROW.findall(line):
                if ns == "0":
                    titles[int(pid)] = unesc(t)
    return titles


def read_links(path, titles):
    out = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            for frm, lang, t in LL.findall(line):
                if lang != "en":
                    continue
                uz = titles.get(int(frm))
                if uz:
                    out.setdefault(unesc(t), []).append(uz)
    return out


def main(page, ll, core, out):
    heads = {}
    for line in open(core, encoding="utf-8"):
        try:
            e = json.loads(line)
            heads[e["w"].lower()] = {p.get("pos") for p in e.get("p", [])}
        except Exception:
            pass
    pairs = read_links(ll, read_pages(page))
    res = {}
    for en, uzs in pairs.items():
        e = en.lower()
        pos = heads.get(e)
        if pos is None or BAD.search(en) or len(en) > 32 or en.count(" ") > 2:
            continue
        if not (pos - {"name"}):        # faqat atoqli ot (Budapest, Portsmouth) — lugʻatga kirmaydi
            continue
        seen = []
        plural_en = en.lower().endswith("s") and not en.lower().endswith("ss")
        for u in uzs:
            u = u.strip()
            if not u or BAD.search(u) or len(u) > 40:
                continue
            u = u[:1].lower() + u[1:]                     # maqola sarlavhasi bosh harf bilan boshlanadi
            if not plural_en and len(u) > 6:              # «vaksinalar» → «vaksina» (ingliz soʻzi birlikda boʻlsa)
                for suf in ("lari", "lar"):
                    if u.endswith(suf) and len(u) - len(suf) >= 4:
                        u = u[:-len(suf)]
                        break
            if u.lower() == e or u.lower().replace("ʻ", "'") == e:   # tarjima emas, shunchaki transliteratsiya
                continue
            if any(w[:1].isupper() for w in u.split()[1:]):           # «half Way Tree» kabi atoqli nomlar
                continue
            if u not in seen:
                seen.append(u)
        if seen:
            res[e] = seen[:3]
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"langlink_pairs": len(pairs), "kept": len(res)}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
