#!/usr/bin/env python3
"""Ovozxat UI build: ext/index.base.html (8.4 interfeysi) + ext/ext*.js + ext/ext*.css → assets/index.html"""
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
if css:
    assert out.count('</head>') == 1
    out = out.replace('</head>', '<style>\n' + css + '</style>\n</head>')
if js:
    # ext fayllari asosiy IIFE ichiga (yopuvchi "})();" dan oldin) qoʻshiladi — $, N, toast, App2 va boshqa yordamchilarga kirish uchun
    END = '\nObject.assign(window.App,App2);prHook();\n})();\n</script>\n</body>'
    assert out.count(END) == 1, out.count(END)
    out = out.replace(END, '\n' + js + END)
open(os.path.join(here, '..', 'assets', 'index.html'), 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes; js files:', len(glob.glob(os.path.join(here, 'ext*.js'))))

import subprocess
chk = subprocess.run(['node','-e',"const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');let bad=0;[...h.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)].forEach((m,i)=>{try{new Function(m[1])}catch(e){bad=1;console.log('JS SYNTAX ERROR in script',i,':',e.message)}});process.exit(bad)", os.path.join(here,'..','assets','index.html')],capture_output=True,text=True)
print(chk.stdout.strip() or 'JS syntax OK')
if chk.returncode: raise SystemExit(1)
