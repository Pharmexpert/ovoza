#!/usr/bin/env python3
"""11.13 · Diktovka aniqligini oʻlchash: WER (soʻz xatosi) va CER (harf xatosi) — oʻzbek, rus va ingliz tillari uchun.

Foydalanish:
  python3 qa/asr_wer.py REF.txt HYP.txt --lang uz            # bitta juftlik: har qator — bitta gap (qatorlar tartibi bir xil)
  python3 qa/asr_wer.py REF.txt HYP.txt --lang en --details  # har qatordagi almashtirish/tushirish/qoʻshish
  python3 qa/asr_wer.py --ref-dir qa/asr_ref --hyp-dir natija/ # natija/{uz,ru,en}.txt — har til uchun jadval
  python3 qa/asr_wer.py ... --json                            # mashina oʻqiydigan natija
  python3 qa/asr_wer.py ... --max-wer 0.15                    # WER chegaradan oshsa — chiqish kodi 1 (CI uchun)
  python3 qa/asr_wer.py --selftest                            # oʻz-oʻzini tekshirish

Qator formati: «matn» yoki «id<TAB>matn» (id boʻlsa — juftlash id boʻyicha; aks holda qator tartibi boʻyicha). Boʻsh qatorlar va # izohlar tashlanadi.
Sinov toʻplami: qa/asr_ref/{uz,ru,en}.txt — har birida 50 ta oddiy, kundalik gap (Ovoza jamoasi yozgan, litsenziya muammosi yoʻq).
Yozib olish tartibi: gapni ilovada diktovka qiling → natijani shu qatorga yozing (HYP fayl) → skript WER ni hisoblaydi.

Normallashtirish (ikkala tomonga bir xil):
  • kichik harf (Unicode); tinish belgilari olib tashlanadi; soʻz ichidagi defis saqlanadi (bitta soʻz), ortiqcha boʻshliqlar yoʻqoladi;
  • oʻzbekcha: tutuq/ayirish belgilarining barcha shakllari — ʻ ʼ ‘ ’ ` ´ ' — bitta «'» ga keltiriladi (oʻ = o‘ = o' = o`), shuningdek gʻ;
    kirill yozuvidagi oʻzbekcha natija lotinga oʻgiriladi (ў→oʻ, ғ→gʻ, қ→q, ҳ→h, ш→sh, ч→ch, ё→yo, ю→yu, я→ya, е→e/ye …);
  • ruscha: ё → е;  inglizcha: qisqartmadagi apostrof saqlanadi (don't, it's).
  Raqamlar soʻz bilan almashtirilmaydi: ITN (masalan «besh» → «5») natijasini oʻlchashda REF ham shu shaklda boʻlishi kerak yoki --no-digits.
"""
import argparse, json, os, re, sys, unicodedata

APOS = "ʻʼ‘’`´′'"
_UZ_CYR = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'ж': 'j', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n',
           'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'x', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sh', 'ъ': "'",
           'ь': '', 'ы': 'i', 'э': 'e', 'ю': 'yu', 'я': 'ya', 'ё': 'yo', 'ў': "o'", 'қ': 'q', 'ғ': "g'", 'ҳ': 'h'}
