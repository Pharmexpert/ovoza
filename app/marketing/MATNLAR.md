# Ovoza — eʼlon matnlari (leflet bilan birga yuboriladi)

Rasmlar: `ovoza-leflet-1.png` (1080×1350) va `ovoza-leflet-2.png`.
Bosma uchun: `ovoza-leflet.pdf` (A4, 2 bet).

---

## 1. Telegram / bot uchun — qisqa post

> **Ishxonada tayyorla — yoʻlda tingla.**
>
> **ovoza.cloud** ishga tushdi. Endi Word hujjatingizni yoki brauzerdagi maqolani
> bir bosishda tabiiy oʻzbek ovoziga aylantirasiz: darhol tinglaysiz yoki **MP3**
> qilib olasiz.
>
> 🟢 **Chrome kengaytmasi** — brauzerda ochilgan istalgan sahifa
> 🟢 **Microsoft Word qoʻshimchasi** — hujjat, kursordan boshlab yoki tanlangan matn
> 🟢 **11 ta tabiiy ovoz** — oʻzbek, rus, ingliz; ayol va erkak
> 🟢 **Tezlik 0,6–2×, ton sozlash** — oʻzingizga moslaysiz
> 🟢 **MP3 qilib yuklab olish** — mashinada, yoʻlda, sport zalida tinglang
>
> Ertalab ishxonada hisobotni MP3 qiling — kechqurun yoʻlda tinglab, ertangi
> majlisga tayyor boʻling.
>
> Platformada yana: diktovka, PDF/DOCX/EPUB/DjVu kitoblarni ovoz bilan oʻqish,
> tarjima va suhbat rejimi, 387 000 soʻzlik lugʻat, ovozli qaydlar.
>
> Bepul, reklama yoʻq → **https://ovoza.cloud**
> Kengaytmalar → https://ovoza.cloud/app/kengaytma.html
> Android → https://play.google.com/store/apps/details?id=uz.ovoza

---

## 2. Pochta uchun — xat

**Mavzu:** ovoza.cloud ishga tushdi — endi Chrome va Word uchun ham

```
Assalomu alaykum!

«Ovoza» platformasi ishga tushdi: https://ovoza.cloud — brauzerda ochiladi,
hech narsa oʻrnatish shart emas.

Eng muhim yangilik — ikkita qoʻshimcha:

1. Chrome kengaytmasi. Brauzerda ochilgan istalgan sahifani ovoz bilan oʻqib
   beradi. Qaysi joydan boshlashni sichqoncha bilan belgilaysiz, tezlik va tonni
   sozlaysiz, butun maqolani MP3 qilib yuklab olasiz.

2. Microsoft Word qoʻshimchasi. Hujjatni butunlay, kursordan boshlab yoki faqat
   tanlangan matnni oʻqitadi. Oʻqilayotgan xatboshi hujjatda belgilanib turadi.
   Hisobotni MP3 qilib saqlab, yoʻlda tinglashingiz mumkin.

Amalda bu shunday koʻrinadi: ertalab ishxonada hujjatni MP3 qilasiz, kechqurun
mashinada uyga ketayotib tinglaysiz. Vaqt yoʻqolmaydi, koʻz charchamaydi.

Ovozlar: oʻzbek (Nilufar, Madina, Jasur, Bekzod), rus (Natasha, Denis), ingliz
(Linda, Mike) — jami 11 ta, ayol va erkak.

Platformada yana bor:
• Diktovka — gapirasiz, matn tinish belgilari bilan yoziladi
• Kitoblar — PDF, DOCX, EPUB, FB2, DjVu, TXT; skanerlangan kitobni OCR oʻqiydi
• Tarjima — matn va suhbat rejimi (har kim oʻz tilida gapiradi)
• 387 000 soʻzlik lugʻat — taʼrif, misollar, IPA, sinonimlar
• Ovozli qaydlar — Word va PDF ga chiqarish, kirill ↔ lotin

Hammasi bepul, reklama yoʻq. Hisobga kirsangiz kunlik chegara kattaroq boʻladi.

Kengaytmalar:  https://ovoza.cloud/app/kengaytma.html
Android ilova: https://play.google.com/store/apps/details?id=uz.ovoza

Sinab koʻring va fikringizni yozing — nima yetishmayotganini bilsam, qoʻshaman.

Hurmat bilan,
Akmalxodja Zaynidinov
info@ovoza.cloud · https://ovoza.cloud
```

---

## 3. TEHNIKUM guruhi uchun — hamkasblarga

