"""Frame raw UI captures into Play screenshots (1080x1920) + feature graphic (1024x500) + contact sheet.
   python3 compose.py [pid ...] [--loc en,ru]"""
import sys, os, json, base64, io, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from playwright.sync_api import sync_playwright
from texts import SHOT, FEATURE
from capture import SHOTS
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw')
OUT = '/home/claude/ovoza/app/store/play-11.13'
ICON = '/home/claude/ovoza/app/store/promo-testers/src/icon_%s.png'
BRAND = {'ovoza': ('#0B7A5F', '#06463A', '#FFD978'), 'reader': ('#2F6BD8', '#173B85', '#FFE08A'), 'english': ('#E2683A', '#9E3216', '#FFF0B3'), 'diary': ('#8A4FD8', '#4A2690', '#FFE08A')}
NAME = {'ovoza': 'Ovoza', 'reader': 'Ovoza Reader', 'english': 'Ovoza English', 'diary': 'Ovoza Diary'}
LOCDIR = {'en': 'en-US', 'ru': 'ru-RU', 'uz': 'uz-UZ'}
ap = argparse.ArgumentParser(); ap.add_argument('pids', nargs='*'); ap.add_argument('--loc', default='en,ru'); A = ap.parse_args()

def b64(path, maxw=None):
    im = Image.open(path).convert('RGB')
    if maxw and im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), im

def nob(h):
    i = h.rfind(' ')
    return h if i < 0 else h[:i] + '&nbsp;' + h[i + 1:]

def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def status(dark_bg):
    col = '#fff' if dark_bg else '#16161a'
    return (f"<div class=sb style='color:{col}'><b>10:00</b><span class=ic>"
            f"<svg viewBox='0 0 24 24' width=30 height=30><path fill='{col}' d='M2 20h3v-4H2zm5 0h3v-8H7zm5 0h3V8h-3zm5 0h3V4h-3z'/></svg>"
            f"<svg viewBox='0 0 24 24' width=30 height=30><path fill='{col}' d='M12 20l3.5-4.2a5.6 5.6 0 0 0-7 0zM4 10.5l2 2.3a9.2 9.2 0 0 1 12 0l2-2.3a12.3 12.3 0 0 0-16 0z'/></svg>"
            f"<svg viewBox='0 0 30 16' width=44 height=24><rect x='1' y='1' width='24' height='14' rx='3.5' fill='none' stroke='{col}' stroke-width='1.6'/><rect x='3.5' y='3.5' width='17' height='9' rx='1.8' fill='{col}'/><rect x='26.5' y='5' width='2.2' height='6' rx='1' fill='{col}'/></svg></span></div>")

CSS = """*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1920px;overflow:hidden;font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased}
.c{position:relative;width:1080px;height:1920px;overflow:hidden;color:#fff}
.blob{position:absolute;border-radius:50%;background:#fff;opacity:.09}
.hd{position:absolute;left:64px;right:64px;top:10px;height:442px;text-align:center;display:flex;flex-direction:column;justify-content:center}
h1{font:800 74px/1.08 'Inter Display','Inter';letter-spacing:-1.8px}
h1 em{font-style:normal;color:var(--hl)}
p.sub{font:500 35px/1.3 'Inter';opacity:.93;margin-top:24px;letter-spacing:-.2px}
.ph{position:absolute;left:206px;top:452px;width:668px;height:1458px;border-radius:78px;background:#0f1014;padding:14px;box-shadow:0 50px 90px rgba(0,0,0,.38),0 0 0 3px rgba(255,255,255,.10) inset}
.scr{width:640px;height:1430px;border-radius:64px;overflow:hidden;position:relative;background:var(--sbg)}
.scr img{display:block;width:640px;height:1386px}
.sb{height:44px;display:flex;align-items:center;justify-content:space-between;padding:6px 48px 0 52px;font:600 25px 'Inter'}
.sb .ic{display:flex;gap:6px;align-items:center}
.cam{position:absolute;left:50%;top:26px;width:22px;height:22px;margin-left:-11px;border-radius:50%;background:#0f1014}
"""

def shot_html(pid, L, i, name):
    c1, c2, hl = BRAND[pid]; h, sub = SHOT[pid][L][i]; h = nob(h)
    src, im = b64(os.path.join(RAW, pid, L, name + '.png'), 640)
    top = im.getpixel((10, 6)); dark = lum(top) < 140
    sbg = '#%02x%02x%02x' % top
    return f"""<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=c style="background:linear-gradient(165deg,{c1} 0%,{c2} 100%);--hl:{hl};--sbg:{sbg}">
<div class=blob style="width:760px;height:760px;right:-300px;top:-260px"></div><div class=blob style="width:520px;height:520px;left:-260px;top:900px;opacity:.06"></div>
<div class=hd><h1 id=h>{h}</h1><p class=sub id=s>{sub}</p></div>
<div class=ph><div class=scr>{status(dark)}<img src="{src}"><div class=cam></div></div></div></div></body></html>"""

