# Ovoza 10.0 — modellar, litsenziyalar va litsenziya darvozasi (15.10.2026)

Qaror (docs/REJA_10.md): notijorat (CC-BY-NC) modellar **faqat bepul qismda** ishlatiladi; Premium funksiyalar ularga tayanmaydi.

## 23.12.2026 — tarjima haqida qatʼiy qaror (Akmal tasdiqlagan)

**Tarjima hamisha bepul qoladi.** Sabab: NLLB-200 **CC-BY-NC 4.0** — notijorat
litsenziya. Tarjima bepul boʻlsa, litsenziya buzilmaydi; pullik mahsulotning
(masalan IELTS kurslarining) bir qismiga aylansa — buziladi.

Shuning uchun **hech qachon**:
- tarjimani paywall orqasiga qoʻymang (`pro`/obuna talab qilmang);
- tarjimani pullik tarif tarkibiga kiritmang, reklamada ham sanab oʻtmang;
- tarjima kvotasini pul toʻlaganga koʻpaytirmang (rol boʻyicha kvota — bu
  suiisteʼmolga qarshi chora, sotuv emas; shu holicha qoladi).

Agar kelajakda tarjima pullik mahsulotga kerak boʻlsa, avval model almashtiriladi.
Tekshirilgan muqobillar va oʻlchovlar: [`training/mt/README.md`](../../training/mt/README.md)
— sinalgan Apache-2.0 modellarning hech biri oʻzbek tili uchun NLLB oʻrnini
bosa olmadi (MADLAD-3B sifati yaqin, lekin serverda 4–18 s/gap).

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
| **Lumo** (platformadagi 4 ta tez ovoz: Nilufar, Madina, Jasur, Bekzod) | HF `repli-ai/lumo-uzbek-tts` (tiny-voca asosida, Copyright 2026 Basyra Agent; tiny-voca — Copyright Muhammed Nazeem) | **Apache-2.0** (+ NOTICE) | **ha** — tijoratda ham erkin; NOTICE fayli serverda `$OVOZA_DATA/lumo/NOTICE` da saqlanadi va shu yerda keltirilgan | `ttsweb.py` (server) | 22.12.2026 |
| **Ovoza ayol ovozi** (rejada, uz_base dan fine-tune) | Navoiy TTS nutqi (referens: lex.uz diktori) + oʻz uz_base modeli (noldan; lex.uz + ISSAI USC) | mulkiy (Ovoza) | **ha** | `UzTts` | — |
| ~~SeamlessM4T v2~~ | Meta | Seamless Licensing Agreement — faqat notijorat tadqiqot; chiqishlari ham | 24.10.2026: Akmal Zaynidinov maʼlum qilishicha, tijorat foydalanishga ruxsat olingan (Meta bilan yozma kelishuv nusxasi docs/ruxsatlar/ ga qoʻyilishi shart) → Seamless 180 tembri «Ovoza erkak ovozi» referensi sifatida ishlatiladi | — | — |

## 1b. Katta lugʻat bazasi (11.2, assets/lx_*.json)

«Katta lugʻat» — ingliz tilining 405 250 soʻzi uchun transkripsiya, soʻz turkumi, inglizcha taʼrif, misol,
rus va oʻzbek tarjimasi. Baza quyidagi ochiq manbalardan yigʻilgan (`content/lex/*.py`):

| Manba | Nimasi olingan | Litsenziya | Tijorat |
|---|---|---|---|
| **English Wiktionary** (kaikki.org / Wiktextract) | bosh soʻz, soʻz turkumi, inglizcha taʼrif, misol, IPA, sinonim/antonim, en→ru va en→uz tarjimalar | **CC BY-SA 4.0** | ha — atribut va share-alike sharti bilan |
| **Russian Wiktionary** (kaikki.org, «Английский» boʻlimi) | en→ru tarjimalar, ikki tilli misollar, IPA | **CC BY-SA 4.0** | ha — xuddi shu shart |
| **Uzbek soʻzlar** (English Wiktionary, kaikki.org/dictionary/Uzbek) | uz→en juftliklar teskari yoʻnaltirilgan | **CC BY-SA 4.0** | ha |
| **Oʻzbek Vikipediyasi** (tillararo havolalar) | 11 091 en→uz atama | **CC BY-SA 4.0** | ha |
| **ipa-dict** (open-dict-data, en_US) | 125 927 soʻzning IPA transkripsiyasi | **MIT** | ha |
| **Ovoza oʻquv bazasi** (deck_a1…c2) | tasdiqlangan uz/ru tarjimalar va misollar — ustuvor qatlam | Ovoza (oʻz mahsuloti) | ha |

