# Ovoza — Microsoft Word qoʻshimchasi

Word hujjatini **ovoza.cloud** serveridagi ovoz dvigateli bilan oʻqib beradi.

## Imkoniyatlar
- **Butun hujjat**, **kursordan boshlab** yoki **tanlangan matn** — uchta rejim
- Oʻzbek, rus, ingliz; ayol va erkak ovozlari (11 ta ovoz)
- Tezlik 0,6–2×, ton 0,75–1,35× (alohida)
- Oʻqilayotgan xatboshi hujjatda belgilanadi
- **MP3 qilib saqlash**
- Keyingi gap oldindan yuklanadi — gaplar orasida pauza yoʻq

## Eng oson yoʻl (Windows)
Arxivni papkaga chiqaring va **`Ovoza-Word-ornatish.bat`** ni ikki marta bosing.
Skript bitta qator bajaradi — qoʻshimchani Office roʻyxatiga qoʻshadi:

    reg add "HKCU\Software\Microsoft\Office\16.0\WEF\Developer" /v Ovoza /t REG_SZ /d "<papka>\manifest.xml" /f

Bu kalit faqat sizning hisobingizga tegishli, administrator huquqi kerak emas.
Soʻng Word'ni yopib qayta oching:
**Вставка → Надстройки → Мои надстройки → РАЗРАБОТЧИК → Ovoza.**

Olib tashlash: **`Ovoza-Word-ochirish.bat`**.
(`.reg` fayllari ham bor, lekin ularda yoʻl qatʼiy yozilgan — `.bat` har qanday
papkadan ishlaydi.)

## Boshqa yoʻllar (sideload)
### Windows, Word 2016 va undan yangi
1. Biror papkani tarmoq ulashuviga chiqaring, masalan `C:\OvozaAddin` →
   oʻng tugma → Properties → Sharing → Share.
2. `manifest.xml` ni shu papkaga nusxalang.
3. Word → **File → Options → Trust Center → Trust Center Settings →
   Trusted Add-in Catalogs** → ulashuv manzilini (`\\KOMPYUTER\OvozaAddin`)
   qoʻshing va **Show in Menu** ni belgilang → OK → Word'ni qayta ishga tushiring.
4. Word → **Insert → My Add-ins → SHARED FOLDER** → **Ovoza** → Add.

### Microsoft 365 (veb) va Mac
Word → **Insert → Add-ins → Upload My Add-in** → `manifest.xml` ni tanlang.

Soʻng **Home** lentasida **Ovoza → Ovoz bilan oʻqish** tugmasi paydo boʻladi.

## Kirish
Panel Office freymida ochilgani uchun saytning sessiya kukisi u yerga yetib
bormaydi. Shuning uchun panelning oʻng yuqorisidagi **«Kirish →»** ni bosing:
kichik oyna ochiladi, unda ovoza.cloud ga pochta orqali kirasiz — oyna oʻzi
ulanib yopiladi va hisobingiz Word'da amal qila boshlaydi (token Word'da
saqlanadi, qayta kirish shart emas). Kirmasdan ham ishlaydi — mehmon chegarasi
kichikroq.

## Fayllar
| Fayl | Vazifasi |
| --- | --- |
| `manifest.xml` | Office qoʻshimchasi tavsifi (siz shuni yuklaysiz) |
| `taskpane.html/js/css` | Panelning oʻzi — serverda `https://ovoza.cloud/app/word/` da turadi |
| `assets/*.png` | Lenta va roʻyxat ikonkalari |

Panel serverda turgani uchun yangilanish avtomatik: `manifest.xml` ni qayta
yuklash shart emas.
