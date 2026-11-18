# Ovoza 10.0 — server (API + panel 2.0 + xavfsizlik) · 15.10.2026

Kod: `server/ovoza_admin/` — `app.py` (asos, middleware, login), `control.py` (faollik, murojaatlar, APK, email/Google hisob),
`security.py` (TOTP 2FA, sessiyalar, shifrlangan zaxira), `api2.py` (10.0 App API), `panel2.py` (dashboard, users, content).
Testlar: `cd server && OVOZA_HTTPS=0 python3 test_server.py` (104 ta tekshiruv, hammasi oʻtadi).

## 1. App API (ilova uchun) — yangi va kengaytirilgan endpointlar

| Endpoint | Soʻrov | Javob |
|---|---|---|
| `GET /api/config` | — | eski maydonlar (`paywall, premium, min, notice, terms, releases, content`) **+** `googleClientId` (panel → muhit `OVOZA_GOOGLE_AUDS`/`GOOGLE_CLIENT_ID` birinchisi), `features:{ocr,sources,djvu,packs,stats,news,google,placement}` (bool), `onboarding:{purposes:[{id,uz,ru,en}],modes:[{id,uz,ru,en,min,max}]}`, `minCode` (int, eng kichik versionCode), `news:[{id,at,url,title:{uz,ru,en},body:{uz,ru,en}}]` (soʻnggi 10), `newsVer`, `sourcesVer`, `packsVer` (unix soniya — oʻzgarishni aniqlash uchun), `versions:{sources,packs,news}` |
| `POST /api/profile` | `{dev, token, op:'get'|'set', profile:{name,gender:'m'|'f'|'',birthYear,lang,purposes:[],levels:{en,ru,uz},goal:{lang,level,months},mode:'pro'|'simple'|'kids'|'elder',avatar}}` | `{ok, profile, updated, email}`; token = `/api/auth/email/verify` yoki `/api/auth/google` dan (acct_of). Tokensiz/begona qurilma → **401** `{ok:false,err:'auth'}`. Qiymatlar tozalanadi (notoʻgʻri rejim → `pro`, yil 1900..hozir). Limit 60/soat/dev |
| `GET /api/sources?lang=uz` | — | `{ok, ver, sources:[{id,title,desc,url,kind:'web'|'opds',lang,icon,free}]}`; `lang` berilsa — shu til + `all`. Odatiy 6 manba: ZiyoNET (library.ziyonet.uz), Mutolaa (mutolaa.com/uz), Milliy kutubxona (natlib.uz), Gutenberg OPDS, Standard Ebooks (veb — OPDS feedi obunachilar uchun 401), Feedbooks OPDS (catalog/index.atom; alohida jamoat-mulki feedi yoʻq, `free:false`) |
| `GET /api/packs?since=<ts>&lang=` | — | `{ok, ver, packs:[{id,title,kind:'dict'|'course'|'text'|'news',ver,size,lang,n,sha,at,url:'/api/pack/<id>.json'}]}` |
| `GET /api/pack/{id}.json` | — | paket JSON (`Cache-Control: max-age=3600`, `ETag`) · 404 |
| `POST /api/convert` | multipart `file` (DjVu, `AT&TFORM` bilan boshlanadi), `dev` | `application/pdf` (ddjvu `-format=pdf -quality=80`, 180 s). Xatolar: **503** `{ok:false,err:'noconv'}` (ddjvu yoʻq), 400 `dev`/`file`/`format`, 413 `size` (>100 MB), 429 `rate` (5/soat/dev, 20/soat/IP), 504 `timeout`, 422 `convert` |
| `GET /api/ocr/{lang}.traineddata` | lang `[a-z_]{2,20}` | tessdata_fast fayli (`/var/lib/ovoza/tessdata/`, `OVOZA_TESSDATA`) · 404. `GET /api/ocr` → `{langs:[…]}` |
| `POST /api/stats` | `{dev, token?, week:{days:[{d:'YYYY-MM-DD',xp,min,words,dict,read,err:{…}}]}}` | `{ok, saved}`; qurilma `sha256(dev|secret)[:16]` bilan anonimlashtiriladi; 24/kun/dev |
| `POST /api/ping` | eski `{dev,ver,lang,ch}` **+** ixtiyoriy `mode`, `purposes:[]` | `{ok, support_unread}` — dashboarddagi «Rejimlar» taqsimoti shundan |

Java whitelist regex (AGENT_BRIEF): `/(ping|support|update|auth/[a-z/]+|profile|sources|packs|pack/[A-Za-z0-9_-]+|config|stats|convert|ocr/[a-z_]+\.traineddata)`.

