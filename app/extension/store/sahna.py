# -*- coding: utf-8 -*-
"""Chrome Web Store uchun 1280x800 skrinshotlar.
Panel haqiqiy panel.html/panel.css dan olinadi — rasm bilan dastur bir xil koʻrinadi."""
import io, re, json, pathlib, sys
from playwright.sync_api import sync_playwright

KOK = pathlib.Path(__file__).resolve().parent
EXT = KOK.parent / "chrome"
CSS = (EXT / "panel.css").read_text("utf-8")
HTML = (EXT / "panel.html").read_text("utf-8")
TANA = re.search(r"<body>(.*?)</body>", HTML, re.S).group(1)
TANA = TANA.replace('<script src="panel.js"></script>', "")

MAQOLA = """<h1>Elektromobillar uchun utilizatsiya yigʻimi bekor qilinadi</h1>
<p class="meta">Iqtisodiyot · 25.12.2026 · 3 daqiqa oʻqish</p>
<p><mark>Oʻzbekistonda qiymati 20 ming dollargacha boʻlgan elektr va gibrid
avtomobillar importida utilizatsiya yigʻimini 2029-yilga qadar bekor qilish
rejalashtirilmoqda.</mark></p>
<p>Davlat rahbarining soʻzlariga koʻra, yashil energiyada harakatlanadigan
transportlarga beriladigan imtiyozlar koʻlami yanada kengaytiriladi. Xususan,
ishlab chiqarilganiga 10 yildan oshgan, metan uskunasi oʻrnatilgan transportdan
voz kechib, elektr yoki gibrid avtomobil sotib olgan haydovchilarga arzon kredit
va alohida subsidiya ajratish koʻzda tutilmoqda.</p>
<p>Mutaxassislar bu qaror ichki bozorda elektromobillar ulushini oshirishi va
zaryadlash infratuzilmasiga investitsiyalarni jalb qilishi mumkinligini
taʼkidlamoqda.</p>"""

SAHNA = """<!doctype html><html lang="uz"><head><meta charset="utf-8"><style>
*{box-sizing:border-box}
html,body{margin:0;width:1280px;height:800px;overflow:hidden;
 font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#171B2A}
body{background:radial-gradient(1100px 620px at 18%% -8%%,#D9F0E7 0%%,#EEF1F8 48%%,#E7EAF4 100%%)}
.cap{height:116px;display:flex;flex-direction:column;justify-content:center;padding:0 64px}
.cap h2{margin:0;font-size:32px;line-height:1.18;letter-spacing:-.025em;font-weight:700}
.cap p{margin:6px 0 0;font-size:16.5px;color:#4A5064;max-width:900px}
.win{position:absolute;left:64px;top:130px;width:1152px;height:652px;background:#fff;
 border-radius:14px 14px 0 0;box-shadow:0 28px 70px -24px rgba(23,27,42,.45),0 0 0 1px rgba(23,27,42,.07);
 overflow:hidden;display:flex;flex-direction:column}
.bar{height:44px;background:#EDEFF5;display:flex;align-items:center;gap:8px;padding:0 14px;
 border-bottom:1px solid #DDE0EA;flex:0 0 auto}
.dot{width:11px;height:11px;border-radius:50%%}
.url{flex:1;margin-left:10px;height:26px;background:#fff;border-radius:8px;border:1px solid #DDE0EA;
 display:flex;align-items:center;padding:0 11px;font-size:12.5px;color:#565B6E}
.pin{width:24px;height:24px;border-radius:7px;background:#0B7A5F;flex:0 0 auto;
 background-image:radial-gradient(circle at 50%% 50%%,#FFC447 0 22%%,transparent 23%%)}
.main{flex:1;display:flex;min-height:0}
.doc{flex:1;padding:30px 38px;overflow:hidden}
.doc h1{font-size:28px;line-height:1.22;margin:0 0 10px;letter-spacing:-.02em}
.doc .meta{color:#7A7F92;font-size:13.5px;margin:0 0 18px}
.doc p{margin:0 0 15px;font-size:15.5px;color:#2B3043}
.doc mark{background:#FFE89A;box-shadow:0 0 0 2px #FFE89A;border-radius:3px}
.pane{width:372px;flex:0 0 auto;border-left:1px solid #DDE0EA;background:#F6F7FB;overflow:hidden}
.pane .bd{padding:10px 14px;gap:9px}
.pane .grp{padding:9px 12px;border-radius:12px}
.pane .lbl{margin-bottom:6px}
.pane .hint,.pane .foot{display:none}
.pane .rows{gap:7px}
.pane .b{padding:9px 11px}
.pane input[type=range]{margin:1px 0 7px}
%(extra)s
</style>
<style>%(css)s</style></head><body>
<div class="cap"><h2>%(sarlavha)s</h2><p>%(tavsif)s</p></div>
<div class="win">
  <div class="bar">
    <span class="dot" style="background:#F2655A"></span><span class="dot" style="background:#F5BE4F"></span>
    <span class="dot" style="background:#5FC37A"></span>
    <span class="url">%(url)s</span><span class="pin"></span>
  </div>
  <div class="main">
    <div class="doc">%(maqola)s</div>
    <div class="pane">%(panel)s</div>
  </div>
</div>%(qoplama)s</body></html>"""


