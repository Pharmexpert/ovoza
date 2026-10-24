"""Ekspert tekshiruvi uchun ish kitobi: insho faktlari, dars darajasi, sinonim tarjimasi tanlovi, takror yozuvlar."""
import json, glob, re, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
A = '/home/claude/app/assets/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/outputs/Ovozxat_ekspert_tekshiruvi_8.5.xlsx'
LVN = {'A1': 1, 'A2': 2, 'A2+': 2.5, 'B1': 3, 'B1+': 3.5, 'B2': 4, 'B2+': 4.5, 'C1': 5, 'C1+': 5.5, 'C2': 6}
base, S = {}, {}
for L in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']:
    for i, e in enumerate(json.load(open(A + f'deck_{L.lower()}.json'))):
        e['lvl'] = L; e['k'] = f'{L}:{i}'; base[e['k']] = e; S.setdefault(e['en'].lower().strip(), []).append(e)
course = json.load(open(A + 'course.json')); gram = {g['id']: g for g in json.load(open(A + 'grammar.json'))}
ie = json.load(open(A + 'ielts.json'))

wb = Workbook(); HF = Font(bold=True, color='FFFFFF'); HB = PatternFill('solid', fgColor='0E7C6B'); WR = Alignment(wrap_text=True, vertical='top')
def sheet(title, head, rows, widths, decision=True, note=None):
    ws = wb.create_sheet(title)
    r0 = 1
    if note:
        ws.cell(1, 1, note).font = Font(italic=True, color='555555'); ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(head) + (2 if decision else 0)); r0 = 2
    H = head + (['Ekspert qarori', 'Izoh / toʻgʻri variant'] if decision else [])
    for j, h in enumerate(H, 1):
        c = ws.cell(r0, j, h); c.font = HF; c.fill = HB; c.alignment = WR
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1): ws.cell(i, j, v).alignment = WR
    for j, w in enumerate(widths + ([16, 40] if decision else []), 1): ws.column_dimensions[chr(64 + j)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 1)
    if decision and rows:
        col = chr(64 + len(head) + 1)
        dv = DataValidation(type='list', formula1='"Toʻgʻri,Oʻzgartirish kerak,Oʻchirish kerak"', allow_blank=True); ws.add_data_validation(dv)
        dv.add(f'{col}{r0 + 1}:{col}{r0 + len(rows)}')
    return ws

# 1) Insho faktlari: raqam/yil/foiz yoki davlat-tashkilot nomi bor gaplar
FACT = re.compile(r'\d|percent|per cent|%|\b(?:UK|USA|US|Britain|Uzbekistan|Norway|Finland|Japan|China|NASA|WHO|OECD|UNESCO|EU|government (?:of|in))\b')
rows = []
for w in ie['writing']:
    for snt in re.split(r'(?<=[.!?])\s+', re.sub(r'\s+', ' ', w.get('essay') or '')):
        if FACT.search(snt): rows.append([w['id'], 'Task ' + str(w['task']), w['title'], snt])
sheet('1 Insho faktlari', ['ID', 'Topshiriq', 'Mavzu', 'Tekshiriladigan gap (fakt, raqam, davlat)'], rows, [8, 9, 30, 90],
      note='IELTS namuna insholaridagi faktlarga oid gaplar. Fakt notoʻgʻri yoki tekshirib boʻlmaydigan boʻlsa — «Oʻzgartirish kerak» va toʻgʻri variant.')

# 2) Dars → grammatika darajasi
rows2, rows3 = [], []
for lv in course:
    for u in lv['units']:
        for ls in u['ls']:
            nL = LVN[lv['lv']]
            g = gram.get(ls.get('g') or '')
            if g and LVN.get(g['lv'], 0) >= nL + 1:
                rows2.append([lv['lv'], u['n'], ls['c'], ls['en'], g['lv'], g['uz'], g['en']])
            hard = [base[k] for k in ls.get('k', []) if k in base and LVN[base[k]['lvl']] - nL >= 2]
            if hard:
                rows3.append([lv['lv'], u['n'], ls['c'], ls['en'], len(ls.get('k', [])), len(hard), ', '.join(f"{e['en']} ({e['lvl']}, {e.get('uz', '')})" for e in hard)])
sheet('2 Grammatika darajasi', ['Daraja', 'Birlik', 'Dars', 'Dars nomi', 'Grammatika darajasi', 'Grammatika (uz)', 'Grammatika (en)'], rows2, [8, 7, 7, 26, 11, 34, 34],
      note='Grammatika mavzusi dars darajasidan kamida bir pogʻona yuqori boʻlgan darslar. Qaror: qoldirish, boshqa mavzuga almashtirish yoki darsni koʻchirish.')
