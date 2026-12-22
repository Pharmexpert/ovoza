"""fft_onnx.py — 22.12.2026 · Lumo vokoderining Fourier amallarini ONNX'ga tushadigan
ko'rinishga o'tkazish.

Muammo: `torch.fft.rfft`, `torch.stft` va `torch.istft` ONNX eksportyorida yo'q — Lumo'ni
telefonda internetsiz ishlatish shularga tirelib qolgan edi.

Yechim: uchalasini ham oddiy matritsa ko'paytmasi va svyortkaga yoyamiz. Natija bit-ma-bit
emas, lekin xatolik 1e-6 darajasida — eshitishda farq yo'q.

  rfft(x)   → x @ Wc,  x @ Ws          (DFT matritsasi)
  stft(x)   → conv1d(x, oyna*bazis)     (qadam = hop)
  istft(X)  → matmul + conv_transpose1d (o'zaro qoplanib qo'shish) + oyna normasi

Hamma matritsalar oldindan hisoblanadi va ONNX ichida doimiy sifatida yotadi.
"""
import math

import torch
import torch.nn.functional as F


def dft_matrices(n, dtype=torch.float32):
    """rfft uchun: Wc[t, k] = cos(2πkt/n), Ws[t, k] = -sin(2πkt/n). Shakli [n, n//2+1]."""
    t = torch.arange(n, dtype=torch.float64)[:, None]
    k = torch.arange(n // 2 + 1, dtype=torch.float64)[None, :]
    ang = 2 * math.pi * k * t / n
    return torch.cos(ang).to(dtype), (-torch.sin(ang)).to(dtype)


def irfft_matrices(n, dtype=torch.float32):
    """irfft uchun: y[t] = (X_re @ IC - X_im @ IS)[t] / n.
    k = 0 va k = n/2 bir marta, qolganlari ikki marta hisobga olinadi."""
    k = torch.arange(n // 2 + 1, dtype=torch.float64)[:, None]
    t = torch.arange(n, dtype=torch.float64)[None, :]
    c = torch.full((n // 2 + 1, 1), 2.0, dtype=torch.float64)
    c[0] = 1.0
    c[-1] = 1.0
    ang = 2 * math.pi * k * t / n
    return (c * torch.cos(ang)).to(dtype), (c * torch.sin(ang)).to(dtype)


def stft_kernels(n, window, dtype=torch.float32):
    """conv1d uchun yadrolar: [n//2+1, 1, n]. Oyna bazisga oldindan ko'paytiriladi."""
    wc, ws = dft_matrices(n, torch.float64)
    w = window.to(torch.float64)[:, None]
    return (wc * w).T[:, None, :].to(dtype).contiguous(), (ws * w).T[:, None, :].to(dtype).contiguous()


class FFTPack(torch.nn.Module):
    """Bitta fft o'lchami uchun barcha doimiy matritsalar."""

    def __init__(self, n, window=None):
        super().__init__()
        self.n = n
        wc, ws = dft_matrices(n)
        self.register_buffer("wc", wc, persistent=False)
        self.register_buffer("ws", ws, persistent=False)
        ic, is_ = irfft_matrices(n)
        self.register_buffer("ic", ic, persistent=False)
        self.register_buffer("is_", is_, persistent=False)
        if window is None:
            window = torch.hann_window(n)
        self.register_buffer("win", window, persistent=False)
        kc, ks = stft_kernels(n, window)
        self.register_buffer("kc", kc, persistent=False)
        self.register_buffer("ks", ks, persistent=False)
        # o'zaro qoplanib qo'shish uchun birlik yadro: [n, 1, n]
        self.register_buffer("ola", torch.eye(n)[:, None, :], persistent=False)
        self.register_buffer("win2", (window ** 2)[None, :, None], persistent=False)

    def rfft(self, x):
        """x: [..., n] → (haqiqiy, mavhum), har biri [..., n//2+1]."""
        return x @ self.wc, x @ self.ws

    def stft(self, x):
        """x: [B, L] → (re, im), har biri [B, n//2+1, T]. center=True, nol bilan to'ldiriladi."""
        p = self.n // 2
        xp = F.pad(x[:, None, :], (p, p))
        return F.conv1d(xp, self.kc, stride=self.hop), F.conv1d(xp, self.ks, stride=self.hop)

    def istft(self, re, im, length):
        """(re, im): [B, n//2+1, T] → [B, length]. center=True ni ochib tashlaydi."""
        # kadrlarni vaqt sohasiga qaytaramiz: [B, T, n]
        frames = (re.transpose(1, 2) @ self.ic - im.transpose(1, 2) @ self.is_) / self.n
        frames = frames * self.win                                   # sintez oynasi
        y = F.conv_transpose1d(frames.transpose(1, 2), self.ola, stride=self.hop)[:, 0]
        # oyna kvadratlari yig'indisi — torch.istft ham shunga bo'ladi
        ones = self.win2.expand(re.shape[0], self.n, re.shape[-1])
        norm = F.conv_transpose1d(ones, self.ola, stride=self.hop)[:, 0]
        y = y / norm.clamp_min(1e-11)
        p = self.n // 2
        return y[:, p:p + length]
