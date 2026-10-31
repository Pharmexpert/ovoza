"""10.3.2 · K6: kontent avtotesti — barcha assets/*.json oʻqiladi, oʻzbekcha matnlarda tutuq belgisi
faqat «ʻ» (U+02BB) va «ʼ» (U+02BC): «o‘», «g‘», «o`», «g`» va oʻzbekcha jumlalardagi «o'»/«g'» xato hisoblanadi."""
import json, glob, os, re, sys
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
R1=re.compile(r"[oOgG][‘`][a-zA-Z]")
R2=re.compile(r"\b[a-zA-Z]*[oOgG]'[a-z]+")
UZ=re.compile(r"ʻ|\b(va|bilan|uchun|kerak|emas|boʻladi|qiling)\b")
EN_OK=re.compile(r"o'clock|O'Brien|o'er",re.I)
bad=[]; files=0
def walk(x,f):
    if isinstance(x,dict):
        for v in x.values(): walk(v,f)
    elif isinstance(x,list):
        for v in x: walk(v,f)
    elif isinstance(x,str):
        for m in R1.finditer(x): bad.append((f,x[max(0,m.start()-25):m.end()+15]))
        if UZ.search(x):
            for m in R2.finditer(x):
                if not EN_OK.search(m.group(0)): bad.append((f,m.group(0)))
for f in sorted(glob.glob(os.path.join(A,'*.json'))):
    try: walk(json.load(open(f,encoding='utf-8')),os.path.basename(f)); files+=1
    except Exception as e: bad.append((os.path.basename(f),'JSON oʻqilmadi: '+str(e)[:80]))
ok=not bad
print(('  ✓ ' if ok else '  ✗ ')+f'kontent: {files} ta JSON, tutuq belgisi xatolari: {len(bad)}')
for b in bad[:15]: print('     ',b)
print('FAILS:',0 if ok else 1)
sys.exit(0 if ok else 1)
