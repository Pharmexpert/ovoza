"""export_lumo.py — 22.12.2026 · Lumo TTS (tiny-voca) modelini ONNX'ga chiqarish.

Maqsad: Ovoza ovozlari (Nilufar, Madina, Jasur, Bekzod) telefonda INTERNETSIZ ishlasin.
Hozir ular ovoza.cloud serverida sintez qilinadi.

Nega bitta emas, IKKITA graf:
  `lumo_enc.onnx`  — tokenlar → yashirin holat + davomiylik bashorati
  `lumo_dec.onnx`  — kengaytirilgan kadrlar → to'lqin (prosodiya + akustika + vokoder)
Orasidagi «kengaytirish» (har bir tokenni o'z davomiyligicha takrorlash) — ma'lumotga bog'liq
o'lcham, ONNX uni yomon ko'radi. Uni Java tomonida bajaramiz: oddiy sikl, bir necha qator kod.
Shu bilan `searchsorted`, `pad_sequence` va boshqa eksport qilib bo'lmaydigan amallar yo'qoladi.

Vokoderdagi Fourier amallari `fft_onnx.py` dagi matritsa ko'paytmalari bilan almashtiriladi.

Ishga tushirish:
    python3 export_lumo.py --model /path/lumo.pt --code /path/lumo/code --out ./onnx
"""
import argparse
import math
import os
import sys
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fft_onnx import FFTPack

OPSET = 17


# ———————————————————————————————————————————————————————————————————————————————
# Vokoderning Fourier qismi — ONNX'ga tushadigan ko'rinishda
# ———————————————————————————————————————————————————————————————————————————————
class VocoderFFT(nn.Module):
    """`filtered` va `cepstrum_response` o'rniga: kompleks son o'rniga (re, im) juftligi."""

    def __init__(self, c):
        super().__init__()
        self.synth = FFTPack(c.synth_fft, torch.hann_window(c.synth_fft))
        self.synth.hop = c.synth_hop
        self.noise = FFTPack(c.noise_fft, torch.hann_window(c.noise_fft))
        self.noise.hop = c.noise_hop

    @staticmethod
    def cepstrum(pack, causal, anti):
        """exp(rfft(cepstr)) — minimal fazali filtr. Natija: (re, im)."""
        n = pack.n
        parts = [causal]
        tail = n - causal.shape[-1] - (anti.shape[-1] if anti is not None else 0)
        if tail > 0:
            parts.append(causal.new_zeros(*causal.shape[:-1], tail))
        if anti is not None:
            parts.append(anti.flip(-1))
        buf = torch.cat(parts, dim=-1)
        re, im = pack.rfft(buf)
        mag = torch.exp(re.clamp(-14, 6))
        return mag * torch.cos(im), mag * torch.sin(im)

    @staticmethod
    def filtered(pack, source, r_re, r_im, length):
        """STFT → javob bilan ko'paytirish → ISTFT. r_*: [B, frames, bins]."""
        s_re, s_im = pack.stft(source)
        a, b = r_re.transpose(1, 2), r_im.transpose(1, 2)
        return pack.istft(s_re * a - s_im * b, s_re * b + s_im * a, length)


