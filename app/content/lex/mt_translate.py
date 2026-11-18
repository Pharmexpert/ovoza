#!/usr/bin/env python3
"""NLLB-200 bilan ommaviy tarjima (en → uz / ru), uzilsa davom ettiriladigan.

Litsenziya ogohlantirishi: NLLB-200 — CC-BY-NC. Natija faqat bepul rejimda
ishlatiladi va bazada ALOHIDA maydonda saqlanadi («mashina tarjimasi» belgisi
bilan), tasdiqlangan tarjimalar bilan aralashtirilmaydi.

Ishlatish:
  python3 mt_translate.py eval  <pack> uzn_Latn 400          # aniqlikni oʻlchash
  python3 mt_translate.py run   <pack> uzn_Latn out.jsonl    # yetishmaganlarini tarjima qilish
"""
import json, os, re, sys, time, collections

APOS = str.maketrans({"\u2018": "'", "\u2019": "'", "\u02bb": "'", "\u02bc": "'", "`": "'"})


def norm(t):
    """Taqqoslash uchun: tutuq belgisining har qanday varianti bir xil hisoblanadi."""
    return re.sub(r"\s+", " ", t.lower().translate(APOS).replace("'", "")).strip(" .")

MODEL = os.environ.get("NLLB_MODEL", "facebook/nllb-200-distilled-600M")
BATCH = int(os.environ.get("MT_BATCH", "24"))
FIELD = {"uzn_Latn": "uz", "rus_Cyrl": "ru"}


def load_pack(pack):
    idx = json.load(open(os.path.join(pack, "lx_idx.json"), encoding="utf-8"))
    rows = []
    for s in idx["shards"]:
        rows += json.load(open(os.path.join(pack, "lx_%s.json" % s), encoding="utf-8"))
    return rows


# --- oʻzbek kirill → lotin (MADLAD «uz» ni kirillda qaytaradi) ---
CYR2LAT = [("ё", "yo"), ("ж", "j"), ("ч", "ch"), ("ш", "sh"), ("ю", "yu"), ("я", "ya"),
           ("ў", "o\u02bb"), ("ғ", "g\u02bb"), ("қ", "q"), ("ҳ", "h"), ("ц", "ts"),
           ("а", "a"), ("б", "b"), ("в", "v"), ("г", "g"), ("д", "d"), ("е", "e"), ("з", "z"),
           ("и", "i"), ("й", "y"), ("к", "k"), ("л", "l"), ("м", "m"), ("н", "n"), ("о", "o"),
           ("п", "p"), ("р", "r"), ("с", "s"), ("т", "t"), ("у", "u"), ("ф", "f"), ("х", "x"),
           ("ъ", "\u02bc"), ("ы", "i"), ("ь", ""), ("э", "e")]


def cyr2lat(t):
    if not re.search(r"[а-яёўғқҳ]", t, re.I):
        return t
    out = []
    for ch in t:
        low = ch.lower()
        rep = None
        for a, b in CYR2LAT:
            if low == a:
                rep = b
                break
        if rep is None:
            out.append(ch)
        else:
            out.append(rep.capitalize() if ch.isupper() and rep else rep)
    r = "".join(out)
    r = re.sub(r"(^|[\saeiouAEIOU])e", lambda m: m.group(1) + "ye", r) if False else r
    return r


def dedupe(t):
    """«хорижда хорижда хорижда» kabi takrorlarni olib tashlaydi."""
    w = t.split()
    out = []
    for x in w:
        if len(out) >= 2 and out[-1] == x and out[-2] == x:
            continue
        if out and out[-1] == x:
            continue
        out.append(x)
    return " ".join(out)