**Shartlar.** CC BY-SA 4.0 ikki narsani talab qiladi: (1) manbaga havola va atribut; (2) hosilaviy bazani
shu litsenziyada tarqatish. Shu sababli `lx_*.json` paketi CC BY-SA 4.0 da, ilova kodi esa oʻz
litsenziyasida qoladi — baza alohida fayl, kod bilan qoʻshilib ketmaydi. Atribut ilovada
Sozlamalar → Litsenziyalar boʻlimida va `lx_idx.json` ichidagi `lic` maydonida koʻrsatiladi.

**GCIDE ishlatilmadi.** GNU Collaborative International Dictionary of English — GPL. GPL hosilaviy
asarga ham GPL ni yuqtiradi, bu esa ilova kodiga taʼsir qilishi mumkin edi; shu sababli u bazaga
kiritilmadi. Webster 1913 (jamoat mulki) matni ham kerak boʻlmadi: Wiktionary taʼriflari zamonaviyroq.

**Mashina tarjimasi (11.4).** Ochiq lugʻat manbalari tugagach (ruscha 51 020, oʻzbekcha 19 718 soʻz),
qolgan soʻzlar **NLLB-200-distilled-600M** bilan oldindan tarjima qilinadi va bazaga `um` (oʻzbekcha)
va `rm` (ruscha) maydonlarida yoziladi. Ilovada ular «mashina tarjimasi» deb belgilanadi va
tasdiqlangan tarjima bor joyda umuman koʻrsatilmaydi. Tarjima oldindan hisoblangani uchun telefonda
internet kerak emas — baza toʻliq oflayn ishlaydi.

**Model tanlovi — oʻlchov bilan** (960 va 320 ta tasdiqlangan tarjimaga solishtirildi):

| Model | Litsenziya | Tezlik (2 CPU) | Aynan moslik |
|---|---|---|---|
| **NLLB-200-600M** | CC-BY-NC 4.0 | 35–44 soʻz/s | **26,4%** |
| MADLAD-400-3B | Apache 2.0 | 11,4 soʻz/s | 0% — gap tarjimoni, alohida soʻzga gap toʻqiydi |
| M2M100-418M | MIT | 39,8 soʻz/s | 2,2% — oʻzbekcha oʻrniga turkcha/ozarbayjoncha chiqadi |

NLLB CC-BY-NC boʻlgani uchun bu qatlam **faqat bepul rejimda** ishlatiladi — ilovaning oflayn
tarjima funksiyasi allaqachon shu modelda ishlaydi, yaʼni yangi cheklov qoʻshilmadi. Tijorat
rejimiga oʻtilsa, bu qatlamni almashtirish kerak: Apache-2.0 litsenziyali MADLAD-400 ga inglizcha
**taʼrifni** (gapni) tarjima qildirish mumkin — u gap tarjimasida kuchli, lekin natija qisqa
ekvivalent emas, izoh boʻladi va hisoblash ancha uzoq davom etadi.

Yigʻish skripti: `content/lex/mt_translate.py` (uzilsa davom ettiriladi; `eval` rejimi aniqlikni
tasdiqlangan tarjimalarga solishtirib oʻlchaydi; MADLAD va M2M100 dvigatellari ham qoʻshilgan).

## 1c. Misollar va mavzular (11.5)

**Qoida.** Lugʻat mantiqida har bir soʻzga **kamida uchta misol** koʻrsatiladi; oʻz misollari yetmasa,
qolgani **krossxavola** orqali toʻldiriladi (manba soʻz yonida koʻrsatiladi, ustiga bosilsa shu
maqolaga oʻtadi). Shuningdek **har bir soʻz mavzuga (kategoriyaga) ajratilgan** — yorliq ustiga
bosilsa, shu mavzudagi soʻzlar roʻyxati chiqadi.

