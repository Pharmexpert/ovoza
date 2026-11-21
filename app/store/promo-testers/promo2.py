"""21.11: (1) 01-karta ruscha (TEHNIKUM.FAMILY), (2) Ibrat doda bilan Instruktor.ai uchun 1080x1350 karta."""
import os, re
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, 'out'); os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(D, 'cards.py'), encoding='utf-8').read()
exec(src[:src.index('CARDS = {}')])  # CSS, page(), b64(), svg()
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'); OUT = os.path.join(os.path.dirname(D), 'out')
C = {}

C['01_taklif_ru'] = page(f"""
<div class=blob style="width:620px;height:620px;right:-180px;top:-160px"></div>
<div class=blob style="width:380px;height:380px;left:-140px;bottom:220px;opacity:.10"></div>
<div class=top><img src="{b64('icon_ovoza.png')}"><div><div class=n>Ovoza</div><div class=s>узбекские речевые технологии</div></div></div>
<div class=pill>ЗАКРЫТЫЙ ТЕСТ · НУЖНЫ ТЕСТИРОВЩИКИ</div>
<h1 style="font-size:64px">Попробуйте <em>первыми</em> три новых приложения</h1>
<p class=lead style="font-size:25px">Узбекский голос, диктовка и словарь — теперь в отдельных приложениях. Для выхода в Google Play нужно 12 тестировщиков на 14 дней.</p>
<div style="display:flex;gap:22px;margin-top:36px">
 {''.join(f'<div style="flex:1;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.25);border-radius:30px;padding:26px 24px"><img src="{b64("icon_"+a+".png")}" style="width:76px;height:76px;border-radius:20px"><div style="font:700 28px/1.15 Inter;margin-top:18px">{n}</div><div style="font:500 20px/1.35 Inter;opacity:.85;margin-top:8px">{d}</div></div>' for a,n,d in [('reader','Reader','Книги и документы вслух узбекским голосом'),('english','English','Английский по 10 минут в день'),('diary','Diary','Дневник и календарь голосом')])}
</div>
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:28px">{''.join(f'<span style="padding:14px 22px;border-radius:999px;background:rgba(255,255,255,.14);border:1.5px solid rgba(255,255,255,.3);font:600 21px/1 Inter">{t}</span>' for t in ['🎙 Диктовка на узбекском','🔊 Живой голос офлайн','📚 Словарь на 387 000 слов','📅 Google · Outlook','🔐 Шифрование данных'])}</div>
<div class=foot style="bottom:48px"><div class=qr>{svg('qr_bot_tehnikum.svg')}</div><div class=ft><div class=k>Присоединиться: @Ovoza1_bot</div><div class=u style="color:#0B7A5F">t.me/Ovoza1_bot?start=tehnikum</div><div class=h>Укажите Gmail → после подтверждения бот пришлёт 3 ссылки</div></div><div class=badge style="background:#0B7A5F">12<small>тестеров</small></div></div>
""", 'linear-gradient(150deg,#0B7A5F 0%,#0E5E7E 100%)', '#0B7A5F')

def phone(img, style):
    return (f'<div style="position:absolute;{style};border-radius:44px;background:#0d0d10;padding:10px;'
            f'box-shadow:0 30px 60px rgba(20,30,60,.28)"><img src="{b64(img)}" style="width:100%;height:100%;'
            f'object-fit:cover;object-position:top;border-radius:35px;display:block"></div>')

C['ibrat_ovoza'] = f"""<html><head><meta charset=utf-8><style>{CSS}
body{{color:#14171f}} .c{{background:#FAFAFC}}
.brand{{display:inline-flex;align-items:center;gap:12px;background:#14213d;color:#fff;border-radius:999px;padding:14px 24px;font:700 24px/1 Inter}}
.brand i{{width:16px;height:16px;border-radius:50%;background:#f5b400;display:block}}
.tag{{display:inline-block;margin-top:34px;padding:12px 20px;border-radius:999px;background:#ff5a5f;color:#fff;font:700 21px/1 Inter;letter-spacing:.4px}}
h1{{color:#14171f;font-size:66px;margin-top:22px}} h1 em{{background:#f5b400;color:#14171f;padding:0 12px;border-radius:12px}}
.app{{display:flex;gap:18px;align-items:center;background:#f6f7fb;border:1.5px solid #e6e8f0;border-radius:26px;padding:18px 22px;width:560px}}
.app img{{width:64px;height:64px;border-radius:18px}} .app b{{font:700 26px/1.2 Inter}} .app span{{display:block;font:500 19px/1.35 Inter;color:#4a5160;margin-top:4px}}
</style></head><body><div class=c>
<div style="display:flex;justify-content:space-between;align-items:center"><div class=brand><i></i>Instruktor.ai</div><div style="font:600 22px Inter;color:#6b7280">Ibrat doda tavsiya qiladi</div></div>
<div class=tag>OʻZBEKCHA AI · 3 YANGI ILOVA</div>
<h1>Gapiring — <em>ilova</em><br>yozadi, oʻqiydi, oʻrgatadi</h1>
<p style="font:500 26px/1.45 Inter;color:#3b4252;margin-top:18px;max-width:600px">Ovoza oilasi: oʻzbekcha nutqni tushunadigan, internetsiz ishlaydigan ilovalar. Birinchi testerlardan boʻling!</p>
<div style="display:flex;flex-direction:column;gap:16px;margin-top:34px">
{''.join(f'<div class=app><img src="{b64("icon_"+a+".png")}"><div><b>{n}</b><span>{d}</span></div></div>' for a,n,d in [('reader','Ovoza Reader','PDF, EPUB, DjVu — oʻzbekcha jonli ovozda; soʻzga bosing — tarjima'),('english','Ovoza English','Kuniga 10 daqiqa: soʻzlar, talaffuz bahosi, eshitib yozish'),('diary','Ovoza Diary','Kundalikni gapirib yozing, tadbirlar kalendarga oʻzi tushadi')])}
</div>
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:28px;max-width:600px">{''.join(f'<span style="padding:12px 18px;border-radius:999px;background:#fff;border:1.5px solid #e1e4ec;font:600 20px/1 Inter;color:#14213d">{t}</span>' for t in ['🎙 Oʻzbekcha diktovka','🔊 Internetsiz ovoz','📚 387 ming soʻz','📅 Google · Outlook','🔐 Shifrlangan'])}</div>
<img src="{b64('../ibrat/ibrat_cut.png')}" style="position:absolute;right:-170px;bottom:150px;width:600px">
<div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:#14213d;color:#fff;display:flex;align-items:center;gap:26px;padding:0 72px">
<div style="flex:none;width:108px;height:108px;background:#fff;border-radius:16px;padding:8px">{svg('qr_bot_instruktorai.svg')}</div>
<div style="font:700 30px/1.25 Inter">Testga qoʻshilish: <span style="background:#f5b400;color:#14171f;padding:2px 12px;border-radius:10px">@Ovoza1_bot</span><div style="font:500 21px/1.3 Inter;opacity:.85;margin-top:6px">Gmail yuboring → 3 ta havola · 12 tester × 14 kun</div></div>
</div></div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, html in C.items():
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        pg.set_content(html); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, name + '.png')); pg.close(); print('ok', name)
    b.close()
