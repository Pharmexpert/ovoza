# Ovoza 10.0 — asosiy reja (15.10.2026, foydalanuvchi tasdiqlagan)

Manba: 15.10 00:12 va 08:43 xabarlari + ilova fayl (fb265085). Qaror: **barcha takliflar tasdiqlandi, toʻliq vakolat berildi.**

## Qarorlar (foydalanuvchi)
- Notijorat (CC-BY-NC) modellar — MMS-TTS (yuklab olinadigan zaxira ovoz) va NLLB-200 (tarjima) — **faqat bepul qismda** qoladi, Premium ularga tayanmaydi.
- «Ovozxat UZ v2» (uz_text/uz_dec_hq) — foydalanuvchining oʻz mahsuloti, lex.uz yozuvlaridan foydalanishga ruxsat bor → tijoratda ishlatiladi.
- `davlatfarmakopeyasi.uz/ovoza/` — shaxsiy, lekin **olib tashlanadi**; yagona manzil `https://ovoza.cloud`.
- Dizayn: Material Design 3, zamonaviy, toza, yorqin palitra.

## Fazalar
| # | Faza | Ish | Fayllar |
|---|---|---|---|
| 1 | Xavfsizlik/infra | DF vhostdan /ovoza/ olib tashlash; HSTS/CSP/X-Frame sarlavhalari; panel TOTP 2FA; shifrlangan zaxira (DB+kalit) emailga; Pro.APIS faqat ovoza.cloud; `pro` prefs zaxiradan chiqariladi; model yuklashda SHA-256; R8; armeabi-v7a; WebViewAssetLoader + CSP | server/, deploy/, Pro.java, MainActivity.java, build_*.sh |
| 2 | Onboarding + rejimlar + M3 dizayn | Roʻyxatdan oʻtish (Google / email+FISh+jins+yosh); til; maqsad; daraja testi (A1–C2); maqsad daraja+muddat; individual dastur; Profil dashboard; rejimlar: professional / oddiy / bolalar (<12) / keksalar (60+); bosh ekran ustuvorligi (Davom ettirish · Diktovka · Kutubxona · Yana); yoʻriqnoma ekranlari, «?» koʻrsatmalar, Yordam videolari | ext50.js/css, ext53 (rejimlar), server accounts |
| 3 | Oʻquvchi + kutubxona | Matnga bosilganda lugʻat kartasi (talaffuz, maʼnosi, tarjima uz/ru/en, sinonim/antonim, misol, «Lugʻatga oʻtish», «Soʻz daftariga»), kitob boʻyicha lugʻat toʻplamlari (oflayn); OCR (Tesseract: uzb, uzb_cyrl, rus, eng) — qidiruv/tinglash/nusxa; «Oʻzbek manbalari» (ZiyoNET, Mutolaa …) serverdan roʻyxat + ilova ichida ochish; DjVu → PDF (server konvertatsiya); EPUB qaydlar eksporti; boʻsh ekranlar; i18n boʻshliqlari; TalkBack; kontent paketlari; haftalik statistika + «kamchiligim qayerda» | ext51, ext52, Library.java, Ocr.java, control.py |
| 4 | Panel | Dashboard (grafiklar), foydalanuvchilar/profillar, kontent (manbalar, paketlar, yangiliklar, onboarding sozlamalari, funksiya bayroqlari), murojaatlar, faollik, APK, 2FA | server/ovoza_admin |
| 5 | Build/QA | 10.0-test1 (2 ABI, R8), AAB; qa testlari; telefon sinovi; docs yangilash; yangi takliflar | — |

## Kelishuvlar (agentlar uchun)
- Yangi UI kodi **faqat yangi ext5x fayllarida**; `index.base.html` va `patches.py` ga faqat muvofiqlashtiruvchi tegadi.
- Java: har agent oʻz fayl(lar)ida; `MainActivity.java` oʻzgarishlari kichik koʻprik qoʻshimchalari sifatida, alohida blokda.
- Server: `control.py` ga yangi endpointlar; yangi fayl `panel2.py` dashboard/kontent uchun.
- Har bir modul oxirida TR lugʻati (ru/en) va `qa/t*.py` testi.
