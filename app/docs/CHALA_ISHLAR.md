# Ovoza — soʻralgan, lekin hali tugallanmagan ishlar (15.10.2026, v10.0)

## A. Sizning qadamingizni kutayotganlar (men bajara olmayman)
| # | Ish | Nima kerak | Qayerda |
|---|---|---|---|
| 1 | **ovoza.cloud domeni** | ✅ Bajarildi: DNS → 178.218.207.185, HTTPS (Let's Encrypt) | — |
| 2 | **Play Console hisobi va ilova** | «Ovoza» ilovasini yaratish, Ovoza-9.0.aab ni yopiq sinovga yuklash, 12+ sinovchi × 14 kun | https://play.google.com/console · docs/YOPIQ_SINOV.md |
| 3 | **Obuna mahsuloti** | `ovoza_premium`: monthly / quarterly / yearly asosiy rejalari, narxlar | Play Console → Monetizatsiya → Obunalar |
| 4 | **Xizmat hisobi (Play API)** | Google Cloud'da service account → Play Console'da «Moliyaviy maʼlumotlar» huquqi → JSON ni serverga `OVOZA_PLAY_SA` | https://developers.google.com/android-publisher/getting_started |
| 5 | **Azure Speech kaliti** | Azure portal → Speech service (West Europe) → kalit va region → `ovoza.service` | https://portal.azure.com |
| 6 | **Google OAuth client** | Web client (panel uchun) va Android client (ilovada Google bilan kirish uchun) | https://console.cloud.google.com/apis/credentials |
| 7 | **SMTP (email kodi)** | ✅ Bajarildi: Gmail ilova paroli serverda (11.10.2026) | — |
| 8 | **GitHub ombori** | `Pharmexpert/ovoza` yarating va menga yangi token bering (eskisi ishlamaydi) — CI shundan keyin | https://github.com/new |
| 9 | **Telefonda sinov** | 9.0-test3 ni oʻrnatib, «Sinov varagʻi»ni toʻldirish; koʻr ovoz baholash (20 gap) natijalari hali boʻsh | Ilova → Profil |
| 10 | **Lugʻatdagi ~20 shubhali yozuv** | Koʻrib chiqib «ha/yoʻq» deyish | Roʻyxatni alohida jadval qilib beraman |
| 11 | **vm1298 nomi** | VMmanager'da nom/domenni `ovoza` ga oʻzgartirish | https://vm.tdc.uz/vm/manager |

## B. Men davom ettiradigan texnik ishlar
| # | Ish | Holat |
|---|---|---|
| 1 | Serverga boshqaruv markazini oʻrnatish (vm1298) | ✅ Ishlayapti: https://ovoza.cloud/ovoza/ va https://davlatfarmakopeyasi.uz/ovoza/ (Apache orqali); imzo kaliti serverda yaratildi, ilovada 9.0-test3 dan |
| 2 | Play Integrity (kod va obunani soxtalashtirishdan himoya) | Rejada; Play Console ulangandan keyin. R8 obfuskatsiya 10.0 da qoʻshildi |
| 3 | Bepul limitlar (masalan, kuniga N daqiqa onlayn ovoz) | Server kvotasi bor, ilovada hisoblagich — keyingi versiya |
| 4 | Modellarni birinchi ishga tushirishda yuklab olish (AAB hajmini 79 MB → ~25 MB) | Play Asset Delivery yoki server orqali |
| 5 | DjVu formatini ochish | ✅ 10.0: server orqali PDF ga aylantirish (ddjvu) — serverda retsept ishga tushgach ishlaydi |
| 6 | Ohang (prosodiya) modelini GPU da oʻqitish | GPU muhiti kerak |
| 7 | API orqali OCR (skanerda sifatliroq matn) | Claude API keyinroq ulanadi (sizning qaroringiz) |
| 8 | Kontent paketlari | ✅ 10.0: ilova lugʻat/matn/yangilik paketlarini oʻrnatadi (ext52) |
| 9 | EPUB/matnli kitoblardagi qoʻlyozmani eksport qilish | ✅ 10.0: «Qaydlar bilan (HTML)» |
| 10 | Ilovada «Google bilan kirish» | ✅ Kod tayyor (10.0, Credential Manager). Ishlashi uchun A-6: Google Cloud da Web client ID + Android client (SHA-256 5ac31e7c…b9c1), Web client ID ni panel → Kontent → Google client ID ga |

## C. 9.0 da yopilganlar
- Hujjat chegarasi 300 000 gapgacha.
- Qoʻlyozma PDF sahifalariga bogʻlangan: kattalashtirish/kichraytirishda oʻz joyida qoladi.
- «Faylni yuborish» → «Qaydlar bilan (PDF)»: marker, qalam va matnli izohlar faylning ichiga yoziladi (pdf-lib); «Qaydlar bilan saqlash» ham bor.
- Librera uslubidagi pastki panel: sahifa shkalasi + mundarija, xatchoʻp, qalam, tun rejimi (sahifa ham qorongʻi), masshtab, 🎧 ovoz paneli, «Yana».
- Serverda boshqaruv markazi: Faollik, Murojaatlar, APK yangilanishlari, Hisoblar, email kodi bilan kirish.
- Ilovada: Profil → Yordam (murojaat + javoblar), kunlik anonim statistika (oʻchirish mumkin), yangilanishni tekshirish, ixtiyoriy email tasdiqlash.
- Maxfiylik siyosati 9.0 ga yangilandi (1b boʻlim, 3 tilda).

## D. 10.0 da qoʻshilgan sizning qadamlaringiz
| # | Ish | Qayerda |
|---|---|---|
| 1 | **ovoza-secure retseptini ishga tushirish** (DF domenidan /ovoza/ olib tashlanadi, sarlavhalar, DjVu, OCR fayllari, shifrlangan zaxira) | VMmanager → Retseptlar → yangi retsept, matn: `Ovozxat-APK\Ovoza\deploy\ovoza-secure.txt` |
| 2 | `/root/ovoza-backup-key.txt` ni parol menejeriga nusxalash | VNC konsol: `cat /root/ovoza-backup-key.txt` |
| 3 | Panelda 2FA (TOTP) ni yoqish | https://ovoza.cloud/ovoza/security |
| 4 | Telefonda 10.0-test1 sinovi (9.0-test3 ustidan yangilab — maʼlumotlar saqlanishini tekshirish) | Ovoza-Test-10.0-test1.apk |
