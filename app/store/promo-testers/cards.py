"""Testerlikka taklif — 5 ta kartochka 1080x1350 (Telegram/Instagram) + 1 ta hikoya 1080x1920."""
import os, base64
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, 'out'); os.makedirs(OUT, exist_ok=True)
def b64(p): return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(D, p), 'rb').read()).decode()
def svg(p): return open(os.path.join(D, p)).read()

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:'Inter','Inter Display',sans-serif;overflow:hidden;color:#fff;-webkit-font-smoothing:antialiased}
.c{position:relative;width:1080px;height:1350px;padding:72px 72px 64px;overflow:hidden}
.blob{position:absolute;border-radius:50%;filter:blur(2px);opacity:.18;background:#fff}
.top{display:flex;align-items:center;gap:22px}
.top img{width:84px;height:84px;border-radius:22px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.top .n{font:700 40px/1.1 'Inter Display','Inter';letter-spacing:-.5px}
.top .s{font:500 22px/1.3 'Inter';opacity:.85;margin-top:4px}
.pill{display:inline-block;margin-top:46px;padding:12px 22px;border-radius:999px;background:rgba(255,255,255,.16);border:1.5px solid rgba(255,255,255,.35);font:600 22px/1 'Inter';letter-spacing:.3px}
h1{font:800 70px/1.04 'Inter Display','Inter';letter-spacing:-1.6px;margin-top:26px}
h1 em{font-style:normal;color:var(--hl)}
.lead{font:500 27px/1.4 'Inter';opacity:.92;margin-top:20px;max-width:560px}
.feat{list-style:none;margin-top:38px;display:flex;flex-direction:column;gap:18px;max-width:420px}
.feat li{display:flex;gap:16px;align-items:flex-start;font:500 24px/1.35 'Inter'}
.feat li b{font-weight:700}
.ck{flex:none;width:38px;height:38px;border-radius:12px;background:rgba(255,255,255,.18);display:grid;place-items:center;font:700 20px/1 'Inter'}
.phone{position:absolute;width:372px;height:780px;border-radius:52px;background:#0d0d10;padding:12px;box-shadow:0 40px 80px rgba(0,0,0,.35),0 0 0 2px rgba(255,255,255,.08) inset}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:41px;display:block}
.p1{right:56px;top:250px;transform:rotate(3deg)}
.two .p1{width:350px;height:735px;top:270px}
.p2{right:250px;top:400px;transform:rotate(-5deg);width:300px;height:630px}
.foot{position:absolute;left:72px;right:72px;bottom:60px;display:flex;align-items:center;gap:26px;background:#fff;color:#16161a;border-radius:30px;padding:22px 26px;box-shadow:0 20px 50px rgba(0,0,0,.25)}
.qr{flex:none;width:132px;height:132px}
.qr svg{width:100%;height:100%}
.ft{flex:1}
.ft .k{font:700 26px/1.2 'Inter';}
.ft .u{font:600 21px/1.3 'Inter';color:var(--bc);margin-top:6px;word-break:break-all}
.ft .h{font:500 19px/1.35 'Inter';color:#55555f;margin-top:8px}
.badge{flex:none;text-align:center;padding:14px 18px;border-radius:20px;background:var(--bc);color:#fff;font:800 30px/1 'Inter Display';}
.badge small{display:block;font:600 15px/1.2 'Inter';opacity:.9;margin-top:6px}
"""

def page(body, bg, bc, hl='#FFE08A'):
    return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=c style='background:{bg};--bc:{bc};--hl:{hl}'>{body}</div></body></html>"

def foot(app, label, hint):
    return (f"<div class=foot><div class=qr>{svg('qr_'+app+'.svg')}</div><div class=ft><div class=k>{label}</div>"
            f"<div class=u>play.google.com/apps/testing/uz.ovoza.{app}</div><div class=h>{hint}</div></div>"
            "<div class=badge>14<small>kun sinov</small></div></div>")

HINT = 'Avval @Ovoza1_bot ga Gmail manzilingizni yuboring — tasdiqlangach havola ishlaydi'
CARDS = {}

# 1 — muqova
CARDS['01_taklif'] = page(f"""
<div class=blob style="width:620px;height:620px;right:-180px;top:-160px"></div>
<div class=blob style="width:380px;height:380px;left:-140px;bottom:220px;opacity:.10"></div>
<div class=top><img src="{b64('icon_ovoza.png')}"><div><div class=n>Ovoza</div><div class=s>oʻzbekcha nutq texnologiyalari</div></div></div>
<div class=pill>YOPIQ SINOV · TESTERLAR KERAK</div>
<h1>Uchta yangi ilovani <em>birinchilardan</em> boʻlib sinang</h1>
<p class=lead>Oʻzbekcha ovoz, diktovka va lugʻat — endi alohida ilovalarda. Google Playʼga chiqishi uchun 12 tester 14 kun sinashi kerak.</p>
<div style="display:flex;gap:22px;margin-top:54px">
 {''.join(f'<div style="flex:1;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.25);border-radius:30px;padding:26px 24px"><img src="{b64("icon_"+a+".png")}" style="width:76px;height:76px;border-radius:20px"><div style="font:700 28px/1.15 Inter;margin-top:18px">{n}</div><div style="font:500 20px/1.35 Inter;opacity:.85;margin-top:8px">{d}</div></div>' for a,n,d in [('reader','Reader','Kitob va hujjatlarni tinglang'),('english','English','Ingliz tili kuniga 10 daqiqa'),('diary','Diary','Kundalik va kalendar ovoz bilan')])}
</div>
<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:40px">{''.join(f'<span style="padding:14px 22px;border-radius:999px;background:rgba(255,255,255,.14);border:1.5px solid rgba(255,255,255,.3);font:600 23px/1 Inter">{t}</span>' for t in ['🎙 Oʻzbekcha diktovka','🔊 Jonli ovoz, internetsiz','📚 387 000 soʻzlik lugʻat','📅 Google · Outlook kalendari','🔐 Maʼlumotlar shifrlangan'])}</div>
<div class=foot style="bottom:60px"><div class=qr>{svg('qr_bot.svg')}</div><div class=ft><div class=k>Qoʻshilish: @Ovoza1_bot</div><div class=u style="color:#0B7A5F">t.me/Ovoza1_bot</div><div class=h>Gmail manzilingizni yuboring → tasdiqlangach 3 ta havola keladi</div></div><div class=badge style="background:#0B7A5F">12<small>tester kerak</small></div></div>
""", 'linear-gradient(150deg,#0B7A5F 0%,#0E5E7E 100%)', '#0B7A5F')

# 2 — Reader
CARDS['02_reader'] = page(f"""
<div class=blob style="width:560px;height:560px;right:-200px;top:-120px"></div>
<div class=top><img src="{b64('icon_reader.png')}"><div><div class=n>Ovoza Reader</div><div class=s>kitob · hujjat · audio</div></div></div>
<h1 style="margin-top:44px;max-width:560px">Kitobni <em>tinglang</em>, soʻzni bir bosishda bilib oling</h1>
<ul class=feat>
<li><span class=ck>✓</span><span><b>PDF, EPUB, DjVu, FB2</b> — oʻzbekcha jonli ovozda, internetsiz</span></li>
<li><span class=ck>✓</span><span>Soʻzga bosing — <b>tarjima darhol</b>, 387 ming soʻzlik lugʻat</span></li>
<li><span class=ck>✓</span><span>Uyqu taymeri, xatchoʻp, qalam va izohlar</span></li>
<li><span class=ck>✓</span><span>Skaner qilingan sahifani matnga aylantirish (OCR)</span></li>
</ul>
<div class="phone p1"><img src="{b64('shots/reader-card.png')}"></div>
{foot('reader', 'Ovoza Reader — testerlikka qoʻshiling', HINT)}
""", 'linear-gradient(155deg,#2F6BD8 0%,#1B3F8F 100%)', '#2F6BD8')

# 3 — English
CARDS['03_english'] = page(f"""<div class=two>
<div class=blob style="width:560px;height:560px;right:-200px;top:-120px"></div>
<div class=top><img src="{b64('icon_english.png')}"><div><div class=n>Ovoza English</div><div class=s>ingliz tili · oʻzbekcha tushuntirish</div></div></div>
<h1 style="margin-top:44px;max-width:470px;font-size:64px">Ingliz tili — <em>kuniga 10 daqiqa</em></h1>
<ul class=feat>
<li><span class=ck>✓</span><span><b>Kunlik reja:</b> 5 yangi soʻz, talaffuz, tinglash</span></li>
<li><span class=ck>✓</span><span><b>Talaffuz bahosi</b> — qaysi tovush xato, maslahat bilan</span></li>
<li><span class=ck>✓</span><span>Katta lugʻat: inglizcha–oʻzbekcha–ruscha, misollar</span></li>
<li><span class=ck>✓</span><span>«Bugun takrorlash» — soʻzlar 1·3·7·14·30 kunda qaytadi</span></li>
</ul>
<div class="phone p2"><img src="{b64('shots/english-big.png')}"></div>
<div class="phone p1"><img src="{b64('shots/english-plan.png')}"></div>
</div>{foot('english', 'Ovoza English — testerlikka qoʻshiling', HINT)}
""", 'linear-gradient(155deg,#E2683A 0%,#A8361A 100%)', '#D9572B', '#FFF0B3')

# 4 — Diary
CARDS['04_diary'] = page(f"""<div class=two>
<div class=blob style="width:560px;height:560px;right:-200px;top:-120px"></div>
<div class=top><img src="{b64('icon_diary.png')}"><div><div class=n>Ovoza Diary</div><div class=s>kundalik · kalendar · ovoz</div></div></div>
<h1 style="margin-top:44px;max-width:470px;font-size:64px">Kundalikni <em>gapirib yozing</em></h1>
<ul class=feat>
<li><span class=ck>✓</span><span>Oʻzbekcha nutq shu zahoti matnga — <b>tinish belgilari bilan</b></span></li>
<li><span class=ck>✓</span><span><b>Kalendar:</b> Google va Outlook bilan sinxron</span></li>
<li><span class=ck>✓</span><span>«Ertaga soat 10 da shifokor» — <b>tadbir ovoz bilan</b></span></li>
<li><span class=ck>✓</span><span>Kayfiyat, teglar, haftalik xulosa, shifrlangan zaxira</span></li>
</ul>
<div class="phone p2"><img src="{b64('shots/diary-note.png')}"></div>
<div class="phone p1"><img src="{b64('shots/diary-cal.png')}"></div>
</div>{foot('diary', 'Ovoza Diary — testerlikka qoʻshiling', HINT)}
""", 'linear-gradient(155deg,#8A4FD8 0%,#4E2A93 100%)', '#8A4FD8')

# 5 — qanday qoʻshilish
STEPS = [('1', 'Botga yozing', '<b>@Ovoza1_bot</b> → «Tester boʻlish» → Gmail manzilingiz (Play Marketʼdagi)'),
         ('2', 'Tasdiqni kuting', 'Gmail roʻyxatga qoʻshilgach, bot 3 ta havolani yuboradi'),
         ('3', 'Havolani oching', '«Стать тестировщиком / Become a tester» → Play Marketʼdan oʻrnating'),
         ('4', '14 kun saqlang', 'Ilovani oʻchirmang, foydalaning, fikringizni botga yozing')]
CARDS['05_qadamlar'] = page(f"""
<div class=blob style="width:620px;height:620px;right:-220px;top:-180px"></div>
<div class=top><img src="{b64('icon_ovoza.png')}"><div><div class=n>Qanday qoʻshilaman?</div><div class=s>4 qadam · 3 daqiqa</div></div></div>
<div style="margin-top:56px;display:flex;flex-direction:column;gap:22px">
{''.join(f'<div style="display:flex;gap:24px;align-items:center;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.22);border-radius:28px;padding:26px 28px"><div style="flex:none;width:72px;height:72px;border-radius:22px;background:#fff;color:#0B7A5F;display:grid;place-items:center;font:800 36px/1 Inter Display">{n}</div><div><div style="font:700 31px/1.15 Inter">{t}</div><div style="font:500 22px/1.4 Inter;opacity:.9;margin-top:6px">{d}</div></div></div>' for n,t,d in STEPS)}
</div>
<div style="position:absolute;left:72px;right:72px;bottom:300px;font:600 22px/1.3 Inter;opacity:.9;text-align:center">Tasdiqdan keyin telefoningiz kamerasi bilan skanerlang</div>
<div style="position:absolute;left:72px;right:72px;bottom:60px;display:flex;gap:18px">
{''.join(f'<div style="flex:1;background:#fff;color:#16161a;border-radius:26px;padding:20px;text-align:center"><div style="width:150px;height:150px;margin:0 auto">{svg("qr_"+a+".svg")}</div><div style="display:flex;align-items:center;justify-content:center;gap:10px;margin-top:14px"><img src="{b64("icon_"+a+".png")}" style="width:34px;height:34px;border-radius:9px"><b style="font:700 22px Inter">{n}</b></div></div>' for a,n in [('reader','Reader'),('english','English'),('diary','Diary')])}
</div>
""", 'linear-gradient(150deg,#0B7A5F 0%,#0E5E7E 100%)', '#0B7A5F')

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, html in CARDS.items():
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        pg.set_content(html); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUT, name + '.png')); pg.close(); print('ok', name)
    b.close()
