# Ovoza 10.0 — modellar, litsenziyalar va litsenziya darvozasi (15.10.2026)

Qaror (docs/REJA_10.md): notijorat (CC-BY-NC) modellar **faqat bepul qismda** ishlatiladi; Premium funksiyalar ularga tayanmaydi.

## 1. Modellar va litsenziyalar

| Model / kutubxona | Manba | Litsenziya | Tijorat | Qayerda (Java) | Fayl |
|---|---|---|---|---|---|
| **Ovozxat UZ v2** (uz_text.onnx + uz_dec_hq.onnx, ixtiyoriy uz_dec_fast.onnx) | oʻz mahsulot; lex.uz ovoz yozuvlarida oʻqitilgan, foydalanishga ruxsat bor | ⚠️ MMS-TTS dan (base_mms) davom ettirib oʻqitilgan → CC-BY-NC 4.0 hosilasi (24.10.2026 tekshiruvi) | **yoʻq** (oʻrniga «Ovoza ayol ovozi», 10.3) | `UzTts` (bundled/ensureBundled), `DocAudio.synthUz`, `ReadAloud` | assets/ (APK ichida) yoki files/models (lite: «fayldan oʻrnatish», SHA-256 tekshiriladi) |
| **MMS-TTS uzb-cyrl** (uztts.onnx, VITS) | Meta MMS, HF `davron112/mms-tts-uzb-cyrl-onnx` | CC-BY-NC 4.0 | **yoʻq** | `UzTts` (mono rejim: `offlineModel()=="mms"` yoki v2 yoʻq boʻlsa) | files/models/uztts.onnx (yuklab olinadi, SHA-256) |
| **NLLB-200 distilled 600M** (encoder/decoder int8) | Meta, HF `Xenova/nllb-200-distilled-600M` | CC-BY-NC 4.0 | **yoʻq** | `Translator` (oflayn tarjima), `MainActivity.downloadMt` | files/mt/*.onnx (yuklab olinadi, SHA-256) |
| **lex.uz nutq sintezi** (onlayn) | https://lex.uz/getaudio.ashx | lex.uz ruxsati (foydalanuvchi kelishuvi) | ha | `LexTts`, `OnlineTts` (uz=lex) | kesh: TtsCache |
| **Azure Speech** (onlayn, ru/en/uz) | Microsoft | tijorat xizmati (kalit serverda) | ha | `AzureTts`, `OnlineTts` (ms) | kesh: TtsCache |
| **Tizim TTS** (Google TTS va h.k.) | qurilma | qurilma litsenziyasi | ha | `MainActivity.tts`, `ReadAloud` | — |
| **Vosk** (uz/ru/en small modellari) | alphacephei | Apache 2.0 | ha | `MainActivity` (SpeechService) | files/models/<lang> |
| **Tesseract 4 / tessdata_fast** (uzb, uzb_cyrl, rus, eng) | Tesseract4Android 4.7.0 (Apache 2.0), tessdata_fast (Apache 2.0) | Apache 2.0 | ha | `Ocr` | files/tessdata/tessdata/*.traineddata |
| ONNX Runtime 1.x | Microsoft | MIT | ha | `UzTts`, `Translator` | lib/<abi>/libonnxruntime*.so |
| JNA | — | Apache 2.0 / LGPL 2.1 | ha | Vosk | lib/<abi>/libjnidispatch.so |
| jump3r (LAME Java porti) | — | LGPL 2.1 | ha (dinamik kutubxona sifatida emas — eʼtibor: LGPL, ilova manbasi ochiq boʻlmasa, Play eʼlonida koʻrsatiladi) | `Mp3Enc` | classes.dex |
| androidx.credentials, googleid, webkit, Play Billing, Play services | Google | Apache 2.0 / Google APIs ToS | ha | `GoogleAuth`, `Pro`, `MainActivity` | classes.dex |
| Golos shrifti | — | SIL OFL 1.1 | ha | assets/Golos.ttf | — |
| pdf.js, pdf-lib, fontkit, html2canvas | — | Apache 2.0 / MIT | ha | assets/pdf, assets/js | — |

| **Navoiy TTS** (oʻqituvchi model, faqat serverda/Kaggle'da; ilovaga kirmaydi) | Aisha AI, HF `aisha-org/navoiy-tts` (CosyVoice2-0.5B asosida) | Apache-2.0 (+ NOTICE) | **ha** — chiqargan nutqi bilan «Ovoza ayol ovozi» oʻqitiladi; 24.10.2026: Akmal Zaynidinov maʼlum qilishicha, barcha ruxsatlar olingan (hujjat nusxasini docs/ruxsatlar/ ga qoʻyish tavsiya etiladi) | — | — |
| **Ovoza ayol ovozi** (rejada, uz_base dan fine-tune) | Navoiy TTS nutqi (referens: lex.uz diktori) + oʻz uz_base modeli (noldan; lex.uz + ISSAI USC) | mulkiy (Ovoza) | **ha** | `UzTts` | — |
| ~~SeamlessM4T v2~~ | Meta | Seamless Licensing Agreement — faqat notijorat tadqiqot; chiqishlari ham | 24.10.2026: Akmal Zaynidinov maʼlum qilishicha, tijorat foydalanishga ruxsat olingan (Meta bilan yozma kelishuv nusxasi docs/ruxsatlar/ ga qoʻyilishi shart) → Seamless 180 tembri «Ovoza erkak ovozi» referensi sifatida ishlatiladi | — | — |

## 2. Qaysi funksiya qaysi modelni ishlatadi

| Funksiya (JS ekran) | Java | Oʻzbek ovozi (ustuvorlik) | Litsenziya darvozasi |
|---|---|---|---|
| Diktovka / nutqni tanish | Vosk, tizim SpeechRecognizer | — | bepul |
| Oflayn tarjima | Translator (NLLB) | — | **faqat bepul**: Premium «tarjima» funksiyasi NLLB ni ishlatmaydi (onlayn API serverda) |
| Matnni oʻqish (speak/speakNow) | `UzTts.ready` → v2 yoki MMS; aks holda tizim TTS / onlayn (lex, Azure) | v2 → mms → lex → sys | bepul; Premium sifat = v2 / lex.uz / Azure |
| ReadAloud (kitob/hujjat jonli oʻqish) | ReadAloud + UzTts | v2 → mms → sys | bepul; Premium — v2/Azure |
| DocAudio (hujjat → MP3), audiokitob (ext34 `audioBook`) | DocAudio.synthUz (UzTts) / synthOnline (lex, Azure) | v2 → mms (faqat bepul) / lex / Azure | **Premium audiokitob faqat `uzEngine()=='v2'`, lex.uz yoki Azure** — MMS bilan Premium audiokitob yaratilmaydi |
| OCR (skan → matn) | Ocr (Tesseract) | — | bepul (serverdagi AI OCR keyin, Premium) |
| DjVu → PDF | Convert (server /api/convert) | — | server kvotasi (5 ta/soat/qurilma) |

## 3. Darvoza mexanizmi

- Java: `N.uzEngine()` → `'v2'` (assets/files dagi uz_text + uz_dec_hq/fast ishlatiladi), `'mms'` (faqat MMS modeli bor yoki foydalanuvchi MMS ni tanlagan va u yuklangan), `'none'`.
  Mantiq: `offlineModel()=="mms" && mmsReady` → `mms`; aks holda `bundled` → `v2`; aks holda `mmsReady` → `mms`; aks holda `none` (UzTts.session bilan bir xil tartib).
- JS (ext34/ext5x): audiokitob/DocAudio/ReadAloud Premium rejimida `N.uzEngine()!=='v2'` boʻlsa — onlayn (lex.uz/Azure) ga oʻtadi yoki «Premium ovoz uchun Ovozxat UZ v2 kerak» xabarini beradi. Gating **JS tomonda** (Pro.java emas); Java faqat haqiqiy dvigatelni aytadi.
- MMS va NLLB **hech qachon** Premium (pullik) oqimda ishlatilmaydi; «Ilova haqida» boʻlimida litsenziya matni (CC-BY-NC) koʻrsatiladi.

## 4. Yuklab olinadigan modellar — xeshlar (Models.java)

| Nom | URL | SHA-256 | Hajm |
|---|---|---|---|
| nllb_enc | HF Xenova/nllb-200-distilled-600M … encoder_model_quantized.onnx | 5cde664e…a3a28 | 419 120 483 |
| nllb_dec | … decoder_model_merged_quantized.onnx | dd66608c…0676b | 475 505 771 |
| mms_uz | HF davron112/mms-tts-uzb-cyrl-onnx … model.onnx | 13800c7f…d0a68 | 114 291 987 |
| uz_text | assets (lite: fayldan) | 4de11dec…6259f | 29 066 085 |
| uz_dec_hq | assets (lite: fayldan) | bec357be…86567 | 28 751 064 |

Toʻliq xeshlar — `src/uz/ovozxat/Models.java`; server `GET /api/models.json` bilan ustiga yozish mumkin (docs/BUILD_10.md).

## Oʻz bazaviy TTS modeli (2026-10-23, oʻqitilmoqda)
| Komponent | Manba | Litsenziya | Tijorat |
|---|---|---|---|
| Ogʻirliklar | noldan (tasodifiy boshlangan), MMS ogʻirliklari ishlatilmaydi | Ovoza mulki | **ha** |
| Oʻqitish kodi | finetune-hf-vits (Y. Lacombe) | MIT | ha |
| Maʼlumot: ISSAI Uzbek Speech Corpus | huggingface.co/datasets/issai/Uzbek_Speech_Corpus | CC BY 4.0 (manba koʻrsatilishi shart: «Ilova haqida») | ha |
| Maʼlumot: lex.uz yozuvlari | lex.uz nutq sintezi, ruxsat bilan | lex.uz ruxsati | ruxsat doirasida |
| Maʼlumot: koʻngilli diktorlar | imzolangan rozilik xati (tijorat foydalanishi kiritilgan) | rozilik xati | ha |
