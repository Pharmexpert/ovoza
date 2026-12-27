# Chrome Web Store — joylash uchun hamma narsa

Hisob: https://chrome.google.com/webstore/devconsole — bir martalik **$5** toʻlov.
Yuklanadigan arxiv: `ovoza-chrome.zip` (manifest.json arxivning **ildizida** boʻlishi shart —
bizda shunday).

---

## 1. Doʻkon kartochkasi

**Nomi** (75 belgigacha)
```
Ovoza — sahifani ovoz bilan oʻqish
```

**Qisqa tavsif** (132 belgigacha)
```
Istalgan sahifani oʻzbek, rus va ingliz ovozida oʻqib beradi. Boshlanish nuqtasi, tezlik va ton, MP3 qilib yuklab olish.
```

> Bu matn `manifest.json` dagi `description` bilan bir xil (120 belgi).
> Chrome Web Store 132 belgidan uzun tavsifni qabul qilmaydi.

**Toʻliq tavsif**
```
Ovoza brauzerdagi istalgan maqola, hujjat yoki sahifani ovoz bilan oʻqib beradi.
Koʻzingiz charchaganda, yoʻlda ketayotganda yoki uzun matnni tinglab oʻzlashtirmoqchi
boʻlganingizda ishlatiladi.

NIMALAR QILA OLADI
• Boshlanish nuqtasini sichqoncha bilan tanlash — tugmani bosasiz, sahifada kerakli
  joyni bosasiz, oʻqish oʻsha gapdan boshlanadi.
• 8 ta tabiiy ovoz, 3 ta til: oʻzbek (Nilufar, Madina, Jasur, Bekzod),
  rus (Natasha, Denis), ingliz (Linda, Mike). Ayol/erkak boʻyicha saralash.
• Tezlik 0,6×–2× va ton 0,75×–1,35× — alohida sozlanadi. Ton ovozni yoʻgʻonroq yoki
  ingichkaroq qiladi, tezlikni oʻzgartirmaydi.
• Butun sahifani bitta MP3 fayl qilib yuklab olish.
• Oʻqilayotgan gap sahifada belgilanadi va ekranga suriladi.
• Yon panelni yopsangiz ham oʻqish davom etadi.
• Sichqonchaning oʻng tugmasi → «Ovoza bilan oʻqib berish».

OʻZBEK TILI UCHUN
Ovoza oʻzbek tiliga atab qilingan: oʻzbekcha matnni tabiiy ohangda oʻqiydi,
lotin va kirill yozuvini ham tushunadi.

QANDAY ISHLAYDI
Ovoz ovoza.cloud serverida yasaladi va kengaytmaga yuboriladi. Shuning uchun
kengaytma yengil — ichida hech qanday model yoʻq.

BEPUL
Kengaytma bepul. Kirmasdan ham ishlaydi; ovoza.cloud hisobiga pochta orqali
kirsangiz, kunlik chegara kattaroq boʻladi.

MAXFIYLIK
Kengaytma faqat siz tugmani bosgan sahifaning matnini oladi va faqat ovoza.cloud
ga yuboradi. Matn serverda saqlanmaydi, uchinchi tomonlarga berilmaydi, reklama
yoki kuzatuv yoʻq.
```

**Turkum:** Accessibility (Imkoniyatlar) · qoʻshimcha: Productivity
**Til:** Uzbek (asosiy), Russian, English
**Sayt:** https://ovoza.cloud
**Qoʻllab-quvvatlash:** https://ovoza.cloud/app/kengaytma.html
**Maxfiylik siyosati:** https://ovoza.cloud/privacy

---

## 2. Rasmlar (tayyor, `skrinshot/` papkasida)

| Fayl | Oʻlcham | Qayerga |
| --- | --- | --- |
| `01-oqish.png` … `05-mp3.png` | 1280×800 | Screenshots (5 ta) |
| `promo-440x280.png` | 440×280 | Small promo tile (majburiy) |
| `promo-920x680.png` | 920×680 | Large promo tile |
| `promo-1400x560.png` | 1400×560 | Marquee promo tile |
| `../chrome/icons/128.png` | 128×128 | Ikonka (arxiv ichida ham bor) |

