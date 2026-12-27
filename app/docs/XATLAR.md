# Yuborishga tayyor xat loyihalari (yuborilmagan — ruxsatingizni kutadi)

---

## 1. PTR (teskari DNS) yozuvi — tcloud.uz ga

**Holat (28.12.2026 da tekshirildi):** `178.218.207.185` uchun PTR yozuvi **yoʻq**
(`socket.gethostbyaddr` → *Unknown host*). Postfix oʻzini `mail.ovoza.cloud` deb
tanishtiradi (`postconf myhostname`), `mail.ovoza.cloud` ham shu IP ga ishora qiladi.
PTR boʻlmagani uchun Gmail, Outlook va Yandex chiqqan xatlarni spamga tushirishi yoki
butunlay rad etishi mumkin.

**Kimga:** tcloud.uz qoʻllab-quvvatlash xizmati
**Mavzu:** `178.218.207.185 uchun PTR (teskari DNS) yozuvini oʻrnatish`

```
Assalomu alaykum.

«Ovoza» loyihasi uchun ijaraga olingan serverda (IP: 178.218.207.185) pochta
xizmati ishlaydi. Chiquvchi xatlar qabul qiluvchi serverlarda ishonchli
hisoblanishi uchun teskari DNS (PTR) yozuvi kerak.

Iltimos, quyidagi yozuvni oʻrnatishingizni soʻrayman:

    IP manzil : 178.218.207.185
    PTR qiymati: mail.ovoza.cloud

Tekshirish uchun: mail.ovoza.cloud allaqachon shu IP ga ishora qiladi (A yozuvi),
shuning uchun toʻgʻri va teskari yozuvlar mos keladi.

Oʻrnatilgach xabar berishingizni soʻrayman.

Hurmat bilan,
Akmalxodja Zaynidinov
«Ovoza» loyihasi
info@ovoza.cloud
```

**Ruscha varianti**

```
Здравствуйте.

На арендованном сервере (IP: 178.218.207.185) работает почтовая служба проекта
«Ovoza». Для того чтобы исходящие письма принимались почтовыми серверами,
необходима обратная DNS-запись (PTR).

Прошу установить:

    IP-адрес    : 178.218.207.185
    Значение PTR: mail.ovoza.cloud

Прямая запись уже настроена: mail.ovoza.cloud указывает на этот же IP,
то есть прямая и обратная записи будут совпадать.

Прошу сообщить после установки.

С уважением,
Акмалходжа Зайнидинов
проект «Ovoza»
info@ovoza.cloud
```

**PTR oʻrnatilgandan keyin tekshirish:**
`dig +short -x 178.218.207.185` → `mail.ovoza.cloud.` qaytarishi kerak.
Qoʻshimcha: SPF va DMARC yozuvlarini ham tekshirib chiqish foydali
(https://mxtoolbox.com/SuperTool.aspx — `ovoza.cloud` kiritiladi).

---

## 2. Sinovchilarga taklif xati (30 kishiga)

**Nima uchun:** Google Play yopiq sinov talabi — ilova ishlab chiqarishga chiqishidan
oldin kamida **12 ta sinovchi 14 kun davomida** uzluksiz qatnashishi kerak.
Yuborish manzili: `info@ovoza.cloud` (yoki BCC bilan bitta xat).

**Mavzu:** `Ovoza ilovasini sinab koʻrishga taklif (14 kun)`

```
Assalomu alaykum, [Ism]!

Men oʻzbek tili uchun «Ovoza» nomli ilova ishlab chiqdim: ovozni matnga
aylantiradi (diktovka), kitob va hujjatlarni ovoz bilan oʻqib beradi, tarjima
qiladi va 387 000 soʻzlik lugʻatga ega. Hammasi oʻzbek, rus va ingliz tillarida.

Google Play talabiga koʻra, ilova hammaga ochiq boʻlishidan oldin bir guruh
sinovchi uni 14 kun davomida ishlatib koʻrishi kerak. Shu bosqichda yordam
berishingizni soʻragan boʻlardim.

Nima qilish kerak:
1. Shu havolani telefoningizdagi Google hisobi bilan oching:
   https://play.google.com/store/apps/details?id=uz.ovoza
2. Ilovani oʻrnating va 14 kun davomida vaqti-vaqti bilan ishlatib turing —
   kuniga bir-ikki daqiqa ham yetarli (ilovani oʻchirib tashlamaslik muhim).
3. Yoqmagan yoki ishlamagan joyi boʻlsa — menga yozing, tuzataman.

Qatnashishingiz uchun Gmail manzilingiz kerak (Play shu manzil orqali ruxsat
beradi). Rozi boʻlsangiz, shu xatga javob tarzda manzilingizni yuboring.

Ilova bepul, reklama yoʻq. Yordamingiz uchun oldindan rahmat.

Hurmat bilan,
Akmalxodja Zaynidinov
«Ovoza» loyihasi muallifi
info@ovoza.cloud · https://ovoza.cloud
```

**Inglizcha qisqa varianti (xorijdagi hamkasblar uchun)**

```
Hello [Name],

I have built an app called Ovoza for Uzbek, Russian and English: speech-to-text
dictation, reading books and documents aloud, translation and a 387,000-word
dictionary.

Google Play requires a group of testers to use the app for 14 consecutive days
before it can be released publicly. I would be grateful if you could help at
this stage.

What it involves:
1. Open this link on your phone, signed in with your Google account:
   https://play.google.com/store/apps/details?id=uz.ovoza
2. Install it and open it from time to time over 14 days — a minute a day is
   enough; the important part is not to uninstall it.
3. Tell me anything that is broken or unclear and I will fix it.

I need your Gmail address to grant access. If you are willing, just reply with it.

The app is free and has no ads. Thank you in advance.

Best regards,
Akmalkhodja Zaynidinov
Ovoza · info@ovoza.cloud · https://ovoza.cloud
```

**Eslatma:** sinovchilar roʻyxati Play Console → *Testing → Closed testing →
Testers* boʻlimiga Gmail manzillari bilan kiritiladi. 12 tadan koʻproq (20–30 ta)
taklif qilish maʼqul — hammasi ham faol boʻlmaydi.

---

## 3. Holat (28.12.2026)
| Ish | Holat |
| --- | --- |
| Play 11.19.1 (170) relizi | **Jonli** — Play sahifasida «Oxirgi yangilanish: 27-dek, 2026»; «Nima yangiliklar» da edge-to-edge tuzatish matni koʻrinmoqda |
| PTR yozuvi | **Yoʻq** — yuqoridagi xat tcloud.uz ga yuborilishi kerak |
| 30 kishiga taklif | Xat tayyor, **yuborilmagan** |
