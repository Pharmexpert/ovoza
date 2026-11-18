# Ovoza oʻzbekcha TTS — sifat strategiyasi (2026-10-22)

Oliy maqsad: diktor darajasidagi ayol va erkak ovozlari; raqam/belgilarni toʻgʻri oʻqish; tabiiy intonatsiya (savol, undov); telefonda oflayn ishlash.

## Oʻlchov tizimi (hammasi avtomatik)
| Mezon | Nimani oʻlchaydi | Vosita |
|---|---|---|
| UTMOS, DNSMOS P808 | tabiiylik | `evalq.py` (Colab, har 2000 qadam) |
| CER (MMS-1b) | diksiya: asl yozuv ↔ sintez transkripti | `evalq.py` |
| STOI, MCD | tushunarlilik, tembr | `evalq.py` |
| F0 RMSE, V/UV | intonatsiyaning asl ovozga mosligi | `evalq.py` |
| savol−darak oxirgi F0 farqi | savol ohangi (yarim ton) | `ttstrain/pq/evalp.py` |
| UzNorm oltin toʻplami | raqam/belgi oʻqilishi | `qa/jvm/gold2.py`, `tnorm.sh` (Java↔Python) |

## Bosqichlar
1. **Dekoder (24 kHz HiFi-GAN)** — koʻp mezonli tanlov + EMA. Natija: 80 000-qadam EMA (`g_bestq.pt`): CER 1,16 %, F0 38,6 sent, UTMOS 3,07.
   Ilova sinovida (matn modeli z bilan) aniq ustunlik koʻrinmadi → **eʼtibordan chetdagi jihat: oʻqitish/ishlatish nomuvofiqligi**
   (dekoder posterior z da oʻqitiladi, ilova esa matn modelidan chiqqan z ni beradi). Yechim: dekoderni matn yoʻlidagi z̃ (MAS davomiyliklari bilan) da qoʻshimcha oʻqitish.
   **v4 (2026-10-22):** 2 200 ta gap uchun z̃ hosil qilindi (`ttstrain/d24t/prep_t.py`, ckpt7/step1500, shovqin 0,85; t000–t008).
   Ilova sharoitidagi boshlangʻich oʻlchov (80k EMA, z̃ bilan): CER 6,6 % (posterior z da 1,2 %) — nomuvofiqlik 5 barobar.
   z̃ da yozuvning ohangi yoʻq (F0 farqi ~310 sent) → z̃ qadamlarida faqat qoʻpol spektral qobiq (24 polosa) + GAN, posterior z qadamlarida toʻliq yoʻqotish (50/50).
   Baholash z̃ da, F0/VUV hisobga olinmaydi (`evalq.score(pitch=False)`). Boshqaruv: serverdagi `run.json`, `restart.json`.
2. **UzNorm 2.0** — valyuta, kasr, nisbat, matematik belgilar, bandlar (2.3.1), manzil qisqartmalari, rim raqamlari, mln/mlrd, kimyoviy formulalar, URL, lotin c. Oltin toʻplam 20/20.
3. **Prosodiya (v3 matn modeli)** — gap oxiridagi «?» → «0», «!» → «1» tokenlari (lugʻatdagi boʻsh 36/37), savol/undov gaplari ×6 namuna.
   Natija (2026-10-22, Colab L4, 1500 qadam, urugʻ qatʼiy): savol−darak farqi asos −0,04 → 750–1250 qadamda +0,4…+0,5 yarim ton, 1500 da 0;
   Vosk WER 33 % → 34–42 % (yomonlashdi). **Ilovaga chiqarilmaydi** (`PROS=false`).
   Sabab (eʼtibordan chetdagi jihat): oʻqituvchi ovoz — lex.uz sintez ovozi — savollarda ohangni izchil koʻtarmaydi
   (-mi savollarda oxirgi F0 −1,8 ± 6,0 yarim ton). Savol ohangini tabiiy inson nutqidan (4-bosqich) oʻrgatish kerak.