---

## 3. Maxfiylik boʻlimi (Privacy practices) — eng koʻp rad etiladigan joy

**Single purpose** (yagona maqsad):
```
The extension reads the text of a web page the user explicitly asks to be read
aloud, sends it to the ovoza.cloud speech server, and plays the returned audio.
That is its only purpose.
```

**Ruxsatlar izohi** (har biriga alohida yoziladi):

| Ruxsat | Izoh (inglizcha, doʻkon uchun) |
| --- | --- |
| `optional_host_permissions: <all_urls>` | The extension does not ask for broad host access at install time. `<all_urls>` is declared under `optional_host_permissions` only: the first time the user presses “Read page”, “Start point” or “Download MP3”, Chrome asks them to grant it, and they may decline. It is used only to read the text of the page after that explicit click; there is no content script that runs on page load, and the text is sent only to ovoza.cloud. The only required host permission is `https://ovoza.cloud/*`. |
| `scripting` | Used to inject the reader script into the active tab on demand, to collect the text and highlight the sentence being read. |
| `activeTab` | Used together with the context-menu entry so the user can start reading from the current tab. |
| `cookies` | Reads only the `ovz_s` session cookie of ovoza.cloud so the user’s own account quota applies. No other cookie is read and the value is sent only to ovoza.cloud. |
| `offscreen` | Audio is played in an offscreen document so playback continues when the side panel is closed and is not blocked by a page’s autoplay policy. |
| `downloads` | Saves the generated MP3 file when the user clicks “Download MP3”. |
| `sidePanel` | The extension’s user interface is a side panel. |
| `contextMenus` | Adds one right-click item, “Read with Ovoza”. |

**Maʼlumot toʻplash (Data usage):**
- Toʻplanadigan: *Website content* — faqat foydalanuvchi oʻqitmoqchi boʻlgan sahifa matni.
- Nima uchun: ovozga aylantirish. Serverda saqlanmaydi.
- Sotilmaydi, uchinchi tomonlarga berilmaydi, reklama yoki kreditga ishlatilmaydi.
- Uchta katakchani belgilang: *I do not sell or transfer user data to third parties*,
  *I do not use or transfer user data for purposes unrelated to my item's single purpose*,
  *I do not use or transfer user data to determine creditworthiness or for lending purposes*.

---

## 4. Joylash tartibi
1. https://chrome.google.com/webstore/devconsole → hisob yaratish ($5).
2. **New item** → `ovoza-chrome.zip` ni yuklash.
3. **Store listing**: yuqoridagi matnlar, 5 ta skrinshot, 440×280 plitka.
4. **Privacy practices**: yuqoridagi izohlar, maxfiylik siyosati havolasi.
5. **Distribution**: Public, barcha mamlakatlar.
6. **Submit for review** — odatda 1–5 kun.

> 28.12.2026 (2): `storage` ruxsati olib tashlandi — doʻkon «Purple Potassium»
> (ishlatilmaydigan ruxsat) sababi bilan rad etdi. Sozlamalar `localStorage`
> da saqlanadi, u ruxsat talab qilmaydi. Versiya 1.1.4.

> 28.12.2026: `<all_urls>` majburiy ruxsatdan **ixtiyoriy**ga koʻchirildi
> (`optional_host_permissions`). Sabab: Google «детальная проверка» ogohlantirishini
> beradi va oʻrnatishda «barcha saytlardagi maʼlumotlarni oʻqish» yozuvi chiqardi.
> `panel.js` dagi `ruxsatBor()` / `ruxsatSora()` mexanizmi buni allaqachon qoʻllab-quvvatlagan.

---

## 5. Microsoft (Word) uchun — AppSource
Word qoʻshimchasi `app/extension/word/` da. AppSource ga joylash uchun:
Partner Center hisobi (https://partner.microsoft.com) → Office Store → yangi mahsulot →
`manifest.xml` yuklanadi. Doʻkonsiz ham ishlaydi: `OQING.md` dagi sideload tartibi.