FCSS = """*{box-sizing:border-box;margin:0;padding:0}body{width:1024px;height:500px;overflow:hidden;font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased}
.c{position:relative;width:1024px;height:500px;overflow:hidden;color:#fff}
.blob{position:absolute;border-radius:50%;background:#fff;opacity:.10}
.tx{position:absolute;left:60px;top:0;bottom:0;width:520px;display:flex;flex-direction:column;justify-content:center}
.brand{display:flex;align-items:center;gap:18px}.brand img{width:76px;height:76px;border-radius:19px;box-shadow:0 8px 24px rgba(0,0,0,.25)}
.brand b{font:800 36px 'Inter Display','Inter';letter-spacing:-.5px}
h1{font:800 54px/1.06 'Inter Display','Inter';letter-spacing:-1.3px;margin-top:30px}h1 em{font-style:normal;color:var(--hl)}
p{font:500 22px/1.38 'Inter';opacity:.93;margin-top:16px}
.ph{position:absolute;width:214px;height:452px;border-radius:30px;background:#0f1014;padding:7px;box-shadow:0 24px 50px rgba(0,0,0,.38)}
.ph img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:24px;display:block}
"""

def feat_html(pid, L, shots):
    c1, c2, hl = BRAND[pid]; h, sub = FEATURE[pid][L]; h = nob(h)
    ic, _ = b64(ICON % pid, 160)
    a, _ = b64(os.path.join(RAW, pid, L, shots[0] + '.png'), 420); b, _ = b64(os.path.join(RAW, pid, L, shots[1] + '.png'), 420)
    return f"""<html><head><meta charset=utf-8><style>{FCSS}</style></head><body><div class=c style="background:linear-gradient(135deg,{c1} 0%,{c2} 100%);--hl:{hl}">
<div class=blob style="width:520px;height:520px;right:-120px;top:-200px"></div><div class=blob style="width:300px;height:300px;left:-120px;bottom:-160px;opacity:.07"></div>
<div class=tx><div class=brand><img src="{ic}"><b>{NAME[pid]}</b></div><h1 id=h>{h}</h1><p id=s>{sub}</p></div>
<div class=ph style="right:214px;top:62px;transform:rotate(-6deg)"><img src="{b}"></div>
<div class=ph style="right:34px;top:30px;transform:rotate(5deg)"><img src="{a}"></div></div></body></html>"""

MEASURE = """()=>{const r=id=>{const e=document.getElementById(id);const lh=parseFloat(getComputedStyle(e).lineHeight);return {lines:Math.round(e.getBoundingClientRect().height/lh),over:e.scrollWidth>e.clientWidth+1}};return {h:r('h'),s:r('s')}}"""

def save_png(page, path):
    page.screenshot(path=path)
    im = Image.open(path).convert('RGB')
    im.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(path, optimize=True)

def main():
    warn = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for pid in (A.pids or list(SHOTS)):
            for L in A.loc.split(','):
                d = os.path.join(OUT, pid, LOCDIR[L]); os.makedirs(d, exist_ok=True)
                pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
                names = [s[0] for s in SHOTS[pid]]; files = []
                for i, name in enumerate(names):
                    pg.set_content(shot_html(pid, L, i, name)); pg.wait_for_timeout(250)
                    m = pg.evaluate(MEASURE)
                    if m['h']['lines'] > 2 or m['s']['lines'] > 2 or m['h']['over'] or m['s']['over']: warn.append((pid, L, name, m))
                    if m['s']['lines'] > 1: warn.append((pid, L, name, 'subline wraps', m['s']))
                    f = os.path.join(d, 'phone-%02d-%s.png' % (i + 1, name[3:])); save_png(pg, f); files.append(f)
                pg.close()
                pg = b.new_page(viewport={'width': 1024, 'height': 500}, device_scale_factor=1)
                pg.set_content(feat_html(pid, L, names[:2])); pg.wait_for_timeout(250)
                m = pg.evaluate(MEASURE)
                if m['h']['lines'] > 2 or m['s']['lines'] > 2: warn.append((pid, L, 'feature', m))
                save_png(pg, os.path.join(d, 'feature-1024x500.png')); pg.close()
                # contact sheet
                th = [Image.open(f).convert('RGB').resize((270, 480), Image.LANCZOS) for f in files]
                cols = 4; rows = (len(th) + cols - 1) // cols
                cs = Image.new('RGB', (cols * 270 + (cols + 1) * 16, rows * 480 + (rows + 1) * 16 + 260), '#eceef2')
                for k, t in enumerate(th): cs.paste(t, (16 + (k % cols) * 286, 16 + (k // cols) * 496))
                fg = Image.open(os.path.join(d, 'feature-1024x500.png')).convert('RGB').resize((492, 240), Image.LANCZOS)
                cs.paste(fg, (16, rows * 496 + 16))
                cs.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(os.path.join(d, 'contact-sheet.png'), optimize=True)
                print('ok', pid, L, len(files))
        b.close()
    for w in warn: print('WARN', w)

if __name__ == '__main__':
    main()