def panel(**kw):
    t = TANA
    t = t.replace('<section class="grp warn" id="perm" hidden>', '<section class="grp warn" id="perm" hidden style="display:none">')
    t = t.replace('>…</a>', '>' + kw.get("hisob", "Kirish →") + '</a>')
    t = t.replace('<select id="voice"></select>',
                  '<select id="voice"><option>' + kw.get("ovoz", "Nilufar (ayol) · tez") + '</option></select>')
    t = t.replace('<b id="spV">1.00×</b>', '<b id="spV">%s</b>' % kw.get("sp", "1.00×"))
    t = t.replace('<b id="ptV">1.00×</b>', '<b id="ptV">%s</b>' % kw.get("pt", "1.00×"))
    t = t.replace('value="1">\n    <label class="lbl">Ton', 'value="%s">\n    <label class="lbl">Ton' % kw.get("spv", "1"))
    t = t.replace('id="pt" min="0.75" max="1.35" step="0.01" value="1"',
                  'id="pt" min="0.75" max="1.35" step="0.01" value="%s"' % kw.get("ptv", "1"))
    t = t.replace('id="sp" min="0.6" max="2" step="0.05" value="1"',
                  'id="sp" min="0.6" max="2" step="0.05" value="%s"' % kw.get("spv", "1"))
    if kw.get("prog"):
        t = t.replace('<div class="prog" id="prog" hidden>', '<div class="prog" id="prog">')
        t = t.replace('<i id="bar"></i>', '<i id="bar" style="width:%s"></i>' % kw["prog"])
        t = t.replace('<small id="pt2">—</small>', '<small id="pt2">%s</small>' % kw.get("pt2", ""))
    if kw.get("tugma"):
        t = t.replace('>▶ Sahifani oʻqish<', '>%s<' % kw["tugma"])
        if kw.get("oqilmoqda"):
            t = t.replace('class="b pri" id="go"', 'class="b pri on" id="go"')
    if kw.get("msg"):
        t = t.replace('<p class="msg" id="msg"></p>', '<p class="msg" id="msg">%s</p>' % kw["msg"])
    if kw.get("ayol"):
        t = t.replace('<button type="button" data-j="" class="on">Hammasi</button>',
                      '<button type="button" data-j="">Hammasi</button>')
        t = t.replace('<button type="button" data-j="ayol">Ayol</button>',
                      '<button type="button" data-j="ayol" class="on">Ayol</button>')
    return t


