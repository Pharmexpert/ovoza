"""X5 · sirlar skaneri: repoda ochiq API kalit, bot token, shaxsiy kalit, imzo paroli yoʻqligini tekshiradi (faqat shifrlangan arxiv ruxsat)."""
import os, re, subprocess
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
PAT=re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|\bAQ\.[A-Za-z0-9_-]{30,}|ghp_[A-Za-z0-9]{30,}|xox[bp]-[A-Za-z0-9-]{20,}|\b[0-9]{8,10}:AA[A-Za-z0-9_-]{30,}|-----BEGIN (?:RSA |EC )?PRIVATE KEY-----\n[A-Za-z0-9+/]{40}")
BADF=re.compile(r"\.(jks|keystore|p12|pem)$|(^|/)\.env$|_token$|\.gemini_key$",re.I)
SKIP=re.compile(r"\.(png|jpg|jpeg|webp|onnx|jar|so|bin|ttf|otf|mp3|wav|gz|zip|aar|enc|apk|aab|ort)$",re.I)
files=subprocess.run(['git','ls-files'],cwd=ROOT,capture_output=True,text=True).stdout.split()
bad=[f for f in files if BADF.search(f)]
for f in files:
    if SKIP.search(f): continue
    try: s=open(os.path.join(ROOT,f),encoding='utf-8',errors='ignore').read()
    except Exception: continue
    for m in PAT.finditer(s): bad.append(f+': '+m.group(0)[:12]+'…')
ok=not bad
print(('  ✓ ' if ok else '  ✗ ')+f'sirlar skaneri: {len(files)} fayl, topildi: {len(bad)}')
for b in bad[:10]: print('     ',b)
print('FAILS:',0 if ok else 1)
