# -*- coding: utf-8 -*-
"""Chrome Web Store promo plitkalari: 440x280 (kichik), 920x680 (katta), 1400x560 (marki)."""
import pathlib
from playwright.sync_api import sync_playwright

KOK = pathlib.Path(__file__).resolve().parent
OUT = KOK / "skrinshot"; OUT.mkdir(exist_ok=True)

SHABLON = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:%(w)spx;height:%(h)spx;overflow:hidden;
 font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff}
body{background:radial-gradient(900px 520px at 78%% 112%%,#12A37C 0%%,#0B7A5F 42%%,#07513F 100%%);
 display:flex;align-items:center;gap:%(gap)spx;padding:%(pad)spx}
.mark{width:%(m)spx;height:%(m)spx;border-radius:%(mr)spx;background:#0A6B53;flex:0 0 auto;position:relative;
 box-shadow:0 18px 44px -12px rgba(0,0,0,.5),inset 0 0 0 1px rgba(255,255,255,.14)}
.mark i{position:absolute;inset:0;display:block}
.mark i:before{content:"";position:absolute;left:50%%;top:50%%;width:%(r)spx;height:%(r)spx;
 margin:-%(r2)spx 0 0 -%(r2)spx;border-radius:50%%;border:%(rb)spx solid #FFC447}
.ray{position:absolute;left:50%%;top:50%%;width:%(rl)spx;height:%(rw)spx;background:#fff;border-radius:9px;
 transform-origin:0 50%%;opacity:.95}
h1{font-size:%(f1)spx;line-height:1.05;letter-spacing:-.03em;font-weight:700}
p{font-size:%(f2)spx;line-height:1.35;color:#D4EFE5;margin-top:%(mt)spx;max-width:%(pw)spx}
.tag{display:inline-flex;gap:8px;margin-top:%(mt2)spx;flex-wrap:wrap}
.tag span{font-size:%(f3)spx;background:rgba(255,255,255,.14);border-radius:999px;padding:%(tp)s}
</style></head><body>
<div class="mark"><i>%(rays)s</i></div>
<div><h1>%(t1)s</h1><p>%(t2)s</p>%(tags)s</div>
</body></html>"""


def rays(n, r0, r1, w):
    out = []
    for i in range(16):
        a = i * 22.5
        out.append('<span class="ray" style="transform:rotate(%.1fdeg) translateX(%dpx);width:%dpx;height:%dpx;margin-top:-%dpx"></span>'
                   % (a, r0, r1 - r0, w, w / 2))
    return "".join(out)


OLCHAM = [
    dict(nom="promo-440x280", w=440, h=280, pad=30, gap=20, m=92, mr=26, r=30, r2=15, rb=5,
         rl=1, rw=1, f1=30, f2=14.5, f3=11, mt=8, mt2=12, pw=250, tp="4px 10px",
         t1="Ovoza", t2="Istalgan sahifani oʻzbek, rus va ingliz ovozida oʻqib beradi",
         tags='<div class="tag"><span>11 ta ovoz</span><span>MP3</span><span>Tezlik va ton</span></div>',
         ro=(16, 33, 5)),
    dict(nom="promo-920x680", w=920, h=680, pad=70, gap=44, m=230, mr=64, r=76, r2=38, rb=12,
         rl=1, rw=1, f1=72, f2=26, f3=17, mt=18, mt2=26, pw=520, tp="8px 18px",
         t1="Ovoza", t2="Istalgan sahifani oʻzbek, rus va ingliz ovozida oʻqib beradi",
         tags='<div class="tag"><span>11 ta tabiiy ovoz</span><span>MP3 yuklab olish</span><span>Tezlik va ton</span></div>',
         ro=(40, 82, 12)),
    dict(nom="promo-1400x560", w=1400, h=560, pad=80, gap=54, m=250, mr=70, r=82, r2=41, rb=13,
         rl=1, rw=1, f1=84, f2=30, f3=19, mt=20, mt2=30, pw=820, tp="9px 20px",
         t1="Ovoza — sahifani ovoz bilan oʻqish", t2="Boshlanish nuqtasini tanlang, tezlik va tonni sozlang, butun sahifani MP3 qilib yuklab oling",
         tags='<div class="tag"><span>Oʻzbek · Rus · Ingliz</span><span>11 ta ovoz</span><span>MP3</span><span>Bepul</span></div>',
         ro=(44, 90, 13)),
]

with sync_playwright() as p:
    br = p.chromium.launch()
    for o in OLCHAM:
        d = dict(o); r0, r1, w = d.pop("ro"); nom = d.pop("nom")
        d["rays"] = rays(16, r0, r1, w)
        html = SHABLON % d
        f = OUT / (nom + ".html"); f.write_text(html, "utf-8")
        pg = br.new_page(viewport={"width": o["w"], "height": o["h"]}, device_scale_factor=1)
        pg.goto(f.as_uri()); pg.wait_for_timeout(180)
        pg.screenshot(path=str(OUT / (nom + ".png")))
        pg.close()
        print("tayyor:", nom + ".png")
    br.close()
