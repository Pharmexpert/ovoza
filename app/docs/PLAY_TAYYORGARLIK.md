# Ovoza — Google Play'ga chiqarish tayyorgarligi (8.8)

## 1. Texnik talablar — tekshirildi
| Talab | Holat |
|---|---|
| Paket nomi | `uz.ovoza` (test: `uz.ovoza.test`) |
| Target API | 36 (Play talabi 31.08.2026 dan: kamida 36) — mos |
| 16 KB sahifa | Barcha `.so` (vosk, jna, onnxruntime) LOAD segmenti 0x4000 — mos |
| Play Billing Library | 8.3.0 (31.08.2026 dan keyin kamida 8-versiya talab qilinadi) |
| Ruxsatlar | RECORD_AUDIO, INTERNET, ACCESS_NETWORK_STATE, POST_NOTIFICATIONS, RECEIVE_BOOT_COMPLETED, VIBRATE, USE_BIOMETRIC, BILLING — maxsus deklaratsiya talab qiladigan ruxsat yoʻq |
| Aniq vaqtli signal | Ishlatilmaydi (`setAndAllowWhileIdle`) — SCHEDULE_EXACT_ALARM kerak emas |
| Foreground service | Ishlatilmaydi |
| Kamera | Ruxsat soʻralmaydi — tizim kamera ilovasi orqali |
| Imzo | `keys/ovozxat.jks`; shifrlangan zaxira kompyuterda |
| Play App Signing | Birinchi yuklashda yoqing; `ovozxat.jks` — upload key boʻlib qoladi |

## 2. Play Console'da obuna sozlash
1. Monetizatsiya → Obunalar → **Obuna yaratish**: Product ID = `ovoza_premium` (ilovadagi kod bilan bir xil boʻlishi shart).
2. Asosiy rejalar (Base plan ID aynan shunday): `monthly` (1 oy, avtomatik yangilanadi), `quarterly` (3 oy), `yearly` (1 yil).
3. Narxlar: har reja uchun asosiy narx, Play qolgan mamlakatlarga mahalliy narxni avtomatik hisoblaydi.
4. (Ixtiyoriy) Taklif: `yearly` uchun 7 kunlik bepul sinov — «Yangi mijozlar» sharti bilan. Ilova huquqli taklifni avtomatik tanlaydi.
5. Toʻlov profili (merchant account): Sozlamalar → Toʻlov profili; bank hisobi — oʻzingizning USD hisobingiz. Daromad Google tomonidan har oy oʻtkaziladi.
6. Sinov: Sozlamalar → Litsenziya sinovi → oʻz Gmail'ingizni qoʻshing; sinov xaridlari pul olmaydi.

