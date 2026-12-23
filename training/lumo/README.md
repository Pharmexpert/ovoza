# Lumo TTS — ONNX eksporti (oflayn ovoz)

Maqsad: Ovoza ovozlari (Nilufar, Madina, Jasur, Bekzod) telefonda **internetsiz** ishlasin.
Hozir ular `ovoza.cloud` serverida sintez qilinadi.

## Nima qilindi

Lumo (tiny-voca, Apache-2.0) PyTorch modeli ONNX'ga chiqarildi. Yo'ldagi yagona to'siq
vokoderdagi Fourier amallari edi — `torch.fft.rfft`, `torch.stft` va `torch.istft` ONNX
eksportyorida yo'q. Ular `fft_onnx.py` da matritsa ko'paytmasi va svyortkaga yoyildi:

| Asl amal | O'rniga |
|---|---|
| `rfft(x)` | `x @ Wc`, `x @ Ws` — DFT matritsasi |
| `stft(x)` | `conv1d(x, oyna × bazis)`, qadam = hop |
| `istft(X)` | matritsa ko'paytmasi + `conv_transpose1d` (o'zaro qoplanib qo'shish) + oyna normasi |
| `torch.polar(m, a)` | `m·cos(a)`, `m·sin(a)` |

Matematika alohida tekshirildi: `torch` ning o'z amallariga nisbatan xatolik **1e-5…1e-6**.

## Ikkita graf, bitta emas

Tokenlarni davomiyligicha takrorlash (length regulation) — ma'lumotga bog'liq o'lcham, ONNX
uni yomon ko'radi. Shuning uchun model ikkiga bo'lindi va o'rtadagi kengaytirish **Java**
tomonida bajariladi (oddiy sikl). Shu bilan `searchsorted` va `pad_sequence` yo'qoladi.

| Fayl | Kirish | Chiqish | Hajm |
|---|---|---|---|
| `lumo_enc.onnx` | tokens, stress, speaker | hidden, duration, phone, vowel | 15,5 MB |
| `lumo_dec.onnx` | hidden, index, feat, speaker, vowel, noise, pitch_shift | wave | 30,7 MB |

Shovqin (`noise`) ham tashqaridan beriladi — shunda natija takrorlanadigan bo'ladi.

## Tekshirish natijalari

- ONNX va PyTorch to'lqini: `max |Δ| = 6,7e-04`, `RMS Δ = 3,4e-05` (signal RMS 0,160) — **−69 dB**, eshitilmaydi.
- Tezlik (4 yadro, konteyner): 4,07 s nutq → 0,57 s, ya'ni **RTF ≈ 0,12**.
- Jami hajm: **46 MB** to'rtala ovoz uchun (hozirgi bitta oflayn o'zbek ovozi 58 MB).

## Hajmni kamaytirish — sinaldi, qabul qilinmadi

- **int8**: 46 → 17 MB, lekin spektr o'rtacha 0,20 nat (≈1,7 dB) siljidi, ba'zi joylarda 5 dB.
  Vokoder eksponenta orqali ishlagani uchun kichik xatolik kuchayadi.
- **fp16**: 46 → 23 MB, lekin `onnxconverter-common` grafni buzadi (`Range` va `Mul` da tur
  mos kelmaydi). Qo'lda tuzatish mumkin, hozircha qoldirildi.

