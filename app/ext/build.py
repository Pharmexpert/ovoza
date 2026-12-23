#!/usr/bin/env python3
"""Ovozxat UI build: ext/index.base.html (8.4 interfeysi) + ext/ext*.js + ext/ext*.css → assets/index.html
Mahsulot varianti (ilovalar oilasi): PRODUCT=reader python3 ext/build.py  — products/<id>.json oʻqiladi va
window.OVZ_PRODUCT sifatida sahifaga qoʻshiladi (ext75 ilovani shu mahsulotga moslaydi). OUT_HTML=<yoʻl> — natija fayli."""
import re, glob, os
here = os.path.dirname(os.path.abspath(__file__))
base = open(os.path.join(here, 'index.base.html'), encoding='utf-8').read()
def key(p):
    m = re.search(r'ext(\d+)', os.path.basename(p)); return int(m.group(1)) if m else 0
css = ''.join(open(p, encoding='utf-8').read() + '\n' for p in sorted(glob.glob(os.path.join(here, 'ext*.css')), key=key))
js = ''.join('/* %s */\n' % os.path.basename(p) + open(p, encoding='utf-8').read() + '\n' for p in sorted(glob.glob(os.path.join(here, 'ext*.js')), key=key))
out = base
import importlib.util
spec = importlib.util.spec_from_file_location('patches', os.path.join(here, 'patches.py')); patches = importlib.util.module_from_spec(spec); spec.loader.exec_module(patches)
for a, b in patches.PATCHES:
    assert out.count(a) == 1, ('patch not found or ambiguous: ' + a[:70], out.count(a))
    out = out.replace(a, b)
print('patches applied:', len(patches.PATCHES))
# --- ilovalar oilasi: mahsulot tavsifi (odatiy — kompleks Ovoza) ---
import json
PID = os.environ.get('PRODUCT', 'ovoza')
prod = json.load(open(os.path.join(here, '..', 'products', PID + '.json'), encoding='utf-8'))
# 11.18: veb versiyasi — OVZ_VER boʻlsa sahifaga yoziladi (nat.web.js shuni koʻrsatadi,
# aks holda Sozlamalar → «Yordam va ilova haqida» da eski raqam turib qolardi)
_wv = os.environ.get('OVZ_VER', '')
if _wv:
    prod['version'] = _wv + '-web'
for a, b in [("const TABS=[", "const TABS=(window.OVZ_PRODUCT&&OVZ_PRODUCT.tabs)||["),
             ("const ROOTS=new Set(['hub','kt','lib','au','pf']);", "const ROOTS=new Set(['hub','kt','lib','au','pf'].concat(((window.OVZ_PRODUCT&&OVZ_PRODUCT.tabs)||[]).map(x=>x[0])));")]:
    assert out.count(a) == 1, ('product patch', a, out.count(a)); out = out.replace(a, b)
assert out.count('<head>') == 1
out = out.replace('<head>', '<head>\n<script>window.OVZ_PRODUCT=' + json.dumps(prod, ensure_ascii=False) + ';</script>', 1)
# 11.18: veb versiyasida «Bosh ekranga qoʻshish» uchun manifest va ikonkalar.
# Faqat veb buildga qoʻshiladi (OVZ_VER boʻlsa) — APK ga keraksiz.
# DIQQAT: OVZ_VER endi build_all.sh da APK uchun ham beriladi, shuning uchun
# veb-maxsus qoʻshimchalar alohida bayroqqa bogʻlandi: OVZ_WEB=1.
_web = bool(os.environ.get('OVZ_WEB'))
if _web:
    # Brauzerda viewport boshqacha: ekran klaviaturasi ochilganda sahifa qisqarsin
    # (pastki panel klaviatura ostida qolib ketmasin) va kitob oʻqiyotgan odam
    # barmogʻi bilan kattalashtira olsin (APK da eski holicha qoladi).
    _vp_eski = ('<meta name="viewport" content="width=device-width, initial-scale=1, '
                'user-scalable=no">')
    _vp_yangi = ('<meta name="viewport" content="width=device-width, initial-scale=1, '
                 'maximum-scale=5, interactive-widget=resizes-content, '
                 'viewport-fit=cover">')
    if _vp_eski in out:
        out = out.replace(_vp_eski, _vp_yangi, 1)
        print('veb viewport qoʻyildi')
    out = out.replace('<head>', '<head>\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<meta name="theme-color" content="#0f9d58">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
        '<meta name="apple-mobile-web-app-title" content="Ovoza">\n'
        '<link rel="icon" href="icon-192.png" sizes="192x192">\n'
        '<link rel="apple-touch-icon" href="icon-192.png">', 1)

# 11.15: veb adapteri (ext*.js emas — asosiy skriptdan OLDIN kerak, chunki N shu yerda tuziladi)
natp = os.path.join(here, 'nat.web.js')
if os.path.exists(natp):
    out = out.replace('<head>', '<head>\n<script>' + open(natp, encoding='utf-8').read() + '</script>', 1)
    print('nat.web.js qoʻshildi:', os.path.getsize(natp), 'bayt')
print('product:', PID, prod['package'])
if css:
    assert out.count('</head>') == 1
    out = out.replace('</head>', '<style>\n' + css + '</style>\n</head>')
if js:
    # ext fayllari asosiy IIFE ichiga (yopuvchi "})();" dan oldin) qoʻshiladi — $, N, toast, App2 va boshqa yordamchilarga kirish uchun
    END = '\nObject.assign(window.App,App2);prHook();\n})();\n</script>\n</body>'
    assert out.count(END) == 1, out.count(END)
    out = out.replace(END, '\n' + js + END)
# 11.17: veb koʻrinishi (chap menyu, markazlashtirilgan ustun) — interfeys tuzilgandan keyin ishlaydi
webp = os.path.join(here, 'web.ui.js')
if os.path.exists(webp):
    i = out.rindex('</body>')          # oxirgi </body> — chinakamisi
    out = out[:i] + '<script>' + open(webp, encoding='utf-8').read() + '</script>\n' + out[i:]
    print('web.ui.js qoʻshildi:', os.path.getsize(webp), 'bayt')

OUTP = os.environ.get('OUT_HTML') or os.path.join(here, '..', 'assets', 'index.html')
open(OUTP, 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes; js files:', len(glob.glob(os.path.join(here, 'ext*.js'))))

import subprocess
chk = subprocess.run(['node','-e',"const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');let bad=0;[...h.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)].forEach((m,i)=>{try{new Function(m[1])}catch(e){bad=1;console.log('JS SYNTAX ERROR in script',i,':',e.message)}});process.exit(bad)", OUTP],capture_output=True,text=True)
print(chk.stdout.strip() or 'JS syntax OK')
if chk.returncode: raise SystemExit(1)