## 2. Panel 2.0 (`https://ovoza.cloud/ovoza/`)
- `/` → `/dashboard`: KPI (bugun/7/30 kun faol, jami qurilma, ochiq murojaatlar, obunalar, hisoblar), serverda chizilgan SVG: 30 kunlik chiziq + versiyalar/tillar/rejimlar/kanallar barlari, soʻnggi murojaatlar va roʻyxatdan oʻtganlar, haftalik XP/daqiqa.
- `/users` (+ `?q=`): hisoblar + profil (ism, til, yosh guruhi, jins, rejim, maqsadlar, daraja, maqsad, qurilmalar, oxirgi faollik); `/users.csv` eksport. Eski «Foydalanuvchilar» (kodlar/obunalar) endi `/devices`.
- `/content`: boʻlimlar `#sources` (CRUD: `POST /content/source`, `/content/source/{id}/toggle|drop`), `#packs` (`POST /content/pack` JSON ≤20 MB, validatsiya kind/dict.entries[].en/text.items[].title; bir xil ID → ver+1; `/content/pack/{id}/view|toggle|drop`), `#news` (3 tilda, `POST /content/news`, `nid` bilan tahrir), `#app` (features bayroqlari, Google client ID, minCode, onboarding JSON — faqat bosh admin), `#legacy` (eski content jadvali).
- `/security`: TOTP sozlash (otpauth URL + base32 sir + SVG QR agar `qrcode` moduli bor — requirements.txt ga qoʻshildi), yoqish (6 raqam), 8 ta zaxira kodi (bir marta koʻrsatiladi, scrypt bilan saqlanadi), yangilash, oʻchirish (parol + kod); faol sessiyalar (yakunlash); audit soʻnggi 50.
- Kirish oqimi: parol / email kodi / Google → TOTP yoqilgan boʻlsa `/login/totp` (5 daqiqa, 10 urinish/15 daqiqa) → sessiya `sessions` jadvalida (8 soat; /security dan bekor qilinadi).
- CSS: M3 tokenlari (`--md-primary #2F6BFF`), qorongʻi mavzu `prefers-color-scheme`, mobil mos.

## 3. Xavfsizlik
- ASGI middleware (`_SecHeaders`): `Strict-Transport-Security: max-age=31536000; includeSubDomains`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, panel sahifalarida CSP `default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'…` (API javoblarida CSP yoʻq).
- DB migratsiyasi avtomatik (`ALTER TABLE` try/except): `admins.totp, totp_on, backup, totp_last`; `accounts.profile_json, profile_upd`; `pings.mode, purposes`; yangi jadvallar `sessions, sources, packs, news, stats`.
- Shifrlangan zaxira: `python -m ovoza_admin.manage backup-mail` — `ovoza.db` (sqlite backup API, izchil) + `grant_ec.pem` → tar.gz → AES-256-GCM (kalit `OVOZA_BACKUP_KEY` dan scrypt n=2^17; fayl: `OVZB1`+salt16+nonce12+shifrmatn) → SMTP ilova `ovoza-backup-YYYYMMDD-HHMM.tar.gz.enc` ga `OVOZA_SUPERADMIN`. >20 MB boʻlsa faqat db; u ham sigʻmasa `/var/backups/ovoza/` ga yoziladi va faqat xabar ketadi.
- Tiklash: `cd /opt/ovoza && OVOZA_DATA=/var/lib/ovoza venv/bin/python -m ovoza_admin.manage backup-restore <fayl> <parol>` (mavjud fayllar `.bak-<vaqt>`), soʻng `systemctl restart ovoza`. Parol `/root/ovoza-backup-key.txt` da — **parol menejeriga nusxalang**.
- TOTP yoʻqolsa: `manage.py totp-reset <email>` (serverda).

## 4. Deploy — `server/deploy/ovoza-secure.sh` → `/mnt/user-data/outputs/deploy/ovoza-secure.txt`
Yigʻish: `python3 server/deploy/make_deploy.py --secure /mnt/user-data/outputs/deploy/ovoza-secure.txt` (server kodi base64 ichida). VMmanager → Retseptlar → matnni qoʻyib ishga tushirish. Jurnal `/root/ovoza-secure.log`. Qadamlari:
1. `/opt/ovoza/ovoza_admin` ni yangilaydi (eski nusxa `/root/ovoza-secure-backup-<ts>/`), `pip install -r requirements.txt`.
2. `davlatfarmakopeyasi.uz` vhost(lar)idan `Include …ovoza-proxy.conf` qatorlarini olib tashlaydi (zaxira bilan) → `davlatfarmakopeyasi.uz/ovoza/` yopiladi.
3. `ovoza.cloud*.conf` (80 va 443 le-ssl): `Header always set` sarlavhalari, 443 da HSTS, `ProxyPass /api/convert … timeout=300`, `LimitRequestBody 110000000`; `apachectl configtest` → reload (xato boʻlsa zaxira tiklanadi).
4. `apt install djvulibre-bin`; tessdata_fast `uzb, uzb_cyrl, rus, eng` → `/var/lib/ovoza/tessdata/`.
5. `OVOZA_BACKUP_KEY` tasodifiy → `/root/ovoza-backup-key.txt` (600) va `/etc/systemd/system/ovoza.service.d/backup.conf` (+ `OVOZA_TESSDATA`); `/usr/local/sbin/ovoza-backup-mail` (service Environment= qatorlarini yuklaydi); cron `/etc/cron.d/ovoza-backup-mail` — yakshanba 04:30.
6. `systemctl daemon-reload && restart ovoza`, tekshiruv: healthz, /api/config, /api/sources, HTTPS sarlavhalari.
Birinchi zaxirani qoʻlda sinash: `/usr/local/sbin/ovoza-backup-mail` (SMTP `OVOZA_SMTP_*` ovoza.service da sozlangan boʻlishi shart).