def engine_madlad(tgt):
    """MADLAD-400 (Apache 2.0), CTranslate2 int8 — tijorat cheklovisiz."""
    import ctranslate2, sentencepiece as spm
    d = os.environ["MADLAD_DIR"]
    sp = spm.SentencePieceProcessor(os.path.join(d, "sentencepiece.model"))
    tr = ctranslate2.Translator(d, device="cpu", compute_type="int8",
                                inter_threads=1, intra_threads=int(os.environ.get("MT_THREADS", "2")))
    code = {"uzn_Latn": "<2uz>", "rus_Cyrl": "<2ru>"}[tgt]

    def run(texts):
        toks = [sp.encode(code + " " + t, out_type=str) for t in texts]
        res = tr.translate_batch(toks, beam_size=1,
                                 max_decoding_length=int(os.environ.get("MT_MAXTOK", "14")),
                                 repetition_penalty=1.6, no_repeat_ngram_size=2,
                                 max_batch_size=len(toks))
        outs = []
        for r in res:
            t = dedupe(sp.decode(r.hypotheses[0]).strip())
            outs.append(cyr2lat(t) if tgt == "uzn_Latn" else t)
        return outs
    return run


def engine_m2m(tgt):
    """M2M100 (MIT) — tijorat cheklovisiz, kichik va tez."""
    import torch
    from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer
    torch.set_num_threads(int(os.environ.get("MT_THREADS", "2")))
    name = os.environ.get("M2M_MODEL", "facebook/m2m100_418M")
    tok = M2M100Tokenizer.from_pretrained(name)
    mdl = M2M100ForConditionalGeneration.from_pretrained(name).eval()
    if os.environ.get("MT_INT8", "1") == "1":
        try:
            mdl = torch.quantization.quantize_dynamic(mdl, {torch.nn.Linear}, dtype=torch.qint8)
        except Exception:
            pass
    tok.src_lang = "en"
    code = {"uzn_Latn": "uz", "rus_Cyrl": "ru"}[tgt]
    bos = tok.get_lang_id(code)

    def run(texts):
        import torch
        with torch.inference_mode():
            enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=32)
            out = mdl.generate(**enc, forced_bos_token_id=bos, num_beams=1,
                               max_new_tokens=int(os.environ.get("MT_MAXTOK", "12")))
        return [dedupe(t.strip()) for t in tok.batch_decode(out, skip_special_tokens=True)]
    return run


def engine_nllb_ct2(tgt):
    """NLLB (CTranslate2 int8 shakli, masalan OpenNMT/nllb-200-distilled-1.3B-ct2-int8).
    NLLB_CT2=<model papkasi>, NLLB_TOK=<tokenizer papkasi>, MT_BEAM=nur kengligi."""
    import ctranslate2
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(os.environ.get("NLLB_TOK", MODEL), src_lang="eng_Latn")
    tr = ctranslate2.Translator(os.environ["NLLB_CT2"], device="cpu", compute_type="int8",
                                inter_threads=1, intra_threads=int(os.environ.get("MT_THREADS", "2")))
    beam = int(os.environ.get("MT_BEAM", "4"))
    maxtok = int(os.environ.get("MT_MAXTOK", "14"))

    def run(texts):
        src = [tok.convert_ids_to_tokens(tok.encode(t)) for t in texts]
        res = tr.translate_batch(src, target_prefix=[[tgt]] * len(src), beam_size=beam,
                                 max_decoding_length=maxtok, repetition_penalty=1.2,
                                 no_repeat_ngram_size=3)
        out = []
        for r in res:
            toks = r.hypotheses[0]
            if toks and toks[0] == tgt:
                toks = toks[1:]
            out.append(dedupe(tok.decode(tok.convert_tokens_to_ids(toks), skip_special_tokens=True).strip()))
        return out
    return run


def engine(tgt):
    if os.environ.get("NLLB_CT2"):
        return engine_nllb_ct2(tgt)
    if os.environ.get("M2M_MODEL"):
        return engine_m2m(tgt)
    if os.environ.get("MADLAD_DIR"):
        return engine_madlad(tgt)
    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    torch.set_num_threads(int(os.environ.get("MT_THREADS", "2")))
    tok = AutoTokenizer.from_pretrained(MODEL, src_lang="eng_Latn")
    mdl = AutoModelForSeq2SeqLM.from_pretrained(MODEL, torch_dtype=torch.float32).eval()
    if os.environ.get("MT_INT8", "1") == "1":      # CPU da 2-3 barobar tez
        try:
            mdl = torch.quantization.quantize_dynamic(mdl, {torch.nn.Linear}, dtype=torch.qint8)
            print("int8 kvantlash yoqildi", flush=True)
        except Exception as e:
            print("int8 ishlamadi:", e, flush=True)
    bos = tok.convert_tokens_to_ids(tgt)

    def run(texts):
        import torch
        with torch.inference_mode():
            enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=32)
            out = mdl.generate(**enc, forced_bos_token_id=bos, max_new_tokens=int(os.environ.get("MT_MAXTOK", "14")),
                               num_beams=1, do_sample=False)
        return [t.strip() for t in tok.batch_decode(out, skip_special_tokens=True)]
    return run