| Misol manbasi | Nimasi olingan | Litsenziya | Tijorat |
|---|---|---|---|
| **English Wiktionary** (misol va sitatalar) | soʻzning oʻz misollari | CC BY-SA 4.0 | ha — atribut bilan |
| **Russian Wiktionary** | ikki tilli (en/ru) misollar | CC BY-SA 4.0 | ha |
| **Ovoza oʻquv bazasi** (deck_a1…c2) | har bir soʻzga uchta uch tilli (en/uz/ru) misol | Ovoza | ha |
| **Tatoeba** (OPUS en-ru, v2023-04-12) | kundalik, qisqa jumlalar + rus tarjimasi | **CC BY 2.0 FR** | ha — atribut bilan |
| **WikiMatrix** (OPUS v1, en-ru) | ilmiy/atamaviy jumlalar + rus tarjimasi | **CC BY-SA 4.0** | ha |
| **wikimedia** (OPUS v20230407, en-ru) | Vikimedia tarjima jumlalari | **CC BY-SA 4.0** | ha |

**Misol toʻldirish zanjiri** (`content/lex/build_ex.py` + `ext/ext90.js`):

1. soʻzning **oʻz** misollari (Wiktionary, ru.wiktionary, oʻquv bazasi);
2. **ikki tilli korpus** jumlalari — soʻz (yoki uning shakli) qatnashgan haqiqiy gaplar, rus tarjimasi bilan;
3. boshqa maqolalardagi, shu soʻz qatnashgan **Wiktionary misollari** — manba soʻz havolasi bilan;
4. boshqa soʻz **taʼrifida** ishlatilishi — manba soʻz havolasi bilan;
5. taʼrif boshqa soʻzga havola qilsa («plural of…», «alternative form of…», «synonym of…») — **oʻsha soʻzning** misollari;
6. **sinonim/giperonim** misollari;
7. oxirgi chora — **taʼrifdan tuzilgan** jumla («A penguin is any of several flightless sea birds.»),
   ilovada «taʼrifdan» deb belgilanadi.

1–4-bosqichlar oldindan hisoblanadi (`assets/lxe_*.json`), 5–7-bosqichlar telefonda, oflayn
bajariladi. Internet kerak emas.

**Mavzular** (45 ta: Tibbiyot, Hayvonot, Kimyo, Sport, Muloqot, Umumiy va h.k.) quyidagi tartibda
aniqlanadi (`content/lex/themes.py`): oʻquv bazasining 252 mavzusi → Wiktionary `topics` →
Wiktionary kategoriyalari → **Open English WordNet** semantik sinfi (noun.animal, verb.motion va h.k.,
CC BY 4.0) → taʼrif ichidagi kalit soʻzlar → soʻz turkumi. Natija `lx_*.json` ichida `t` maydonida,
mavzu nomlari va soʻz sanogʻi — `assets/lt_idx.json` da, har bir mavzuning soʻzlari — `lt_<kod>.json` da.

### 1d. Sifat qatlami (11.6)

- **Havola qiluvchi soʻzlar** («plural of X», «past tense of X», «alternative form of X», «synonym of X»,
  «abbreviation of X») — `rf` maydoni. Maʼnodosh shakllar X ning **tasdiqlangan** tarjimasini oladi;
  soʻz shakllarining oʻz mashina tarjimasi koʻrsatilmaydi (u koʻpincha xato edi: «whale sharks» →
  «baliq baliqlari»), oʻrniga «koʻplik: whale shark — …» qatori chiqadi.
- **Transkripsiya**: koʻp soʻzli bosh soʻzlar uchun tarkibdagi soʻzlarning IPA sidan yasaladi
  (Wiktionary CC BY-SA, ipa-dict MIT) — yangi manba qoʻshilmadi.
- **Qolgan boʻshliqlar** NLLB-200-distilled-**1.3B** (CTranslate2 int8, `OpenNMT/nllb-200-distilled-1.3B-ct2-int8`)
  bilan qayta tarjima qilindi — litsenziyasi 600M bilan bir xil (CC-BY-NC 4.0, faqat bepul rejim).
  Oʻlchov: 400 ta tasdiqlangan juftlikda 1.3B aniq moslik 27,0% (600M — 26,4%), kontekst bilan
  tarjima 24,8%, model ishonch bali toʻgʻrilik bilan bogʻlanmadi — shuning uchun butun bazani
  qayta tarjima qilish foyda bermaydi; faqat boʻsh qolgan soʻzlar uchun ishlatildi.