4. **Ikkinchi ovoz / tirik nutq** — ochiq korpuslardan sifat boʻyicha saralangan ayol/erkak ovozi, har biri ≥ 10 soat.
   **ISSAI USC tahlili (2026-10-22, CC BY 4.0):** 108 387 gap, 104,9 soat, 823 soʻzlovchi (+ 35 audiokitob turkumi), 16 kHz.
   Sifat past (telefon yozuvi): UTMOS mediana 2,5, P808 mediana 3,35; UTMOS ≥ 3 va P808 ≥ 3,4 — atigi 68 soʻzlovchi, 3,7 soat (ayol 1,4, erkak 2,3).
   ≥ 3 soatli soʻzlovchi faqat 2 ta (5,2 soat erkak UTMOS 2,9; 5,2 soat ayol UTMOS 2,0). Matnlar tinish belgisiz; leksik aniqlangan savollar — 5 063.
   Xulosa: USC diktor sifatidagi alohida ovoz uchun yetarli emas; koʻp soʻzlovchili bazaviy model (litsenziya muammosi, 5-bosqich) va
   inson savol ohangini oʻrganish uchun foydali. Diktor ovozi uchun: ruxsatli studiya audiokitoblari yoki koʻngilli yozuv (10+ soat) kerak.
5. **Litsenziya** — MMS-TTS bazasi CC-BY-NC: tijorat uchun oʻz bazaviy modelini noldan oʻqitish.
6. **Telefon** — ONNX fp16w, RTF < 0,3 arzon telefonlarda.

## 2026-10-23: strategiyaning keyingi bosqichi (tasdiqlangan, joriy qilinmoqda)
Xulosa: lex.uz sintez ovozi (oʻqituvchi) bilan sifat shipiga yetildi (dekoder v4 108 000 qadamda toʻxtadi: CER 6,48 %, UTMOS 2,97 — sezilarli yutuq yoʻq).
Keyingi omil — tirik inson nutqi va MMS ga bogʻliq boʻlmagan oʻz bazaviy modelimiz.

| Yoʻnalish | Holat | Fayllar |
|---|---|---|
| Oʻz bazaviy modeli (noldan, MMS ogʻirliklarisiz): toʻliq VITS + GAN, koʻp soʻzlovchili (256-oʻlchamli soʻzlovchi vektori) | Colab L4 da ishga tushirildi; 200 000 qadam, har 4000 qadamda holat serverga, har 8000 da CER (MMS-1b) va UTMOS | `ttstrain/base/train_base.py`, `prep_base.py`, `b_run.py`; server: `b_state.json`, `b_last.pt.*`, `b_eval.jsonl`, `b_g<qadam>.pt.*` |
| Maʼlumot: lex.uz 15,2 soat (soʻzlovchi 0, ×2 namunalanadi) + ISSAI USC (CC BY 4.0) UTMOS ≥ 2,4 boʻlgan 493 soʻzlovchi (~71 soat) | USC matni `uznorm.normalize` bilan kirillga va ilova tokenlariga | `prep_base.py` |
| Litsenziya | ogʻirliklar tasodifiy boshlanadi → CC-BY-NC cheklovi yoʻq; kod: finetune-hf-vits (MIT); USC — CC BY 4.0 (manba koʻrsatiladi) | `LITSENZIYA.md` ga qoʻshiladi |
| Diktor yozuvlarini qabul qilish | @Ovoza1_bot: admin «/diktor @user ayol»; diktor «/partiya», audio (izoh P001) → avtomatik tekshiruv va qayta oʻqiladigan gaplar roʻyxati | `ovoza_admin/diktor.py`, server `/opt/ovoza/qc/qc_partiya.py` |
| Avtomatik tekshiruv (QC) | sifat (chastota, dBFS, SNR, kesilish), pauza boʻyicha boʻlaklash, Vosk bilan 25 gapga tartibni hisobga olgan DP moslash, takrorlarda oxirgisi; gaplar asl chastotada FLAC ga kesiladi | sintetik sinov: 24/25 (tashlab ketilgan gap topildi, qayta oʻqilgani olindi) |
| Koʻr-koʻrona MOS (testerlar) | «/baho_start s1» (admin) → testerlar «/baho»: tizim nomi yashirin, 1–5 ball; «/baho_natija» — MOS ± 95 % | `ovoza_admin/mos.py`; 1-toʻplam s1: lex.uz asl va hozirgi ilova, 12 ta ushlab qolingan gap |
| Keyingi | bazaviy model tayyor boʻlgach: s2 toʻplami (asl / ilova / bazaviy); diktor yozuvlari kelgach — har bir diktor ovoziga moslashtirish (24 kHz), savol ohangi inson nutqidan; ilovaga eksport (bitta soʻzlovchi ONNX) | — |
