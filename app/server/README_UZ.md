# Ovoza boshqaruv paneli va API

Asosiy manzil: `https://ovoza.cloud` (API `/api/*`, maxfiylik `/privacy`, shartlar `/terms`, panel `/ovoza/`). Zaxira manzil: `https://davlatfarmakopeyasi.uz/ovoza/`. Ilova avval ovoza.cloud ga, u javob bermasa zaxira manzilga murojaat qiladi.

## Panel nima qiladi
| Boʻlim | Vazifasi |
|---|---|
| Bosh sahifa | Faol obunalar, kod bilan ulangan qurilmalar, soʻnggi amallar |
| Kirish kodlari | Bepul Premium kodlari: kim uchun, muddat (30/90/365 kun yoki muddatsiz), qurilmalar soni; bekor qilish; CSV |
| Foydalanuvchilar | Kod bilan ulangan qurilmalar (uzish mumkin) va Google Play obunalari holati |
| Sozlamalar va versiyalar | Qaysi imkoniyatlar Premium; eng kichik versiya («yangilang» xabari); 3 tilda eʼlon; versiya matnlari |
| Kontent | Lugʻat soʻzlari va boshqa JSON paketlarni yuklash, yoqish/oʻchirish |
| Faollik | Bugun/7/30 kunda faol qurilmalar, 30 kunlik grafik, versiya, til va kanal boʻyicha taqsimot |
| Murojaatlar | Ilovadan kelgan xato/taklif/savollar; javob ilovaning «Mening murojaatlarim» boʻlimiga qaytadi (xohlasangiz emailga ham) |
| Yangilanishlar | Sinov va Play'dan tashqari nusxalar uchun APK yuklash; ilova kuniga bir marta tekshiradi. Play nusxasiga faqat Play havolasi |
| Hisoblar | Ilovada emailini tasdiqlagan foydalanuvchilar (ixtiyoriy) |
| Jurnal | Barcha amallar (kim, qachon, nima) |

Ilova ism yoki telefon yubormaydi; qurilma — oʻrnatishda yaratiladigan tasodifiy ID. Email faqat foydalanuvchi oʻzi murojaatga yozsa yoki tasdiqlasa keladi.

## Kirish usullari (panel)
1. **Parol** — `manage add-admin` bilan yaratilgan.
2. **Email kodi** — «Email kodi bilan kirish»: roʻyxatdagi administrator emailiga 6 xonali kod keladi (10 daqiqa, 5 urinish). SMTP sozlamasi kerak (pastda).
3. **Google** — GOOGLE_CLIENT_ID/SECRET berilganda.

## Pochta (SMTP) sozlash
Gmail misolida: Google hisobi → Xavfsizlik → 2 bosqichli tasdiqlash → «Ilova parollari» → yangi parol. Keyin `/etc/systemd/system/ovoza.service` ga:
```
Environment=OVOZA_SMTP_HOST=smtp.gmail.com
Environment=OVOZA_SMTP_PORT=465
Environment=OVOZA_SMTP_USER=texnopharm@gmail.com
Environment=OVOZA_SMTP_PASS=<ilova paroli>
Environment=OVOZA_SMTP_FROM=Ovoza <texnopharm@gmail.com>
```
`systemctl daemon-reload && systemctl restart ovoza`. Server xatni faqat kod soʻralganda yoki siz murojaatga javobda «emailga ham yuborish» ni belgilaganingizda yuboradi.

## Oʻrnatish (Ubuntu 22.04, vm1298)
1. `server/` papkasini va `grant_ec.pem` kalitini serverga koʻchiring (masalan, `scp -r server root@178.218.207.185:/root/ovoza-server` va `scp grant_ec.pem root@178.218.207.185:/root/`).
2. Serverda: `bash /root/ovoza-server/deploy/install.sh /root/ovoza-server /root/grant_ec.pem`
3. nginx'dagi davlatfarmakopeyasi.uz HTTPS server blokiga `include snippets/ovoza.conf;` qoʻshing, keyin `nginx -t && systemctl reload nginx`.
4. Bosh administrator: `cd /opt/ovoza && sudo -u ovoza OVOZA_DATA=/var/lib/ovoza venv/bin/python -m ovoza_admin.manage add-admin texnopharm@gmail.com` (parol kamida 12 belgi). Bu email bosh administrator: obuna kaliti, ilova sozlamalari va boshqa administratorlarni faqat u boshqaradi.
5. Tekshirish: `curl https://davlatfarmakopeyasi.uz/ovoza/healthz` → `{"ok":true}`.
6. Kalitni serverdan boshqa joyda saqlamang: `grant_ec.pem` faqat `/var/lib/ovoza/` da (600 huquq). Nusxasi — shifrlangan zaxira arxivida.