_DIGITS = {'uz': ['nol', 'bir', 'ikki', 'uch', "to'rt", 'besh', 'olti', 'yetti', 'sakkiz', "to'qqiz"],
           'ru': ['ноль', 'один', 'два', 'три', 'четыре', 'пять', 'шесть', 'семь', 'восемь', 'девять'],
           'en': ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']}


def uz_cyr2lat(s):
    out = []
    for i, ch in enumerate(s):
        lo = ch.lower()
        if lo == 'е':  # soʻz boshida va unlidan keyin «ye», aks holda «e»
            prev = s[i - 1].lower() if i else ' '
            v = 'ye' if (not prev.isalpha() or prev in 'аеёиоуўэюяaeiou') else 'e'
        elif lo in _UZ_CYR:
            v = _UZ_CYR[lo]
        else:
            out.append(ch); continue
        out.append(v.capitalize() if ch != lo and v else v)
    return ''.join(out)


def normalize(text, lang='uz', digits=False):
    s = unicodedata.normalize('NFC', str(text or ''))
    if lang == 'uz' and re.search(r'[а-яёўқғҳ]', s, re.I):
        s = uz_cyr2lat(s)
    s = s.lower()
    if lang == 'ru':
        s = s.replace('ё', 'е')
    # barcha tutuq/apostrof shakllari → '
    s = re.sub('[' + re.escape(APOS) + ']', "'", s)
    if lang == 'uz':
        s = re.sub(r"([og])\s*'", r"\1'", s)            # «o ʻ» → «o'»
    if digits:  # ixtiyoriy: yolgʻiz raqamlarni soʻz bilan (ITN farqini hisobga olmaslik uchun)
        s = re.sub(r'\b\d\b', lambda m: _DIGITS.get(lang, _DIGITS['en'])[int(m.group())], s)
    # tinish belgilari: soʻz ichidagi ' va - saqlanadi
    s = re.sub(r"(?<![\w])['\-]+|['\-]+(?![\w])", ' ', s)
    s = re.sub(r"[^\w'\-\s]", ' ', s)
    s = s.replace('_', ' ')
    return ' '.join(s.split())


def align(ref, hyp):
    """Levenshtein hizalash: (S, D, I, ops) — ops: ('=',r,h) ('S',r,h) ('D',r,None) ('I',None,h)."""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): d[i][0] = i
    for j in range(m + 1): d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]))
    i, j, ops = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append(('=' if ref[i - 1] == hyp[j - 1] else 'S', ref[i - 1], hyp[j - 1])); i -= 1; j -= 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            ops.append(('D', ref[i - 1], None)); i -= 1
        else:
            ops.append(('I', None, hyp[j - 1])); j -= 1
    ops.reverse()
    S = sum(o[0] == 'S' for o in ops); D = sum(o[0] == 'D' for o in ops); I = sum(o[0] == 'I' for o in ops)
    return S, D, I, ops


def read_lines(path):
    rows = []
    with open(path, encoding='utf-8-sig') as f:
        for ln in f:
            ln = ln.rstrip('\n')
            if not ln.strip() or ln.lstrip().startswith('#'):
                continue
            if '\t' in ln:
                k, v = ln.split('\t', 1); rows.append((k.strip(), v))
            else:
                rows.append((None, ln))
    return rows


def pair(ref_rows, hyp_rows):
    if ref_rows and all(k for k, _ in ref_rows) and hyp_rows and all(k for k, _ in hyp_rows):
        H = dict(hyp_rows)
        return [(k, r, H.get(k, '')) for k, r in ref_rows]
    out = []
    for i, (k, r) in enumerate(ref_rows):
        out.append((k or str(i + 1), r, hyp_rows[i][1] if i < len(hyp_rows) else ''))
    return out


def score(pairs, lang, digits=False):
    tot = dict(N=0, S=0, D=0, I=0, C=0, CN=0, sent=0, sent_err=0); lines = []
    for k, r, h in pairs:
        R, Hn = normalize(r, lang, digits), normalize(h, lang, digits)
        rw, hw = R.split(), Hn.split()
        S, D, I, ops = align(rw, hw)
        cS, cD, cI, _ = align(list(R.replace(' ', '')), list(Hn.replace(' ', '')))
        tot['N'] += len(rw); tot['S'] += S; tot['D'] += D; tot['I'] += I; tot['C'] += cS + cD + cI; tot['CN'] += len(R.replace(' ', ''))
        tot['sent'] += 1; tot['sent_err'] += int(S + D + I > 0)
        lines.append(dict(id=k, ref=r, hyp=h, n=len(rw), S=S, D=D, I=I, wer=(S + D + I) / max(1, len(rw)),
                          ops=[o for o in ops if o[0] != '=']))
    tot['wer'] = (tot['S'] + tot['D'] + tot['I']) / max(1, tot['N'])
    tot['cer'] = tot['C'] / max(1, tot['CN'])
    tot['ser'] = tot['sent_err'] / max(1, tot['sent'])
    return tot, lines


def report(lang, tot, lines, details=False, out=sys.stdout):
    print(f"[{lang}] gaplar: {tot['sent']} · soʻzlar: {tot['N']} · WER {tot['wer'] * 100:.2f}% (S {tot['S']}, D {tot['D']}, I {tot['I']})"
          f" · CER {tot['cer'] * 100:.2f}% · xatoli gaplar {tot['ser'] * 100:.1f}%", file=out)
    if details:
        for L in lines:
            if not L['ops']:
                continue
            ed = '; '.join({'S': lambda o: f"«{o[1]}»→«{o[2]}»", 'D': lambda o: f"−«{o[1]}»", 'I': lambda o: f"+«{o[2]}»"}[o[0]](o) for o in L['ops'])
            print(f"  {L['id']:>4}  WER {L['wer'] * 100:5.1f}%  {ed}", file=out)