## 3. Data safety (Maʼlumotlar xavfsizligi) javoblari
| Savol | Javob |
|---|---|
| Maʼlumot yigʻiladimi yoki ulashiladimi? | Ha |
| Qurilma yoki boshqa ID | Yigʻiladi (tasodifiy ilova ID) · ulashilmaydi · maqsad: ilova funksiyasi (obuna/kodni tekshirish) · majburiy emas (faqat Premium/kod ishlatilganda) |
| Xarid tarixi (Moliyaviy) | Yigʻiladi (Play xarid tokeni, buyurtma raqami) · ulashilmaydi · maqsad: ilova funksiyasi |
| Audio, matn, qaydlar | Yigʻilmaydi (qurilmada qoladi) |
| Onlayn ovoz (ixtiyoriy, odatiy holatda oʻchiq) | «Boshqa foydalanuvchi kontenti» — ulashiladi (lex.uz onlayn ovozi; Microsoft Azure AI Speech) · ixtiyoriy · maqsad: ilova funksiyasi |
| Ilova faolligi → «Ilova bilan oʻzaro taʼsir» (9.0) | Yigʻiladi (kuniga 1 marta: tasodifiy ID, versiya, til, oʻrnatish manbasi) · ulashilmaydi · maqsad: analitika · foydalanuvchi oʻchira oladi (Sozlamalar → Maxfiylik) |
| Ilova maʼlumoti va unumdorligi → «Nosozlik jurnallari / Diagnostika» (9.0) | Yigʻiladi faqat foydalanuvchi murojaat yuborib, «Diagnostika» ni belgilasa · ulashilmaydi · maqsad: ilova funksiyasi (qoʻllab-quvvatlash) · ixtiyoriy |
| Shaxsiy maʼlumot → Email (9.0) | Yigʻiladi faqat foydalanuvchi murojaatga yozsa yoki tasdiqlasa · ulashilmaydi · maqsad: hisobni boshqarish, qoʻllab-quvvatlash · ixtiyoriy |
| Xabarlar → «Boshqa ilova ichidagi xabarlar» (9.0) | Murojaat matni · ulashilmaydi · maqsad: qoʻllab-quvvatlash · ixtiyoriy |
| Shaxsiy maʼlumot → Ism, Jins/Yosh (tugʻilgan yil) (10.0) | Yigʻiladi faqat hisob ochilsa (onboarding) · ulashilmaydi · maqsad: ilovani moslashtirish (personalizatsiya), hisobni boshqarish · ixtiyoriy · 13 yoshgacha — yuborilmaydi |
| Ilova faolligi → «Boshqa foydalanuvchi harakatlari» (10.0, haftalik statistika) | Yigʻiladi (XP, daqiqa, soʻzlar soni, xato turlari soni; matnsiz) · ulashilmaydi · maqsad: analitika · oʻchiriladi |
| Fayllar va hujjatlar (10.0, DjVu→PDF) | Vaqtincha qayta ishlanadi (ephemeral) — faqat foydalanuvchi bossa; saqlanmaydi |
| Uzatishda shifrlanadimi? | Ha (HTTPS) |
| Maʼlumotni oʻchirish soʻrovi | texnopharm@gmail.com orqali; hisob ixtiyoriy (email tasdiqlansa) — Play «hisobni oʻchirish» URL talabi uchun: https://ovoza.cloud/privacy (1b boʻlim) |

## 4. Matn va kontent
- Maxfiylik siyosati URL: `https://ovoza.cloud/privacy` (zaxira: `https://davlatfarmakopeyasi.uz/ovoza/privacy`).
- Kontent reytingi soʻrovnomasi: taʼlim/vosita; zoʻravonlik, qimor va foydalanuvchilar oʻzaro muloqoti yoʻq.
- Maqsadli auditoriya: 13+ (bolalar uchun «Families» dasturiga kirmaydi).
- Nom, qisqa va toʻliq tavsif: brend sahifasidagi matnlar (nomda emoji va «Free» yoʻq).
- «IELTS» — roʻyxatdan oʻtgan savdo belgisi (British Council, IDP, Cambridge). Toʻliq tavsif oxiriga qoʻshing: «IELTS is a registered trademark of the British Council, IDP and Cambridge University Press & Assessment. Ovoza is not affiliated with or endorsed by them.»

## 5. Hal qilingan masalalar (8.8)
1. **Microsoft onlayn ovozi** — norasmiy Edge xizmati ilovadan butunlay olib tashlandi; oʻrniga rasmiy Microsoft Azure AI Speech (kalit serverda, ilova 10 daqiqalik token oladi, faqat Premium).
2. **Oʻzbekcha ovoz** — ishlab chiquvchining shaxsiy ishlanmasi (Ovoza UZ modeli, telefonda oflayn ishlaydi). Ixtiyoriy onlayn rejimda matn lex.uz ovoz xizmatiga ham yuboriladi — bu tarmoq murojaati Data safety javobida koʻrsatilgan.
3. **Server va domen** — VM va domen ishlab chiquvchiga tegishli; server nomi `ovoza`, asosiy domen `ovoza.cloud` (roʻyxatdan oʻtkazilishi kerak), zaxira manzil `davlatfarmakopeyasi.uz/ovoza`.
4. **Yopiq sinov** — 12 sinovchi, 14 kun: `docs/YOPIQ_SINOV.md`.


## 10.0 — maqsadli auditoriya (muhim)
- Target audience: **13+** (13–15, 16–17, 18+). «Bolalar» rejimi — ota-ona nazoratidagi sodda koʻrinish; ilova bolalarga moʻljallangan deb belgilanmaydi.
- 13 yoshgacha (tugʻilgan yil boʻyicha) — email hisobi ochilmaydi, profil serverga yuborilmaydi (ext50 `under13`).
- Agar kelajakda ilova 13 yoshgacha bolalarni ham maqsad qilsa → Google Play «Families» siyosati: hisob/analitika SDK cheklovlari, ota-ona roziligi talab qilinadi.