- **Iboralar maʼnosi (`gm`)**: koʻp soʻzli iboralarda soʻzma-soʻz MT idiomani buzadi («piece of cake» →
  «kekning bir qismi»). Shuning uchun iboraning inglizcha **taʼrifi** NLLB-1.3B bilan tarjima qilinadi
  («To wait; to be patient» → «kutish; sabrli boʻlish») va ilovada «maʼnosi: …» deb koʻrsatiladi;
  soʻzma-soʻz tarjima «soʻzma-soʻz» belgisi bilan qoladi. Litsenziya — NLLB (CC-BY-NC, bepul rejim).
  Koʻrsatilmaydi: birinchi taʼrifi jinsiy/haqoratli yoki tor soha (dasturlash, kriket, poker) maʼnosida
  boʻlsa, ibora faqat eng koʻp ishlatiladigan soʻzlardan tuzilgan boʻlsa («be with», «go to» — bular
  qoʻlda beriladi) yoki tarjima buzuq boʻlsa.
- **Iboralar misollari**: korpusda iboraning oʻrinbosarli shakllari ham topiladi — «hold one's horses»
  → «Hold your horses», «drive someone crazy» → «drove the kids crazy» (yangi manba qoʻshilmadi).
- **Iboralar mavzusi**: feʼlli/ravishli iboralarga oxirgi soʻzning mavzusi berilmaydi («take it out on»
  ≠ geografiya); taʼrifdan mavzu topilmasa — «Iboralar va frazeologiya».
- **Qoʻlda tekshirilgan** (`uz_manual.json`): eng koʻp uchraydigan soʻz va iboralar hamda 117 ta
  mashhur idioma oʻzbekcha ekvivalenti bilan («bir oʻq bilan ikki quyonni urmoq», «boʻrini
  yoʻqlasang, qulogʻi koʻrinadi»).

### 1e. Play Asset Delivery (11.8)