def selftest():
    fails = []
    def ok(c, m):
        print(('  ✓ ' if c else '  ✗ ') + m)
        if not c: fails.append(m)
    ok(normalize("Oʻzbekiston — goʻzal!", 'uz') == normalize("O'zbekiston gozal", 'uz').replace('gozal', "go'zal"), 'tutuq belgisi: oʻ = o\'')
    ok(normalize("o‘g‘il", 'uz') == normalize("oʻgʻil", 'uz') == normalize("o`g`il", 'uz') == "o'g'il", 'oʻ/gʻ: ‘ ` ʻ — bir xil')
    ok(normalize("маъно ўғил қизиқ", 'uz') == "ma'no o'g'il qiziq", 'kirill oʻzbekcha → lotin')
    ok(normalize("Ещё ёлка", 'ru') == "еще елка", 'ruscha: ё → е, kichik harf')
    ok(normalize("Don't stop, it's fine.", 'en') == "don't stop it's fine", 'inglizcha: qisqartma apostrofi saqlanadi')
    ok(normalize("ob-havo, — yaxshi", 'uz') == "ob-havo yaxshi", 'soʻz ichidagi defis saqlanadi, tire olib tashlanadi')
    t, _ = score([('1', 'Bugun havo juda issiq.', 'bugun havo juda issiq')], 'uz'); ok(t['wer'] == 0, 'tinish/bosh harf farqi xato emas')
    t, L = score([('1', 'men ishga avtobusda boraman', 'men ishga avtobus da boraman')], 'uz')
    ok(t['S'] == 1 and t['I'] == 1 and abs(t['wer'] - 0.5) < 1e-9, 'almashtirish + qoʻshish: WER 2/4')
    t, _ = score([('1', 'a b c d', 'a c d')], 'en'); ok(t['D'] == 1 and t['wer'] == 0.25, 'tushirish: WER 1/4')
    t, _ = score([('1', 'uch kun', '3 kun')], 'uz', digits=True); ok(t['wer'] == 0, '--no-digits: «3» = «uch»')
    for lg in ['uz', 'ru', 'en']:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'asr_ref', lg + '.txt')
        rows = read_lines(p) if os.path.exists(p) else []
        ok(len(rows) == 50 and len({r for _, r in rows}) == 50, f'asr_ref/{lg}.txt: 50 ta takrorlanmas gap')
        t, _ = score(pair(rows, rows), lg); ok(t['wer'] == 0 and t['N'] > 200, f'{lg}: REF=HYP → WER 0 ({t["N"]} soʻz)')
    print('asr_wer selftest:', 'OK' if not fails else f'{len(fails)} kamchilik')
    return not fails


def main():
    ap = argparse.ArgumentParser(description='Diktovka WER/CER (uz/ru/en)')
    ap.add_argument('ref', nargs='?'); ap.add_argument('hyp', nargs='?')
    ap.add_argument('--lang', default=None, choices=['uz', 'ru', 'en'])
    ap.add_argument('--ref-dir'); ap.add_argument('--hyp-dir')
    ap.add_argument('--details', action='store_true'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--no-digits', dest='digits', action='store_true', help='yolgʻiz raqamlarni soʻzga aylantirib solishtirish')
    ap.add_argument('--max-wer', type=float, default=None)
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    jobs = []
    if a.ref_dir and a.hyp_dir:
        for lg in ['uz', 'ru', 'en']:
            rp, hp = os.path.join(a.ref_dir, lg + '.txt'), os.path.join(a.hyp_dir, lg + '.txt')
            if os.path.exists(rp) and os.path.exists(hp):
                jobs.append((lg, rp, hp))
        if not jobs:
            print('Juftlik topilmadi: {uz,ru,en}.txt ikkala papkada ham boʻlishi kerak', file=sys.stderr); return 2
    elif a.ref and a.hyp:
        lg = a.lang or next((x for x in ['uz', 'ru', 'en'] if os.path.basename(a.ref).startswith(x)), 'uz')
        jobs.append((lg, a.ref, a.hyp))
    else:
        ap.print_help(); return 2
    res, worst = {}, 0.0
    for lg, rp, hp in jobs:
        tot, lines = score(pair(read_lines(rp), read_lines(hp)), lg, a.digits)
        res[lg] = dict(tot, lines=lines if a.details else None)
        worst = max(worst, tot['wer'])
        if not a.json:
            report(lg, tot, lines, a.details)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    if a.max_wer is not None and worst > a.max_wer:
        print(f'WER {worst * 100:.2f}% > chegara {a.max_wer * 100:.2f}%', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