Shuning uchun float32 holida qoldi. Kelajakda: faqat transformer qatlamlarini int8 qilib,
vokoderni float qoldirish (tugunlar bo'yicha tanlab) — eng istiqbolli yo'l.

## Qayta chiqarish

```bash
python3 export_lumo.py --model lumo.pt --code <lumo>/code --out ./onnx
```

Skript eksport qiladi, ONNX natijasini PyTorch bilan solishtiradi va ikkita namuna wav yozadi.

## Java tomonida nima kerak

1. **Fonemizator** — `tiny_voca/text.py` (84 qator, qoidalarga asoslangan) Java'ga ko'chiriladi:
   harflar jadvali, `sh/ch/ng/o'/g'` birikmalari, tinish belgilari, oxirgi unlida urg'u.
   Ruscha o'zlashmalar ro'yxati — `loan_o.json` (shu papkada nusxasi bor).
2. **Kengaytirish** — `expand_py()` ning Java varianti (export_lumo.py ichida namuna bor).
3. **Shovqin** — takrorlanadigan RNG (seed bo'yicha).

## 22.12.2026 (kechqurun) — telefon tomoni

**`app/src/uz/ovozxat/LumoText.java`** — `tiny_voca/text.py` ning Java varianti. Belgilar
ro'yxati va TARTIBI modeldagi lug'at bilan bitta-bitta mos (vocab_size = 48); tartib o'zgarsa
model boshqa tovushni o'qiydi. Ruscha o'zlashmalar `assets/lumo/loan_o.json` dan o'qiladi.

**Tekshirildi:** Python bilan **406 ta holatda** bir xil natija — oddiy gaplar, o'zlashmalar,
`sh/ch/ng/o'/g'` birikmalari, tinish belgilari, chiziqcha, apostrof chetki holatlari
(`o'`, `g'`, `'`, `a'b`, `--`, `o''o`), kirill matn va raqamlar. Sinov: `app/qa/LumoTextCheck.java`.

**`app/src/uz/ovozxat/LumoTts.java`** — ikkita ONNX grafini chaqiradi, oradagi kengaytirishni
o'zi bajaradi, shovqinni qat'iy urug' bilan yaratadi (bir xil matn har safar bir xil eshitiladi)
va WAV qaytaradi. `OnlineTts.chunk()` endi avval shu yo'lni sinaydi, model yo'q bo'lsagina
serverga boradi.

**TUZATILGAN TO'SIQ.** `pulse_train` fazani float64 da hisoblardi va ONNX grafiga `Cos`/`Sin`
ning double varianti tushardi — ORT 1.20 da ularning amalga oshirilishi **yo'q**
(«Could not find an implementation for Cos»). Faza `remainder` bilan [0, 2π) ga o'ralgandan
KEYIN float32 ga o'tkazildi: yig'indi aniqligi saqlanadi, graf esa hamma versiyada ishlaydi.

**Haqiqiy Java kodi ishga tushirilib tekshirildi** (desktop ORT 1.20):
- 4,07 s nutq → 0,58 s hisob, **RTF 0,143**; namunalar soni Python bilan bir xil (97 792).
- Java va Python spektri farqi **1,33 dB**; ikki xil shovqin urug'i orasidagi farq esa
  **1,28 dB** — ya'ni farq faqat tasodifiy shovqindan, hisob aynan bir xil.

## Modelni kichraytirish: toʻrtta urinish, toʻrttasi ham muvaffaqiyatsiz (23.12.2026)

Maqsad edi: 46,2 MB (enc 15,5 + dec 30,7) ni ikki barobar kichraytirish.

| Urinish | Hajm | Natija |
|---|---|---|
| Butun model int8 | 17 MB | ovoz buzildi (spektr ~5 dB siljidi) |
| Butun model fp16 | 23 MB | konvertor grafni buzdi |
| Dekoder fp16 (nozik amallar fp32 da) | 15,6 MB | **log-spektr farqi 8,4 dB** — ovoz boshqacha |
| Enkoder int8, dekoder fp32 | 34,8 MB | **log-spektr farqi 8,3 dB** — ovoz boshqacha |

Oʻlchov usuli muhim: oddiy SNR bu yerda yaramaydi, chunki kichik oʻzgarish ham
toʻlqin fazasini siljitadi. Shuning uchun **ovozli kadrlardagi log-spektr farqi**
oʻlchandi. Taqqoslash uchun: bir xil model, ikki xil tasodifiy urugʻ — 1,3 dB;
ONNX va PyTorch — 0,1 dB dan kam. 8 dB esa **eshitiladigan** farq.

Xulosa: bu model kvantlashga sezgir — vokoderning ichki dinamik diapazoni
fp16/int8 ga sigʻmaydi. Yagona yoʻqotishsiz yoʻl — **siqib uzatish**:
gzip enc uchun 8 %, dec uchun 18 % beradi (jami 46,2 → 39,5 MB, −15 %).
