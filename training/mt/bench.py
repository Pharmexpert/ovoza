import json, time, sys
import ctranslate2, sacrebleu
from transformers import AutoTokenizer

P = json.load(open('/tmp/claude-0/par.json', encoding='utf-8'))
ids = [str(i) for i in P['ids'][:60]]
src = [P['uz'][i] for i in ids]
ref_ru = [P['ru'][i] for i in ids]
ref_en = [P['en'][i] for i in ids]

def run(nom, yol, tokdan, kod_uz, kod_ru, kod_en):
    tok = AutoTokenizer.from_pretrained(tokdan, local_files_only=True)
    tr = ctranslate2.Translator(yol, device='cpu', inter_threads=2, intra_threads=2)
    out = {}
    for til, kod, ref in (('ru', kod_ru, ref_ru), ('en', kod_en, ref_en)):
        tok.src_lang = kod_uz
        batches = [tok.convert_ids_to_tokens(tok.encode(s)) for s in src]
        t0 = time.time()
        res = tr.translate_batch(batches, target_prefix=[[kod]] * len(batches),
                                 beam_size=4, max_batch_size=8)
        dt = time.time() - t0
        hyp = []
        for r in res:
            t = r.hypotheses[0]
            if t and t[0] == kod:
                t = t[1:]
            hyp.append(tok.decode(tok.convert_tokens_to_ids(t), skip_special_tokens=True))
        ch = sacrebleu.corpus_chrf(hyp, [ref]).score
        bl = sacrebleu.corpus_bleu(hyp, [ref]).score
        out['uz-' + til] = (ch, bl, dt, hyp[0][:90])
    del tr
    return out

if __name__ == '__main__':
    qaysi = sys.argv[1]
    if qaysi == 'nllb':
        r = run('NLLB-600M', 'nllb_ct2', 'facebook/nllb-200-distilled-600M',
                'uzn_Latn', 'rus_Cyrl', 'eng_Latn')
    else:
        r = run('M2M-418M', 'm2m_ct2', 'facebook/m2m100_418M', 'uz', '__ru__', '__en__')
    for k, v in r.items():
        print('%s  chrF %.1f  BLEU %.1f  %.1fs' % (k, v[0], v[1], v[2]))
        print('    ', v[3])