def patched_source_filter(sf, vfft, hidden, f0, lengths, noise, pulse_train, length_mask):
    """`SourceFilter.forward` ning aynan o'zi, faqat kompleks sonlarsiz."""
    c = sf.config
    frames = hidden.shape[1]
    samples = frames * c.hop
    hidden = hidden.float()
    audible = length_mask(lengths * c.hop, samples).to(hidden.dtype)
    last = (lengths - 1).clamp_min(0)[:, None]

    h = sf.harmonic(hidden)
    split = c.cep_causal + c.cep_anti
    sub = sf._subframes(frames, lengths, sf.harmonic_steps)
    here = sub // sf.harmonic_steps
    following = torch.minimum((sub + 1) // sf.harmonic_steps, last)
    causal = 0.5 * (sf._take(h[..., :c.cep_causal], here) + sf._take(h[..., :c.cep_causal], following)) * sf.causal_lifter
    anti = 0.5 * (sf._take(h[..., c.cep_causal:split], here) + sf._take(h[..., c.cep_causal:split], following)) * sf.anti_lifter
    gain = h[..., split:].flatten(1).gather(1, sub)[..., None]
    causal = torch.cat((causal[..., :1] + gain, causal[..., 1:]), dim=-1)
    hr_re, hr_im = vfft.cepstrum(vfft.synth, causal, anti)

    n = sf.noise(hidden)
    sub = sf._subframes(frames, lengths, sf.noise_steps)
    shape = sf._take(n[..., :c.noise_cep], sub // sf.noise_steps) * sf.noise_lifter
    gain = n[..., c.noise_cep:].flatten(1).gather(1, sub)[..., None]
    shape = torch.cat((shape[..., :1] + gain, shape[..., 1:]), dim=-1)
    nr_re, nr_im = vfft.cepstrum(vfft.noise, shape, None)

    idx = torch.minimum(torch.arange(frames, device=f0.device)[None], last)
    f0 = f0.float().gather(1, idx)
    pulses = pulse_train(f0, c.sample_rate, c.hop, c.harmonic_limit, None) * audible

    def shaped(src, re, im, pack):
        padded = F.pad(src, (0, pack.n // 2))
        return VocoderFFT.filtered(pack, padded, re, im, src.shape[-1])

    wave = (shaped(pulses, hr_re, hr_im, vfft.synth)
            + shaped(noise * audible, nr_re, nr_im, vfft.noise))
    return wave * audible



def pulse_train_f32(f0, sample_rate, hop, limit=0.47, phase=None):
    """`tiny_voca.model.pulse_train` ning aynan o'zi, faqat burchak o'ralgandan KEYIN float32.

    Nega: faza yig'indisi (cumsum) uzun audio uchun float64 da bo'lishi shart, lekin
    `remainder` dan keyin burchak [0, 2π) ga tushadi va u yerda float32 yetarli. Shu bilan
    grafdan double sin/cos chiqib ketadi — ularning ONNX Runtime'da hamma versiyada
    amalga oshirilishi yo'q (ORT 1.20: «Could not find an implementation for Cos»).
    """
    frames = f0.shape[1]
    knots = torch.log(f0.double().clamp_min(1.0))
    knots = torch.cat((knots, knots[:, -1:]), dim=1)
    position = torch.arange(frames * hop, device=f0.device, dtype=torch.float64) / hop
    low = position.floor().long()
    weight = position - low
    frequency = torch.exp(knots[:, low] * (1 - weight) + knots[:, low + 1] * weight)
    theta = 2 * math.pi * torch.cumsum(frequency / sample_rate, dim=1)
    if phase is not None:
        theta = theta + phase.double()[:, None]
    theta = torch.remainder(theta, 2 * math.pi).float()          # <<< shu yerdan keyin float32
    harmonics = (limit * sample_rate / frequency).clamp_min(1.0).float()
    whole = torch.floor(harmonics)
    denominator = 2 * torch.sin(theta / 2)
    tiny = denominator.abs() < 1e-7
    core = torch.where(tiny, whole,
                       torch.sin((whole + 0.5) * theta) / torch.where(tiny, torch.ones_like(denominator), denominator) - 0.5)
    wave = core + (harmonics - whole) * torch.cos((whole + 1) * theta)
    return wave * torch.sqrt(2.0 / harmonics)


# ———————————————————————————————————————————————————————————————————————————————
# Eksport uchun o'ramlar
# ———————————————————————————————————————————————————————————————————————————————
class EncGraph(nn.Module):
    """tokens, stress, speaker → hidden, duration_head, phone, vowel.

    Davomiylikni yaxlitlash (speed bilan) Java tomonida bajariladi — shunda tezlikni
    modelni qayta chiqarmasdan o'zgartirish mumkin."""

    def __init__(self, m):
        super().__init__()
        self.m = m

    def forward(self, tokens, stress, speaker):
        m = self.m
        mask = torch.ones_like(tokens, dtype=torch.bool)
        x = (m.tokens(tokens) + m.stress(stress) + m.voices(speaker)[:, None])
        hidden = m.encoder(x, mask)
        dur = m.duration(hidden, mask).float()
        phone = m.phone_tokens[tokens].to(torch.int64)
        vowel = m.vowel_tokens[tokens].to(torch.int64)
        return hidden, dur, phone, vowel


class DecGraph(nn.Module):
    """hidden + kadr indekslari → to'lqin.

    Java beradi: `index[1,F]` (har bir kadr qaysi tokenniki), `feat[1,F,3]`
    (token ichidagi o'rin), `vowel[1,F]`, `noise[1,F*hop]`, `pitch_shift`.
    """

    def __init__(self, m):
        super().__init__()
        self.m = m
        self.vfft = VocoderFFT(m.config)

    def forward(self, hidden, index, feat, speaker, vowel, noise, pitch_shift):
        m = self.m
        c = m.config
        from tiny_voca.model import length_mask
        pulse_train = pulse_train_f32
        F_ = index.shape[1]
        mask = torch.ones(1, F_, dtype=torch.bool, device=hidden.device)
        exp = hidden.gather(1, index[..., None].expand(-1, -1, hidden.shape[-1]))
        frames = exp + m.frame_position(feat) + m.frame_voices(speaker)[:, None]
        ph, pros = m.predict_prosody(frames, mask)
        # unli tovush har doim jarangli bo'lsin (asl koddagi voiced_vowels)
        v = vowel.to(torch.bool)
        pros = torch.cat((pros[..., :1],
                          torch.where(v, pros[..., 1].clamp_min(2.0), pros[..., 1])[..., None],
                          pros[..., 2:]), dim=-1)
        acoustic = m.decode(ph, m.hard_prosody(pros), mask)
        pitch = pros[..., 0] + pitch_shift
        f0 = m.frequency(pitch)
        lengths = torch.full((1,), F_, dtype=torch.int64, device=hidden.device)
        return patched_source_filter(m.vocoder, self.vfft, acoustic, f0, lengths, noise,
                                     pulse_train, length_mask)


# ———————————————————————————————————————————————————————————————————————————————
def expand_py(durations, hop):
    """`TinyVoca.expand` ning Java'da takrorlanadigan qismi — tekshirish uchun."""
    ends = durations.cumsum(1)
    total = int(ends[0, -1])
    index = torch.searchsorted(ends, torch.arange(total)[None], right=True).clamp(max=durations.shape[1] - 1)
    owned = durations.gather(1, index).clamp_min(1)
    offset = torch.arange(total)[None] - (ends.gather(1, index) - durations.gather(1, index))
    rel = (offset.float() + 0.5) / owned
    feat = torch.stack((rel, 1 - rel, torch.log1p(owned.float()) / 4), dim=-1)
    return index, feat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--code", required=True, help="lumo/code papkasi")
    ap.add_argument("--out", default="onnx")
    ap.add_argument("--text", default="Assalomu alaykum. Ovoza endi internetsiz ham gapiradi.")
    ap.add_argument("--voice", default="nilufar")
    a = ap.parse_args()

    sys.path.insert(0, a.code)
    from tiny_voca.infer import load_model, match_frontend
    from tiny_voca.text import phonemize

    match_frontend(a.model)
    m = load_model(a.model, check_frontend=False).eval()
    c = m.config
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    ph = phonemize(a.text)
    tokens = torch.tensor([list(ph.ids)], dtype=torch.long)
    stress = torch.tensor([list(ph.stress)], dtype=torch.long)
    speaker = torch.tensor([c.speakers.index(a.voice)], dtype=torch.long)

    enc = EncGraph(m).eval()
    with torch.no_grad():
        hidden, dur, phone, vowel = enc(tokens, stress, speaker)
        frames_n = torch.round(torch.expm1(dur[..., 0].clamp(0, math.log1p(400)))).long().clamp_min(1)
        present = phone.bool() | (dur[..., 1] > 0)
        durations = torch.where(present, frames_n, torch.zeros_like(frames_n))
        index, feat = expand_py(durations, c.hop)
        total = index.shape[1]
        fvowel = vowel.gather(1, index)
        noise = torch.randn(1, total * c.hop, generator=torch.Generator().manual_seed(0))
        dec = DecGraph(m).eval()
        wave = dec(hidden, index, feat, speaker, fvowel, noise, torch.zeros(()))
    print("kadrlar: %d, namunalar: %d (%.2f s)" % (total, wave.shape[-1], wave.shape[-1] / c.sample_rate))

    torch.onnx.export(enc, (tokens, stress, speaker), str(out / "lumo_enc.onnx"),
                      input_names=["tokens", "stress", "speaker"],
                      output_names=["hidden", "duration", "phone", "vowel"],
                      dynamic_axes={"tokens": {1: "n"}, "stress": {1: "n"}, "hidden": {1: "n"},
                                    "duration": {1: "n"}, "phone": {1: "n"}, "vowel": {1: "n"}},
                      opset_version=OPSET, do_constant_folding=True, dynamo=False)
    print("lumo_enc.onnx:", (out / "lumo_enc.onnx").stat().st_size // 1024, "KB")

    torch.onnx.export(dec, (hidden, index, feat, speaker, fvowel, noise, torch.zeros(())),
                      str(out / "lumo_dec.onnx"),
                      input_names=["hidden", "index", "feat", "speaker", "vowel", "noise", "pitch_shift"],
                      output_names=["wave"],
                      dynamic_axes={"hidden": {1: "n"}, "index": {1: "f"}, "feat": {1: "f"},
                                    "vowel": {1: "f"}, "noise": {1: "s"}, "wave": {1: "s"}},
                      opset_version=OPSET, do_constant_folding=True, dynamo=False)
    print("lumo_dec.onnx:", (out / "lumo_dec.onnx").stat().st_size // 1024, "KB")

    # ——— tekshirish: ONNX natijasi PyTorch bilan bir xilmi ———
    import numpy as np
    import onnxruntime as ort
    se = ort.InferenceSession(str(out / "lumo_enc.onnx"), providers=["CPUExecutionProvider"])
    sd = ort.InferenceSession(str(out / "lumo_dec.onnx"), providers=["CPUExecutionProvider"])
    h2, d2, p2, v2 = se.run(None, {"tokens": tokens.numpy(), "stress": stress.numpy(),
                                   "speaker": speaker.numpy()})
    print("enc hidden |Δ| =", float(np.abs(h2 - hidden.numpy()).max()))
    w2 = sd.run(None, {"hidden": hidden.numpy(), "index": index.numpy(), "feat": feat.numpy(),
                       "speaker": speaker.numpy(), "vowel": fvowel.numpy(), "noise": noise.numpy(),
                       "pitch_shift": np.array(0, dtype=np.float32)})[0]
    d = np.abs(w2 - wave.numpy())
    print("wave |Δ| max = %.2e, RMS = %.2e (signal RMS %.3f)"
          % (d.max(), float(np.sqrt((d ** 2).mean())), float(wave.pow(2).mean().sqrt())))

    import soundfile as sf
    sf.write(str(out / "onnx_namuna.wav"), w2[0] / max(1e-6, abs(w2).max()) * 0.95, c.sample_rate)
    sf.write(str(out / "torch_namuna.wav"), wave[0].numpy() / max(1e-6, wave.abs().max().item()) * 0.95, c.sample_rate)
    print("namunalar yozildi:", out)


if __name__ == "__main__":
    main()
