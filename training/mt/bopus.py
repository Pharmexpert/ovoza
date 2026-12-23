import json, time
import ctranslate2, sacrebleu
from transformers import AutoTokenizer

P = json.load(open('/tmp/claude-0/par.json', encoding='utf-8'))
ids = [str(i) for i in P['ids'][:60]]
src = [P['uz'][i] for i in ids]
tok = AutoTokenizer.from_pretrained('Helsinki-NLP/opus-mt-tc-bible-big-mul-mul', local_files_only=True)
tr = ctranslate2.Translator('opus_ct2', device='cpu', inter_threads=2, intra_threads=2)

for til, bel, ref in (('ru', '>>rus<<', [P['ru'][i] for i in ids]),
                      ('en', '>>eng<<', [P['en'][i] for i in ids])):
    b = [tok.convert_ids_to_tokens(tok.encode(bel + ' ' + s)) for s in src]
    t0 = time.time()
    res = tr.translate_batch(b, beam_size=4, max_batch_size=8)
    dt = time.time() - t0
    hyp = [tok.decode(tok.convert_tokens_to_ids(r.hypotheses[0]), skip_special_tokens=True) for r in res]
    print('uz-%s  chrF %.1f  BLEU %.1f  %.1fs' % (
        til, sacrebleu.corpus_chrf(hyp, [ref]).score, sacrebleu.corpus_bleu(hyp, [ref]).score, dt))
    print('     ', hyp[0][:95])