def batched(items, run, note=""):
    """uzunlik boʻyicha guruhlab tarjima qiladi (padding kam boʻlsin)."""
    order = sorted(range(len(items)), key=lambda i: len(items[i]))
    res = [None] * len(items)
    t0, done = time.time(), 0
    for i in range(0, len(order), BATCH):
        part = order[i:i + BATCH]
        outs = run([items[j] for j in part])
        for j, o in zip(part, outs):
            res[j] = o
        done += len(part)
        if done % (BATCH * 10) == 0:
            sp = done / max(time.time() - t0, 1e-6)
            print(f"  {note}{done}/{len(items)}  {sp:.1f} soʻz/s  "
                  f"qolgan ~{(len(items)-done)/max(sp,1e-6)/60:.0f} daq", flush=True)
    return res


def do_eval(pack, tgt, n):
    f = FIELD[tgt]
    rows = [r for r in load_pack(pack) if r.get(f)]
    rows.sort(key=lambda r: r["w"].lower())
    step = max(1, len(rows) // int(n))
    sample = rows[::step][:int(n)]
    run = engine(tgt)
    outs = batched([r["w"] for r in sample], run, "eval ")
    exact = soft = 0
    ex = []
    for r, o in zip(sample, outs):
        gold = [norm(g) for g in r[f]]
        goldparts = set()
        for g in gold:
            goldparts.update(x.strip() for x in re.split(r"[,;/]", g) if x.strip())
        ol = norm(o)
        if ol in gold or ol in goldparts:
            exact += 1
        elif any(ol in g or g in ol for g in gold):
            soft += 1
        elif len(ex) < 12:
            ex.append((r["w"], o, r[f][0]))
    tot = len(sample)
    print(json.dumps({"lang": tgt, "checked": tot, "exact": exact, "partial": soft,
                      "exact_%": round(100 * exact / tot, 1),
                      "exact+partial_%": round(100 * (exact + soft) / tot, 1)}, ensure_ascii=False))
    for w, o, g in ex:
        print(f"    {w:18} MT={o[:34]:36} tasdiqlangan={g[:28]}")


def do_run(pack, tgt, out):
    f = FIELD[tgt]
    done = set()
    if os.path.exists(out):
        for line in open(out, encoding="utf-8"):
            try:
                done.add(json.loads(line)["w"])
            except Exception:
                pass
    rows = [r for r in load_pack(pack) if not r.get(f) and r["w"] not in done]
    try:
        from wordfreq import zipf_frequency
        rows.sort(key=lambda r: -zipf_frequency(r["w"].lower(), "en"))   # keraklisi avval
    except Exception:
        pass
    lim = int(os.environ.get("MT_LIMIT", "0"))
    if lim:
        rows = rows[:lim]
    print(f"tarjima qilinadi: {len(rows)} (allaqachon: {len(done)})", flush=True)
    run = engine(tgt)
    fh = open(out, "a", encoding="utf-8")
    for i in range(0, len(rows), BATCH * 20):
        chunk = rows[i:i + BATCH * 20]
        outs = batched([r["w"] for r in chunk], run, f"{tgt} ")
        for r, o in zip(chunk, outs):
            fh.write(json.dumps({"w": r["w"], "t": o}, ensure_ascii=False) + "\n")
        fh.flush()
    fh.close()
    print("tugadi", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "eval":
        do_eval(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 300)
    else:
        do_run(sys.argv[2], sys.argv[3], sys.argv[4])