- `com.google.android.play:asset-delivery` 2.2.2 va `core-common` 2.0.4 (`app/libs/pad/`) — [Play Core Software Development Kit Terms of Service](https://developer.android.com/guide/playcore/license); Google Play'da tarqatiladigan ilovalar uchun bepul, tijorat cheklovi yoʻq.
- Paketlarga faqat ilovaning oʻz maʼlumotlari ajratiladi (lugʻat — §1, ovoz modellari — §3); litsenziya shartlari oʻzgarmaydi.

### 1f. 11.9 da qoʻshilganlar

- **DOCX eksporti** (`ext/ext94.js`) — OOXML fayl JS da yasaladi (ZIP «stored» + CRC-32), tashqi kutubxona yoʻq.
- **PDF eksporti** — mavjud `ext41` (`__scan.savePdf`) orqali, matn A4 sahifalarga chiziladi.
- **OCR** — Tesseract (Apache-2.0, `libs/ocr`), til fayllari foydalanuvchi tanloviga koʻra yuklanadi; internetga ulanmaydi.
- **Shovqinni bostirish** — Android `NoiseSuppressor` va `AutomaticGainControl` (tizim API si), qoʻshimcha 100 Hz filtr ilovaning oʻz kodi.
- **Veb-sahifa matni** — faqat foydalanuvchi bergan havoladan, `N.libHttp` orqali; sahifa mazmuni saqlanmaydi, kitob sifatida foydalanuvchining oʻz qurilmasida qoladi.
- **Diary qulfi** — AES-GCM (WebCrypto) + PBKDF2 150 000 iteratsiya; kalit faqat xotirada, PIN qurilmaning Keystore'ida (`Sec.java`).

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
| uz_dec_hq | assets (lite: fayldan) — 11.12: Ovoza dekoderi 148000 EMA (`g_ema_148000.pt`) | f8b7037b…04d14 | 57 415 258 |

Toʻliq xeshlar — `src/uz/ovozxat/Models.java`; server `GET /api/models.json` bilan ustiga yozish mumkin (docs/BUILD_10.md).

## Oʻz bazaviy TTS modeli (2026-10-23, oʻqitilmoqda)
| Komponent | Manba | Litsenziya | Tijorat |
|---|---|---|---|
| Ogʻirliklar | noldan (tasodifiy boshlangan), MMS ogʻirliklari ishlatilmaydi | Ovoza mulki | **ha** |
| Oʻqitish kodi | finetune-hf-vits (Y. Lacombe) | MIT | ha |
| Maʼlumot: ISSAI Uzbek Speech Corpus | huggingface.co/datasets/issai/Uzbek_Speech_Corpus | CC BY 4.0 (manba koʻrsatilishi shart: «Ilova haqida») | ha |
| Maʼlumot: lex.uz yozuvlari | lex.uz nutq sintezi, ruxsat bilan | lex.uz ruxsati | ruxsat doirasida |
| Maʼlumot: koʻngilli diktorlar | imzolangan rozilik xati (tijorat foydalanishi kiritilgan) | rozilik xati | ha |

### 21.11.2026 — uz_dec_hq.onnx almashtirildi (11.12)
Yangi dekoder Ovoza'ning oʻz oʻqitishi: `g_ema_148000.pt` → `ovoza_dekoder_148000.onnx` (manba SHA-256 8ca4c362…c856), serverda `/ovoza/api/train/f/`.
Akmal tasdigʻi (21.11.2026): 148000 checkpoint Akmal oʻzi ishlab chiqqan boshlangʻich modeldan oʻqitilgan, **MMS dan emas** —
MMS ning CC-BY-NC cheklovi bu dekoderga oʻtmaydi. Dekoder fp32 holida qoladi (siqilmaydi — Akmal qarori).
Eslatma: u bilan ishlaydigan `uz_text.onnx` (matn → latent) hali Ovozxat UZ v2 qatoridagi holatda — tijorat rejimida ishlatishdan oldin uning kelib chiqishi alohida tasdiqlanadi.


## 22.12.2026 — platformaga qoʻshilgan modellar

### Tarjima: NLLB-200-distilled-600M
| Komponent | Manba | Litsenziya | Tijorat |
|---|---|---|---|
| Model ogʻirliklari | facebook/nllb-200-distilled-600M | **CC-BY-NC 4.0** | **yoʻq** — faqat bepul rejim |
| CTranslate2 (ishlatuvchi kod) | github.com/OpenNMT/CTranslate2 | MIT | ha |
| sentencepiece | github.com/google/sentencepiece | Apache-2.0 | ha |

**Muhim:** NLLB CC-BY-NC, shuning uchun tarjima xizmati **faqat bepul rejimda** ishlatiladi.
Ovoza hozir butunlay bepul, shuning uchun cheklov buzilmaydi. Agar kelajakda tarjima pullik
IELTS kurslariga kiritilsa, model tijorat ruxsatli muqobil bilan almashtirilishi shart.

### Rus va ingliz nutqi: Piper VITS
| Ovoz | Maʼlumot manbasi | Litsenziya | Tijorat |
|---|---|---|---|
| `ru_natasha` — Natasha (ruscha, ayol) | rhasspy/piper-voices · ru_RU-natasha-medium | **CC BY 4.0** — manba koʻrsatilishi shart | ha |
| `ru_denis` — Denis (ruscha, erkak) | rhasspy/piper-voices · ru_RU-denis-medium (OHF-Voice) | **CC0** | ha |
| `en_linda` — Linda (inglizcha, ayol) | rhasspy/piper-voices · en_US-ljspeech-medium (LJSpeech) | **public domain** | ha |
| `en_mike` — Mike (inglizcha, erkak) | rhasspy/piper-voices · en_US-mike-medium | **CC0** | ha |
| Piper (kod) | github.com/OHF-Voice/piper1-gpl | MIT | ha |

**Manba koʻrsatish majburiyati:** `ru_natasha` CC BY 4.0 — ilovaning «Ilova haqida» boʻlimida
va shu hujjatda manba koʻrsatiladi: *ru_RU-natasha-medium, rhasspy/piper-voices, CC BY 4.0*.

**Rad etilgan ovozlar** (litsenziya mos kelmagani uchun): `ru_RU-irina` (noaniq),
`ru_RU-ruslan`, `en_US-ryan`, `en_US-hfc_female` (CC BY-NC-SA — tijoratga ruxsat yoʻq),
`en_US-amy`, `en_US-kusal` (noaniq), `en_US-lessac` (Blizzard 2013 cheklovlari).