> Salom! Kursdan keyin qilgan ishimni koʻrsatmoqchiman: **ovoza.cloud** —
> oʻzbek tili uchun ovoz platformasi. Bugun ikkita yangi narsa chiqdi:
>
> **Chrome kengaytmasi** (MV3) — sahifadan matnni oʻzi ajratib oladi (faqat
> maqola tanasi, menyu va havolalar roʻyxatisiz), gap-gap serverga yuboradi va
> keyingisini oldindan yuklab turadi, shuning uchun gaplar orasida pauza yoʻq.
> Ovoz offscreen hujjatda ijro etiladi — panelni yopsangiz ham davom etadi.
>
> **Word qoʻshimchasi** (Office.js) — hujjatni butunlay, kursordan yoki
> tanlangan matnni oʻqiydi, oʻqilayotgan xatboshini belgilaydi, MP3 qiladi.
>
> Ton va tezlik alohida sozlanadi: serverdan `speed = S/P` soʻraladi, ijroda
> `playbackRate = P` va `preservesPitch = false` — natijada temp oʻzgarmaydi,
> ton esa oʻzgaradi.
>
> Backend: FastAPI + VITS ovoz modellari, oʻzbekcha ASR, OCR. Hammasi bepul.
> Kod ochiq: https://github.com/Pharmexpert/ovoza
>
> Sinab koʻring, kamchilik topsangiz yozing: https://ovoza.cloud

---

## 4. Toʻliq matn — kanal/sayt tavsifi uchun

**ovoza.cloud — oʻzbek tili uchun ovoz platformasi**

Ovoza ovozni matnga, matnni ovozga aylantiradi. Bitta hisob — brauzer, Android
ilova, Chrome kengaytmasi va Microsoft Word qoʻshimchasi.

**Ovoz bilan oʻqish.** PDF, DOCX, EPUB, FB2, DjVu va TXT fayllarni oʻqib beradi.
Skanerlangan kitobda matn qatlami boʻlmasa, OCR oʻzi tanib oladi. Oʻqilayotgan
gap belgilanadi, tezlik 0,5–2×, uyqu taymeri bor. Kitobdagi istalgan soʻzni
bosib tarjimasini koʻrasiz.

**Chrome kengaytmasi.** Brauzerda ochilgan istalgan sahifa. Kengaytma faqat
maqolaning oʻzini ajratadi — menyu, reklama va «oʻxshash xabarlar» roʻyxati
oʻqilmaydi. Boshlanish nuqtasini sichqoncha bilan belgilaysiz. Butun sahifani
bitta MP3 fayl qilib olasiz.

**Word qoʻshimchasi.** Butun hujjat, kursordan boshlab yoki tanlangan matn.
Oʻqilayotgan xatboshi hujjatda belgilanadi. Hisobot yoki maqolani MP3 qilib
saqlang va yoʻlda tinglang.

**Diktovka.** Gapirasiz — matn tinish belgilari va bosh harflar bilan yoziladi.
Oʻzbek, rus, ingliz. Ovozli buyruqlar: «nuqta», «vergul», «yangi qator».
Yozilayotgan matn ekranda darhol koʻrinadi.

**Tarjima.** Matnni oʻzbek, rus va ingliz tillari orasida tarjima qiladi. Suhbat
rejimida har kim oʻz tilida gapiradi — platforma ovoz bilan tarjima qiladi.
Tarjima har doim bepul.

**Lugʻat va oʻrganish.** 387 000 inglizcha soʻz va ibora: oʻzbekcha va ruscha
tarjima, taʼrif, misollar, IPA, sinonimlar, 46 ta mavzu. A1–C2 darajalar uchun
15 406 soʻzlik toʻplam, kartochkalar va mashqlar.

**Qaydlar.** Ovozli qaydlar, papkalar, eslatmalar, qoʻlyozma va rasm. TXT, Word
va PDF ga chiqarish. Kirill ↔ lotin bir bosishda.

**Ovozlar.** Oʻzbek: Nilufar, Madina (ayol), Jasur, Bekzod (erkak) va Ovoza
modellari. Rus: Natasha, Denis. Ingliz: Linda, Mike.

**Narxi.** Bepul. Reklama yoʻq. Hisobga kirsangiz kunlik chegara sezilarli
kattaroq boʻladi.

Havolalar:
• Platforma — https://ovoza.cloud
• Kengaytmalar — https://ovoza.cloud/app/kengaytma.html
• Android — https://play.google.com/store/apps/details?id=uz.ovoza
• Kod — https://github.com/Pharmexpert/ovoza

---

## 5. Instagram / qisqa kliplar uchun sarlavhalar

- «Hisobotni ertalab MP3 qiling — kechqurun mashinada tinglang.»
- «Word'da hujjat. Bir bosish. Quloqchinda ovoz.»
- «Brauzerda maqola uzunmi? Oʻqimang — tinglang.»
- «Oʻzbekcha matn, tabiiy ovoz, 11 ta tanlov.»
- «Koʻz charchadimi? Ovozga topshiring.»
