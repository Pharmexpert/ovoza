# Tarjima modellarini solishtirish (23.12.2026)

Maqsad: NLLB-200-distilled-600M (**CC-BY-NC** — faqat bepul foydalanishga ruxsat)
oʻrniga tijorat litsenziyali model topish. IELTS kurslari pullik boʻlsa va
tarjima oʻsha mahsulotning bir qismi boʻlsa, hozirgi litsenziya buziladi.

## Usul

FLEURS toʻplamidan **339 ta parallel gap** (uz / ru / en bir xil mazmun);
oʻlchov — `sacrebleu` chrF va BLEU; barchasi CTranslate2 int8, 2 oqim, CPU.
Skriptlar: `bench.py` (NLLB, M2M), `bopus.py` (OPUS-MT), `bmad.py` (MADLAD).

## Natija

| Model | Litsenziya | uz→ru chrF | uz→en chrF | Tezlik | Hajm |
|---|---|---|---|---|---|
| **NLLB-600M** (hozirgi) | CC-BY-NC ❌ | **44,2** | **57,1** | 0,5 s/gap | 600 MB |
| MADLAD-400-3B | Apache-2.0 ✅ | 20,1¹ | 52,8 | 4–18 s/gap | 2,8 GB |
| OPUS-MT mul-mul | Apache-2.0 ✅ | 26,6 | 33,3 | 0,25 s/gap | 244 MB |
| M2M-100 418M | MIT ✅ | 15,9 | 18,8 | 1 s/gap | 471 MB |

¹ ochkoʻz (greedy) dekodlashda takrorlanish halqasiga tushdi; nur qidiruvi bilan
yuqoriroq boʻlardi, lekin tezlik yanada pasayadi va 8 GB serverda xotira yetmaydi.

## Xulosa

Sinalganlar orasida **oʻzbek tili uchun NLLB oʻrnini bosadigani yoʻq**:
Apache-2.0 modellar yo sifat jihatidan ancha past (OPUS, M2M), yo serverimiz
koʻtarmaydigan darajada ogʻir va sekin (MADLAD-3B).

Shuning uchun uch yoʻldan biri tanlanadi:
1. **NLLB qoladi, tarjima bepul qoladi** — litsenziya buzilmaydi (tavsiya).
2. Pullik foydalanuvchilar uchun tijorat API (Google Cloud Translation oʻzbekchani
   qoʻllab-quvvatlaydi) — har soʻrov uchun toʻlanadi.
3. Apache-2.0 asosda (MADLAD yoki boshqa) **oʻz modelimizni oʻqitish** — uzoq yoʻl.
