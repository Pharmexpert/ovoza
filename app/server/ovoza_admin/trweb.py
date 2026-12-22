"""trweb.py — 11.17 · oʻzbek/rus/ingliz tarjimasi (NLLB-200-distilled-600M, CTranslate2 int8).

Nega CTranslate2: ONNX Runtime bilan oʻsha model 1,8 GB operativ xotira olgan va sekin ishlagan.
CT2 int8 da model ~620 MB, xotira ~1 GB, protsessorda bir necha barobar tez.

Ilovadagi `Translator.java` bilan BIR XIL interfeys: til kodlari uz→uzn_Latn, ru→rus_Cyrl,
en→eng_Latn. Shuning uchun veb tomonda sahifa kodiga tegmasdan ishlaydi.

Model papkasi: $OVOZA_NLLB yoki $OVOZA_DATA/nllb — ichida model.bin, config.json,
shared_vocabulary.json va sentencepiece.bpe.model.

Tokenizator sifatida `transformers` emas, toʻgʻridan-toʻgʻri `sentencepiece` ishlatiladi:
natija bir xil, lekin xotira 1511 MB oʻrniga 1032 MB (serverda torch ham, transformers ham
shart emas). NLLB kirishi: [src_lang] + boʻlaklar + </s>, chiqish prefiksi: [dst_lang].
"""
import os
import re
import threading
import time
from pathlib import Path

DATA = Path(os.environ.get("OVOZA_DATA", "/var/lib/ovoza"))
MDIR = Path(os.environ.get("OVOZA_NLLB", str(DATA / "nllb")))

LANG = {"uz": "uzn_Latn", "ru": "rus_Cyrl", "en": "eng_Latn"}
MAX_CHARS = 6000          # bitta soʻrovdagi eng koʻp belgi
MAX_SENT = 480            # bitta gapning eng koʻp belgisi (undan uzunini boʻlamiz)
BEAM = 2                  # tezlik/sifat muvozanati (4 yadroli serverda 2 yetarli)

_lock = threading.Lock()
_tr = None
_tok = None
_loaded_at = 0.0


def ready() -> bool:
    return (MDIR / "model.bin").exists()


def state() -> dict:
    return {
        "ok": ready(),
        "loaded": _tr is not None,
        "langs": sorted(LANG),
        "dir": str(MDIR),
    }


def _load():
    """Modelni bir marta yuklaydi. Chaqiruvchi _lock ni ushlab turadi."""
    global _tr, _tok, _loaded_at
    if _tr is not None:
        return
    if not ready():
        raise RuntimeError("tarjima modeli yoʻq")
    import ctranslate2
    import sentencepiece as spm

    n = max(1, min(4, os.cpu_count() or 2))
    _tr = ctranslate2.Translator(
        str(MDIR), device="cpu", compute_type="int8",
        inter_threads=1, intra_threads=n,
    )
    _tok = spm.SentencePieceProcessor(model_file=str(MDIR / "sentencepiece.bpe.model"))
    _loaded_at = time.time()


_SENT = re.compile(r"[^.!?…\n]+[.!?…]*\s*|\n+")


def _sentences(text: str):
    """Matnni gaplarga boʻladi. NLLB gap darajasidagi model — uzun xatboshi sifatni tushiradi."""
    out = []
    for part in _SENT.findall(text):
        s = part.strip()
        if not s:
            continue
        while len(s) > MAX_SENT:
            cut = s.rfind(" ", 0, MAX_SENT)
            if cut <= 0:
                cut = MAX_SENT
            out.append(s[:cut].strip())
            s = s[cut:].strip()
        if s:
            out.append(s)
    return out or ([text.strip()] if text.strip() else [])


def translate(text: str, src: str, dst: str) -> str:
    """Matnni tarjima qiladi. src/dst — 'uz' | 'ru' | 'en' (yoki toʻliq NLLB kodi)."""
    text = (text or "").strip()
    if not text:
        return ""
    if len(text) > MAX_CHARS:
        raise ValueError("matn juda uzun")
    s = LANG.get(src, src)
    d = LANG.get(dst, dst)
    if s not in LANG.values() or d not in LANG.values():
        raise ValueError("til qoʻllab-quvvatlanmaydi")
    if s == d:
        return text

    sents = _sentences(text)
    with _lock:
        _load()
        batch = [[s] + _tok.encode(x, out_type=str) + ["</s>"] for x in sents]
        res = _tr.translate_batch(
            batch,
            target_prefix=[[d]] * len(batch),
            beam_size=BEAM,
            max_batch_size=8,
            max_decoding_length=512,
            replace_unknowns=True,
        )
        outs = []
        for r in res:
            toks = r.hypotheses[0]
            if toks and toks[0] == d:
                toks = toks[1:]
            outs.append(_tok.decode(toks))
    return " ".join(x.strip() for x in outs if x.strip())


def translate_all(text: str, src: str) -> dict:
    """Bitta matnni qolgan ikkala tilga tarjima qiladi: {'uz':…, 'ru':…, 'en':…}."""
    src = src if src in LANG else "uz"
    out = {src: (text or "").strip()}
    for k in LANG:
        if k != src:
            out[k] = translate(text, src, k)
    return out


def unload():
    """Xotirani boʻshatish (xizmat boʻsh turganda kerak boʻlsa)."""
    global _tr, _tok
    with _lock:
        _tr = None
        _tok = None
