"""19.12.2026 — Ovoza 11.14.0 leafletlari: 4 ta karta 1080x1350 (bot, kanal, Instagram, TEHNIKUM)."""
import os, base64
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, 'out1114'); os.makedirs(OUT, exist_ok=True)
def b64(p): return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(D, p), 'rb').read()).decode()
def svg(p): return open(os.path.join(D, 'src', p)).read()

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:'Inter','Inter Display',sans-serif;overflow:hidden;color:#fff;-webkit-font-smoothing:antialiased}
.c{position:relative;width:1080px;height:1350px;padding:72px 72px 64px;overflow:hidden}
.blob{position:absolute;border-radius:50%;filter:blur(2px);opacity:.18;background:#fff;z-index:0}
.top,h1,.lead,.feat,.chart,.tags,.box,.steps{position:relative;z-index:2}
.top{display:flex;align-items:center;gap:22px}
.top img{width:84px;height:84px;border-radius:22px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.top .n{font:700 40px/1.1 'Inter Display','Inter';letter-spacing:-.5px}
.top .s{font:500 22px/1.3 'Inter';opacity:.85;margin-top:4px}
.pill{display:inline-block;margin-top:40px;padding:12px 22px;border-radius:999px;background:rgba(255,255,255,.16);border:1.5px solid rgba(255,255,255,.35);font:600 22px/1 'Inter';letter-spacing:.3px}
h1{font:800 70px/1.04 'Inter Display','Inter';letter-spacing:-1.6px;margin-top:24px}
h1 em{font-style:normal;color:var(--hl)}
.lead{font:500 27px/1.4 'Inter';opacity:.92;margin-top:18px;max-width:830px}
.feat{list-style:none;margin-top:34px;display:flex;flex-direction:column;gap:16px}
.feat li{display:flex;gap:16px;align-items:flex-start;font:500 25px/1.35 'Inter'}
.feat li b{font-weight:700}
.ck{flex:none;width:38px;height:38px;border-radius:12px;background:rgba(255,255,255,.18);display:grid;place-items:center;font:700 20px/1 'Inter'}
.foot{position:absolute;left:72px;right:72px;bottom:60px;display:flex;align-items:center;gap:26px;background:#fff;color:#16161a;border-radius:30px;padding:22px 26px;box-shadow:0 20px 50px rgba(0,0,0,.25)}
.qr{flex:none;width:132px;height:132px}
.qr svg{width:100%;height:100%}
.ft{flex:1}
.ft .k{font:700 27px/1.2 'Inter'}
.ft .u{font:600 21px/1.3 'Inter';color:var(--bc);margin-top:6px;word-break:break-all}
.ft .h{font:500 19px/1.35 'Inter';color:#55555f;margin-top:8px}
.badge{flex:none;text-align:center;padding:14px 18px;border-radius:20px;background:var(--bc);color:#fff;font:800 30px/1 'Inter Display'}
.badge small{display:block;font:600 15px/1.2 'Inter';opacity:.9;margin-top:6px}
/* diagramma */
.chart{margin-top:30px;display:flex;flex-direction:column;gap:26px}
.lg{display:flex;gap:26px;margin-top:26px;font:600 21px/1 'Inter';opacity:.9;align-items:center}
.lg b{display:inline-block;width:26px;height:16px;border-radius:5px;vertical-align:-2px;margin-right:9px}
.box{margin-top:30px;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.25);border-radius:28px;padding:24px 28px}
.steps{margin-top:28px;display:flex;flex-direction:column;gap:14px}
.row .lb{font:700 26px/1 'Inter';margin-bottom:12px;display:flex;justify-content:space-between;align-items:baseline}
.row .lb i{font-style:normal;font:600 22px/1 'Inter';opacity:.8}
.track{position:relative;height:56px;border-radius:14px;background:rgba(255,255,255,.14);overflow:hidden}
.old{position:absolute;left:0;top:0;height:56px;background:rgba(255,255,255,.3);display:flex;align-items:center;justify-content:flex-end;padding-right:14px;font:600 20px/1 'Inter';opacity:.9}
.new{position:absolute;left:0;top:0;height:56px;background:var(--hl);color:#10231d;border-radius:14px;display:flex;align-items:center;justify-content:flex-end;padding-right:14px;font:800 22px/1 'Inter'}
.tags{display:flex;flex-wrap:wrap;gap:13px;margin-top:32px}
.tags span{padding:13px 20px;border-radius:999px;background:rgba(255,255,255,.14);border:1.5px solid rgba(255,255,255,.3);font:600 22px/1 'Inter'}
"""
def page(body, bg, bc, hl='#FFE08A'):
    return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=c style='background:{bg};--bc:{bc};--hl:{hl}'>{body}</div></body></html>"

GREEN = 'linear-gradient(150deg,#0B7A5F 0%,#0E5E7E 100%)'
WER = [('Oʻzbekcha', 28.8, 11.1), ('Ruscha', 21.8, 8.5), ('Inglizcha', 22.7, 9.1)]
def chart():
    r = ''
    for name, o, n in WER:
        r += (f'<div class=row><div class=lb><span>{name}</span><i>{str(o).replace(".",",")} % → <b style="color:#FFE08A">{str(n).replace(".",",")} %</b></i></div>'
              f'<div class=track><div class=old style="width:{o/28.8*100:.0f}%">{str(o).replace(".",",")} %</div>'
              f'<div class=new style="width:{n/28.8*100:.0f}%">{str(n).replace(".",",")} %</div></div></div>')
    return f'<div class=chart>{r}</div>'

C = {}

# 1 — Yangi dvijok (bot + kanal + IG slayd 1)
C['1_dvijok'] = page(f"""
<div class=blob style="width:620px;height:620px;right:-180px;top:-160px"></div>
<div class=blob style="width:380px;height:380px;left:-150px;bottom:260px;opacity:.10"></div>
<div class=top><img src="{b64('src/icon_ovoza.png')}"><div><div class=n>Ovoza 11.14.0</div><div class=s>oʻzbekcha nutq texnologiyalari</div></div></div>
<div class=pill>YANGI TANISH DVIJOGI · 19.12.2026</div>
<h1>Xatolar <em>3 barobar</em> kamaydi</h1>
<p class=lead>Har 100 soʻzdan 29 tasini xato eshitardi — endi 11 tasini. Google FLEURS sinov toʻplamida oʻlchandi.</p>
{chart()}
<div class=lg><span><b style="background:rgba(255,255,255,.3)"></b>avval (Vosk)</span><span><b style="background:#FFE08A"></b>hozir (tinyasr)</span></div>
<div class=tags>{''.join(f'<span>{t}</span>' for t in ['Tinish belgilari va bosh harflar','Internetsiz ishlaydi','Model 102 MB → 34 MB','Mutlaqo bepul'])}</div>
<div style="position:relative;z-index:2;margin-top:34px;font:500 23px/1.45 Inter;opacity:.9;max-width:900px">Eski Vosk dvijogi oʻrniga tinyasr qoʻyildi. Avval matn kichik harfda, vergulsiz chiqardi — endi tinish belgilari va bosh harflar oʻzi qoʻyiladi.</div>
<div class=foot><div class=qr>{svg('qr_play_ovoza.svg')}</div><div class=ft><div class=k>Play Marketʼdan yangilang</div>
<div class=u style="color:#0B7A5F">Ovoza: Voice to Text &amp; Reader</div><div class=h>Raqamlar sokin muhitda oʻlchangan — shovqinda natija boshqacha boʻlishi mumkin</div></div>
<div class=badge style="background:#0B7A5F">3×<small>kam xato</small></div></div>
""", GREEN, '#0B7A5F')

# 2 — 12 tester kerak (bot + kanal + IG slayd 3)
APPS = [('reader', 'Reader', 'Kitob va PDFʼni oʻzbekcha ovozda tinglash', '0 / 12'),
        ('english', 'English', 'Ingliz tili kuniga 10 daqiqa, talaffuz bahosi', '0 / 12'),
        ('diary', 'Diary', 'Kundalikni gapirib yozish, kalendar', '1 / 12')]
STEPS = [('1', 'Botga Gmail yuboring', '@Ovoza1_bot → Play Marketʼga ulangan Gmail manzilingiz'),
         ('2', '«Become a tester»', 'Tasdiq kelgach, bot yuborgan havolani oʻsha Gmail bilan oching'),
         ('3', '14 kun oʻchirmang', 'Haftada 2–3 marta ochib qoʻyish kifoya')]
C['2_testerlar'] = page(f"""
<div class=blob style="width:620px;height:620px;right:-220px;top:-180px"></div>
<div class=top><img src="{b64('src/icon_ovoza.png')}"><div><div class=n>Testerlar kerak</div><div class=s>Ovoza oilasi · yopiq sinov</div></div></div>
<div class=pill style="margin-top:34px">GOOGLE TALABI: 12 TESTER × 14 KUN</div>
<h1 style="font-size:62px;margin-top:20px">Uchta ilova <em>eshik oldida</em></h1>
<p class=lead style="margin-top:14px;font-size:25px">Ish tayyor, lekin Play Marketʼga chiqa olmayapti. Eshikni siz ochasiz.</p>
<div style="display:flex;gap:20px;margin-top:30px">
{''.join(f'<div style="flex:1;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.25);border-radius:30px;padding:24px 22px"><img src="{b64("src/icon_"+a+".png")}" style="width:72px;height:72px;border-radius:19px"><div style="font:700 27px/1.15 Inter;margin-top:16px">{n}</div><div style="font:500 19px/1.35 Inter;opacity:.85;margin-top:8px;min-height:74px">{d}</div><div style="margin-top:6px;display:inline-block;padding:8px 16px;border-radius:999px;background:#FFE08A;color:#10231d;font:800 22px/1 Inter">{s}</div></div>' for a, n, d, s in APPS)}
</div>
<div class=steps style="margin-top:26px;gap:12px">
{''.join(f'<div style="display:flex;gap:20px;align-items:center;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.22);border-radius:22px;padding:15px 20px"><div style="flex:none;width:54px;height:54px;border-radius:17px;background:#fff;color:#0B7A5F;display:grid;place-items:center;font:800 28px/1 Inter Display">{n}</div><div><div style="font:700 25px/1.15 Inter">{t}</div><div style="font:500 19px/1.35 Inter;opacity:.9;margin-top:4px">{d}</div></div></div>' for n, t, d in STEPS)}
</div>
<div class=foot><div class=qr>{svg('qr_bot.svg')}</div><div class=ft><div class=k>Qoʻshilish: @Ovoza1_bot</div>
<div class=u style="color:#0B7A5F">t.me/Ovoza1_bot</div><div class=h>🎁 14 kun sinaganlarga — Ovoza English (IELTS) kurslari butunlay bepul</div></div>
<div class=badge style="background:#0B7A5F">23<small>tester kerak</small></div></div>
""", GREEN, '#0B7A5F')

# 3 — Ibrat doda (Instruktor.ai kanal + Instagram)
C['3_ibrat'] = f"""<html><head><meta charset=utf-8><style>{CSS}
body{{color:#14213d}}</style></head><body><div class=c style="background:#f3f5f9;--bc:#14213d;--hl:#0B7A5F">
<div style="position:absolute;right:-220px;top:-200px;width:700px;height:700px;border-radius:50%;background:#e6ecf7"></div>
<div class=top style="color:#14213d"><img src="{b64('src/icon_ovoza.png')}"><div><div class=n>Instruktor.ai</div><div class=s style="opacity:.7">Ibrat doda tavsiya qiladi</div></div></div>
<div class=pill style="background:#14213d;border-color:#14213d;color:#fff">SHOGIRDLAR, BIR ISHIM TUSHDI</div>
<h1 style="max-width:620px">Ovozaʼning <em>qulogʻi</em> almashtirildi</h1>
<p class=lead style="max-width:560px;opacity:1;color:#3c4a66">Avval har 100 soʻzdan 29 tasini xato eshitardi. Endi — 11 tasini. Vergul, nuqta va bosh harflarni ham oʻzi qoʻyadi.</p>
<ul class=feat style="max-width:560px;color:#14213d">
<li><span class=ck style="background:#0B7A5F;color:#fff">✓</span><span>Oʻzbek, rus va ingliz tilida — <b>internetsiz</b></span></li>
<li><span class=ck style="background:#0B7A5F;color:#fff">✓</span><span>Model 3 barobar kichik: <b>102 MB → 34 MB</b></span></li>
<li><span class=ck style="background:#0B7A5F;color:#fff">✓</span><span>Ovoza endi <b>mutlaqo bepul</b></span></li>
</ul>
<div style="margin-top:30px;max-width:560px;background:#fff;border:2px solid #e1e6f0;border-radius:26px;padding:24px 26px">
<div style="font:800 28px/1.2 Inter;color:#14213d">Ammo bir muammo bor</div>
<div style="font:500 22px/1.4 Inter;color:#3c4a66;margin-top:8px">Ovozaʼning 3 ta ukasi Playʼga chiqishi uchun <b>12 kishi 14 kun</b> sinashi kerak. Hozir: Reader 0/12 · English 0/12 · Diary 1/12.</div></div>
<img src="{b64('ibrat/ibrat_cut.png')}" style="position:absolute;right:-150px;bottom:140px;width:560px">
<div style="position:absolute;left:0;right:0;bottom:0;height:170px;background:#14213d;color:#fff;display:flex;align-items:center;gap:26px;padding:0 72px">
<div style="flex:none;width:118px;height:118px;background:#fff;border-radius:16px;padding:8px">{svg('qr_bot_instruktorai.svg')}</div>
<div style="font:700 31px/1.25 Inter">Testga qoʻshilish: <span style="background:#FFC447;color:#14171f;padding:2px 12px;border-radius:10px">@Ovoza1_bot</span>
<div style="font:500 21px/1.35 Inter;opacity:.85;margin-top:7px">Gmail yuboring → 3 ta havola · 🎁 14 kun sinaganlarga IELTS kurslari butunlay bepul</div></div>
</div></div></body></html>"""

# 4 — TEHNIKUM / IT oʻquvchilari
C['4_tehnikum'] = page(f"""
<div class=blob style="width:600px;height:600px;right:-200px;top:-180px;opacity:.10"></div>
<div class=top><img src="{b64('src/icon_ovoza.png')}"><div><div class=n>Ovoza 11.14.0</div><div class=s>Android · oflayn nutqni tanish</div></div></div>
<div class=pill style="margin-top:32px">TEHNIKUM BITIRUVCHILARIGA</div>
<h1 style="font-size:64px;margin-top:20px">Vosk oʻrniga <em>tinyasr</em></h1>
<p class=lead style="margin-top:14px;font-size:25px">Kursdan keyin qilgan ishim: oʻzbekcha diktovka ilovasining dvijogi butunlay almashtirildi.</p>
<ul class=feat style="margin-top:26px;gap:13px;font-size:24px">
<li><span class=ck>▸</span><span>Dvijok: <b>Rust + Zipformer2 (int4)</b>, arm64-v8a va armeabi-v7a uchun NDK bilan yigʻilib, <b>JNI</b> orqali Javaʼga ulandi</span></li>
<li><span class=ck>▸</span><span>Oʻzbekcha xato <b>28,8 % → 11,1 %</b> (FLEURS), model <b>102 MB → 34 MB</b></span></li>
<li><span class=ck>▸</span><span>Tinish belgilari va bosh harflar — modelning oʻzidan</span></li>
<li><span class=ck>▸</span><span>Butunlay oflayn: nutq serverga yuborilmaydi</span></li>
</ul>
<div class=box style="margin-top:24px;padding:20px 26px">
<div style="font:800 28px/1.2 Inter">Yordam kerak boʻlgan joy</div>
<div style="font:500 22px/1.4 Inter;opacity:.92;margin-top:8px">Reader, English va Diary Playʼga chiqishi uchun Google har biridan <b>12 tester 14 kun</b> talab qiladi. Hozir 0, 0 va 1 ta tester bor.</div></div>
<div class=steps style="margin-top:20px;gap:10px">
{''.join(f'<div style="display:flex;gap:18px;align-items:center;background:rgba(255,255,255,.10);border:1.5px solid rgba(255,255,255,.20);border-radius:20px;padding:11px 18px"><div style="flex:none;width:48px;height:48px;border-radius:15px;background:#8FD8C2;color:#0F1C3A;display:grid;place-items:center;font:800 26px/1 Inter Display">{n}</div><div><div style="font:700 24px/1.15 Inter">{t}</div><div style="font:500 18px/1.3 Inter;opacity:.9;margin-top:3px">{d}</div></div></div>' for n, t, d in STEPS)}
</div>
<div class=foot><div class=qr>{svg('qr_bot_tehnikum.svg')}</div><div class=ft><div class=k>@Ovoza1_bot → Gmail → Become a tester</div>
<div class=u style="color:#1B3F8F">ovoza.cloud/ovoza/testlar</div><div class=h>Androidingiz boʻlsa, 2 daqiqa vaqt kifoya. Fikr va xatolarni botga yozing.</div></div>
<div class=badge style="background:#1B3F8F">2<small>daqiqa</small></div></div>
""", 'linear-gradient(155deg,#243B6B 0%,#0F1C3A 100%)', '#1B3F8F', '#8FD8C2')

# 5 — Shaxsiy taklif (Playʼdan pochta bilan roʻyxatdan oʻtgan foydalanuvchilarga)
C['5_taklif'] = page(f"""
<div class=blob style="width:640px;height:640px;right:-200px;top:-190px"></div>
<div class=blob style="width:360px;height:360px;left:-140px;bottom:300px;opacity:.10"></div>
<div class=top><img src="{b64('src/icon_ovoza.png')}"><div><div class=n>Ovoza 11.14.0</div><div class=s>oʻzbekcha nutq texnologiyalari</div></div></div>
<div class=pill>SHAXSIY TAKLIF · DASTLABKI FOYDALANUVCHILARGA</div>
<h1>Siz <em>birinchilardansiz</em></h1>
<p class=lead>Ovozaʼga hisob ochgan sanoqli odamdan birisiz. Shuning uchun yangi ilovalarni sinash imkoniyati avval sizga berilmoqda.</p>
{chart()}
<div class=lg><span><b style="background:rgba(255,255,255,.3)"></b>avval</span><span><b style="background:#FFE08A"></b>hozir</span></div>
<div style="display:flex;gap:18px;margin-top:30px;position:relative;z-index:2">
{''.join(f'<div style="flex:1;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.25);border-radius:26px;padding:20px 18px;text-align:center"><img src="{b64("src/icon_"+a+".png")}" style="width:64px;height:64px;border-radius:17px"><div style="font:700 25px/1.15 Inter;margin-top:12px">{n}</div><div style="font:500 18px/1.3 Inter;opacity:.85;margin-top:6px">{d}</div></div>' for a, n, d in [("reader","Reader","Kitob va PDF tinglash"),("english","English","Talaffuz mashqi"),("diary","Diary","Gapirib yozish")])}
</div>
<div style="position:relative;z-index:2;margin-top:28px;font:600 25px/1.4 Inter">Uchalasi ham — va Ovozaʼning oʻzi ham — <span style="color:#FFE08A">butunlay bepul</span>.</div>
<div class=foot><div class=qr>{svg('qr_bot.svg')}</div><div class=ft><div class=k>Testerlikka qoʻshilish: @Ovoza1_bot</div>
<div class=u style="color:#0B7A5F">t.me/Ovoza1_bot</div><div class=h>Gmailʼingizni yuboring → 3 ta havola · kuniga bir marta ochish kifoya</div></div>
<div class=badge style="background:#0B7A5F">3<small>yangi ilova</small></div></div>
""", GREEN, '#0B7A5F')

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, html in C.items():
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        pg.set_content(html); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, name + '.png')); pg.close(); print('ok', name)
    b.close()