SAHNALAR = [
    dict(nom="01-oqish",
         sarlavha="Istalgan sahifani ovoz bilan oʻqib beradi",
         tavsif="Oʻzbek, rus va ingliz tillarida. Oʻqilayotgan gap sahifada belgilanadi va ekranga suriladi.",
         panel=panel(tugma="■ Toʻxtatish", oqilmoqda=1, prog="38%", pt2="3 / 8 gap",
                     ovoz="Nilufar (ayol) · tez"),
         qoplama="", extra=""),
    dict(nom="02-nuqta",
         sarlavha="Qaysi joydan boshlashni sichqoncha bilan tanlaysiz",
         tavsif="«Boshlanish nuqtasi» tugmasini bosing va sahifada kerakli xatboshini bosing — oʻqish oʻsha yerdan boshlanadi.",
         panel=panel(msg="Sahifada kerakli joyni bosing…"),
         qoplama='<div class="tip">Qaysi joydan boshlashni bosing · Esc — bekor</div>',
         extra=""".doc p:nth-of-type(3){outline:2px dashed #0B7A5F;outline-offset:4px;border-radius:4px}
.doc mark{background:none;box-shadow:none}

.tip{position:absolute;left:390px;top:700px;transform:translateX(-50%);background:#171B2A;color:#fff;
 padding:11px 20px;border-radius:999px;font-size:15px;box-shadow:0 14px 34px rgba(0,0,0,.3)}"""),
    dict(nom="03-ovozlar",
         sarlavha="11 ta tabiiy ovoz — ayol va erkak",
         tavsif="Oʻzbek: Nilufar, Madina, Jasur, Bekzod va Ovoza modellari. Rus: Natasha, Denis. Ingliz: Linda, Mike.",
         panel=panel(ayol=1, ovoz="Madina (ayol) · tez"),
         qoplama='<div class="list"><div class="t">Oʻzbek · ayol</div>'
                 '<div class="i on">Nilufar (ayol) · tez</div><div class="i">Madina (ayol) · tez</div>'
                 '<div class="i">Ovoza ayol ovozi</div><div class="t">Oʻzbek · erkak</div>'
                 '<div class="i">Jasur (erkak) · tez</div><div class="i">Bekzod (erkak) · tez</div></div>',
         extra=""".list{position:absolute;right:92px;top:372px;width:300px;background:#fff;border-radius:12px;
 box-shadow:0 20px 50px -14px rgba(23,27,42,.4),0 0 0 1px rgba(23,27,42,.08);padding:7px;font-size:14px}
.list .t{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#7A7F92;padding:8px 10px 4px}
.list .i{padding:8px 10px;border-radius:8px}
.list .i.on{background:#0B7A5F;color:#fff;font-weight:600}"""),
    dict(nom="04-tezlik",
         sarlavha="Tezlik va ton — alohida sozlanadi",
         tavsif="Tezlik 0,6×–2×. Ton ovozni yoʻgʻonroq yoki ingichkaroq qiladi va tezlikka tegmaydi — bu kamdan-kam uchraydi.",
         panel=panel(sp="1.45×", spv="1.45", pt="1.12×", ptv="1.12", ovoz="Jasur (erkak) · tez"),
         qoplama="", extra=""),
    dict(nom="05-mp3",
         sarlavha="Butun sahifani MP3 qilib yuklab oling",
         tavsif="Maqola, hujjat yoki kitob bobini bitta MP3 fayl qilib saqlang — yoʻlda, mashinada, telefonda tinglang.",
         panel=panel(prog="100%", pt2="MP3: 8 / 8 gap · tayyor", msg="MP3 tayyor: Elektromobillar uchun utilizatsiya yigʻimi.mp3"),
         qoplama='<div class="dl"><b>Elektromobillar uchun utilizatsiya yigʻimi.mp3</b><span>4,2 MB · tugadi</span></div>',
         extra=""".pane .hd{position:relative;z-index:2;background:#F6F7FB}
.pane .bd{transform:translateY(-72px)}
.dl{position:absolute;left:112px;bottom:64px;background:#fff;border-radius:12px;padding:13px 17px;
 box-shadow:0 20px 50px -14px rgba(23,27,42,.4),0 0 0 1px rgba(23,27,42,.08);font-size:14px}
.dl b{display:block}.dl span{color:#7A7F92;font-size:12.5px}"""),
]


def main():
    out = KOK / "skrinshot"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
        for s in SAHNALAR:
            html = SAHNA % dict(css=CSS, maqola=MAQOLA, panel=s["panel"], url=s.get("url","misol.uz/yangiliklar/elektromobillar"),
                                sarlavha=s["sarlavha"], tavsif=s["tavsif"],
                                qoplama=s["qoplama"], extra=s["extra"])
            (out / (s["nom"] + ".html")).write_text(html, "utf-8")
            pg.goto((out / (s["nom"] + ".html")).as_uri())
            pg.wait_for_timeout(250)
            pg.screenshot(path=str(out / (s["nom"] + ".png")))
            print("tayyor:", s["nom"] + ".png")
        br.close()


main()