Zaxira: har kuni 03:00 da `/var/backups/ovoza/` ga SQLite nusxa, 30 kun saqlanadi.

## Server nomini «ovoza» ga oʻzgartirish
1. `install.sh` serverning ichki nomini (hostname) `ovoza` qiladi.
2. vm.tdc.uz → Virtual mashinalar → vm1298 → «…» → Tahrirlash: nomini `ovoza`, domenini `ovoza.cloud` ga oʻzgartiring (panel boʻyicha amal; uni siz bajarasiz).
3. Domen: ovoza.cloud hozircha DNS da yoʻq (11.10.2026 tekshiruvi). Uni .uz registratoridan roʻyxatdan oʻtkazing va A-yozuvni 178.218.207.185 ga yoʻnaltiring.
4. Serverda: `ln -s /etc/nginx/sites-available/ovoza.cloud /etc/nginx/sites-enabled/ && nginx -t && systemctl reload nginx && certbot --nginx -d ovoza.cloud -d www.ovoza.cloud`.

## Microsoft Azure AI Speech (onlayn neyron ovoz)
1. portal.azure.com → «Speech service» resursi yarating (narx rejasi: Standard S0; F0 — oylik cheklangan bepul hajm; narxlar: https://azure.microsoft.com/pricing/details/speech/).
2. «Keys and Endpoint» dan Key 1 va Region (masalan `westeurope`) ni oling.
3. `ovoza.service` dagi `AZURE_SPEECH_KEY` va `AZURE_SPEECH_REGION` qatorlarini ochib toʻldiring, `systemctl daemon-reload && systemctl restart ovoza`.
Kalit faqat serverda turadi. Ilova Premium foydalanuvchi uchun 10 daqiqalik token oladi (`/api/tts-token`), bir qurilmaga kuniga 150 tadan koʻp token berilmaydi (`OVOZA_TTS_TOKENS_DAY`).

## Google Play obunalarini server tomonda tekshirish (ixtiyoriy, tavsiya)
1. Google Cloud'da xizmat hisobi (service account) yarating va JSON kalitini oling.
2. Play Console → Foydalanuvchilar va ruxsatlar → shu xizmat hisobini taklif qiling: «Moliyaviy maʼlumotlarni koʻrish» va «Buyurtma va obunalarni boshqarish».
3. JSON faylni `/var/lib/ovoza/play-service-account.json` ga qoʻying (`chown ovoza`, `chmod 600`), `ovoza.service` dagi `OVOZA_PLAY_SA` qatorini ochib, `systemctl daemon-reload && systemctl restart ovoza`.
Shundan keyin «Foydalanuvchilar» sahifasida obuna holati (active, canceled, expired …) va tugash sanasi koʻrinadi.

## Google bilan kirish (texnopharm@gmail.com)
1. console.cloud.google.com → APIs & Services → Credentials → «OAuth client ID» → turi: Web application.
2. Authorized redirect URI: `https://ovoza.cloud/ovoza/auth/callback` (zaxira domen uchun ham: `https://davlatfarmakopeyasi.uz/ovoza/auth/callback`).
3. `ovoza.service` ga qoʻshing: `Environment=GOOGLE_CLIENT_ID=…`, `Environment=GOOGLE_CLIENT_SECRET=…`, `Environment=OVOZA_BASE_URL=https://ovoza.cloud/ovoza`, keyin `systemctl daemon-reload && systemctl restart ovoza`.
Kirish sahifasida «Google bilan kirish» tugmasi paydo boʻladi; faqat roʻyxatdagi emaillar (va bosh admin) kira oladi.

## Xavfsizlik
- Parollar scrypt bilan saqlanadi; kirish urinishlari cheklangan (15 daqiqada 8 ta); har bir forma CSRF bilan himoyalangan; sessiya 8 soat.
- Panelni faqat oʻz IP manzilingizdan ochishni nginx'da cheklash mumkin (`/ovoza/api/` ochiq qolishi shart).
- Kodlar faqat bepul beriladi. Ularni sotish Google Play toʻlov siyosatiga zid.

## Testlar
`python3 test_server.py` — kirish, CSRF, kod yaratish/faollashtirish/bekor qilish, imzo, sozlamalar.
