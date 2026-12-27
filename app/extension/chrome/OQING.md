# Ovoza — Chrome kengaytmasi (v1.1.0)

Brauzerdagi istalgan sahifa yoki hujjatni **ovoza.cloud** serveridagi ovoz dvigateli
bilan oʻqib beradi.

## Imkoniyatlar
- **Boshlanish nuqtasi** — «⌖ Boshlanish nuqtasi» tugmasi, soʻng sahifada kerakli
  joyni sichqoncha bilan bosasiz. Oʻqish oʻsha gapdan boshlanadi.
- **Til va ovoz** — oʻzbek, rus, ingliz; har tilda **ayol** va **erkak** ovozlari
  (jami 11 ta ovoz, roʻyxat serverdan olinadi).
- **Tezlik** 0,6×–2× va **ton** 0,75×–1,35× — alohida sozlanadi. Ton ovozni
  yoʻgʻonroq/ingichkaroq qiladi, tezlikka tegmaydi.
- **MP3 qilib yuklab olish** — butun sahifa (yoki tanlangan nuqtadan oxirigacha)
  bitta MP3 fayl boʻlib saqlanadi.
- Oʻqilayotgan gap sahifada belgilanadi va ekranga suriladi.
- Ovoz **sahifada** ijro etiladi — yon panelni yopsangiz ham oʻqish davom etadi.
- Sichqonchaning oʻng tugmasi → «Ovoza bilan oʻqib berish».

## Yangilash (v1.0.0 dan)
`chrome://extensions` → Ovoza kartochkasidagi **↻ (Обновить / Reload)**. Papkani
yangi arxivdan qaytadan chiqarib, soʻng Reload bosing.

## Oʻrnatish (do'kondan tashqari)
1. Arxivni papkaga chiqaring.
2. Chrome'da `chrome://extensions` ni oching.
3. Oʻng yuqorida **«Dasturchi rejimi» (Developer mode)** ni yoqing.
4. **«Load unpacked» / «Qadoqlanmaganini yuklash»** → shu papkani tanlang.

## Kirish
Ovoz serverda yasaladi, shuning uchun **ovoza.cloud** ga pochta orqali kiring:
panelning oʻng yuqorisidagi «Kirish →» havolasi sizni hisob sahifasiga olib boradi.
Kirgandan keyin kengaytma oʻsha seansdan foydalanadi — alohida parol kerak emas.
Kirmasdan ham ishlaydi, lekin mehmon chegarasi kichikroq.

## Ruxsatlar nima uchun
| Ruxsat | Nima uchun |
| --- | --- |
| `host_permissions: <all_urls>`, `scripting` | Siz «Sahifani oʻqish» ni bosganingizda — oʻsha sahifadan matn olish va oʻqilayotgan gapni belgilash. Kengaytma hech qanday sahifani siz soʻramaguningizcha oʻqimaydi va hech qayerga yubormaydi |
| `host_permissions: ovoza.cloud` | Ovozni server dvigatelidan olish |
| `cookies` | Faqat `ovoza.cloud` ning sessiya kukisi — hisobingiz kengaytmada ham tanilishi uchun |
| `offscreen` | Ovozni kengaytmaning oʻz hujjatida ijro etish (sahifa ijroni toʻsmasligi uchun) |
| `downloads` | MP3 ni saqlash |
| `sidePanel`, `storage`, `contextMenus` | Panel, sozlamalarni eslab qolish, oʻng tugma menyusi |

## Maxfiylik
- Kengaytma **faqat** `https://ovoza.cloud` ga murojaat qiladi.
- Sahifa matni ovozga aylantirish uchun yuboriladi va serverda saqlanmaydi.
- Sahifa manzili, cookie yoki boshqa maʼlumot uchinchi tomonga uzatilmaydi.
- Kengaytma sahifaga faqat siz tugmani bosganingizda joylashadi (`activeTab`).
