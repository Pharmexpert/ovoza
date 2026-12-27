# -*- coding: utf-8 -*-
"""t130: brauzerda real vaqtda diktovka (VAD boʻlaklash) va lugʻat hover kartasi.
Statik tekshiruv: nat.web.js va web.ui.js dagi mantiq joyidami."""
import io, os, re, sys
d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nat = io.open(os.path.join(d, 'ext', 'nat.web.js'), encoding='utf-8').read()
ui  = io.open(os.path.join(d, 'ext', 'web.ui.js'), encoding='utf-8').read()
fails = []
def ok(c, m):
    if not c: fails.append(m)

# ——— real vaqtda diktovka ———
ok('function vad()' in nat, 'vad() yoʻq')
ok('vad();' in nat, 'level() vad() ni chaqirmaydi')
ok('function cut()' in nat, 'cut() yoʻq')
ok('function mkRec(' in nat, 'mkRec() yoʻq')
ok('function segPush(' in nat and 'function segPump(' in nat, 'segment navbati yoʻq')
ok('SEG_MIN' in nat and 'SEG_MAX' in nat and 'SEG_SIL' in nat and 'VAD_TH' in nat, 'VAD chegaralari yoʻq')
# boʻlak yopilgach yangisi darhol boshlanadi
ok(re.search(r"if \(!last && RECon\)[\s\S]{0,120}RECmr = mkRec\(RECstream\)", nat), 'yangi boʻlak boshlanmaydi')
# har boʻlak natijasi darhol maydonga qoʻshiladi
ok(re.search(r"fire\('onResult'", nat), 'onResult boʻlak tugaganda chaqirilmaydi')
# tartib: bitta soʻrov — bittalab
ok('if (SEGbusy || !SEGq.length) return;' in nat, 'navbat ketma-ket emas')
# eskirgan javob tashlanadi
ok('it.g !== SEGgen' in nat, 'avlod tekshiruvi yoʻq')
# start yangi avlodni ochadi
ok('SEGgen++; SEGq = [];' in nat, 'start() avlodni yangilamaydi')
# mikrofon ochilgandan keyingina «tinglanmoqda»
i_gum = nat.index('navigator.mediaDevices.getUserMedia')
i_lis = nat.index("state('listening')")
ok(i_lis > i_gum, '«listening» mikrofondan oldin qoʻyilgan')
ok('vadReset();' in nat, 'vadReset chaqirilmaydi')
# eski bitta-blob yoʻli olib tashlandi
ok('RECbuf' not in nat, 'eski RECbuf qoldi')
ok('function send()' not in nat, 'eski send() qoldi')
# chegaralar maʼnoli
m = re.search(r'SEG_MIN = (\d+), SEG_MAX = (\d+), SEG_SIL = (\d+), VAD_TH = ([\d.]+)', nat)
ok(bool(m), 'chegaralar oʻqilmadi')
if m:
    mn, mx, sl, th = int(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4))
    ok(500 <= mn <= 2000, 'SEG_MIN maʼnosiz: %d' % mn)
    ok(mn < mx <= 20000, 'SEG_MAX maʼnosiz: %d' % mx)
    ok(300 <= sl <= 1200, 'SEG_SIL maʼnosiz: %d' % sl)
    ok(0.01 <= th <= 0.2, 'VAD_TH maʼnosiz: %s' % th)

# ——— lugʻat hover kartasi ———
ok('function hoverCard(' in ui, 'hoverCard() yoʻq')
ok('hoverCard();' in ui, 'hoverCard() ishga tushirilmagan')
ok('#ovzpv' in ui, 'karta uslubi yoʻq')
ok('__o90.lookup' in ui, 'lugʻatdan qidirmaydi')
ok('__o90r.revLookup' in ui, 'teskari qidiruv yoʻq')
ok('(hover:hover) and (pointer:fine)' in ui, 'faqat sichqonchada ishlashi tekshirilmagan')
ok('.w97[data-w]' in ui and '.xw[data-w]' in ui, 'nishon tanlagichlar toʻliq emas')
ok(re.search(r"/\^\\\\d\+\$/\.test\(w\)", ui) or "/^\\d+$/.test(w)" in ui, 'raqamli data-w ajratilmagan')
ok('pointer-events:none' in ui, 'karta sichqonchani ushlab qolmasligi kerak')

# ——— dizayn ———
ok('box-shadow:0 0 0 1px var(--line' in ui, 'ustun kartasi soyasi yoʻq')
ok('position:sticky;top:0' in ui, 'sarlavha yopishqoq emas')
ok('font-variant-numeric:tabular-nums' in ui, 'raqamlar bir xil enlikda emas')
ok("aria-current=\"true\"]::before" in ui, 'faol boʻlim koʻrsatkichi yoʻq')

print(('t130: %d xato' % len(fails)) if fails else 't130: hammasi oʻtdi')
for f in fails: print('  ✗', f)
sys.exit(1 if fails else 0)
