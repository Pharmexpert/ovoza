"""Bazaviy model uchun maʼlumot roʻyxati (manifest.jsonl): lex.uz (soʻzlovchi 0) + ISSAI USC sifat filtridan oʻtgan soʻzlovchilar.
USC matnlari lotincha, tinish belgisiz → uznorm.normalize (lotin→kirill, raqamlar) → ilova bilan bir xil token qoidalari.
Foydalanish: python prep_base.py --usc /content/usc --lex /content/b/data --survey usc_survey.json --out manifest.jsonl [--minu 2.4]"""
import argparse, glob, json, os, re, sys, collections
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import uznorm
from transformers import VitsTokenizer

ap = argparse.ArgumentParser()
ap.add_argument('--usc', default=''); ap.add_argument('--lex', default=''); ap.add_argument('--survey', default='')
ap.add_argument('--out', required=True); ap.add_argument('--minu', type=float, default=2.4); ap.add_argument('--held', type=int, default=20)
a = ap.parse_args()
tok = VitsTokenizer.from_pretrained(os.path.join(HERE, 'config'))
VOC = set(tok.get_vocab())


def ptext(t):
    """train_p.py dagi bilan bir xil: tinish → pauza belgilari («–» qisqa, «—» gap chegarasi), oxiridagi «?»/«!» → «0»/«1»."""
    t = t.lower().replace('…', '.')
    t = re.sub(r'\s*[,;:()«»"“”–—]+\s*', ' – ', t.strip())
    end = re.search(r'([.!?])[\s.!?–]*$', t); mark = {'?': ' 0', '!': ' 1'}.get(end.group(1), '') if end else ''
    t = re.sub(r'[.!?]+[\s–]*$', '', t)
    t = re.sub(r'\s*\?+\s+', ' 0 — ', t); t = re.sub(r'\s*!+\s+', ' 1 — ', t)
    t = re.sub(r'\s*[.!?]+\s+', ' — ', t)
    return re.sub(r'(\s*–\s*)+', ' – ', t).strip(' –') + mark


def ids_of(cyr):
    t = ptext(cyr)
    bad = [c for c in t if c not in VOC]
    if bad: return None
    return tok(t, return_attention_mask=False)['input_ids']


rows, held, drop = [], [], collections.Counter()
# ---------- lex.uz ----------
if a.lex:
    lexs = []
    for sent, done in (('sentences.jsonl', 'done.tsv'), ('sentences_num.jsonl', 'done_num.tsv')):
        if not os.path.exists(os.path.join(a.lex, done)): continue
        ok = {l.split('\t')[0] for l in open(os.path.join(a.lex, done)) if l.strip().endswith('ok')}
        for l in open(os.path.join(a.lex, sent)):
            it = json.loads(l)
            if it['id'] in ok: lexs.append(it)
    hold_ids = {it['id'] for it in [x for x in lexs if not x['id'].startswith('n')][-a.held:]}
    for it in lexs:
        p = next((q for q in (os.path.join(a.lex, 'wav', it['id'] + '.wav'), os.path.join(a.lex, 'flac', it['id'] + '.flac')) if os.path.exists(q)), None)
        if not p: drop['lex: fayl yoʻq'] += 1; continue
        ids = ids_of(it['text'])
        if ids is None: drop['lex: belgi'] += 1; continue
        if it['id'] in hold_ids:
            held.append({'id': it['id'], 'p': p, 'text': it['text'], 'ids': ids}); continue
        rows.append({'p': p, 'ids': ids, 'spk': 0, 'n': sf.info(p).frames, 'src': 'lex'})
# ---------- USC ----------
spk_map = {'lex': 0}
if a.usc:
    sv = {s['spk']: s for s in json.load(open(a.survey))['speakers']} if a.survey else {}
    good = sorted(k for k, s in sv.items() if (s.get('utmos') or 0) >= a.minu)
    for k in good: spk_map[k] = len(spk_map)

    def spk_of(p):
        b = os.path.basename(p); m = re.match(r'^(\d{5,})_', b)
        if m: return m.group(1)
        m = re.match(r'^(.+?)_data_', b)
        return 'kitob:' + re.sub(r'\d+$', '', m.group(1)) if m else 'nomaʼlum'
    txts = {os.path.splitext(p)[0]: p for p in glob.glob(a.usc + '/**/*.txt', recursive=True)}
    for p in sorted(glob.glob(a.usc + '/**/*.wav', recursive=True) + glob.glob(a.usc + '/**/*.flac', recursive=True)):
        k = spk_of(p)
        if k not in spk_map: drop['usc: sifat/soʻzlovchi'] += 1; continue
        t = txts.get(os.path.splitext(p)[0])
        if not t: drop['usc: matn yoʻq'] += 1; continue
        raw = open(t, encoding='utf-8', errors='ignore').read().strip()
        if not raw or re.search(r'[<>\[\]{}#@*]', raw): drop['usc: maxsus belgi'] += 1; continue
        cyr = uznorm.normalize(raw)
        ids = ids_of(cyr)
        if ids is None: drop['usc: belgi'] += 1; continue
        try: n = sf.info(p).frames
        except Exception: drop['usc: audio'] += 1; continue
        rows.append({'p': p, 'ids': ids, 'spk': spk_map[k], 'n': n, 'src': 'usc'})
with open(a.out, 'w') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(held, open(os.path.join(os.path.dirname(os.path.abspath(a.out)), 'held.json'), 'w'), ensure_ascii=False)
json.dump(spk_map, open(os.path.join(os.path.dirname(os.path.abspath(a.out)), 'spk_map.json'), 'w'), ensure_ascii=False)
H = collections.defaultdict(float)
for r in rows: H[r['src']] += r['n'] / 16000 / 3600
print('manifest', len(rows), {k: round(v, 1) for k, v in H.items()}, 'soʻzlovchi', len(spk_map), 'held', len(held), 'tashlandi', dict(drop), flush=True)