sheet('3 Qiyin soʻzlar', ['Daraja', 'Birlik', 'Dars', 'Dars nomi', 'Soʻzlar soni', 'Qiyin', 'Ikki va undan ortiq pogʻona qiyin soʻzlar'], rows3, [8, 7, 7, 24, 9, 7, 80],
      note='Darsdagi soʻz dars darajasidan ≥2 pogʻona qiyin. Ilovada ularning darajasi belgi bilan koʻrsatiladi; qaror: qoldirish yoki osonroq soʻzga almashtirish.')

# 4) Sinonim tarjimasi: ilova (ext28) tanlagan maʼno ilgarigi «birinchi maʼno»dan farq qiladigan holatlar
STOP = set('qilmo boʻlmo etmoq kelmo bermo qolmo olmoq chiqm haqid kimni birov biror narsa bilan uchun kishi odam кого чего что быть себя кому чем для что-т кто-т нибуд чтобы очень juda ham'.split())
toks = lambda e: {w[:5] for w in re.findall(r'[a-zа-яёʻʼ]{3,}', ((e.get('uz') or '') + ' ' + (e.get('ru') or '')).lower())} - STOP
syn = json.load(open(A + 'synant.json')); rows4 = []
for w, v in syn.items():
    if len(v) < 3: continue
    src = S.get(w, [])
    for (k, p), si in zip(v[0], v[2].get('s', [])):
        if si < 0 or si >= len(src): continue
        s = src[si]; c = [e for e in S.get(k, []) if e.get('pos') == s.get('pos')] or S.get(k, [])
        if len(c) < 2: continue
        st = toks(s); best, bs = c[0], 0
        for e in c:
            n = len(toks(e) & st)
            if n > bs: bs, best = n, e
        if best is not c[0]:
            rows4.append([w, s.get('pos', ''), s.get('uz', ''), k, c[0].get('uz', ''), best.get('uz', ''), ' | '.join(e.get('uz', '') for e in c)])
rows4.sort(key=lambda r: (r[0], r[3]))
sheet('4 Sinonim tarjimasi', ['Soʻz', 'Turkum', 'Soʻz maʼnosi (uz)', 'Sinonim', 'Avval koʻrsatilardi', 'Endi koʻrsatiladi', 'Sinonimning barcha maʼnolari'], rows4, [14, 9, 26, 14, 24, 24, 60],
      note='Sinonim ostidagi tarjima endi soʻz maʼnosiga eng mos maʼnodan olinadi. «Endi koʻrsatiladi» notoʻgʻri boʻlsa — toʻgʻri maʼnoni «Izoh» ustuniga yozing.')

# 5) Takror yozuvlar
import collections
G = collections.defaultdict(list)
for e in base.values(): G[(e['en'].lower().strip(), e.get('pos'), (e.get('uz') or '').lower().strip())].append(e)
rows5 = [[k[0], k[1] or '', k[2], ', '.join(e['k'] for e in v), 'ha' if len({e['lvl'] for e in v}) < len(v) else 'yoʻq',
          ' || '.join((e.get('x') or [''])[0] for e in v)] for k, v in G.items() if len(v) > 1]
rows5.sort(key=lambda r: r[3])
sheet('5 Takror yozuvlar', ['Soʻz', 'Turkum', 'Tarjima (uz)', 'Yozuvlar (daraja:tartib)', 'Bitta daraja ichida', 'Birinchi misollar'], rows5, [16, 9, 26, 22, 10, 80],
      note='8.5 da takrorlar oʻquv natijasini oʻzaro boʻlishadi (biri oʻrganilsa, ikkinchisi ham oʻrganilgan hisoblanadi). Qaror: ikkala maʼnoni ajratish (tarjimani aniqlashtirish) yoki bittasini olib tashlash.')

ws = wb['Sheet']; ws.title = 'Yoʻriqnoma'
info = [('Ovozxat 8.5 — ekspert tekshiruvi', True), ('', False),
        ('Har bir varaqda «Ekspert qarori» ustunidan tanlang: Toʻgʻri / Oʻzgartirish kerak / Oʻchirish kerak.', False),
        ('«Oʻzgartirish kerak» boʻlsa, toʻgʻri variantni «Izoh / toʻgʻri variant» ustuniga yozing. Toʻldirilgan faylni qaytarsangiz, tuzatishlar ilovaga kiritiladi.', False), ('', False)]
for name, n in [('1 Insho faktlari', len(rows)), ('2 Grammatika darajasi', len(rows2)), ('3 Qiyin soʻzlar', len(rows3)), ('4 Sinonim tarjimasi', len(rows4)), ('5 Takror yozuvlar', len(rows5))]:
    info.append((f'{name}: {n} ta qator', False))
for i, (t, b) in enumerate(info, 1):
    ws.cell(i, 1, t).font = Font(bold=b, size=14 if b else 11)
ws.column_dimensions['A'].width = 120
wb.save(OUT)
print(OUT, 'facts', len(rows), 'gram', len(rows2), 'hard', len(rows3), 'syn', len(rows4), 'dup', len(rows5))
