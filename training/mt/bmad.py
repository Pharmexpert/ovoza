import json, time
import ctranslate2, sacrebleu, sentencepiece as spm

P = json.load(open('/tmp/claude-0/par.json', encoding='utf-8'))
ids = [str(i) for i in P['ids'][:16]]
src = [P['uz'][i] for i in ids]
sp = spm.SentencePieceProcessor('madlad_ct2/spiece.model')
tr = ctranslate2.Translator('madlad_ct2', device='cpu', compute_type='int8', inter_threads=1, intra_threads=4)

for til, bel, ref in (('ru', '<2ru>', [P['ru'][i] for i in ids]),
                      ('en', '<2en>', [P['en'][i] for i in ids])):
    b = [[bel] + sp.encode(s, out_type=str) + ['</s>'] for s in src]
    t0 = time.time()
    res = tr.translate_batch(b, beam_size=1, max_batch_size=1, max_decoding_length=200)
    dt = time.time() - t0
    hyp = [sp.decode(r.hypotheses[0]) for r in res]
    print('uz-%s  chrF %.1f  BLEU %.1f  %.1fs (%.2f s/gap)' % (
        til, sacrebleu.corpus_chrf(hyp, [ref]).score,
        sacrebleu.corpus_bleu(hyp, [ref]).score, dt, dt/len(src)))
    print('     ', hyp[0][:95])
