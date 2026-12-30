# Ovozxat — ish holati (2026-10-07, 22:40; oxirgi APK: 8.5-test5, code 97)

## Tiklash (yangi muhitda)
1. `Ovozxat-backup-2026-10-07.tar.gz` ni oching → `/home/claude/app` (git tarixi ichida).
2. Muhit: Android SDK (platforms;android-36, build-tools;36.0.0) → /home/claude/sdk; kutubxonalar Maven Central'dan:
   vosk-android 0.3.75 (aar) → /home/claude/vosk, jna 5.18.1 (aar) → /home/claude/jna,
   onnxruntime-android 1.30.0 (aar) → /home/claude/ort, jump3r 1.0.5 (jar) → /home/claude/jump3r/classes.jar.
3. UI: `python3 ext/build.py` (8.4 interfeysi asos + ext/patches.py + ext/ext*.js/css). APK: `./build_all.sh <ver> <code>`.
4. Kalit: keys/ovozxat.jks + keys/pass.txt (zaxira: Ovozxat-imzolash-kaliti.zip).

## Bajarilgan (8.5 WIP, oxirgi test APK: 8.5-test2, code 93)
- Manba kodi APK'dan tiklandi; confirm/prompt → ilova uslubidagi varaqlar; audio o'chirishda undo; qatlam (z-index) xatolari;
  orqaga zanjiri; ≥44dp tugmalar; haptika; svayp; «Vaqt» bandi; bo'sh javob izohi; sarlavha havolalari kattalashtirildi.
- Kurs: 80 birlik o'qish matnlari daraja (±0.5) va mavzu bo'yicha qayta bog'landi, takrorsiz
  (content/course_read_v85.py) — assets/course.json yangilangan (test-2 dan keyin, APK'ga hali kirmagan).

## Sinonim/antonim bazasi — TUGALLANDI (test-3)
## (tarixiy) Sinonim/antonim tozalash jarayoni
- content/vocab/clean.py → synant_clean.json (qoidalar + WordNet + embedding + qo'lda o'chirish ro'yxati manual_drop.txt).
  Talab: /root/nltk_data/corpora/wordnet (raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip),
  feat.json (tayyor, qayta hisoblash shart emas).
- A1 va A2 qo'lda ko'rib chiqildi (manual_drop.txt). B1–C2: rev_part1..6.txt (3 617 yozuv) ko'rib chiqilishi kerak;
  noto'g'ri havolalarni «so'z|nishon|s» yoki «so'z|nishon|a» qatori qilib manual_drop.txt ga qo'shish,
  so'ng clean.py → synant_clean.json → assets/synant.json.
- Keyin: UI havolalari funksional testi, yorug'/qorong'i dizayn ko'rigi, test-3 APK, yakuniy hisobot.

## Hozirgacha topilgan xatolar (hisobot uchun)
- synant: 37 raqamga antonim «first, second…»; noto'g'ri ma'no (house→firm, run→trial, hot→sexy/legal, buy→bribe);
  funksional so'zlar (or→surgery, as→a); antonimlarning 67% bir tomonlama.
- Kurs: 17 birlikda o'qish matni darajadan 1–2.5 pog'ona farq qiladi; bitta matn 6 birlikda takrorlangan; 4 birlikda matn yo'q.
- O'lik havola yo'q: 20 267 sinonim/antonim, 2 408 dars→so'z, 239 dars→grammatika, 618 lug'at izohi; barcha test javoblari to'g'ri.

## 2-davra (test-4, code 95) — bajarildi
- Lugʻat: 135 ta «stub» misol toʻliq gap + uz/ru bilan almashtirildi (content/fix_examples_v85.py).
- i18n: RU/EN rejimida 0 ta tarjima qilinmagan satr (ext/ext25.js: 80 nutq vazifasi nomi, yangi ekranlar, I18PRE shablonlari).
- Zaxira: fontScale, growth, msDone, wordHist BK_KEYS ga qoʻshildi; toʻliq tiklash sinovi oʻtdi (qa/tpersist.py).
- Katta shrift (×1.3, 360px): 18 ekranda toʻlib chiqish 0 (qa/tbig.py).
- Tezlik: soʻz oynasi indeksi fonda (ext/ext26.js) + xrBuild 2× tezlashtirildi (patches.py), natija bir xil.
- Kurs testlari: 240 ta generatsiya qilingan test toza; IELTS reading/listening savollari toza.
## Ochiq takliflar
- IELTS Writing: 31/36 topshiriqda reja yoʻq, toʻliq namuna insho yoʻq.
- Zaxirada audio MP3 yoʻq. 29 darsda ≥2 daraja qiyin soʻzlar; 23 darsda grammatika darajasi +1.
- Sinonimlarni maʼno boʻyicha guruhlash; 21 MB maʼlumotni bosqichma-bosqich yuklash.

## 3-davra (test-5, code 97) — bajarildi
- IELTS Writing: 36 namuna insho + reja; xatolar jurnali (ext27) + crash.txt + hisobot qoralamasi (mailto, foydalanuvchi oʻzi yuboradi).
- ZIP zaxira (audio bilan) — Java kodi bor, telefonda sinalmagan. Sinonimlar maʼno boʻyicha (ext28), sinonim tarjimasi manbaa maʼnosiga mos tanlanadi.
- Qisqa tab yorliqlari (ext29). ext30: muted rang WCAG AA (#626561 / qorongʻi #9AA09E), qorongʻida daraja nishonlari,
  pfTrk aria-label, toast pastki boshqaruvlar ustida chiqadi (mikrofonni yopmaydi), audio belgilarining bosish maydoni.
- Maxfiylik siyosati 8.5: content/privacy-policy.html (Claude sahifasi sifatida eʼlon qilingan), Play paketi 8.5 (AAB yoʻq).
- Testlar: qa/t3.py (a11y, kontrast, xato jurnali, insho, guruhlar RU/EN) + toʻliq regressiya; crawler 1 369 bosish, 0 xato.
## Ochiq
- 134 ta aynan takror lugʻat yozuvi (en+pos+uz bir xil; ~55 tasi bitta deck ichida) — indekslar course.json'da ishlatilgani uchun oʻchirilmadi.
- Ekspert: insholardagi faktlar, 23 dars grammatika +1, 33 dars qiyin soʻzlar. Telefon: ZIP zaxira, crash jurnali, mailto.

## 4-davra (test-6, code 98) — bajarildi
- ext31: 134 ta takror yozuv oʻquv natijasini boʻlishadi (setP oʻrami + ishga tushishda sinxronlash); qa/tdup.py.
- ext26: soʻz oynasi indeksi 1.2 s dan tayyorlanadi. ext30: sarlavha tor ekranda sigʻadi; planshetda (≥760px) matn 720px ustunda.
- content/expert_v85.py → Ovozxat_ekspert_tekshiruvi_8.5.xlsx (45 fakt gapi, 22 grammatika, 28 qiyin soʻzli dars, 507 sinonim tarjimasi, 134 takror).
- qa/t4.py: planshet/landshaft/RU+katta shrift/320px, oflayn-modelsiz holat, uzun matnlar, 200 qadam tasodifiy navigatsiya — 0 xato.

## 5-davra (test-7, code 99) — bajarildi
- Imzo: 8.4 eski kalit (SHA-256 1047…) bilan, 8.5 yangi kalit (5ac3…) bilan → ustidan oʻrnatilmaydi.
  `VARIANT=test ./build_all.sh <ver> <code>` → Ovozxat-Test-*.apk (uz.ovozxat.test, «Ovozxat Test»), yonma-yon oʻrnatiladi.
- AAB: `./build_aab.sh <ver>` (build_all.sh dan keyin). bundletool 1.18.1: github.com/google/bundletool/releases → /home/claude/dl/bundletool.jar.
- ext32: yopilgan soʻz oynasi (15 s) va Lugʻat (45 s) roʻyxatlari boʻshatiladi, qayta ochilganda chiziladi; TTS «Sozlash» (Java openTtsSettings);
  ≥1000px: soʻz oynasi ikki ustun (chapda sinonimlar yopishqoq panel). Java: WebView tashqi havolalarni tizimda ochadi.
- qa/t5.py. Regressiya 16 toʻplam — 0 xato.

## 6-davra (test-8, code 100) — onlayn/oflayn ovozli oʻqish
- EdgeTts.java (Edge «Read aloud» WebSocket, uz-UZ Madina/Sardor, ru-RU Svetlana/Dmitry, en-US Ava/Andrew, 24 kHz 96 kbps MP3),
  OnlineTts.java (boʻlaklab ijro, oldindan yuklash, 1-boʻlak olinmasa → oflayn), TtsText.java (normalizatsiya: belgilar, oʻnli kasr «butun»,
  sanalar, ЎРҚ/ПФ/ПҚ/ВМҚ, oʻzbek kirill→lotin; boʻlaklash), DocAudio.synthOnline. Sozlama: SharedPreferences "tts" mode=online|offline, voice=f|m.
- UI ext33 (Sozlamalar → Ovozli oʻqish). Maxfiylik siyosati 4a-band. Namunalar: Ovozxat-TTS-dvijoklari\Namunalar (PC).
- Oflayn MMS «sozlangan» varianti (noise 0.4, noise_w 0.6, length 1.08) faqat namuna sifatida; ilovaga kiritilmagan.

## 7-davra (test-9, code 101) — lex.uz oʻzbekcha dvijogi
- Foydalanuvchi (2026-10-09): lex.uz dvijogidan foydalanishga ruxsat olinganini bildirdi → LexTts.java: POST https://lex.uz/getaudio.ashx {"text"} → MP3 24 kHz,
  lex.uz lx_splitText boʻlaklash qoidalari aynan (presets 50/100, 70/150, 70/200, 70/300), 500 xatoda: tinish belgisisiz → ikkiga boʻlib.
  Oʻzbekcha onlayn = lex.uz (odatiy), sozlamada Microsoft (Madina/Sardor); lex boʻlagi olinmasa → shu boʻlak Microsoft; ikkalasi ham boʻlmasa → oflayn.
- oyqiz.airi.uz (lex.uz ruscha/inglizcha): sertifikat zanjiri toʻliq emas (YE1 oraliq sertifikati yoʻq) va tts-ru/tts-en «Error generating audio» qaytaradi → ishlatilmadi.

## 8-davra (test-10, code 102) — lex.uz ovozi internetsiz
- TtsCache.java: files/ttscache, kalit SHA-1("lex\n"+boʻlak) yoki "ms|ovoz|tezlik"; 200 MB, eskilari oʻchadi. Onlayn oʻqilgan har bir boʻlak saqlanadi.
- Internetsiz: matnning barcha boʻlaklari keshda boʻlsa — lex.uz ovozi bilan (OnlineTts netOk=false), aks holda oflayn MMS.
- Bridge: ttsCacheInfo/ttsCacheClear/ttsPrefetch(text,lang) → App.onTtsPrefetch. UI: Sozlamalar → Ovozli oʻqish → «Daftardagi matnni internetsiz oʻqishga saqlash», «Ovoz keshi».
- Toʻliq oflayn lex.uz dvijogi uchun model fayllari (lex.uz/AIRI) kerak — serverdan olinmaydi.

## 9-davra (test-11, code 103) — oʻz oflayn modelimiz «Ovozxat UZ v1»
- Maʼlumot: lex.uz ovozida 11 630 gap ≈ 12,5 soat (/home/claude/ttstrain/data; record_lex.py; matnlar: 40 ta lex.uz hujjati + deck xu gaplari, kirill).
- Oʻqitish: /home/claude/ttstrain/train.py (finetune-hf-vits modeli, diskriminatorsiz; 1-bosqich dekoder muzlatilgan ~2 500 qadam, 2-bosqich toʻliq 1 750 qadam, CPU).
  Yakuniy: ckpt6/step1500 → export_onnx.py (NS=0.4 NSW=0.5 SR=0.9) → to_fp16w.py → assets/uzlex.onnx (57,8 MB, SHA-256 a5f3266e…).
- Baholash (32 gap, Vosk small-uz WER; eval_onnx.py): MMS 7–11%, lex.uz asl 17%, Ovozxat UZ v1 ~22%; lex.uz ga mel-masofa 0,154 → 0,042.
- Ilova: UzTts — bundled uzlex.onnx (birinchi ishlatilganda files/models ga koʻchiriladi); sozlama uzOffline=lex|mms; APK 82 MB.

## 10-davra (8.6) — Kutubxona, oʻqish rejimi, oflayn ovoz v2
- Navigatsiya: «Oʻquv markazi» → «Bosh menyu» (patches.py: TABS, ROOTS, navTo, I18D, WL); 2-tab «Kutubxona» (kt). ext29: 6 tab → <480px qisqa nomlar (Menyu, Daftar).
- Library.java: SAF (OPEN_DOCUMENT koʻp tanlov, OPEN_DOCUMENT_TREE + persistable), papka skaneri (20 000 fayl), parserlar → JSON {title,author,lang,cover,chapters[{t,h}]}
  (EPUB nav/ncx, FB2/FB2.ZIP binary rasmlar, DOCX sarlavha/qalin/jadval, ODT, RTF \ansicpg/\u, DOC, MOBI PalmDOC (DRM/HUFF yoʻq), HTML, MD, TXT, CBZ), kesh files/bookcache (v=3, srcSize).
  PDF: JS pdf.js PDFDataRangeTransport + N.libRange(uri,s,e) base64 (katta fayllar boʻlaklab). Rasmlar: N.libRes → data URL (kesh). Muqovalar files/covers/<id>.txt.
  OPDS: N.libHttp / N.libDownload → files/books. VIEW/SEND intent: persistable boʻlmasa importCopy → files/books.
- ext34.js/css: kutubxona (Kutubxona/Papkalar/Yaqinda/Saralangan+teglar/Xatchoʻplar/Tarmoq/Sozlamalar), oʻquvchi #kr (id prefiksi kr — eski «rd» oʻqish moduli bilan toʻqnashmaslik uchun;
  gap span klassi .snt — .sn band). Gap boʻlish splitSent + wrapSents; N.readStart(json,lang,from) → App.onRead('idx'|'done'|'error'|'engine'|'note').
  Belgilash/zametka/xatchoʻp: LS lbNotes; holat LS lbState (recent,fav,tags,prog); sozlama lbSet; kitoblar roʻyxati N.save('lib_books.json'). BK_KEYS ga lb* qoʻshilgan.
- ReadAloud.java: onlayn (OnlineTts, keyingi 2 gap oldindan keshga) → oflayn uz (UzTts.play roʻyxat, AudioTrack boshi boʻyicha gap indeksi) → tizim TTS (QUEUE_ADD oynasi 12, utteranceId rd:gen:i).
- UzNorm.java: oflayn oʻzbek ovoz normalizatori (raqam/tartib/kasr «ўндан»/sana/vaqt/telefon/birliklar/rim/qisqartmalar/harflab oʻqish/lotin→kirill); PUNCT=true — vergul va h.k. «–» pauza belgisi.
  UzTts: sintez↔ijro quvuri (navbat 3), ORT ALL_OPT + optimized model kesh, warmUp (N.uzWarm).
- QA: qa/tlib.py (+ mock_lib.js, qa/books — Java parser natijalari oldindan *.json) — 55+ tekshiruv, RU/EN tarjima.
- Oflayn ovoz v2 (ttstrain): distill/ (precompute.py → shards; train_student.py: 256-kanal HiFi-GAN, oʻqituvchidan pruning bilan boshlanadi; cmp_dec.py),
  gen_num.py → data/sentences_num.jsonl (1 580 raqamli gap, lex.uz da yozildi, done_num.tsv), train_b.py (pauza belgilari, dekoder+posterior muzlatilgan, HOLD toʻplami),
  pipeline_v2.sh → export/v2_s*.onnx; eval2.py (Java UzNorm bilan bir xil quvur: WER, RTF).

### 8.6-test2 (2026-10-11)
- assets/uz_dec_hq.onnx = 24 kHz GAN dekoder (ttstrain/d24, 4000 qadam; metadata sample_rate=24000). DNSMOS P808 3.29, mel24 masofa lex.uz ga 4.51 (16 kHz: 7.06). WER 20.3 (16k: 19.3), RTF 0.25.
- uz_dec_fast.onnx olib tashlandi (xirillash manbai). Tezlik — text grafidagi `speed` kirishi orqali (sifat pasaymaydi).
- Ochiq: prosodiya («robot» ohang), duration-modelni lex.uz ga moslash.

### 8.6-test3 (2026-10-11)
- Ohang: uz_text.onnx = ckpt7/step1500, NS=0.85, NSW=1.0 (F0 std 2.34→2.50 yarim ton, WER oʻzgarmadi). ckpt9 (davomiy mel-oʻqitish) ohangni tekislashtirdi — rad etildi. PSOLA F0 kengaytirish — artefakt, rad etildi.
- UzTts.trim: har boʻlak boshi/oxiridagi ~150 ms model jimligi kesiladi (gaplar orasi 560→380 ms). Python port: pc/ovozxat_uz_tts.trim.
- Talaffuz lugʻati: UzNorm.setUser (prefs "uzLex"), bridge uzLexGet/uzLexSet/uzNormPreview; UI ext35 (oflayn ovoz oynasi → «Talaffuz lugʻati»); zaxira kaliti uzLex. PC: lugat.txt.
- Audiokitob: ext34 audioBook() — har bob alohida MP3 (auSynth navbati), toʻxtatib davom ettirish (ST.ab), 1,2× tabiiy tezlik (DocAudio.synthUz rate).
- Sinxron fayl: bridge syncPick/syncWrite/syncRead/syncName/syncOff (RC_SYNC 7324, persistable URI); UI ext35 Sozlamalar → «Sinxronlash».
- Testlar: qa/tnew.py (audiokitob, lugʻat, sinxron), qa/jvm/tnorm.sh (UzNorm Java ↔ uznorm.py, 405 qator).
- Koʻr tinglash sahifasi: https://claude.ai/artifact/JLSBgfgw1PLiDyxPpiU2GR (db: ratings/<sid>_<A|B|C>); generator ttstrain/evalpage.

### 8.7-test1 (2026-10-11)
- Tuzatishlar: Bpe.word birlashtirish sikli (Index N out of bounds → tarjima ishlamas edi); diktovka onError: 6/7/5/8/1/2/4 — toʻxtamaydi, asta kutish, aniqlagichni qayta yaratish, pauzada yarim matn saqlanadi (flushPartial); uzun jimlik ekstralari.
- Lugʻat: 24 boʻlim / 252 mavzu (tools/topics/taxonomy.py; 15 697 soʻz LLM bilan qayta tasniflangan → deck_*.json "t"); ext36 — ikonkali mavzu tanlash oynasi (#ftp, #stTopic), tpName ikonka bilan.
- Qaydlar (ext37 + ext37.css): «Audiolar» tabi → «Qaydlar» (qd). Papkalar daraxti, saralangan, korzina, kitob qaydlari; muharrir #qe: contenteditable + qoʻlyozma (vektor, kenglik 1000), 5 qalam turi, marker, oʻchirgich, undo/redo; qoʻshish: PDF (pdf.js sahifalar), rasm/kamera/skan (N.qPick, AudioProvider cam_*.jpg), audio fayl, diktovka, stiker, jadval, kitob; AI: xulosa (ekstraktiv), avto-format, imlo, tarjima (tr), kalit soʻzlar, ovozli oʻqish. Saqlash: store/qd_index.json, qd_n_<id>.json.
- Kutubxona: barcha formatlarga birinchi sahifa albomi (textCover), nomlar yirikroq (ext38.css).
- Oʻquvchi (ext39): qalam/marker/oʻchirgich qatlami (ink_<bookId>.json), tanlash paneli → «Qaydga».
- Rangli ikonkalar: tabbar va asosiy tugmalar (ext38.css).
- Testlar: qa/ttopic.py, tqd.py, tink.py; tback.py Qaydlar → Audiolar yoʻliga moslandi.

### 8.7-test2 (2026-10-11)
- Claude AI (ext40): MainActivity aiKeySet/aiKeyInfo/aiModel/aiAsk → api.anthropic.com/v1/messages (kalit prefs "ai"). Qaydlar AI: xulosa, savol, tahrir (3 uslub), tarjima, vazifalar, OCR (rasm/PDF sahifa). Oʻquvchi ✨: bob/sahifa xulosasi (kalitsiz — ekstraktiv), savol, tarjima, skanerlangan PDF OCR; 📒 kitob qaydlari (belgilash/zametka/xatchoʻp → bitta qayd, TXT eksport). Belgilangan soʻz chipi: Lugʻatga (window.__libEdit), Tarjima, Izoh. Diktovka audiosi (onAuSaved 'dict') qaydga .qvn sifatida, bosilsa apOpen (sinxron transkripsiya).
- Skaner va PDF (ext41): burchaklarni avto-topish (Otsu + eng katta yorugʻ hudud), 4 burchakni surish, perspektiva (gomografiya), filtrlar (asl/kulrang/hujjat), koʻp sahifa; makePdf (JPEG DCTDecode); N.saveB64 (RC_SAVEB 7326). Qayd → PDF: assets/js/html2canvas.min.js (MIT) + fixColors (color-mix → rgba).
- Maxfiylik siyosati 4b-band (Qaydlar va Claude AI) — artifact 5K2SGAjxKUXn63kLv2FdZK v6.
- Test: qa/t41.py (AI mock, chip, ovozli qayd, skaner burchaklari, PDF pypdf bilan), tink.py kengaytirildi.

### 8.7-test3 (2026-10-11)
- Claude API UI yashirildi (keyinroq): ext40 ON() = localStorage aiOn==='1'. Kod saqlanadi.
- ext42: zaxira/sinxronga Qaydlar (qd_index, qd_n_*, ink_*) — bkData/bkApply oʻrami; kunlik ichki nusxalar 1,5 MB dan oshsa qaydlarsiz (window.__bkFull faqat eksport/sinxronda). Shablonlar (6), qayd eslatmalari (Reminder.noteSet/noteResched, bildirishnoma → screen "note:<id>"), farmakopeya rejimi (talaffuz toʻplami, offlayn matn tekshiruvi + xavfsiz avto-tuzatish).
- Diagnostika: «Claude uchun nusxalash». setInterval ilgaklari MutationObserver ga almashtirildi.
- Telefon sinov varagʻi: https://claude.ai/artifact/CArpkCk3UMXw3g3AUqxo8t (db results/<ver>_<step>).

## 8.7-test4 (code 110) — sha256 d0c893f2…b8f
- Imzo kaliti: dist/keybk/Ovozxat-imzo-kaliti.7z (AES-256, parol foydalanuvchida) → PC: Ovozxat-APK\Kalit-zaxira\
- Qaydlar media: qdm_<xesh>.txt alohida fayllar (mOut/mIn), bir martalik migrate(), mGc tozalash; N.save(k,'') faylni oʻchiradi
- Qulf: ext43 (PBKDF2 150k + AES-GCM, DB.lock={salt,chk}), Sec.java (Keystore + BiometricPrompt, API 29+), USE_BIOMETRIC
- Sinxron: ext42 qdMerge — har qayd boʻyicha, DB.gone tombstone
- ext44: umumiy qidiruv (#gs, App.onOpen('search')), «Nima yangi?» (NEWS, newsSeen)
- ext22: onBodyChange — yagona body kuzatuvchisi; ext30 subtree kuzatuvchisi olib tashlandi
- Atamalar: zametka → qayd; a11y: kontrast/tegish maydoni (qa/ta11y.py: 0/0/0)
- CI: .github/workflows/qa.yml, qa/run_all.sh (repo hali yaratilmagan)
- Yangi testlar: tmedia, tlock, tsync, tgs, ta11y

## 8.8 (code 112, AAB) / 8.8-test1 (code 111) — Ovoza
- Paket uz.ovoza (test uz.ovoza.test), nom «Ovoza», ikonka res/drawable/ic_fg.xml (+monochrome); Java paketi uz.ovozxat oʻzgarmagan
- Play Billing 8.3.0: libs/play/*.aar|jar (gradle bilan yigʻilgan, /home/claude/deps), build_all.sh AAR resurs/R/klasslarni qoʻshadi; manifestga qoʻlda birlashtirilgan
- Pro.java: obuna ovoza_premium (monthly/quarterly/yearly), acknowledge, restore, bepul kod (ECDSA P-256, keys/grant_ec.pem), /api/config; API = https://davlatfarmakopeyasi.uz/ovoza/api
- ext45: Premium oynasi va darvozalar (audiobook, docaudio, scan, pdf, lock) — panel /config bilan boshqariladi
- server/: FastAPI panel + API, deploy/install.sh, test_server.py; docs/PLAY_TAYYORGARLIK.md
- Onlayn TTS odatiy holatda oʻchiq (OnlineTts mode default offline)

## 8.9 (code 115 AAB) / 8.9-test1 (114)
- Lugʻat: tools/registry/merge.py — 988 dublikat (dup → asosiy yozuv, progress koʻchadi), 697 yangi soʻz (out*.jsonl agentlar), xref.json (sin/ant/alias); UI: SIN/ANT havolalari, alias qidiruv, lvPos raqamlash
- Obuna talabi odatiy oʻchiq (CFG.paywall); panelda bosh admin yoqadi; docs/OBUNA_TAKLIF.md
- Panel: bosh admin texnopharm@gmail.com (OVOZA_SUPERADMIN), Google OAuth, /admins, sozlamalar faqat bosh admin
- Oʻquvchi: ext39 kanvas oyna kattaligida (uzun PDF qotishi), matnli izoh (tx), PDF render xatosida matn rejimi, ochilish watchdog 45 s; shareUri (faylni yuborish)
- Hujjatdan audio: stopKeep (qisman saqlash), 15 000 gap
- Profil 2.0: ext46

## 10.0 (15.10.2026) — test1 code 121 (APK sha dff9617b…), AAB code 122 (sha 343a1f76…)
Reja: docs/REJA_10.md; agent kelishuvi: docs/AGENT_BRIEF.md; server: docs/SERVER_10.md; build: docs/BUILD_10.md; litsenziya: docs/LITSENZIYA.md.
- Server: TOTP 2FA (security.py), sarlavhalar middleware, shifrlangan zaxira (manage.py backup-mail/backup-restore), api2.py (/api/profile, sources, packs, pack, convert, ocr, stats, models.json, config kengaytmasi), panel2.py (/dashboard, /users, /content), /security. Deploy: server/deploy/ovoza-secure.sh → make_deploy.py --secure → ovoza-secure.txt (DF vhostdan /ovoza/ olib tashlanadi).
- Java: Pro.APIS faqat ovoza.cloud; R8 (proguard/ovoza.pro, mapping outputs da); arm64-v8a + armeabi-v7a; WebViewAssetLoader (https://appassets.androidplatform.net) + CSP + localStorage migratsiyasi (file:// → https origin, birinchi ishga tushishda); Models.java (SHA-256); Ocr.java (Tesseract4Android 4.8.0 (16 KB sahifa tekislangan, 10.11.2026)); WebScreen.java (ilova ichidagi brauzer); GoogleAuth.java (Credential Manager); Convert.java (DjVu→PDF); libs/{ocr,cred,webkit}; backup: pro.xml/ai.xml chiqarilgan.
- UI: ext50 (onboarding, roʻyxat, daraja testi ru/uz — assets/leveltest_*.json, individual dastur #iplan, «?» maslahatlar, Qoʻllanma; under13 himoyasi), ext51 (soʻz kartasi #wcard, soʻz daftari wnb, OCR, Oʻzbek manbalari, DjVu, boʻsh ekranlar, aria-label, EPUB qaydlari HTML), ext52 (haftalik statistika, kontent paketlari), ext53 (rejimlar pro/simple/kids/elder, bosh ekran «Davom ettirish» + «Yana»), ext54 (M3 dizayn, 4 rang preseti, ripple), ext55 (zaxiraga ocr_/pack_ fayllari). ext34: opdsOpen, pageText OCR zaxirasi. ext49: __o49 kengaytmasi.
- QA: qa/run_all.sh — 24 toʻplam (yangi: tonb trd tstat tm3 tbig). Parallel ishga tushirish tavsiya (10 daq dan oshadi).
- Ochiq: telefonda sinov (ayniqsa 9.0 → 10.0 yangilashda localStorage migratsiyasi!), Google OAuth Android client (SHA-256 5ac31e7c…b9c1), serverda ovoza-secure retseptini ishga tushirish, AAB ni kompyuterga yetkazish (OneDrive orqali sekin — 10 MB boʻlaklar), Play Asset Delivery (hajm 158 MB universal / ~100 MB AAB).

## 10.0-test2…test4 (15.10.2026, telefonda sinov — Galaxy S25 Ultra, Android 16)
- Diagnostika: PC `Ovozxat-APK\Ovoza\adb\` — platform-tools, `5-koprik.bat` (faqat adb + `cdp` — WebView DevTools Runtime.evaluate; buyruqlar kom2\*.cmd → *.out). Bulutdan: device_bash `$HOME/run.sh NAME 'cmd'…`.
- test2: WebViewAssetLoader domeni `appassets.androidplatform.net` (avval xato `androidapp.net` → oq «Не удалось открыть» sahifa); migratsiya faqat haqiqiy origin'da; OvozaJS konsol jurnali.
- test3: lugʻat roʻyxatida soʻz nomi bosilsa soʻz kartasi (ext55); kutubxona: Android auto-backup roʻyxatni tiklaydi, lekin SAF ruxsati/files/books qaytmaydi → ogohlantirish + «papkaga ruxsat berish» + precheck (ext34 openBook → __o55.precheck, removeBook); Google xatolari tushunarli.
- test4: ext54 `#wcard` qoidasi ext51 toʻliq ekran oʻramini oq qilib qoʻyardi (karta yopilgach ham butun ilova oq) — ext55.css; boʻsh ovozli qayd muqovasi; OCR (rus) telefonda ishladi; onboarding ishladi.
- Ochiq: Google kirish (OAuth client + server ovoza-secure), back: oʻquvchida birinchi «orqaga» faqat imm rejimdan chiqaradi.

### 15.10 kech — test5…test7 (telefonda sinaldi)
- test5: oʻzbek kirill soʻz kartasi (UZ aniqlash, lotinga oʻgirish, MT yuklash tugmasi) — telefonda tasdiqlandi («ишларини → ishlar»).
- test6: koʻmakchi/bogʻlovchilar lugʻati (UZF: boʻyicha, uchun, bilan…), OCR banneri faqat skaner kitoblarda.
- test7: yakka soʻz tarjimasi pivot orqali (uz→ru→en; NLLB «Commission of the Republic of Kazakhstan» gallyutsinatsiyasi), lugʻat qidiruvida kirill→lotin, «Orqaga» toʻliq ekranda ham kitobdan chiqadi.
- test8 uchun (kodda, hali yigʻilmagan): qisqa (≤20 bet) aralash hujjatlarda 2-betdan OCR taklifi.
- PC ga yuborish: device_commit_files `stagedPath=/mnt/user-data/outputs/tN/apk.NN` (SendUserFile shart emas), 3 tadan.
- Server: /api/auth/google hali eski (auds boʻsh → "bad"), `googleClientId` boʻsh — yangilangan ovoza-secure.txt qayta ishga tushirilishi kerak.

### 16.10 tun — test8…test10 (chuqur tahlil)
- Kutubxona: banner «×» (LS ktFixHide = son|papkalar), banner choʻzilmaydi; muqova `nocv` endi vaqt belgisi (3 kun) + qayta skanerda tozalanadi → docx/pdf 1-beti koʻrinadi; ☆ fonsiz.
- ext56: «🔎 Hujjatda», «🔤 Lotin yozuvida» (LS lat_<id>), «📚 Kitob lugʻati» (#kvoc); tip «Orqaga» varaqlardan keyin.
- PDF: birinchi ochilish 7 s → 0.3 s (pdf.js umumiy workerPort, ilova ochilgach 4 s da isitiladi; metadata/til/muqova fonda); til 8 betgacha (≥1200 belgi) aniqlanadi (`langN`); satr oraligʻiga bosish → eng yaqin soʻz.
- Qaydlar: prev matnida sarlavha/matn yopishmaydi (bir martalik `prevFix10`).
- Java (agent auditi): kesh atomik yozish, EPUB/CBZ rasm oqim bilan, Models null/https/xesh, convIo alohida, Convert chunked + noyob nom, WebScreen yopilganda destroy + onPause/onResume, file:// ichki maʼlumotlarga taqiq, fetch disconnect, OCR iterator finally.
- Koʻprik: 5-koprik.ps1 cdp endi `appassets` sahifasini tanlaydi (qayta ishga tushirilganda).

### 17.10 — test12: fonda ijro va tabiiy ovoz
- PlaybackService.java (foreground service, type mediaPlayback): bildirishnoma (Pauza/Davom/Toʻxtatish), MediaSession (bloklangan ekran, quloqchin/Bluetooth: play/pause/next/prev), PARTIAL_WAKE_LOCK (4 soat) + WifiLock, audio fokus (qoʻngʻiroqda pauza → keyin davom), ACTION_AUDIO_BECOMING_NOISY (quloqchin uzilsa pauza), onTaskRemoved → toʻxtaydi.
  Xizmat bir marta ishga tushadi: ReadAloud done → end(45 s) (keyingi bob begin() bilan bekor qiladi; fondan FGS qayta ishga tushirish taqiqlangani uchun). readStop → paused (10 daqiqa), playEnd (oʻquvchi yopildi) → darhol.
  Manifest: FOREGROUND_SERVICE, FOREGROUND_SERVICE_MEDIA_PLAYBACK, WAKE_LOCK; <service foregroundServiceType="mediaPlayback">.
- MainActivity.onPause: ijro boʻlsa TextToSpeech toʻxtatilmaydi. Ctl → AudioLib (src=au) yoki JS App.onMedia (src=read). Bridge: playMeta(title,sub), auTitle, playEnd.
- ext34: showCh/showPdfMode da document.hidden boʻlsa rAF oʻrniga setTimeout (fonda bob almashganda ovoz toʻxtab qolardi). ext57: App.onMedia.
- Ovoz: OnlineTts.mode odatiy "offline" edi → "online" (lex.uz); bir martalik migrate10. Oflayn v2 faqat internet yoʻq paytda.
  DNSMOS P808 (10 gap): lex.uz 3.85, MS Madina 3.88, MMS 3.98, bizning v2 (24k) 3.35, v2+dec16hq 3.47, v2+mmsbase 3.24 — oflayn model tabiiylikda orqada (diskriminatorli toʻliq GAN oʻqitish kerak, CPU da ~5.4 s/qadam).
- qa/t56.py: fonda bob almashishi, onMedia pauza/davom/keyingi.

### 17.10 — test13: uyqu taymeri, bobni oldindan yuklash, GPU oʻqitish infratuzilmasi
- Uyqu taymeri: PlaybackService.sleepIn (Java Handler, fonda aniq; bildirishnomada ⏲ HH:mm), bridge sleepTimer/sleepLeft; ext57: Aa varagʻida «⏲ Uyqu taymeri» (15/30/45/60, «Bob oxirida» — JS App.onRead oʻrami 400 ms da: ext34 60 ms, ext51 200 ms da oʻraydi).
- Oldindan yuklash: ext34 pfNext → N.ttsPrefetchBg(joriy bob qolgani + keyingi bob/bet, ≤600 gap) → ReadAloud.prefetchAll (BG executor, bgGen bilan bekor qilinadi). splitSent [boshi,oxiri] juftlik qaytaradi!
- Server: /api/train/f/{name} (PUT/GET), /api/train/ls — $OVOZA_DATA/train.token bilan; retsept ovoza-secure.txt tokenni yozadi va server CPU/RAM/diskni chiqaradi.
- GPU oʻqitish: ttstrain/gpu/train_gpu.py (Colab T4, bs16, lr×0.9885/1000 qadam, har 2000 da DNSMOS P808 → serverga progress.jsonl, g_last/g_best, d_last (boʻlakli), state.json; uzilsa davom). Daftar: Google Drive «Ovoza_ovoz_GPU.ipynb» (https://colab.research.google.com/drive/1_X2tQXrpVe8G6odrYhSdmoVvvAxdJ0K3). Yuklagich: ttstrain/gpu/upload.sh (server tayyor boʻlishini kutadi). CPU parallel: d24/run_long.sh → d24/ck4.

### 17.10 (kech) — test14 tayyorlanmoqda: «Davom ettirish», yumshoq uyqu taymeri, xato hisobotini serverga yuborish; server barqarorligi
- ext34: kutubxona boshida «Davom ettirish» kartasi (oxirgi kitob, foiz, bir bosishda ochiladi; qidiruvda yashirinadi; SET.cont=0 bilan oʻchadi).
- PlaybackService: uyqu taymeri tugashidan 10 s oldin STREAM_MUSIC asta pasayadi, pauzadan 1,5 s keyin asl balandlik tiklanadi; fade paytida qoʻlda pauza → taymer bekor, balandlik tiklanadi.
- ext58 (yangi): Diagnostika → «Dasturchiga yuborish» (/support, cat=bug, diag.report = ext27 reportText); kutilmagan yopilishdan keyin bir marta taklif (crSeen/crSent). Yuborish faqat foydalanuvchi bosganda.
- ext27: window.__o27={reportText,crashTxt}.
- server: GET /api/train/tickets (train.token) — xato hisobotlarini dasturchi oʻqiydi. test_server.py: 0 FAIL.
- deploy/ovoza-improve.sh: ffmpeg hisoboti (/root/ffmpeg-report.txt), ffmpeg yumshatgichi (/usr/local/bin/ffmpeg: nice+ionice+oom_score_adj 900), 2 GB swap, ovoza/apache2/DB uchun OOMScoreAdjust=-500, kechki zaxira /var/backups/ovoza/daily (7 kun), monitoring /usr/local/bin/ovoza-watch (cron 10 daq, email OVOZA_SMTP_* bilan, soatiga 1 marta), fail2ban sshd, tickets API.
- deploy/yangila.bat: `yangila.bat ovoza-improve.sh` — scp + ssh bitta qadamda.
- qa/t58.py (run_all.sh ga qoʻshildi).
- Telefon (17.10 17:46, test14): «Davom ettirish» kartasi koʻrindi; ekran bloklanganda onlayn ovoz davom etdi (PLAYING); uyqu taymeri 1 daq: fade 3→1, PAUSED, balandlik 3 ga tiklandi. ffmpeg OOM manbai: uniq-bot.service (video render, ~3 GB) → ovoza-improve2.sh MemoryHigh 1800M/MemoryMax 2600M. kalit.bat + ssh-faqat-kalit.sh tayyor.
- Ovoz oʻqitish: GPU yoʻq (Colab natija bermadi, RunPod rad etildi) → bulut konteynerida CPU: ttstrain/cpu_loop.sh → cpu_train.py (= gpu/train_gpu.py), --bs 4 --eval 1000; holat ovoza.cloud /api/train (status.json, progress.jsonl, state.json, g_last/g_best). Konteyner qayta ishga tushsa: `cd ttstrain && setsid nohup ./cpu_loop.sh &` — serverdagi holatdan davom etadi.
- 17.10 18:40: Colab bug topildi — `onnxruntime` yoʻq edi (DNSMOS). train_gpu.py endi oʻzi oʻrnatadi. Colab T4: 2,11 s/qadam (bs16). Navbat (lease.json): gpu ishlasa server-trener (ovoza-train.service, deploy/ovoza-train-srv.sh: --role server --lean --threads 1 --bs 2, MemoryMax 2900M) kutadi va srv_wait.json yozadi; gpu 20 daq yangilamasa — server davom etadi. deploy/tekshir.bat — server holati (faqat oʻqish).
- 10.1 (code 138) AAB: Ovoza-10.1.aab sha a6878ea6… (test14 funksiyalari) — PC Ovoza\ papkasida. Play'ga yuklash Akmal tomonidan.

### 18.10 (00:40) — 10.1-test15-lite (code 139): oflayn ovoz serverdan yuklanadi
- APK 62 MB (test14: 120 MB). LITE=1 — uz_text/uz_dec_hq assets'da yoʻq; `Native.uzDownload()` → ovoza.cloud/ovoza/api/model/{uz_text,uz_dec_hq}.onnx (SHA-256 tekshiriladi, .imp belgisi), progress App.onDl('uzv2'), natija App.onUzDl. Telefonda sinaldi: 56 MB yuklandi, uzTtsBundled=true.
- Server (6-server-koprik — SSH kalit bilan, deploy\skom\*.sh → *.out): bosh sahifa / (3 til, skrinshotlar, OG, hreflang, JSON-LD), robots.txt, sitemap.xml, /api/model/*, GSC tasdiqlandi (google4ec424239d20d84d.html), sitemap yuborildi (3 sahifa).
- ovoza-train.service ishlayapti (Colab GPU limiti tugadi 23:51); server CPU AVX'siz → mkldnn oʻchirildi.
- GitHub: Pharmexpert/ovoza (private) yaratildi; push uchun Claude GitHub ilovasiga ruxsat kerak.
- Play Console: ilova hali yaratilmagan; shaxsiy hisob — production'dan oldin 12 tester × 14 kun yopiq test majburiy. store/data-safety-uz.md tayyor.

### 23.10.2026 — 10.2.0 (code 146): «Yangi ovoz (sinov)», diktor qabul qilish, MOS
- Ilova: UzTts offlineModel = lex | mms | **base** (Ovoza oʻz bazaviy modeli, MMS siz; bitta ONNX input_ids/attention_mask → waveform 16 kHz, soʻzlovchi 0 qotirilgan).
  Fayl files/models/uzbase.onnx; Models «uz_base» (url ovoza.cloud/ovoza/api/model/uz_base1.onnx, sha 7e1f019a…, 61 328 067 B); bridge uzBaseReady/uzBaseInfo/uzBaseDownload/uzBaseDelete, App.onUzBase; ext33 ovoz varagʻida «Yangi ovoz (sinov)».
  Standart ovoz oʻzgarmadi (lex). uzEngine() → "base" (tijorat ruxsatli).
- Model: ttstrain/base (train_base.py, prep_base.py, b_run.py, export_base.py): 32 000-qadam holati serverda (b_last.pt.*, b_state.json); CER 25,6 %, UTMOS 2,69 (lex.uz ushlab qolingan 20 gap). Colab runtime oʻchirilgan; davom ettirish: Colab «Ovoza_prosodiya_GPU» 3-katak (b_run.py) — holatdan davom etadi.
  Yangi versiya chiqarish: export_base.py → to_fp16w.py → /api/train/f/uz_base<N>.onnx → api2 MODELS_DEFAULT["uz_base"] (yoki panel models JSON) — ilova models.json orqali yangilaydi.
- Server: diktor.py (@Ovoza1_bot: /diktor, /partiya, /holat, audio → /opt/ovoza/qc/qc_partiya.py), mos.py (/baho, /baho_start, /baho_natija; s1 faol, 12 testerga taklif 23.10 06:3x).
  **104-uzbase.sh** (api2: uz_base*.onnx ni berish + models.json) — PC koʻprigi orqali hali oʻrnatilmagan boʻlsa, oʻrnatish kerak, aks holda ilovada yuklab olish 404.
- Build: LITE=1 bash build_all.sh 10.2.0 146 && LITE=1 bash build_aab.sh 10.2.0 146 → Ovoza-10.2.0.aab (47,5 MB), Ovoza-10.2.0-lite.apk.

### 23.10.2026 — 10.2.1 (code 147): diktovka sifati, parallel yuklash, «Xatoni belgilash», Vitals
- ext68: oʻzbekcha diktovka natijasi — raqamlar raqam bilan (ITN: yil/sana «2026-yil 19-dekabr», foiz, kasr «0,25», birliklar mg/ml, °C, «5 ta», ≥10 000 guruhlab), grammatik tinish (lekin/chunki/yaʼni oldidan vergul, kirish soʻzlari, -mi/soʻroq soʻzi → «?»), atoqli otlar, ovozli buyruqlar (vergul, nuqta, soʻroq belgisi, yangi qator). Sozlama LS 'itn'. Test: qa/t68_itn.js (20/20), qa/t68.py.
  fmt() oʻrami (asosiy diktovka) + ext37 qayd muharriri diktovkasi. ext60 tasodifan ustidan yozilgan edi — assets/index.html dan aynan tiklandi.
- MainActivity: netIo = 3 oqimli pool, dlKey ThreadLocal (parallel yuklash, foizlar aralashmaydi); fetch() Range bilan davom etadi.
- ext69 «Xatoni belgilash»: asl tanilgan + tuzatilgan matn (ovozsiz) rozilik bilan → /api/stt_fix; serverda stt_fix jadvali, /api/train/stt_fix (train.token). Maxfiylik siyosati 3a-band (uz/ru/en). Play Data safety yangilanishi kerak.
- vitals.py: haftalik (dushanba 09:00) Android Vitals hisoboti Telegramga, «/vitals». Hozir 403: GCP loyiha 498232726322 da Play Developer Reporting API yoqilmagan.
- Server deploy: 104-uzbase.sh, 105-fix.sh — oʻrnatildi.
- Vitals: API yoqildi (23.10), hisobot ishlaydi (crash/ANR 0 %).

### 23.10.2026 — 10.2.2 (code 148): kam ishonchli soʻz belgisi, «Aniqlashtirish» (server bayrogʻi bilan oʻchiq)
- ext70: kam ishonchli soʻzlar qatori (#uncBar, Vosk setWords). ext71: «Aniqlashtirish» — oxirgi diktovka yozuvi → /api/stt_refine → ovoza-stt (faster-whisper, BuzzASR/uzbek int8, /opt/ovoza/stt/buzz_ct2, 1,55 GB).
- Konvertatsiya serverda: transformers 4.46 ctranslate2 4.8.3 bilan mos emas ('dtype') → PYTHONPATH=/opt/ovoza/stt/tfx (transformers 4.57.1, hub 0.35.3, tokenizers 0.22.1 --no-deps).
- Tezlik oʻlchovi (ovoza.cloud, QEMU CPU, AVX yoʻq, 2 yadro): model yuklash 96 s, 25,5 s audio 453 s → RTF 17,8. Amalda yaroqsiz.
  Akmal qarori: 10.2.2 tugmasiz chiqadi. Tugma GET /api/stt_refine_on {"on":…} javobiga bogʻliq; yoqish: `touch /var/lib/ovoza/stt_refine_on` (tez AVX2 server ulangach). POST oʻchiq paytda err:"off".
- Kuzatuv: BuzzASR chiqishida oʻ/gʻ tutuq belgisi yoʻqoladi («malum», «bolsa», «kocha») — yoqishdan oldin keyingi tuzatish kerak.
- Deploy: 116–131 (131 = bayroq). ovoza-stt xizmati turibdi, ish boʻlmasa model xotiraga yuklanmaydi.

### 23.10.2026 — 10.2.3 (code 149): oʻquvchi — testerlar takliflari (Small Business kitobi skrinlari)
- ext72 (+ext72.css): PDF sahifasi tuzilma boʻyicha (pdf.js item: shrift oʻlchami, y-joy, x-boʻshliq): kolontitul/sahifa raqami/mualliflik qatori,
  kichik shriftli izoh va manbalar (sozlama: oʻtkazish | sahifa oxirida | matn ichida), izoh raqamlari (yuqori indeks) olib tashlanadi;
  jadval bloklari (≥3 raqamli qator + sarlavha qatorlari) TBL ga yoziladi va ovozda «Table with N rows…» (yoki Claude kaliti boʻlsa AI xulosa, LS tblAi kesh).
  speak(): uzunligi R.sents bilan bir xil roʻyxat (indekslar saqlanadi); havola → «link/havola/ссылка», and/or, «///», nuqta qatorlari, small-caps («NewfouNdlaNd»),
  KATTA HARFLI sarlavha → oddiy gap + nuqta; raqamli ketma-ketlik bir marta eʼlon qilinadi.
- Soʻzma-soʻz: telefon TTS onRangeStart → App.onRead('word','i:k:n') (ReadAloud.onRange); boshqa ovozlarda moslashuvchi taxmin (cps EMA).
  Matn/EPUB rejimida CSS Custom Highlight ('kw72'), PDF sahifa rejimida subtitrda; katta subtitr (subtitrga bosish, soʻzga bosish → lugʻat kartasi).
- ReadAloud (telefon TTS): gaplar orasida tinish belgisiga mos sukut (TtsText.endPause / tezlik) — playSilentUtterance.
- TtsText.tidy(): havola/slash/belgi/small-caps tozalash barcha normalize chaqiruvlarida.
- ext34: pageText → __o72.page (yoqilgan boʻlsa), play/pfNext → __o72.speak, ttsControls → «Aqlli oʻqish» boʻlimi, __o34.ptClear.
- QA: qa/t72.py (haqiqiy pdf.js, qa/books72/t72.pdf ← qa/mk72.py) + qa/t72_unit.js; run_all ga qoʻshildi.
- Play: yopiq test qoralamasi releases/5 da 148 yuklangan (nashr qilinmagan) — 149 bilan almashtiriladi.

### 23.10.2026 kech — TTS o'qitish (1-band) va server (2-band)
- O'qitish 72000-qadamda to'xtagan (Colab runtime uzilgan, 14:05 UTC). Baholash: 64k CER 16,8 % UTMOS 2,80 → 72k CER 14,75 % UTMOS 2,98. Colab «Выполнить все» bilan qayta ishga tushirildi (L4), b_state dan davom etadi; 100k ≈ +5–6 soat.
- Train API konteynerdan to'g'ridan-to'g'ri ochiq (curl, X-Train-Token) — kuzatish ko'priksiz mumkin.
- Server: ovoza.cloud = 178.218.207.185, AS59668 Turon Media (Toshkent) — ehtimol tcloud.uz «VDS Business» (2 vCPU/4 GB). CPU modeli QEMU generic (AVX yo'q) → provayderdan host-passthrough so'raladi; bo'lmasa VDS Pro (6 vCPU/8 GB).
- uzfix.py + uzlex.json (21 458 shakl, 3 308 tutuqli; poslex + lex.uz jumlalari kirill→lotin): BuzzASR natijasida oʻ/gʻ/ʼ tiklash; sinov: 728/800 tiklandi, maʼlum tutuqsiz soʻzlarda 0 xato. stt_worker ga ulandi. Deploy 134 navbatda (ko'prik qayta ishga tushishini kutmoqda), 133 = CPU yangilangach AVX2 tekshiruvi + RTF≤3 bo'lsa avtomatik yoqish.

### 24.10.2026 — ovoz yoʻnalishi qayta koʻrildi (Akmal qarori)
- uz_base (noldan) 120k: CER 12,8 %, UTMOS 2,98 — Akmal quloqqa yoqmadi; oʻqitish toʻxtatildi (holat serverda b_last.pt, 120k).
- Solishtiruv (tts_cmp/, artefakt «Oʻzbek TTS solishtiruvi»): Meta MMS (asl/qoida), Ovozxat v2, SeamlessM4T v2 (12 tembr), Navoiy TTS.
  Akmal: Seamless 120/180 asl va Navoiy (lex.uz/120/180 referens) — yaxshi. Seamless litsenziyasi (Seamless Licensing Agreement) chiqishlarni ham tijorat/ommaviy foydalanishdan taqiqlaydi → ilovaga kirmaydi.
- MUHIM: Ovozxat UZ v2 (uzlex/uz_text+uz_dec) base_mms dan fine-tune → CC-BY-NC hosilasi; LITSENZIYA.md tuzatildi. Premium oflayn oqimni yangi ovozga oʻtkazish kerak.
- Yangi yoʻl (Apache-2.0): Navoiy TTS (aisha-org/navoiy-tts, CosyVoice2) + referens lex.uz diktori → oʻquv nutqi (tts_cmp/gen_nav.py, matnlar nav_texts.json: lex 5200 + raqamli 1580 + kundalik 81 = 6861 gap ≈ 10 soat).
  Kaggle notebook akmalkhodja/notebook51bfd1d1dc (GPU T4×2, commit rejimi) → serverga nav_ds_s{0,1}_NNNN.tar (100 gapdan, 24 kHz). RTF ≈1,2/GPU.
- Keyingi: base/nav_run.py (Kaggle/Colab) — tarlarni 16 kHz manifestga, b_last.pt (120k) dan --init, lr 1e-4, 40k qadam, n_last/n_state/n_eval/n_g*.pt; train_base.py: bitta diktorga moslashda embedding qisqartiriladi.
- Aisha AI ga tasdiq xati loyihasi Akmalga berildi (yuborish — Akmal). Erkak ovozi: rozilik bergan diktor yozuvi kutilmoqda.
- Colab GPU limiti: sotib olingan birliklarga qaramay «limit» xabari; Kaggle (30 soat/hafta) ishlatilmoqda.
- 24.10 13:00: Akmal — «barcha ruxsatlar» (Aisha AI va Seamless/Meta) olingan; nusxalar docs/ruxsatlar/ ga qoʻyilishi kerak. Erkak ovozi = Navoiy + Seamless 180 referens (nav_ref_seam180.wav).
- Navbat: tts_cmp/kaggle_job.py (serverda) → gen nav_ds (ayol) → gen nav_dsm (erkak) → train n_ (ayol) → train m_ (erkak); har commit oʻz joyidan davom etadi. gen_nav.py: NAV_TAG/NAV_REF; nav_run.py: --tag/--pfx.

## 24.10 (kech) — yangi ovozlarni ilovaga ulash (APK chiqarilmagan)
- UzTts: «base» uyasi umumlashtirildi → `isVoice/voiceKey/voiceFile/voiceReady/voiceDownload/voiceDelete/activeVoice`; ovozlar: base (uzbase.onnx, uz_base), fem (uzfem.onnx, uz_fem), male (uzmale.onnx, uz_male). setOfflineModel fem/male ni qabul qiladi; uzEngine() → fem|male|base|mms|v2.
- Koʻprik: `uzVoiceReady/uzVoiceInfo/uzVoiceDownload/uzVoiceDelete(id)`, qaytish `App.onUzVoice(id, holat, foiz|xato)`. Eski uzBase* saqlangan.
- ext33: «Oʻzbekcha ovoz (oflayn)» menyusida «Ovoza ayol ovozi» / «Ovoza erkak ovozi» — faqat server Models roʻyxatida uz_fem/uz_male boʻlsa koʻrinadi; ular boʻlsa «Yangi ovoz (sinov)» yashiriladi.
- ext73: Premium MP3 (audiokitob, hujjatdan audio) — joriy ovoz v2/MMS (NC) boʻlsa, tayyor fem/male ga oʻtadi yoki yuklashni taklif qiladi. Roʻyxatda yoʻq boʻlsa — eski xatti-harakat.
- Server: model tayyor boʻlgach api2 MODELS_DEFAULT ga uz_fem/uz_male (url, size, sha256) qoʻshiladi (/api/model/ nom regex: uz_fem\d+, uz_male\d+ ham ruxsat etilishi kerak). uz_base lokal faylda serverdagi uz_base1 ga qaytarildi.

## 24.10 — GitHub va bulut ish tartibi
- Asosiy manba endi https://github.com/Pharmexpert/ovoza (xususiy, `main`). Oldingi lokal tarix (137 commit) tokenni o'z ichiga olgani uchun GitHub'ga toza boshlang'ich commit yuborildi.
- Har sessiya: o'zgarishlarni commit + push; o'qitish skriptlari `training/` da tahrirlanadi va serverga PUT qilinadi (Kaggle ularni serverdan oladi).
- Maxfiy fayllar `secrets.tar.gz.enc` da; parol Akmalda. `tools/setup_env.sh` SDK, kutubxonalar va (parol bilan) kalitlarni tiklaydi.

## 24.10 — Akmal qarori: keyingi Play relizi (10.3.0)
Ayol (va imkon bo'lsa erkak) ovozi o'qitilgach, bitta yangi versiyada Play'ga chiqariladi:
1. Model: release_voice.py → ONNX, WER/RTF, MP3 namuna → Akmal tinglab tasdiqlaydi.
2. Server: api2.py MODELS_DEFAULT ga uz_fem (/uz_male) + model faylini serverga joylash (ko'prik orqali deploy).
3. Ilova: 10.3.0 — yangi ovozlar menyusi, Premium MP3 faqat tijorat ovozida (ext73), 10.2.3 dagi tester takliflari (o'qish rejimi, jadval, izohlar, karaoke).
4. QA (qa/run_all.sh) + telefonda sinov APK → Akmal tasdig'i.
5. AAB → Play: reliz eslatmalari (uz/ru/en), Data safety yangilash, nashr — Akmalning yakuniy tasdig'i bilan.
- 25.10 02:15 — ayol ovozi n_ 2000-qadam: WER 18,5% (uz_base 120k: 26,6%), RTF 0,26, ONNX 114 MB (sha 012bc3ac…). Kaggle notebook25 v6, 1,53 s/qadam (T4 fp32, bs16). Namuna Akmalga yuborildi.
- 25.10 03:20 — n_ 4000-qadam: ichki eval CER 10,1%, UTMOS 3,57; Vosk WER 17,3%, RTF 0,245 (sha 17d0bb1d…). Namuna yuborildi.
- 25.10 ~05:00 — n_ 8000-qadam: CER 11,0%, UTMOS 3,64 (n_g8000.pt bosqich nusxasi serverda).

## 25.10 05:00 — Akmal qarori: o'qituvchi–shogird (2-yo'l), joriy n_ o'qitish TO'XTATILDI
- Sabab: shogird (16 kHz VITS, 10 soat, 8k qadam) asl Navoiy namunasidan (Navoiy_ayol_ovozi_asl / Navoiy_erkak_ovozi_asl) ancha past. n_ natijalari ilovaga CHIQARILMAYDI.
- Referens tekshirildi: o'quv ma'lumoti aynan tasdiqlangan referenslar (nav_ref_lexuz.wav md5 c72db4a7…, nav_ref_seam180.wav md5 314548ba…) va bir xil «calm» ko'rsatmasi bilan yaratilgan.
- Yangi reja:
  1. Ma'lumot 10 → ~35 soat har ovoz uchun (lex.uz qolgan 6529 gap ≈7 soat + yangi lex.uz hujjatlari + mualliflik muammosiz o'zimiz yozgan kundalik/dialog/raqamli gaplar). Manbasi noma'lum raw_everyday.txt ISHLATILMAYDI.
  2. Shogird 24 kHz da (16 kHz tembrni xiralashtiradi): matn kodlovchi uz_base dan, dekoder 24 kHz.
  3. Ikki T4 (DDP), 150k+ qadam; Kaggle haftalik limitlari bo'yicha 2–3 hafta.
  4. Baholash o'qituvchiga nisbatan: ushlab qolingan gaplarda MCD, so'zlovchi o'xshashligi, CER, UTMOS; har 20k qadamda Akmal tinglaydi (asl bilan yonma-yon).
- 25.10 06:40 — n_ o'qitish to'xtatildi (13k qadam). Kaggle GPU: 26:09/30 soat ishlatilgan. notebook25 v7: nav_ds2 (ayol, lexuz ref) + nav_dsm2 (erkak, seam180 ref), nav_texts2.json (lex.uz qolgan 4239 gap ≈6,4 soat); jurnal serverda gen_log.txt.
- 25.10 07:47 — Akmal yangi ma'lumot namunasini (nav_ds2, ayol) tinglab tasdiqladi: asl Navoiy ovozi bilan bir xil.
- 25.10 — nav_texts3.json: o'zimiz yozgan 5994 gap (kundalik 30%, dialog 20%, raqam 15%, fan/tibbiyot 15%, hikoya 10%, nom/qisqartma 10%) ≈7,6 soat; raqamlar uznorm bilan so'zga ochilgan (o'qituvchi va shogird bir xil so'zlarni ko'radi). Navbat: nav_ds2 → nav_ds3 → nav_dsm2 → nav_dsm3.
- 25.10 10:30 — RunPod pod 5jme1dtnubz5ha (RTX 4090, $0,89/soat, balans $25): rp_job — nav_ds3 → nav_ds2 qoldig'i → f24_ (24 kHz, 100k qadam) → erkak. Jurnal: rp_log.txt, gen_log.txt, f24_rp.txt.

## 2026-10-25 — RunPod o'qitish (f24_/m24_)
- Pod e81g67d8refv7b (RTX 4090, EU-RO-1, $0.89/s). nav_dsm3 (60 tar) RunPod'da yaratildi; nav_dsm2 Kaggle'da tayyor edi.
- Tuzatishlar: nav_run o'zi transformers va boshqa bog'liqliklarni o'rnatadi; torch<2.6 → 2.6.0 cu124; buzilgan torchvision olib tashlanadi.
- rp_job: xatoda pod o'chmaydi, 30 daqiqa `rp_cmd.txt` (retry|stop) ni kutadi — yuklangan ma'lumot saqlanadi.
- Server ovoza.cloud uzatish tezligi past (~0.65–1.2 MB/s): 4 GB ma'lumot ≈ 60–100 daq.
- f24_ tezligi 0.24–0.26 s/qadam (bs32, 24 kHz) → 100k qadam ≈ 7 soat ≈ $6.4. Navbat: f24_ → m24_. Balans ~$17.
- 25.10 22:40 — Play: 10.3.0 (150) yopiq test (Alpha) Google tekshiruviga yuborildi (eslatmalar en-US/ru-RU; 148 qoralamadan olib tashlandi; mapping.txt qo'lda yuklandi).
- 25.10 22:45 — f24_ 40k (f24_g40000.pt → uzfem_f24_40k.onnx, 24 kHz, 114 MB): Vosk WER 15,2% (eval_onnx endi 24k→16k resample qiladi; avvalgi 40% — xato o'lchov), RTF 0,31 (2 ip). Namuna Akmalga yuborildi.
- Pod ichidagi CER/UTMOS: f24 da ascii locale xatosi; train_base held/manifest UTF-8 bilan tuzatildi (m24 uchun).

## 26.10 07:00 — SESSIYA SAQLANDI (keyingi qadamlar shu yerdan)
- Play: 10.3.0 (150) yopiq test (Alpha) — 25.10 22:40 Google tekshiruviga yuborildi («Изменения на проверке»). Natijani Обзор публикации'da tekshirish.
- RunPod pod e81g67d8refv7b ishlayapti: f24_ 100k TUGADI (f24_last.pt serverda); m24_ ~65k/100k (0,23 s/qadam) → ~09:00 tugaydi, pod o'zini o'chiradi. m24 pod-eval: 50k CER 7,9% UTMOS 3,71; 60k CER 6,6% UTMOS 3,69. Nusxalar: f24_g40000/g80000, m24_g40000 (+ m24_g80000 keladi).
- f24 40k: Vosk WER 15,2% (fp32) / 11,3% (fp16 og'irlik, 57,9 MB) — namuna Akmalga yuborilgan (Ovoza_ayol_f24_40000qadam.mp3).
- fp16: training/base/fp16w.py (og'irliklar fp16 + Cast, hisob fp32; avtomatik float16 konvertor ORT tur xatosi bergani uchun).
- Navbatdagi ish:
  1. /home/claude/ttstrain/f24/last.pt (f24_last.pt 11 bo'lak) → export_base.py --sr 24000 → fp16w.py → eval_onnx.py (24k→16k resample tuzatilgan) → namuna MP3.
  2. Serverga: train API PUT uz_fem1.onnx (≤95 MB) → ko'prik (Документы\Ovozxat-APK\Ovoza\deploy\skom\NNN-x.sh, oxirgi raqam 137; ishlayapti) bilan /var/lib/ovoza/train → /var/lib/ovoza/models ga ko'chirish, /opt/ovoza/ovoza_admin/api2.py MODELS_DEFAULT ga "uz_fem" (url https://ovoza.cloud/ovoza/api/model/uz_fem1.onnx, sha256, size) qo'shish (zaxira nusxa bilan), systemctl restart ovoza, /api/models.json tekshirish.
  3. m24 tugagach: xuddi shu (uz_male1.onnx), namuna Navoiy_erkak_ovozi_asl.mp3 bilan solishtirish.
  4. Akmal tinglab tasdiqlagach — yakuniy tester versiyasi (dastur kamchiliklari tuzatilgan) 10.3.1 tayyorlash.
- Play AAB yuklash: brauzer kengaytmasi ≤10 MB fayl yuklaydi → AAB'ni 25 MB bo'laklarda device_commit_files bilan Документы\Ovoza ga yig'ib, Akmal o'zi «Загрузить» qiladi. Mapping: Документы\Ovoza\Ovoza-10.3.0-mapping.txt.
- 26.10 07:20 — f24 100k TAYYOR (lokal): /home/claude/ttstrain/f24/uz_fem1.onnx — 57 859 184 B, sha256 b2cd6d404e816ab29739a260fb4035db7d07265ffc48a7db195c5decc111a54e, Vosk WER 13,4%, RTF 0,39. Namuna Ovoza_ayol_f24_100000qadam.mp3 Akmalga yuborildi. Serverga HALI qo'yilmagan (Akmal sessiyani to'xtatdi).
- 26.10 08:50 — uz_fem1.onnx serverda (/var/lib/ovoza/models; api2 MODELS_DEFAULT «uz_fem»; /api/model regex uz_(base|fem|male) serverda ham tuzatildi; 138-fem, 140-rx). Akmalga sinov APK yuborildi: Ovoza-10.3.0.apk (150, 158 MB, sha 80b82e8b…) + PC: Документы\Ovoza\Ovoza-10.3.0-sinov.apk. m24: 85k, eval 70k CER 5,8% UTMOS 3,60; 80k CER 9,1% UTMOS 3,57.
- 26.10 17:20 — O'QITISH YAKUNLANDI. RunPod pod e81g67d8refv7b o'zini o'chirdi (18,03 soat); RunPod jami $20,62 ($25 dan ~$4,4 qoldi).
  m24 100k: pod-eval CER 8,5% UTMOS 3,68 (90k: 7,7%/3,65); lokal: /home/claude/ttstrain/m24/uz_male1.onnx — 57 859 184 B, sha256 ec38c94a425a79ad83c3dbb6d536a0bf8a1ad5b981ff291aa8d4491d911431d5, Vosk WER 15,1%, RTF 0,39. Namuna Ovoza_erkak_m24_100000qadam.mp3 Akmalga yuborildi; Akmal tasdig'idan keyin serverga (138-fem.sh namunasi bo'yicha, kalit «uz_male»).

## 27.10 — AUDIO O'QITISH TO'XTATILDI (Akmal qarori), endi Android ilovani takomillashtirish
- Modellar Akmal kompyuteriga saqlandi: D:\Project\Ovoz dvijok\{ayol,erkak}\ — to'liq holat (f24/m24_last_100k.pt, 1 GB), ONNX fp32 (114 MB) va fp16 (58 MB) + README.txt (sha256 lar). Barcha sha256 tekshirildi.
- Serverda: uz_fem1 (ilovada). uz_male1 serverga QO'YILMAGAN (Akmal tasdig'i kerak). RunPod pod yo'q, balans ~$4,4.
- O'qitishni keyin Akmal o'zi so'raganda davom ettiriladi.

## 30.10 — Ovoza ilovalar oilasi: 0-bosqich (Akmal rejani tasdiqladi)
- Reja (Claude Docs): https://claude.ai/artifact/2HhfVuWS1djSs1RqxWYt93 — Ovoza + Reader, English, Diary, Yoz, Pharma; 12 tester/14 kun har ilova uchun; takroriy kontent siyosati.
- Mahsulot variantlari: app/products/<id>.json (package, label, brand, tabs, start, hub, purposes, dropAssets).
  `PRODUCT=reader ./build_all.sh 10.4.0 160` — paket/nom/rang/"uz.ovoza.*" amallari almashtiriladi, ext/build.py OVZ_PRODUCT bilan index.html yigʻadi, dropAssets olib tashlanadi.
- ext75.js — mahsulot qobigʻi (tabbar, start ekran, HUB filtri, Profil → «Ovoza oilasi»); __o75.nav/hub QA uchun. qa/t75.py — 4 variant, 0 xato.
- Keyingi: Reader/English birinchi ekranlari va onboarding, ikonkalar, Google OAuth mijozlari (har paket), Play Console'da yangi ilovalar, tester Google Group (Akmal).

## 30.10 kech — testerlar e'loni, PRO kanal, Artemis
- E'lonlar (muqova: Ibrat doda / TEHNIKUM dasturchi uslubi, HTML→Playwright 1080×1350): @Ovoza1_bot 16/16 (tgbot.announce target=all), Instagram @instruktor.ai https://www.instagram.com/p/DfIJBGIFFM1/ (+izoh: bot havolasi, javob: Play test), t.me/instruktorai va TEHNIKUM.FAMILY — Akmalning Telegram Desktop'i orqali (computer use). Matnlar: scratchpad posts/*.txt; muqovalar PC: Документы\Ovozxat-APK\Ovoza\elon\.
- Server: Apache sites-ENABLED/ovoza.cloud-le-ssl.conf alohida fayl (symlink EMAS) — tahrirni o'sha faylda qilish kerak. Ochiq rasm: https://ovoza.cloud/ovz-tester.jpg, /ovz-tehnikum.jpg (/var/lib/ovoza/pub). Ko'prik 141–145.
- tgbot importi: `cd /opt/ovoza && python -c "from ovoza_admin import tgbot"` (nisbiy import).
- PRO kanal (Instruktor.ai PRO, -1004297735174): /opt/ovoza/pro_grant.py — tester_chats() ga @instruktorai_bot (/opt/instruktorai-bot/.env) nomidan bir martalik 14 kunlik taklif havolasi, @Ovoza1_bot DM. Holat /var/lib/ovoza/pro_granted.json; cron /etc/cron.d/ovoza-pro (*/30); log /var/log/ovoza-pro.log. 30.10: 12/12 yuborildi.
- Artemis (google/artemis, Apache-2.0): Документы\Ovozxat-APK\Ovoza\artemis\1-ornatish.bat (zip yuklaydi, Gemini kalitini Akmal kiritadi → artemis\.env, start.ps1 < nul) va 2-ovoza-test.bat (natija\ovoza_test.log). Telefon: Galaxy S25 Ultra (USB). Bulutda KVM yo'q — emulyator ishlamaydi.
- 31.10 00:40 — Artemis ishladi (C:\Users\texno\artemis; Claude Sonnet 5.5, pro profil; router.py patch: temperature/thinking yuborilmaydi). Hujjat: Документы\…\artemis\5-test-claude-pro.bat / 6-test-gemini-flash.bat (run_test.ps1, 15 daq chegara), 4-toxtat.bat. Flash+Claude sikl qiladi — ishlatmang.
  Topilgan: Daftar boshlang'ich tili English; «Oyna tozalandi» o'zi chiqdi; stop 2 bosish (UI kechikishi); «Ovozli o'qish» plitkasi Kutubxona'ni ochadi; Kutubxona: «Un-named» (tarjimasiz), yulduzcha/DOCX nishoni muqova matnini yopadi, TXT muqova sarlavhasiga «3794» qo'shiladi; yashirin Daftar elementlari a11y daraxtida qoladi. Crash/ANR yo'q. TTS o'qish ishladi.
- 31.10 07:00 — 10.3.1 tuzatishlari (ext76 + ext34/37/51/53, qa/t76.py 21 tekshiruv): yashirin Daftar inert/hidden; mikrofon 1,5 s qayta bosish himoyasi; yozishda va to'xtagandan 2 s ichida «Tozalash» yo'q;
  «Ovozli o'qish» tez menyusi (__o76.readSheet); Un-named va h.k. muallif filtri (__o34.au); matn kitobi muqovasi foydalanuvchi sarlavhasi bilan, burchaklar bo'sh, eski muqovalar cv2 bilan qayta chiziladi;
  so'z turi/mavzu o'zbekcha (ext51 posU/topU); klaviaturada tabbar/tipC yashirin; uzun pickSheet pastki xira belgi; qaydlar korzinaga + «Qaytarish»; papka nomlari T(); yordam kartasi Daftarda tepada, 12 s avtoyopilishdan keyin 700 ms bosish yutiladi; deck_c2 «algʻov-dalgʻov».
  Artemis (Claude pro) telefonda Ovoza Test 10.3.1 (uz.ovoza.test, lite) ni tekshirdi: 1,3 PASS; 2 (yozishda tozalash) FAIL → tuzatildi (2 s himoya). Artemis fayllari: Документы\…\artemis\8-test-apk-tekshir.bat, goal_verify.txt, 7-kamchilik-qidirish.bat.
  Artemis topgan, hali qilinmagan (kichik): Lug'at qidiruvida 'kitob' → 'book' birinchi emas (qurilmada); kurs darsi tugmalari ekran chetiga tegadi; «Diktovka»/«Diktant» nomlari aralash; qayd muharriri sarlavhasi ikonkalar ostida kesiladi.

## 12.11.2026 — Ovoza oilasi: Play Console holati
- Yangi yuklash kaliti (SHA-256 `96:CC:55:76…1B:F6`), `secrets-2026-11.tar.gz.enc`; `uz.ovoza` uchun yuklash kalitini almashtirish so'rovi 12.11 da yuborildi (Akmal «Запросить»ni bosdi) — Google tasdiqlagach `Ovoza-11.1.0.aab` yuklanadi.
- Play Console'da yaratildi (dasturchi `6949011632100771675`, bepul, standart til en-US):
  - Ovoza Reader — `uz.ovoza.reader` — app `4972283530947530061`
  - Ovoza Diary — `uz.ovoza.diary` — app `4974074159509610310`
  - Ovoza English — `uz.ovoza.english` — app `4972922754839534400`
- Uchala ilovada ham ommaga nashr YOPIQ: Play «yopiq test o'tkazib, ishlab chiqarishga ariza bering» deb talab qiladi (12 tester × 14 kun). Aylanib o'tish yo'li yo'q.
- Qolgan ish (har ilovaga): ilova mazmuni deklaratsiyalari (maxfiylik siyosati, reklama, kontent reytingi, auditoriya, ma'lumotlar xavfsizligi), do'kon sahifasi (`dist/<id>_store.json`, ikonka, grafika, skrinshotlar), yopiq test yo'li + AAB (`Ovozxat-APK\Ovoza\play\Ovoza-<Nom>-11.1.0.aab`; Chrome vositasi 10 MB dan katta faylni yuklay olmaydi — AAB'ni Akmal yuklaydi yoki Play API xizmat hisobi kerak).

## 13.11.2026 — Oila ilovalari: Play Console'da bajarilgani
- Uchala ilovada (Reader/Diary/English) saqlandi: do'kon sahifasi en-US (nom, qisqa/to'liq tavsif, ikonka, feature, 4 skrinshot — `store/family/<id>/`, generator `store/family/make_assets.py`; ikonka va feature «SI yordamida yaratilgan» deb belgilangan), maxfiylik siyosati (`https://ovoza.cloud/privacy`), reklama — yo'q, reklama ID — yo'q, davlat ilovasi — yo'q, moliyaviy funksiyalar — yo'q, sog'liq — yo'q.
- Har ilovada QOLGAN 4 deklaratsiya: «Учетные данные» (ilovada kirish majburiy → sharhlovchi hisobi email+parol; parolni Akmal kiritadi), «Возрастные ограничения» (IARC shartlarini Akmal qabul qiladi), «Целевая аудитория» (13+; «Учетные данные»dan keyin ochiladi), «Безопасность данных» (Ovoza'dan CSV eksport → import).
- Direkt URL'lar: `…/app/<appId>/app-content/{privacy-policy,ads-declaration,testing-credentials,content-rating-overview,target-audience-content,data-privacy-security,government-apps,finance,health,ad-id-declaration}`, do'kon sahifasi `…/store-listings/default/edit`.
- Aktivlar kutubxonasiga fayl bittadan yuklanadi (ketma-ket tez yuklansa faqat oxirgisi qoladi); tanlangan uyaga mos o'lchamli fayl avtomatik joylashadi.
- Oila ilovalarida «Google bilan kirish» tugmasi yashirin (`nog75`): har paket uchun Google Cloud'da Android OAuth mijozi (paket + Play imzo SHA-1) kerak; sozlangach `products/<id>.json` → `"googleSignIn": true`.
- `uz.ovoza`dagi «1 нарушение правил» — 16 KB sahifa talabi; 11.1.0 da tuzatilgan (kalit almashtirish tasdiqlangach yuklanadi).
- uz/ru do'kon tarjimalari hali qo'shilmagan (`dist/<id>_store.json` da tayyor).
- 13.11 (davomi): uchala ilovada kontent reytingi anketasi topshirildi (IARC: hamma uchun / PEGI 3; Reader — «internet-kontent tavsiya qiladi: ha», English — «asosan ta'limiy: ha», qolgani «yo'q»). Ovoza'ning «Безопасность данных» javoblari `app/store/family/data_safety_export.csv` ga olindi (Akmal kompyuterida `Downloads\data_safety_export.csv`) — uch ilovaga «Импортировать из CSV-файла» orqali kiritiladi. Chrome oynasi fonda/yig'ilgan bo'lsa Play Console dialoglari ochilmaydi (requestAnimationFrame to'xtaydi) — oyna ko'rinib turishi shart.
- 13.11 (kechki): uchala ilovada «Безопасность данных» Ovoza CSV'sidan import qilindi va QORALAMA saqlandi (yakuniy «Сохранить» maqsadli auditoriya to'ldirilgach faollashadi). Yopiq test (Alpha) yo'llari tayyor: «Ovoza testers» (24) ro'yxati ulangan, fikr manzili, 176 mamlakat. Track ID: Reader `4701277141000383972`, Diary `4700608864552308017`, English `4698051683738289880`.
- QOLDI (har ilovada): 1) «Учетные данные» — Akmal (parol); 2) AAB yuklash — Akmal (>10 MB); 3) so'ng Claude: «Целевая аудитория» 13+, data safety yakuniy saqlash, reliz yozuvi, tekshiruvga yuborish.
- 13.11 (16:30): uchala ilovada «Контент приложения» 10/10 yopildi (kirish ma'lumotlarini Akmal o'zi kiritdi; auditoriya 13–15/16–17/18+; data safety yakuniy saqlandi). QOLDI: AAB yuklash (Akmal) → reliz yozuvi, saqlash, tekshiruvga yuborish (Claude) → Google tasdiqlagach testerlarga havola, 14 kun.
- 13.11 (kechki, yakun): uchala oila ilovasi YOPIQ TEST uchun Google tekshiruviga YUBORILDI («Изменения на проверке», har birida 15 o'zgarish; reliz 161 (11.1.0), en-US reliz yozuvi). Yuborishdan oldin har ilovada «Настройки для Google Play» to'ldirildi: toifa — Reader «Книги и справочники», Diary «Работа», English «Образование»; aloqa — Ovoza bilan bir xil e-pochta, sayt `https://ovoza.cloud/` (telefon kiritilmadi). Reliz sahifasidagi 2 ogohlantirish (deobfuskatsiya fayli, native debug belgilari) — bloklamaydi.
  Holat sahifalari: `…/app/<appId>/publishing`; sozlamalar `…/app/<appId>/store-settings`. Veb-sayt maydoniga manzil `https://` bilan to'liq yoziladi (triple-click → type), aks holda `http://` bo'lib saqlanadi.
- KEYINGI: Google tasdiqlagach (odatda 7 kungacha) — `…/tracks/<trackId>?tab=testers` dan qo'shilish havolasini testerlarga berish → 12 tester × 14 kun → ishlab chiqarishga ariza. `uz.ovoza`: yuklash kaliti almashtirilishi tasdiqlangach `Ovoza-11.1.0.aab`.

## 17.11.2026 — Katta lugʻat (ext90): 405 250 soʻzlik ingliz-rus-oʻzbek bazasi
- **Nima qoʻshildi.** `assets/lx_<ikki harf>.json` (684 shard, 68 MB xom; APK ga ~19 MB qoʻshadi) + `lx_idx.json`. Har soʻzda: transkripsiya (IPA), soʻz turkumi, inglizcha taʼrif (3 tagacha), misol, rus va oʻzbek tarjimasi, sinonim/antonim, CEFR darajasi (oʻquv bazasida bor boʻlsa).
  Qamrov: **ru 50 792**, **uz 18 841**, **IPA 97 482**, **misol 41 560**. Eng koʻp ishlatiladigan 5000 inglizcha soʻzning 99% bazada, 99,7% da transkripsiya, 61% da oʻzbekcha bor.
- **Manbalar** (`content/lex/`, hammasi ochiq litsenziya — tafsilot `docs/LITSENZIYA.md` §1b):
  | Skript | Manba | Natija |
  |---|---|---|
  | `build_lex.py` | kaikki.org English (Wiktextract, 3,4 GB, 1,5 mln satr) | 1,3 mln soʻzlik `lexcore.jsonl` |
  | `build_ru.py` | kaikki.org ruwiktionary «Английский» | 59 358 soʻz: ruscha taʼrif + ikki tilli misol + IPA |
  | `uz_pairs.py` | kaikki.org Uzbek (en.wiktionary) | 2 488 en→uz juftlik (teskari yoʻnaltirilgan) |
  | `wiki_terms.py` | uzwiki page + langlinks SQL dump | 11 091 en→uz atama (fotosintez, ferment, vaksina…); atoqli ot va transliteratsiyalar filtrlangan |
  | `build_pack.py` | yuqoridagilar + `ipa_us.txt` (ipa-dict, MIT) + `deck_*.json` | shardlar |
  Yigʻish: `python3 content/lex/build_lex.py en-wikt.jsonl lexcore.jsonl` → `build_ru.py` → `uz_pairs.py` → `wiki_terms.py` → `MINZ=3.0 MINZ_TERM=1.5 build_pack.py lexcore.jsonl ru_layer.json uz_pairs.json <app> <out> ipa_us.txt wiki_uz.json`.
- **Saralash.** `MINZ=3.0` (zipf) — 278 ming keng tarqalgan soʻz; `MINZ_TERM=1.5` — kamyob, lekin haqiqiy taʼrifi bor 127 020 kasbiy/ilmiy atama (`excipient`, `solubility`, `bioavailability`, `pharmacokinetics`). Qolgan ~900 ming yozuv — asosan soʻz shakllari («plural of…») — tushirib qoldirilgan.
- **Ustuvorlik.** uz/ru tarjimada avval `deck_*.json` (tasdiqlangan), soʻng ru.wiktionary, soʻng en.wiktionary tarjimalari, oxirida Vikipediya atamalari.
- **Ilovada** (`ext/ext90.js` + `ext90.css`): lugʻat qidiruvida oʻquv bazasida topilmagan soʻz «Katta lugʻat» boʻlimida chiqadi; sinonimga bosilsa qayta qidiruv; «Lugʻatimga qoʻshish» yozuvni `lib` ga va takrorlash navbatiga qoʻshadi; oʻzbekchasi yoʻq soʻz uchun «Mashina tarjimasi» (qurilmadagi NLLB) — natija «mashina tarjimasi» deb belgilanadi va bazaga yozilmaydi (NLLB CC-BY-NC). Qidiruv natijalaridagi oʻquv bazasi qatorlariga ham transkripsiya qoʻshiladi.
- **Shardlar talab boʻyicha oʻqiladi** (`N.asset('lx_wa.json')`), bir vaqtda 6 tasi xotirada; eng katta shard ~2,2 MB (`deck_c2.json` 2,5 MB bilan bir xil tartib).
- **Diary** da baza yoʻq: `products/diary.json` → `dropAssets` ga `lx_*.json` qoʻshildi. Reader/English/Ovoza da bor.
- **Litsenziya.** Wiktionary va Vikipediya — CC BY-SA 4.0: atribut shart va hosilaviy baza ham shu litsenziyada. Shuning uchun `lx_*.json` alohida fayl sifatida CC BY-SA 4.0 da, ilova kodi oʻz litsenziyasida qoladi. Atribut: Sozlamalar → Litsenziyalar (ext90 qoʻshadi) va `lx_idx.json` dagi `lic`. **GCIDE olinmadi — GPL** (hosilaviy asarga yuqadi).
- **Sinov.** `qa/t90.py` (yangi, `run_all.sh` roʻyxatiga qoʻshildi). `qa/tcontent.py` tutuq belgisi talabi: baza yigʻilishida barcha oʻzbekcha matn `oʻ`/`gʻ` (U+02BB) ga keltiriladi, ingliz/rus matnidagi jingalak apostroflar oddiysiga almashtiriladi (`build_pack.py: uzfix/plain`).
- **QOLDI / keyingi qadam:** (1) kamyob soʻzlar uchun yuklab olinadigan toʻliq paket (zipf ≥ 1,5, ~474 ming soʻz) — serverga qoʻyish kerak, mexanizmi `MODELS_DEFAULT` bilan bir xil; (2) oʻzbekcha qamrovni oshirish — ochiq manbalar tugadi, qolgan yoʻl mashina tarjimasi (NLLB, NC) yoki qoʻlda tahrir; (3) ruscha/oʻzbekcha soʻrov boʻyicha katta lugʻatdan qidirish uchun teskari indeks.

## 17.11.2026 (ikkinchi bosqich) — krossxavolalar, soʻz shakllari va oʻzbekcha qamrov
- **Soʻz shakllari indeksi** `assets/lf_<ikki harf>.json` (642 shard, 8,9 MB): 261 904 ta shakl → asos soʻz va grammatik belgi (`running → run, pr`). Ilovada: tarjimasi yoʻq shaklda asos soʻzning tarjimasi «hozirgi zamon: run — yugurmoq» koʻrinishida chiqadi. **Eng koʻp ishlatiladigan 5000 soʻzda oʻzbekcha qamrov 61% → 87%, 10 000 da 79%.** Skript: `content/lex/build_forms.py`.
- **WordNet** (Open English WordNet 2024, CC BY 4.0): 143 122 soʻz uchun sinonim/antonim/giperonim. Sinonimlar soʻzning BIRINCHI maʼnosidan va soʻz turkumi boʻyicha olinadi (aks holda `medicine` ga `music` tushadi). Skript: `content/lex/build_wordnet.py`.
- **Teskari indeks** `lv_<harf>.json` (oʻzbekcha → inglizcha, 22 423 kalit), `lr_<NN>.json` (ruscha → inglizcha, 48 504; kirill harfi raqam bilan kodlanadi, chunki ilova fayl nomidan lotin boʻlmagan belgini olib tashlaydi), `lz.json` (oʻzbekcha-ruscha lugʻat, 18 121 yozuv). Endi `yurak` → heart, `вода` → water ishlaydi. Skript: `content/lex/build_index.py`, manba: uz.wiktionary (`content/lex/uz_ru_wikt.py`).
- **Maʼno tartibi**: har bir soʻzda eng foydali maʼno birinchi (ot → feʼl → sifat → …, atoqli ot va qisqartmalar oxirida); «Book» va «book» kabi registr variantlari bitta maqolaga birlashtirildi. Soʻzlar soni 405 250 → 387 121 (takrorlar yoʻqoldi).
- **Pivot RAD ETILDI (oʻlchov bilan).** en→ru→uz zanjiri 16 210 soʻzga nomzod berdi, lekin tasdiqlangan tarjimalarga solishtirilganda aniqlik **30%** (baho ≥ 2 boʻlganda ham 25–32%). WordNet sinonimlari orqali tarqatishda kesishuv **9%**. Ikkalasi ham lugʻatga kiritilmadi — notoʻgʻri tarjima boʻsh katakdan yomonroq. Oʻlchov skripti sifatida `content/lex/build_pivot.py` saqlanadi (natijasi ishlatilmaydi).
- **Qoʻlda tarjima** `content/lex/uz_manual.json` — eng ustun qatlam (deckdan ham oldin). Hozir **568 yozuv**; kalitlar kichik harfda qidiriladi. Qamrov: top 5000 — **91%**, top 10 000 — **84%**, top 20 000 — **65%**; top 10 000 da ~470 bosh soʻz qoldi (boshida 1 037 edi). Yetishmayotganlar roʻyxati: `content/lex/missing_uz.py` (atoqli ot, qisqartma, soʻz shakli va «Alternative form of…» kabi yozuvlar filtrlangan) — top 10 000 da 1 037 ta, top 20 000 da 3 897 ta bosh soʻz qoldi.
- **Hajm**: lx 68 MB + lf 8,9 MB + indeks 4 MB ≈ 81 MB xom (APK ga ~22 MB). Diary da hammasi `dropAssets` orqali chiqarib tashlanadi.
- **Sinov**: `qa/t90.py` kengaytirildi (shakl indeksi, oʻzbekcha/ruscha qidiruv, WordNet aloqalari). Toʻliq QA toʻplami (50 test) oʻtdi.
- **KEYINGI**: qolgan ~755 ta bosh soʻzni (top 10 000) qoʻlda tarjima qilish; soʻng top 20 000.

## 17.11.2026 (uchinchi bosqich) — mashina tarjimasi: 405 ming soʻzga uz/ru
**Holat: bajarildi.** Oʻzbekcha 367 876 va ruscha 340 933 ta tarjima hisoblandi (jami 708 809).
Yakuniy qamrov (387 121 bosh soʻz): **oʻzbekcha 337 484 (87%)** — 19 245 tasdiqlangan + 318 239 mashina;
**ruscha 384 802 (99%)** — 46 188 tasdiqlangan + 338 614 mashina; ikkala tilda ham 336 774 (86%).
Hajm: lx 86,9 MB + lf 8,9 MB + indeks 4 MB ≈ 100 MB xom (APK ga ~27–30 MB).

- **Model tanlovi oʻlchov bilan** (bir xil sinov, tasdiqlangan tarjimalarga nisbatan aynan moslik):
  NLLB-200-600M (CC-BY-NC) — **26,4%**, 35–44 soʻz/s · MADLAD-400-3B (Apache 2.0) — 0%, alohida
  soʻzga gap toʻqiydi · M2M100-418M (MIT) — 2,2%, oʻzbekcha oʻrniga turkcha chiqaradi.
  **NLLB tanlandi.** Tafsilot va tijorat rejimi uchun muqobil yoʻl: `docs/LITSENZIYA.md` §1b.
- **Bajarildi**: oʻzbekcha **367 876** ta tarjima (sifat filtridan keyin 318 243 saqlanadi, 86%).
- Ruscha tarjima ham yakunlandi. Davom ettirish/qayta hisoblash buyrugʻi:
  `HF_HOME=<kesh> MT_THREADS=2 MT_BATCH=48 MT_MAXTOK=12 python3 content/lex/mt_translate.py run <pack> rus_Cyrl mt_ru.jsonl`
  (uzilgan joyidan davom etadi; bulut konteynerida fon ishi 2 soatda toʻxtaydi — qayta ulash kerak).
- **Natijalar saqlandi**: `content/lex/src/` (gz), yoʻriqnoma `content/lex/src/README.md`.
  `lexcore.jsonl` (230 MB) saqlanmagan — kaikki dumpidan qayta yasaladi (README da buyruq bor).
- **Baza maydonlari**: `uz`/`ru` — tasdiqlangan, `um`/`rm` — mashina tarjimasi. Ilovada mashina
  tarjimasi «mashina tarjimasi» belgisi bilan va faqat tasdiqlangani boʻlmaganda koʻrsatiladi.
  Tarjima oldindan hisoblangani uchun ilova **toʻliq oflayn** ishlaydi.
- **Sifat filtri** (`build_pack.mt_ok`): soʻzning oʻzini qaytargan, takrorli, manba soʻzi ichida
  qolgan, gap toʻqilgan, notoʻgʻri alifbodagi natijalar chetlatiladi.
- **Oʻzbekchadagi 13% boʻshliq** — sifat filtri chetlatgan buzuq natijalar (soʻzning oʻzini
  qaytargan, takrorli, gap toʻqilgan). Ularni yaxshilash yoʻli: `uz_manual.json` ga qoʻlda
  tarjima qoʻshish yoki boshqa model bilan qayta hisoblash.

## 18.11.2026 — Misollar va mavzular: har bir soʻzga ≥3 misol, har bir soʻz kategoriyada

**Talab (Akmal).** «Dastur logikasida lugʻatda har bir soʻzga kamida 3 ta example berilishi kerak,
qolgani krossxavola orqali taʼminlanadi, shuningdek har bir soʻz kategoriyaga ajratilgan
tematikaga ajratilishi kerak.»

### Natija (387 121 bosh soʻz)
| Koʻrsatkich | Oldin | Hozir |
|---|---|---|
| Misoli bor soʻz | 43 040 (11%) | **387 120 (100%)** |
| Kamida 3 ta misol koʻrsatiladi | 7 005 (2%) | **376 125 (97,2%)** |
| Kamida 2 ta | 16 433 (4%) | 382 010 (98,7%) |
| Oʻz misoli bor (Wiktionary/oʻquv bazasi) | 43 040 | 107 669 |
| Oldindan hisoblangan krossxavola misollari | — | 215 313 soʻzga 463 457 jumla (`lxe_*.json`, 67,9 MB) |
| Oldindan (telefonda hisoblashsiz) 3 taga yetgan | 7 005 | 254 831 (66%) |
| Mavzuga ajratilgan soʻz | 0 | **387 121 (100%)**, 45 mavzu |
| assets hajmi | 183 MB | 275 MB |
| APK (english, arm64) | 88 MB | 130 MB |

### Misol zanjiri (7 bosqich; 1–4 oldindan, 5–7 telefonda)
1. soʻzning oʻz misollari — Wiktionary, ru.wiktionary (en/ru), oʻquv bazasi (en/uz/ru, endi 3 tasi ham);
2. **ikki tilli korpus**: Tatoeba (CC BY 2.0 FR), WikiMatrix va wikimedia (OPUS, CC BY-SA 4.0) —
   soʻz yoki uning shakli qatnashgan haqiqiy gaplar (155 102 soʻzga); rus tarjimasi faqat inson
   tarjimasi boʻlgan korpuslardan (Tatoeba, wikimedia — 85 431 soʻzga), WikiMatrix avtomatik
   moslashtirilgani uchun uning rus tarjimasi ishlatilmaydi;
3. boshqa maqolaning Wiktionary misoli — manba soʻz havolasi bilan;
4. boshqa soʻz taʼrifida ishlatilishi — manba soʻz havolasi bilan;
5. taʼrif havola qilgan soʻz («plural of…», «alternative form of…», «synonym of…») misollari — 83 543 soʻzga;
6. qoʻshma/koʻp soʻzli bosh soʻz tarkibidagi soʻzlar misollari (lugʻatning 62%i — 240 511 soʻz koʻp soʻzli);
7. sinonim/giperonim misollari, oxirgi chora — taʼrifdan tuzilgan jumla («taʼrifdan» deb belgilanadi).

Har bir krossxavola misoli yonida manba soʻz tugmasi: bosilsa shu maqolaga oʻtadi.

### Mavzular (kategoriyalar)
- 45 mavzu: Tibbiyot, Biologiya, Hayvonot, Oʻsimliklar, Kimyo, Fizika, Matematika, Astronomiya,
  Geografiya, Texnika, Kompyuter, Transport, Harbiy ish, Huquq, Siyosat, Iqtisod, Tarix, Din,
  Falsafa, Psixologiya, Tilshunoslik, Adabiyot, Sanʼat, Musiqa, Kino va matbuot, Sport, Oʻyin,
  Ovqat, Qishloq xoʻjaligi, Kiyim, Uy, Tana, Odam, Jamiyat, Hissiyot, Harakat, Fikr, Muloqot,
  Vaqt, Miqdor, Shakl, Buyum, Tabiat, Jarayon, Umumiy (`content/lex/themes.py`).
- Aniqlash tartibi: oʻquv bazasining 252 mavzusi → Wiktionary `topics` → Wiktionary kategoriyalari →
  Open English WordNet semantik sinfi (45 ta lexicographer file, 153 724 soʻz) → taʼrif kalit soʻzlari →
  soʻz turkumi. Mavzusiz soʻz qolmadi.
- Ilovada: bosh soʻz yonida mavzu yorligʻi; bosilsa — shu mavzudagi 60 ta soʻz roʻyxati
  (`lt_<kod>.json`, har mavzuda 300 tagacha soʻz; `lt_idx.json` — nomlar va sanoq).

### Yangi/oʻzgargan skriptlar
- `content/lex/build_extra.py` — Wiktionary misollari va mavzu belgilarini yigʻadi (extra.jsonl, 82 MB).
- `content/lex/build_wnlex.py` — OEWN sense-key ichidagi semantik sinf raqami (wn_lex.json).
- `content/lex/build_corp.py` — OPUS zip'laridan (Tatoeba/WikiMatrix/wikimedia) misol tanlaydi; koʻp
  soʻzli bosh soʻzlar uchun 5 soʻzgacha birikma moslashtiriladi (corp_ex.jsonl).
- `content/lex/build_ex.py` — krossxavola misollari (`lxe_*.json`) va mavzu roʻyxatlari (`lt_*`).
- `content/lex/themes.py`, `lexutil.py` — mavzu qoidalari va umumiy n-gramm moslashtirish.
- `content/lex/build_pack.py` — misollarni toʻldiradi, `t` (mavzu) maydonini yozadi, oʻquv
  bazasidan uchta misolni oladi (`dx` endi roʻyxat).
- `ext/ext90.js` — 7 bosqichli misol zanjiri, mavzu yorligʻi va mavzu roʻyxati; yordamchi fayllar
  uchun alohida kesh (katta shardlarni siqib chiqarmaslik uchun).
- `qa/t90.py` — 5 soʻzda ≥3 misol, mavzu yorligʻi, mavzu roʻyxati va mavzusiz soʻz yoʻqligi sinovi.

### Eslatma
- `rebuild.sh` endi 5 qadam; qoʻshimcha manbalar SRC ichida: `extra.jsonl`, `wn_lex.json`, `corp_ex.jsonl`.
- Korpus zip'lari (305 MB) saqlanmaydi — kerak boʻlsa OPUS dan qayta yuklanadi (manzillar build_corp.py da).
- Diary variantida `lxe_*`/`lt_*` ham tashlanadi (`products/diary.json`).

### Yakuniy holat (18.11.2026, 07:20)
- QA: 50 sinovdan 50 oʻtdi (t90 — ≥3 misol, mavzu yorligʻi va mavzu roʻyxati sinovlari ham).
- APK: `Ovoza-English-11.5.0.apk`, code 121, arm64-v8a, 130 MB (ikki ABI bilan 160 MB).
- Commitlar: cf75b0c (asosiy), 0b2149a (mavzu va korpus sifati), fcee57f (tutuq belgisi).
- Qolgan 2,8% (10 995 soʻz) — 1–2 misol: asosan noyob qoʻshma nomlar va familiyalar,
  ularga hech bir manbada misol yoʻq.
- Keyingi qadam (taklif): oʻzbekcha mashina tarjimasi sifatini oshirish — «whale sharks» →
  «baliq baliqlari», «smother crop» → «oʻsimliklarni» kabi xatolar NLLB dan qolgan.

## 18.11.2026 (ikkinchi bosqich) — sifatsiz va chala joylarni yakunlash (11.6.0)

Akmal: «tasdiqlayman, barchasini oʻzing bajar… Sifatsiz va chala ishlarni yetkaz».

| Koʻrsatkich | 11.5.0 | 11.6.0 |
|---|---|---|
| Transkripsiya (IPA) | 85 750 (22%) | **345 821 (89,3%)** — koʻp soʻzlilar tarkibdan (260 071) |
| «Umumiy» mavzudagi soʻz | 82 200 (21%) | **4 430 (1,1%)** |
| Oʻzbekcha tarjima (oʻzi yoki asosiy soʻzi orqali) | 337 484 (87%) | **348 746 (90,1%)** |
| Tasdiqlangan oʻzbekcha | 19 718 | **26 226** (meros 6 790 + qoʻlda 191 ibora) |
| Ruscha tarjima | 384 802 (99%) | **386 548 (99,9%)** |
| Xato chiqadigan shakl MT si yashirildi | — | 102 227 uz, 102 646 ru |

### Nima qilindi
- **`rf` (havola) maydoni** — 144 918 soʻz: plural 64 039, present participle 16 003, past 14 734,
  third-person 11 784, past participle 2 649, comparative/superlative 764, maʼnodosh shakl 34 945.
  Maʼnodosh meros faqat asosiy (birinchi) maʼno havola boʻlsa («done» = «clipping of methadone» kabi
  kamyob maʼno hisobga olinmaydi). Nishon nomidagi izoh kesiladi («plural of work in its countable
  senses» → work). Feʼl shakllari va koʻp soʻzli shakllarning oʻz MT si yashiriladi, ilovada
  «oʻtgan zamon: hang — …» qatori; bir soʻzli koʻplik/qiyosiy daraja MT si saqlanadi («kuchliroq»).
- **Mavzu**: havoladan (71 858) va qoʻshma soʻzning asosiy soʻzidan (131 063) meros; grammatik
  kartali soʻzlar («have», «of», «the») — Tilshunoslik; ranglar — Shakl va xususiyat.
  `themes.theme2()` ishonch darajasini qaytaradi (0 oʻquv bazasi … 4 soʻz turkumi).
- **Transkripsiya**: koʻp soʻzli/qoʻshma bosh soʻzlarga tarkibiy soʻzlarning IPA si.
- **MT boʻshliqlari**: NLLB-1.3B (ct2 int8) bilan 11 481 uz va 1 792 ru qayta tarjima
  (`"m":"nllb13"`). Butun bazani 1.3B ga oʻtkazish oʻlchov bilan rad etildi (27,0% vs 26,4%;
  kontekst bilan 24,8%; ishonch bali toʻgʻrilik bilan bogʻlanmadi).
- **Qoʻlda tekshiruv**: eng koʻp uchraydigan 191 ibora (as to, have to, for now, by the way…)
  uz_manual.json ga (jami 759) — mashina tarjimasi oʻrniga tasdiqlangan uz/ru.
- Ilova: `baseOf()`; lugʻatga qoʻshishda tarjima asosiy soʻzdan; t90 ga «whale sharks» sinovi.

### Qolgan (ochiq)
- Oʻzbekchasi yoʻq ~38 400 soʻzning ~35 000 tasi atoqli ot/qisqartma (oʻzbekchada yozilishi bir xil).
- IPA siz 41 300 soʻz — bir soʻzli noyob atamalar; G2P (g2p_en) oʻrnatishga ruxsat berilmadi.
- Mashina tarjimalari umuman ~50% toʻgʻri — keyingi qadam: eng koʻp qidiriladigan soʻzlardan
  boshlab uz_manual.json ni kengaytirish.
- Yakuniy: QA 51/51 (t42 yuklama ostida bir marta yiqildi, alohida qayta ishga tushirilganda oʻtdi —
  vaqtga sezgir sinov). APK 11.6.0 (code 122, arm64-v8a): English 132 MB, Ovoza 189 MB,
  Reader 186 MB, Diary 56 MB.

## 18.11.2026 (uchinchi bosqich) — ochiq masalalar

Akmal: «Ochiq qolgan masalalar boʻyicha ishla».

| Koʻrsatkich | 11.6.0 (ertalab) | 11.6.0 (qayta yigʻilgan) |
|---|---|---|
| Oʻzbekcha yozilishi bor soʻz (tarjima + transliteratsiya) | 348 746 (90,1%) | **365 605 (94,4%)** |
| Transkripsiya (IPA) | 345 821 (89,3%) | **361 619 (93,4%)** |
| Qoʻlda tasdiqlangan yozuvlar (uz_manual.json) | 759 | **905** |

1. **Atoqli otlar** — `ut` maydoni (16 859 soʻz): ruscha shaklidan oʻzbek lotin yozuviga
   (`ru2uz()`: «Джонсон» → Jonson, «Хэммерфест» → Xemmerfest, «Нью-Йорк» → Nyu-York; soʻz boshi
   va unlidan keyingi «е» → ye). Ilovada «transliteratsiya» belgisi bilan. Izoh koʻrinishidagi
   ruscha («английская фамилия») olinmaydi.
2. **IPA** — `seg_ipa()`: lugʻatdagi qismlardan (qoʻshimcha: -ness, -less, -ism, -er, -ing…;
   old qoʻshimcha: un-, re-, pre-, over-, anti-…; koʻplik/oʻtgan zamon fonetik qoidasi bilan;
   ikki soʻzli qoʻshma). Bir soʻzlilarga 11 941 ta, koʻp soʻzlilarning yetishmagan qismlariga ham.
   G2P kutubxonasi (g2p_en) oʻrnatishga xavfsizlik tizimi ruxsat bermadi — chetlab oʻtilmadi.
3. **Qoʻlda tekshiruv (1-partiya)**: eng koʻp uchraydigan bir soʻzli MT larning 146 tasi
   tuzatildi (lay → qoʻymoq; tab → varaqcha, yorliq; chad «Shvetsiya» → qogʻoz teshikchasi;
   crane → turna, kran; vault → gumbaz, seyf …). Qoʻpol soʻzlarga «(qoʻpol)» belgisi.

Qolgan: IPA siz ~25 500 soʻz (noyob bir soʻzli atamalar, qismlarga boʻlinmaydiganlari);
oʻzbekchasi yoʻq ~21 500 soʻz (asosan qisqartmalar — EHC, HPU kabi; ruscha shakli yoʻq nomlar).

## 18.11.2026 (toʻrtinchi bosqich) — inglizcha iboralar (11.7.0, code 123)

Akmal: «ingliz tilidagi iboralar boʻyicha ham shu tartibda ishlarni davom et».

| Koʻrsatkich (koʻp soʻzli bosh soʻzlar) | Avval | Hozir |
|---|---|---|
| Iboralar (asosiy shakl, `rf` siz) | 134 451 | 134 451 |
| Oʻzbekcha maʼnosi bor (tasdiqlangan `uz` + `gm`) | 10 440 + 35 904 | **8 174 + 56 305 = 64 479** |
| Qoʻlda tekshirilgan yozuvlar (uz_manual.json) | 2 030 | **2 273** |
| Kamida bitta oʻz misoli bor ibora (shakllar bilan) | 137 504 | **139 362** |
| «Iboralar va frazeologiya» mavzusi | — | **41 473** |

1. **Misollar** — `lexutil.hits()` oʻrinbosarli qoliplarni taniydi: one's → my/your/his…,
   someone → me/him/the kids, someone's → Tom's/his brother's, oneself → yourself…, something → 1–3 soʻz;
   birinchi feʼl shakli bilan (drove, got). Faqat umumiy soʻzlardan iborat qoliplar («this is someone»,
   «do sb good») chiqarilgan (`COMMON`). Tatoeba namunasida aniqlik qoʻlda tekshirildi.
2. **Mavzu** — feʼlli/ravishli iboralarga oxirgi soʻzning mavzusi berilmaydi («take it out on» →
   geografiya edi, endi hissiyot); Wiktionary «English idioms / phrasal verbs» kategoriyasidagi
   iboralar mavzusi birinchi taʼrifdan olinadi («come by» → hayvonot edi, «man up» → siyosat edi);
   topilmasa — yangi `ibor` mavzusi. `HEAD_STOP` — ot birikmalarida «out/way/time…» bosh soʻz emas.
3. **Maʼno (`gm`)** — 60 004 ibora taʼrifi NLLB-1.3B bilan tarjima qilindi; `gm_ok()` 3 464 tasini
   yashiradi (jinsiy/haqoratli, tor soha, faqat umumiy soʻzlardan iborat, buzuq tarjima); «… uchun»
   qoʻshimchasi olib tashlanadi («Kamsitish uchun» → «kamsitish»).
4. **Qoʻlda** — 243 ta: eng koʻp ishlatiladigan phrasal verb va idiomalar (put up with — chidamoq,
   come up with — oʻylab topmoq, take it out on — alamini boshqadan olmoq, best man — kuyov navkari…).
5. Sinov: `qa/t90.py` 11.7 — 3 ta idioma (misol ≥3, iboraning oʻzi misolda, maʼno, mavzu) va
   3 ta mavzu tekshiruvi.

Qolgan: ~63 700 ibora faqat soʻzma-soʻz MT bilan (asosan atama va nomlar: «brain fingerprinting»,
«income elasticity of demand»); ularning taʼrif tarjimasi (~5 soat NLLB) keyingi navbatda.

## 18.11.2026 (beshinchi bosqich) — qulaylik va ishlash (11.8.0, code 124)

Akmal: barcha takliflar tasdiqlandi («Majburiy kirishni olib tashlash … bir marta Google avtorizatsiyadan oʻtgandan soʻng
ishlataversin»; Reader lugʻat va modellari PAD orqali; birinchi ishga tushish ≤ 60 s; oflayn belgisi; 200% shrift; ulashish).

| Ish | Natija | Sinov |
|---|---|---|
| Kirish ixtiyoriy (ext66, ext50) | «Keyinroq»/«Orqaga» — ekran qayta chiqmaydi (acctLater); 401 da hisob saqlanadi, «Qayta ulash» (acctStale); bloklangan — olib tashlanadi, ilova yopilmaydi | t66, tonb |
| Play Asset Delivery (Pad.java, build_aab.sh, ext90) | Reader Play yuklamasi (arm64): 150,6 → **28,4 MB**; ovoz +52,5 MB fast-follow (avtomatik), lugʻat +69,7 MB on-demand (birinchi kerak boʻlganda, #padBar) | t91, bundletool get-size |
| Birinchi ishga tushish (ext50) | Reader 3 bosish ~13 s, Diary 3 ~12 s, English 6 ~23 s, Ovoza 5 ~19 s | t92 |
| Oflayn belgisi + xato matnlari (ext91) | #netBadge; HTTP 5xx/401/timeout/Failed to fetch → tushunarli matn | t93 |
| Bosh ekranlar (ext53, ext75) | Ovoza: 3 katta tugma + «Barchasi»; English: «Bugungi dars (10 daqiqa)»; Diary: darhol yozish | t94 |
| 200% shrift (MainActivity.applyTextZoom, ext91.css) | tizim shrift oʻlchami ilovada; 7 ekran × 2 mavzu — 0 buzilish | t95, ta11y |
| Ulashish (ext92, N.shareToApp) | Diary → Reader («Reader’da tinglash»), Reader → English («EN»), qabul qiluvchi mahsulotga mos | t96 |
| Lugʻat | 93 199 ibora/atama maʼnosi (gm), 5 048 tasi filtrlandi | t90, tcontent |

Toʻxtash nuqtalari (Akmal):
- Play Console: AAB'larni yuklash; `FOREGROUND_SERVICE_DATA_SYNC` (PAD paketini ochish xizmati) uchun «Foreground service» deklaratsiyasi soʻralishi mumkin.
- Oila ilovalarida Google bilan kirish tugmasi `products/<id>.json` → `googleSignIn:true` boʻlmaguncha yashirin: har paket va imzo uchun Google Cloud'da OAuth mijozi kerak.
- APK (toʻgʻridan-toʻgʻri oʻrnatish) — lugʻat va ovoz ichida (PAD faqat Play orqali ishlaydi).

Qolgan (keyingi bosqich, tasdiqlangan rejadan): diktovka sifati (raqamlar ITN, tinish belgilari, ovozli buyruqlar, shovqin),
uzun yozuv avtosaqlash va soʻzni qayta tinglash, eksport DOCX/PDF/TXT + kirill↔lotin, Reader importi (EPUB/PDF/DOCX/havola/OCR),
tinglash qulayligi (gap belgisi, 0,5–2×, uyqu taymeri, Bluetooth), English daraja testi + FSRS + mashqlar, Diary qulfi, kalendar,
eslatma, «Shu kuni», vidjet va tezkor sozlama tugmasi.

## 18.11.2026 (oltinchi bosqich) — diktovka, Reader, English, Diary (11.9.0, code 125)

Akmal: «Takliflarni maqullayman, barchasini oʻzing bajar». 3–6-hafta bandlari bajarildi.

| Ish | Natija | Sinov |
|---|---|---|
| Diktovka: ITN kengaytirildi | soat («14:30 da»), telefon raqami («91 234 56 78»), oraliq («3–4 kun»), «yarim» («2,5 kg»), qoʻshimchali son, gap oʻrtasidagi kirish soʻzi, «yangi qator» saqlanishi | t68 + t68_itn 29/29 |
| Ovozli buyruq | «oxirgi soʻzni/gapni oʻchir» — Daftar va qayd muharririda | t68 |
| Shovqin | NoiseSuppressor + AutomaticGainControl + 100 Hz filtr; Sozlamalar → «Shovqinni bostirish» | t97 |
| Avtosaqlash | tugallanmagan nutq har 10 s LS ga, qayta ochilganda tiklanadi | t97 |
| Fonda yozish | DictService (foregroundServiceType=microphone), bildirishnomada «Toʻxtatish»; Sozlamalar → «Fonda yozish» | t97 |
| Vidjet va tezkor tugma | RecWidget + RecTile → screen=rec: ekran ochiladi va mikrofon yoqiladi | t97 |
| Eksport | TXT, Word (DOCX, OOXML+ZIP, tashqi kutubxonasiz), PDF (A4) va Kirill ↔ Lotin — Daftar va qaydda | t98 (DOCX python-docx bilan ochildi) |
| Audiolar | gapni eshitib turib tuzatish (✎ → AudioLib.editSeg) | t97 |
| Reader: havola | «Veb-sahifa (havola)» — menyu/reklama/skript tozalanadi, sarlavha + matn + manba; brauzerdan «Ulashish» ham | t99 |
| Reader: rasm | «Rasm yoki skaner (OCR)» — Tesseract, internetsiz, bir nechta rasm, til soʻralmaydi | t99 |
| Reader: tezlik | 0,5–2× (avval 0,8–1,8×) | trd, t56 |
| TTS normallashtirish | «va h.k.», «va b.», «Ph. Eur.», «Ph. Int.», «USP–NF», «COVID-19», «2026 y.» | tnorm |
| English: misollar | misolda soʻzning oʻzi (shakllari bilan) ajratib koʻrsatiladi | t90 |
| English: toʻplam | mavzudan «20 tasini oʻrganishga qoʻshish» — iboralar/IELTS uchun ham, FSRS navbatiga | t90 |
| Diary: qulf | PIN + barmoq izi (AES-GCM), fonga oʻtganda berkitiladi va kalit oʻchadi | t100 |
| Diary: kalendar | oy boʻyicha yozuvli kunlar, kunga bosilsa yozuv ochiladi | t100 |
| Diary: «Shu kuni» | oʻtgan yillardagi shu sanadagi yozuv | t100 |
| Diary: eslatma va PDF | kundalik uchun eslatma matni (seriya bilan), «PDF kitobcha» eksporti | t100 |

Allaqachon bor ekani aniqlandi (qayta yozilmadi): FSRS takrorlash algoritmi (v6.3, 4 ta baho va interval koʻrsatkichi bilan),
daraja testi birinchi kunda (onboarding), mashq turlari (boʻsh joy, maʼno, teskari, yozma, tinglab yozish), uyqu taymeri,
gapni belgilash, oxirgi joydan davom etish, bloklangan ekran va Bluetooth tugmalari (PlaybackService + ext57), MP3 eksport (ext73).

Qolgan: talaffuzni baholash (hozir faqat yozib tinglash), iboralardan tayyor IELTS banki (hozir mavzudan toʻplam),
kayfiyat va teglar (Diary), shifrlangan zaxira nusxa, haqiqiy telefonda sinov (PAD, shovqin, fonda yozish).

## 21.11.2026 (yettinchi bosqich) — modern minimal qobiq (11.10.0, code 126)

Akmal (11.9.0 skrinshotlari bilan): «Bosh menyu va sozlamalar juda murakkab — soddalashtirish, ergonomika, minimalistik; dizayn sharqona emas, modern.
500 mingdan ortiq lugʻat APK ichida chiqmadi. Dastlabki kirishda soʻrovnomani qisqartirish, animatsiyani koʻpaytirish. Tugma va ishga tushish ovozi kerak emas.»

| Ish | Natija | Sinov |
|---|---|---|
| Tovushlar | `ext60`: tugma tovushi, tanishuv musiqasi, musiqa tugmasi va «Tovushlar» sozlamasi butunlay olib tashlandi (AudioContext yaratilmaydi); `MainActivity`: `web.setSoundEffectsEnabled(false)` — tizim «chiq» tovushi ham yoʻq | t60, t101 |
| Bosh ekran | `ext80`: girih yulduzi, aylanuvchi bezak va gradiyentlar olib tashlandi. Sana + salomlashuv (chapda), bitta asosiy amal kartasi (`#orb80`: Ovoza/Diary — «Gapirib yozish», Reader — «Oʻqib berish», English — «Bugungi dars») va 3 tezkor tugma. Reja — bitta ixcham qator (`#sum97`), bosilganda ochiladi. Bosh menyu 901 → 640 px (bir ekran) | t80, t101 |
| Sozlamalar | `ext97`: 5 950 px sahifa oʻrniga 7 qatorli roʻyxat (`#nav97`) → boʻlim alohida sahifa. «Tovushlar» → Bildirishnomalar; «Yordam» + «Ilova haqida» birlashtirildi; Diagnostika va «Maslahatlarni qayta koʻrsatish» — «Qoʻshimcha» ostida; uzun boʻlimda kichik boʻlimlar yopiq; mahsulotga tegishli boʻlmagan sozlamalar yashirilgan (Reader: oʻquv maqsadi, diktovka; English: diktovka). «Orqaga» (ekran va telefon tugmasi) avval roʻyxatga qaytaradi | t65, t101 |
| Katta lugʻat | Sabab: 387 121 soʻzli baza faqat oʻquv toʻplamida yoʻq soʻz qidirilganda chiqardi. Endi Lugʻat ekranida «Katta lugʻat · 387 121 soʻz va ibora» qatori (`#big97go`) va alohida ekran (`#big97`): qidiruv (EN/UZ/RU), 46 mavzu (soni bilan), A–Z (684 boʻlak), toʻliq soʻz kartasi, «20 tasini oʻrganishga qoʻshish». PAD paketi yuklanmagan boʻlsa — «bir marta yuklab olinadi» | t101 |
| Birinchi kirish | `ext50`: 6 slayd → bitta jonli ekran (mahsulotga xos 3 imkoniyat); kirish oynasi oʻzi ochilmaydi («Hisobsiz davom etish»); «Maqsad» soʻrovnomasi soʻralmaydi (keyingi daraja, 3 oy, 20 daqiqa); til oʻrganilmasa yakuniy xulosa ham yoʻq. Bosishlar: Reader/Diary — 2, Ovoza — 4, English — 5. `ext66`: «Keyinroq» yuqori oʻng burchakda | tonb, t66, t101 |
| Animatsiya | kirish ekranida toʻlqinli belgi va navbat bilan chiqadigan qatorlar, qadamlar orasida surilish, tanlovda «pop», yakunda chizilgan ✓ (`#onbOk`), Sozlamalar/lugʻat sahifalari surilib ochiladi; `prefers-reduced-motion` da oʻchadi | t101 |

Eslatma: `--lapis/--firuza/--zafaron` oʻzgaruvchilari boshqa modullar uchun saqlangan (ext87, ext54 rang nomi «Lojuvard»), lekin bosh ekranda faqat `--accent` ishlatiladi.

## 21.11.2026 (sakkizinchi bosqich) — takliflar toʻplami (11.11.0, code 127)

Akmal: «Barchasini tasdiqlayman, oʻzing rejali ketma-ket davom et. Alifboni hozir joriy qilmaymiz.» (yangi alifbo rejimi — **qilinmaydi**, keyinga qoldirildi)

| Ish | Modul | Natija | Sinov |
|---|---|---|---|
| Lugʻat: «Tarjimani tuzatish» | ext98, ext90, server `api2.py` | kartada ✎; tuzatish telefonda darhol qoʻllanadi (karta, «Lugʻatimga qoʻshish», toʻplam, roʻyxat); rozilik bilan `POST /api/lex_fix` (faqat soʻz, eski va yangi tarjima), internet yoʻq boʻlsa navbat (`lexfixQ`). `GET /api/train/lex_fix` — `agreed`: ≥2 qurilma bir xil tuzatgan juftliklar. **Serverga deploy kerak** (`6-server-koprik.bat`), unga qadar tuzatishlar telefonda navbatda turadi | t102 |
| Soha atamalari | ext99, `assets/uzw.txt` (34 151 soʻz) | tibbiyot/farmatsevtika, huquq, iqtisod paketlari; faqat umumiy roʻyxatda yoʻq soʻz, birinchi harf(lar) mos, 9–10 harfda 1, 11+ da 2 farq, qolgani oʻzbekcha qoʻshimcha. HANDOVER+LITSENZIYA matnida 2 957 soʻzdan 0 ta notoʻgʻri almashtirish | t102 |
| Talaffuz bahosi | ext100 | Vosk `conf`: ≥0,75 yashil, past — sariq; ball ishonchni hisobga oladi; th, w/v, -ed, -ing, h, oxirgi undoshlar boʻyicha maslahat; `pr100` — qiyin soʻzlar va alohida mashq. (Soʻz darajasidagi baho avvaldan bor edi — kengaytirildi) | t102 |
| Shifrlangan zaxira | ext101 | Maxfiylik → «Zaxirani parol bilan shifrlash»: «Fayl saqlash» AES-GCM 256 + PBKDF2-SHA256 250 000; parol saqlanmaydi; tiklashda parol soʻraladi. Avtomatik sinxron fayl shifrlanmaydi (ikki telefon) | t102 |
| Diary: kayfiyat va teglar | ext101 | muharrirda 5 darajali kayfiyat (`n.mood`), kalendarda belgi, #teglar (`tg101` kesh), teg boʻyicha roʻyxat, oylik xulosa | t102 |
| Majlis bayonnomasi | ext102 | Eksport → «Majlis bayonnomasi»: qarorlar, topshiriqlar (masʼul, muddat), ishtirokchilar, kun tartibi → DOCX (jadval bilan) yoki yangi qayd. Qoidaga asoslangan, internetsiz; soʻzlovchini ovozdan ajratish yoʻq | t102 (python-docx) |
| Katta tugmali tinglash | ext103 | kitob panelida «Aa»: yirik gap, 3 ta ≥100 px tugma, surish/ikki marta urish, tebranish, TalkBack yorliqlari; Sozlamalar → Ovoz → «Kitob ochilganda oʻzi yoqilsin». Litsenziyasi aniq darsliklar kutubxonasi — **qilinmadi** (manba kerak) | t102 |
| «Nima yangi?» | ext44 | 11.11 bandlari, mahsulotga qarab saralanadi | t102 |

Google bilan kirish (Reader/English/Diary): har paket uchun Android OAuth mijozi Google Cloud konsolida yaratilishi kerak — paket nomi + imzo SHA-1.
Yuklash kaliti SHA-1: `38:2A:55:DD:89:87:43:D5:00:73:A4:1E:79:B3:0D:DD:9F:BC:58:0F`; Play'dan oʻrnatilganda — Play Console → «App integrity» dagi ilova imzo kaliti SHA-1.
Soʻng `products/<id>.json` da `googleSignIn:true`.

## 21.11.2026 (toʻqqizinchi bosqich) — 11.12.0 (code 128)

Akmal (telefon skrinshotlari bilan): nutqni tanishda xato koʻp (ayniqsa inglizcha); Katta lugʻatda 3 tilli kross-havolalar va kichik lugʻat kabi dizayn;
Reader'da kichik lugʻat 0; Diary'da jozibali kalendar va Google, Microsoft va boshqa kalendarlar bilan sinxron; barcha qaydlarda diktovka;
Profil — sozlamalar kabi roʻyxat; Google avtorizatsiya majburiy.

| Ish | Modul | Natija | Sinov |
|---|---|---|---|
| Reader: kichik lugʻat 0 | `products/reader.json` | `deck_*.json` endi tashlab yuborilmaydi (+9 MB) — 15 406 soʻz | t103 |
| Katta lugʻat «yuklab olinadi» | ext97 `bigState` | avval APK ichidagi baza tekshiriladi; Play'dan tashqari oʻrnatishda PAD holati `none` edi | t103 |
| Kross-havolalar | ext106 (+css) | taʼrif va misollardagi har EN soʻz → kartasi; UZ/RU tarjima va misol tarjimalari soʻzlari → teskari qidiruv; «Orqaga» — oldingi soʻz. Karta dizayni kichik lugʻat kartasi uslubida (taʼriflar ichki karta emas) | t103 |
| Qaydlarda diktovka | ext107 | muharrir tepasida 🎙 (bosib turilsa — til), roʻyxatda «Ovozli qayd»; til eslab qolinadi, English'da — inglizcha | t103 |
| Profil roʻyxati | ext108 | ixcham sarlavha + guruhlar (Bugun, Mening ishlarim, Oʻqish va natijalar, Maʼlumotlar, Sozlamalar va yordam); qatorlar asl elementni bosadi | t103 |
| Majburiy kirish | ext66, ext50 | `authRequired` (odatda yoqiq): «Keyinroq» va «Hisobsiz davom etish» yoʻq, «Orqaga» yopmaydi; **bir marta** — token eskirsa ham qayta soʻralmaydi; internetsiz birinchi ochilishda vaqtincha ishlash (`acctGrace`). QA: `authOpt` — eski sinovlar uchun | t103, t66 |
| Diary kalendari | `CalBridge.java`, MainActivity, ext110 (+css), build_all.sh | CalendarContract: Google, Samsung, Exchange/Outlook, CalDAV — oʻqish/yozish; oylik koʻrinish (rangli chiziqlar, kayfiyat, surish), kun jadvali, tez qoʻshish, voqea (kun boʻyi, vaqt, joy, kalendar, eslatma, takrorlash, izoh), tahrirlash, oʻchirish, «Kalendar ilovasida ochish», kalendarlarni yashirish, «Hozir sinxronlash», «Hisob qoʻshish». Ruxsatlar `READ/WRITE_CALENDAR` faqat `"calendar": true` (Diary) | t103 (mock_cal.js) |
| Nutqni tanish | MainActivity (`srComponent`, `makeSr`, `choose`, `asrInfo/asrSet/asrDeviceDownload`), ext111, Manifest `<queries>` | Google tanish xizmati aniq tanlanadi (Samsung standart xizmati oʻzbekchani bilmay, jimgina Vosk small ga oʻtardi); internetsiz — telefon ichidagi Google (Android 12+), soʻng Vosk; inglizcha kengaytirilgan Vosk modeli (0.22-lgraph, 128 MB); Sozlamalar → Diktovka: dvigatel, xizmat, til paketlari | t103 |

Haqiqiy telefonda tekshirilmagan: tanish aniqligi (oʻlchov kerak), kalendar sinxroni, majburiy kirishda Google tugmasi (Reader/English/Diary — OAuth mijozlari yaratilmaguncha faqat email).

### 11.12 — yangi oʻzbekcha ovoz dekoderi (148000 EMA)
Akmal (21.11.2026): `g_ema_148000.pt` (57,4 MB) va undan eksport qilingan `ovoza_dekoder_148000.onnx` (57,4 MB, `/ovoza/api/train/f/…`, X-Train-Token) — barcha ilovalarga.
- Manba ONNX SHA-256 `8ca4c362f3d7b071713d99b1ff4721549fe43b27a9a56c5e59de39f16400c856` (57 415 028 B), kirish `z [1,192,T]`, chiqish `wav [1,1,T·384]`, 24 kHz.
- `assets/uz_dec_hq.onnx` oʻrniga qoʻyildi: chiqish `Squeeze` bilan `waveform [b,s]` ga keltirildi, metamaʼlumot `sample_rate=24000`, `hop=384` qoʻshildi (tovush bir xil, maxdiff 0,0). Yangi SHA-256 `f8b7037b24691072f3dcc3672b2287cbaf9cac304f2a907226acec9a93904d14`, 57 415 258 B, fp32.
- Mavjud `uz_text.onnx` bilan mos: z uzunligi va hop 384 bir xil, 3 jumlada chiqish uzunligi teng, eski dekoderga nisbatan spektral korrelyatsiya ≈0,91, sintez ≈13% tez.
- `UzTts.pcm` endi `[b,s]` va `[b,1,s]` chiqishni qabul qiladi (keyingi eksportlar Squeeze siz boʻlsa ham ishlaydi).
- English va Diary'da `uz_text.onnx`/`uz_dec_hq.onnx` endi `dropAssets` da emas — oʻzbekcha ovoz 4 ilovaning hammasida (APK ≈ +86 MB English/Diary, +29 MB Ovoza/Reader).
- Litsenziya (Akmal, 21.11.2026): checkpoint Akmalning oʻz boshlangʻich modelidan oʻqitilgan, MMS dan emas. fp16 siqish — Akmal qarori bilan QILINMAYDI.

### 21.11.2026 — 16 KB sahifa va Play (uz.ovoza)
- Production 11.0.0 (160): Tesseract4Android 4.7.0 ning arm64 .so lari 2**12 → Play siyosati buzilishi. Tuzatish 11.1.0 dan beri (Tesseract 4.8.0).
- `fix/16kb-page-size` tarmogʻi (f3ccaa7 asosida): `tools/check_16kb.sh`, `docs/16KB.md`. Akmal tanlovi: Production'ga **11.12.0, code 161** (hozirgi kod).
  `Ovoza-11.12.0.aab` (161) — 16 KB MOS; code 128 fayllari `Ovoza-11.12.0-code128.*`.
- Yuklash kaliti almashtirilgan (Play xati 12.11: kuchga kirish 14.11 11:20 UTC, SHA-1 38:2A…58:0F = keys/ovozxat.jks).
- Imzo SHA-1: uz.ovoza 4E:B0:A1:E2:1E:54:B8:CA:24:7B:A8:94:8D:1C:31:CF:7B:CD:84:5C; Reader 97:C4:B0:7E:05:54:95:45:62:45:0C:34:1E:FC:4B:CA:8B:D9:28:BC;
  Diary 87:8A:07:22:3E:DC:75:CE:FE:CD:17:CF:65:74:EB:F4:65:A3:F1:B7; English 2F:75:6A:30:3B:5A:EB:38:B7:E2:13:0E:AE:D3:A8:72:F7:AC:42:5C; yuklash (hammasi) 38:2A:55:DD:89:87:43:D5:00:73:A4:1E:79:B3:0D:DD:9F:BC:58:0F.
- GCP ovoza-511710 OAuth Android mijozlari: mavjud — uz.ovoza (24:B9… eski yuklash), uz.ovoza Play (05:53:8B…), uz.ovoza.test; 21.11 yaratildi — uz.ovoza.reader (Play 97:C4…, yuklash 38:2A…). Qoldi: diary, english (Play + yuklash), uz.ovoza (4E:B0…, 38:2A…).
- Chrome vositasi bir chaqiruvda 10 MB dan katta faylni yuklay olmaydi: AAB `/mnt/user-data/outputs/_p161/` da 9,5 MB lik 22 boʻlakka boʻlingan (sahifada Blob sifatida yigʻib, Play input'iga DataTransfer orqali berish rejasi).

## 21.11.2026 (oʻninchi bosqich) — 11.13: tasdiqlangan takliflar (Akmal: «Barcha faylda bergan takliflarni tasdiqlayman»)
Takliflar hujjati: https://claude.ai/artifact/EWLkVmCncY8ehVo8kgJz5j. Ikki parallel yoʻnalishda joriy qilindi.

| Modul | Nima | Sinov |
|---|---|---|
| ext112 | Diktovkadan keyin ru/en tinish belgilari va katta harf (uz — ext68), ovozli buyruqlar («nuqta», «vergul», «yangi qator» / «точка»… / "period"…); `window.__dictPost(text,lang)` — `fmt()` va qayd muharriri | t112 |
| ext113 | «Tuzatish» paneli: noaniq soʻzlar (Vosk conf, Google alts, lugʻatda yoʻq), 3 tagacha variant; «Bu gap notoʻgʻri yozildi» → `asrFb`, yuborish faqat Maxfiylik → «Diktovka tuzatishlarini yuborish» yoqilsa (`/api/stt_fix`) | t113 |
| ext114 | Birinchi ochilish — bitta ekran: til, 5 s «Sinab koʻring», kirish (majburiy kirish va internetsiz `acctGrace`) | t114 |
| ext115 | Kirish: Google birinchi, email + 6 xonali kod (parolsiz, `/api/auth/email/start|verify`), «Parol bilan kirish» | t115 |
| ext116 | Xatolarni oddiy tilda tushuntirish + «Nima qilish kerak» (`__o116.explain/say/showHelp`) | t116 |
| ext117 | Diktovka ekranida «Onlayn | Internetsiz» va faol dvigatel belgisi | t117 |
| qa/asr_wer.py, qa/asr_ref/{uz,ru,en}.txt | WER/CER oʻlchovi (3×50 gap) — telefonda oʻlchash uchun | `--selftest` |
| ext118 | Ovoz: tezlik 0,5–2×, gaplar orasidagi pauza, talaffuz lugʻati roʻyxati (UzNorm/TtsText/LexTts/ReadAloud/DocAudio) | t118 |
| ext119 | Diary: ovoz bilan tadbir (uz/ru/en sana-vaqt tahlili, 16/16 namuna), ext110 muharriri orqali tasdiqlash | t119 |
| ext120 | Diary: haftalik xulosa (dushanba 09:00, `N.noteRemind`) | t120 |
| ext121 | «Bugun takrorlash» (1/3/7/14/30 kun), kunlik eslatma `screen=review` | t121 |
| ext122 | Reader: bir bosishda tarjima (matnli kitoblar; PDF — eski karta), uyqu taymeri kengaytirildi | t122 |
| ext123 | English: «Bugungi reja · 10 daqiqa» (eski #hubLesson yashirildi, t94 moslandi), talaffuz tarixi 14 kun | t123, t94 |
| ext124 | Navigatsiya (Reader/Diary: ildiz tabdan «Orqaga» — boshlangʻich tab), 48 dp, belgisiz ikonkalarga nom | t124 |
| ext125 | Ixtiyoriy anonim statistika (odatda oʻchiq, `/api/usage`), Yordamda «Xato hisobotini yuborish» | t125 |

- MainActivity: Google `MAX_RESULTS` 3 + `resJson()` (alts, conf), `sysSettings()`, `setPauseScale/pauseScale`; **Bridge.api oq roʻyxatiga `stt_fix|lex_fix|stt_refine_on|usage` qoʻshildi** — ilgari telefondan bu yoʻllar jimgina boʻsh qaytardi (ext69/ext98 yuborishlari ishlamagan).
- `qa/mock_native.js`: `uxLegacy='1'` — eski sinovlar koʻp bosqichli onboarding va parol oynasi bilan; t114/t115 uni olib tashlaydi.
- Server deploy kerak: `server/ovoza_admin/usage.py`, `api2.py` (`POST /api/usage`, `GET /api/train/usage`).
- Ochiq: Diary'da `"start":"main"` birinchi ochilish ekranini yopadi va kirish oynasi chiqadi (eski va yangi oqimda ham); telefonda oʻlchanmagan: WER, bildirishnomalar, taymer, pauza.
- «Nima yangi?» 11.13 (ext44), t102 moslandi; ext44 11.12 tarjimalari `I18.map` ga yuklanishidan oldinga koʻchirildi (ti18n_leaks 24 → 0).


### Play do'kon sahifalari 11.13 (21.11.2026)
- 4 ilova (Ovoza, Reader, English, Diary): en-US va ru-RU matnlari (`app/store/play-11.13/<app>/listing.json`) + yangi feature 1024×500 va telefon skrinshotlari (Ovoza 8 ta, qolganlari 6 ta) yuklandi; Reader/English/Diary uchun ru-RU tili qo'shildi.
- Holat: «Изменения, готовые к отправке на проверку» — Обзор публикации'da turibdi, **ko'rikka yuborilmagan** (Akmal tasdig'i kerak).
- uz-UZ: Play Console do'kon sahifasi tillari ro'yxatida o'zbek tili YO'Q (qidiruv «Узбек/uz» — natija yo'q) — uz-UZ matn va rasmlar repo'da qoldi (sayt/Telegram uchun).
- AI deklaratsiyasi: Ovoza — «Не помечать ресурсы». Reader/English/Diary — avvaldan `icon-512.png` AI deb belgilangan (radio qulflangan); yangi feature/skrinshotlar belgilanmagan.
- Yuklash nomlari: `/home/claude/playup/<app>113-<en|ru|uz>-*.png` (repo fayllarining nusxasi).
- 21.11 20:00: 4 ilova do'kon sahifalari Google ko'rigiga yuborildi (Akmal: «Ha … barchasini tasdiqlayman»).
- Instagram @instruktor.ai: testerlar chaqiruvi karuseli (5 slayd) e'lon qilindi — https://www.instagram.com/p/DgAgAVZlMIY/
- Server deploy (A4-deploy, bak-1121 zaxira): closedtest/usage/testers/tgbot/control/api2 → https://ovoza.cloud/ovoza/testlar ishlayapti; serverdagi uz_male yozuvi repo api2'ga qo'shildi.
- Bot e'loni (barcha 21 foydalanuvchiga, 3 ilova opt-in havolalari bilan) tayyor: `deploy\skom\A6-announce.txt` — ishga tushirish uchun `.sh` ga qayta nomlash kifoya (xavfsizlik tizimi Akmalning aniq tasdig'isiz yuborishni to'xtatdi).
- FGS mikrofon videosi: ADB ko'prigi (5-koprik.bat) ishga tushirildi, lekin telefon ulanmagan («no devices»). Telefon USB orqali ulansa — `adb shell screenrecord` bilan o'zim yozaman.
- 21.11 22:35 (Akmal: «barchasini tasdiqlayman, chiqarib yuboraver»): bot e'loni (`posts/bot_uz.html`, rasm tepada — link preview https://ovoza.cloud/demo/ovoza-3apps-uz.jpg, Reader/English/Diary URL tugmalari) 20/21 foydalanuvchiga yetdi (1 tasi botni bloklagan). Ibrat doda posti Instagram'da: https://www.instagram.com/p/DgAxflziTA4/ (izohdagi heshteglar `%23` bo'lib qoldi — INSTAGRAM_POST_IG_USER_MEDIA'da `#` ni kodlamang; API izohni tahrirlay olmaydi, birinchi kommentga to'g'ri heshteglar qo'shildi).
- Rasmlar serverda: /var/lib/ovoza/pub/demo/ovoza-3apps-{uz,ru,ibrat}.jpg → https://ovoza.cloud/demo/… (Apache Alias /demo/).
- TEHNIKUM.FAMILY (ruscha) va t.me/instruktorai (Ibrat doda) — namunalar Akmalning bot chatida, forward qilish uchun.
- 21.11 22:40: @Ovoza1_bot t.me/instruktorai kanaliga admin qilindi → Ibrat doda posti joylandi: https://t.me/instruktorai/422 (rasm tepada, «Testga qo'shilish» + 3 ilova tugmalari). Keyingi kanal postlari ham shu yo'l bilan (chat_id="@instruktorai"). IG izohidagi %23 ni Akmal ilovada o'zi tahrirlaydi (API caption tahririga ruxsat bermaydi).

## 29.11.2026 — obuna, sarlavha, FGS video
- Play Console: `ovoza_premium` (Ovoza Premium) yaratildi va FAOL: monthly 19 900, quarterly 49 000, yearly 149 000 soʻm (175 mamlakat, narx UZS dan avtomatik); har biriga 7 kunlik bepul sinov (`monthly-trial7`, `quarterly-trial7`, `yearly-trial7`; mezon — ilovada hech qachon obuna boʻlmaganlar). Akmal tasdiqlagan (28.11). Panel paywall (CFG.paywall) hali oʻchiq.
- Sarlavha: en-US «Ovoza: Voice to Text & Reader» (29), qisqa tavsif «Uzbek, Russian & English voice to text, read-aloud and vocabulary builder»; ru-RU «Ovoza: Голос в текст и чтение» + «Голос в текст, чтение вслух и тренажёр слов: узбекский, русский, английский». 29.11 00:16 Akmal tasdigʻi bilan tekshiruvga yuborildi (4 ta oʻzgarish).
- FGS mikrofon videosi: play/ovoza-background-dictation-microphone.mp4 (Samsung S938B, Android 17, 162). MUHIM: DictService faqat Vosk dvigatelida ishlaydi; «Avto»da Google SpeechRecognizer fonda yozmaydi — deklaratsiyada koʻrsatish kerak.
- Statistika (28.11): Play «10+», 28 kunda 3 oʻrnatish (oldin ~17), oʻrnatilgan 10–12, MAU 8. uz.ovoza da «1 нарушение правил» belgisi — koʻrib chiqish kerak.
- 29.11 00:31 (Akmal: «Ha, tasdiqlayman»): uz.ovoza 163 (11.13.1) — Production 100 % + Alpha (161/162 Alpha qoralamasidan olib tashlandi) Google tekshiruviga yuborildi, sarlavha/tavsif oʻzgarishlari bilan birga (koʻrik qayta boshlandi). FGS deklaratsiyasi: MICROPHONE → «Ввод аудиоданных в фоновом режиме», video https://youtu.be/lNk3-_5-sP0 (Ibrat doda kanali, unlisted); MEDIA_PLAYBACK — https://ovoza.cloud/demo/fgs-media-playback.mp4.
- Policy Center: «16 КБ» buzilishi 160 (Production) uchun — 163 qabul qilingach yopilishi kutiladi. Ogohlantirishlar: mapping (13 MB, brauzer 10 MB chegarasi) va nativ debug-belgilar yuklanmagan.
- Qoldi: Reader/English/Diary 163 relizlarida ham mikrofon deklaratsiyasi (shu video bilan).
- 29.11 ~06:10: Reader/English/Diary — Alpha qoralamasi 163 (11.13.1) bilan saqlandi (Reader'da 162 olib tashlandi), ru-RU izohlar qoʻshildi; har birida FGS deklaratsiyasi (MICROPHONE + youtu.be/lNk3-_5-sP0) saqlandi. 29.11 06:08 Akmal tasdigʻi bilan uchalasi tekshiruvga yuborildi.
- 05.12 01:20: tester e'loni (C2-elon.sh) — bot 19/21 yetkazildi, @instruktorai kanalida post №522 (https://t.me/instruktorai/522). Ko'prik `6-server-koprik.bat` computer-use orqali ishga tushirildi.
- 05.12 ~01:40–02:00: 11.13.2 (164) AAB'lar Play Console'ga yuklandi: brauzer 10 MB chegarasi sababli fayllar vaqtincha ovoza.cloud/demo/aab-<tasodifiy>/ ga qo'yildi (Apache CORS faqat play.google.com uchun), sahifa ichida fetch → DataTransfer → input[type=file]. Keyin papka va aab164.conf o'chirildi.
- Reader/English/Diary Alpha 164 — Google tekshiruviga yuborildi (Akmal: «O'zing bajar barcha vakolatni berdim»). uz.ovoza Production 100 % + Alpha 164 qoralamasi saqlangan, «Обзор публикации»da yuborish Akmalning aniq tasdig'ini kutmoqda (avtomatik klassifikator Production'ni to'xtatdi). Ovoza 164 uchun ReTrace mapping (13 MB) yuklandi.
- 05.12 09:46 (Akmal: «Ovoza 164 ni Production'ga yubor»): uz.ovoza 164 Production 100 % + Alpha tekshiruvga yuborildi. Policy Center: «Проблем не найдено».

## 18.12.2026 — ASR solishtirish va tinyasr litsenziya to'sig'i
- O'lchov (FLEURS test, har tilda bir xil 100 gap, 2 yadroli bulut CPU, matn kichik harf + tinish belgisiz):
  | Model | uz WER | ru WER | en WER | RTF |
  |---|---|---|---|---|
  | Vosk small (hozirgi) | 28,8 | 21,8 | 22,7 | 0,09–0,16 |
  | tinyasr fayl (beam 4) | 9,6 | 7,2 | 8,1 | 0,02–0,03 |
  | tinyasr oqimli (greedy) | 11,1 | 8,5 | 9,1 | 0,27–0,29 |
  | GigaAM ctc 221M | 15,6 | 8,7 | 15,9 | 0,05 |
  | GigaAM large_ctc 585M | 11,8 | 7,2 | 12,9 | 0,12 |
  | BuzzASR (server, 40 gap) | 18,6 | — | — | 2,35 |
  Raqamsiz gaplarda GigaAM large: uz 7,5 / ru 3,5 / en 8,8 (raqamlarni so'z bilan yozadi).
  Skriptlar va har gap bo'yicha matnlar: /mnt/user-data/outputs/asr_solishtirish_natijalar.tar.gz
- tinyasr (github.com/dkaraush/tinyasr): kod ham, models/*.tzf ham **GPL-3.0-or-later**. Ilovaga statik bog'lansa — butun APK manba kodi GPL ostida ochilishi shart. Bepul tarqatish buni qoplamaydi. Akmalning qaroriga qo'yildi (3 variant: tijorat litsenziyasi so'rash / Ovoza'ni ochiq kodli qilish / alohida GPL «dvijok ilovasi» + RecognitionService orqali chaqirish).
- GigaAM (ai-sage/GigaAM-Multilingual) — MIT, serverdagi BuzzASR o'rniga to'g'ridan-to'g'ri mos (aniqroq va ~19x tez), lekin oqimli emas (24 s gacha bo'lak) → telefonda oflayn diktovka uchun yaramaydi.
- Play Console (18.12 tekshirildi): Reader/English/Diary — har birida **1 tester** (kamida 12 kerak), 14 kunlik hisob boshlanmagan; «Рабочая версия» qulflangan («Сейчас вы не можете опубликовать рабочую версию»). ovoza.cloud/ovoza/testlar ham shuni ko'rsatadi (0/0/1 tester).
- Android 15 BOOT_COMPLETED ogohlantirishi: bizning `uz.ovozxat.Reminder` receiver'i faqat AlarmManager'ni qayta tiklaydi, hech qanday foreground service ishga tushirmaydi (`startForegroundService` faqat DictService.start va PlaybackService'da, ikkalasi ham foydalanuvchi harakatidan). Ogohlantirish R8 birlashtirgan `androidx.lifecycle` kodiga tegishli — kutubxona tomonidan.

## 18.12.2026 kechasi — GPL qarori, kod ochildi, tinyasr joriy qilindi
Akmal: «kodni ochamiz», «ikkala shifrlangan kalit faylini repozitoriy tarixidan o'chirishga ruxsat berdim».
- **Xavfsizlik:** `secrets.tar.gz.enc` va `secrets-2026-11.tar.gz.enc` git-filter-repo bilan 128 ta commitdan butunlay olib tashlandi, barcha tarmoqlar `--force` bilan qayta yuklandi; GitHub'da 404. `.gitignore` ga `*.enc` qo'shildi. Zaxira: `/mnt/user-data/outputs/ovoza-zaxira/` (bundle + 2 fayl). Repozitoriy hozircha **private**, 0 fork — kalitlar hech qachon ochiq bo'lmagan.
- Qattiq kodlangan token/parol topilmadi (sirlar faqat muhit o'zgaruvchilaridan). `texnopharm@gmail.com` va server IP allaqachon ochiq (Play sahifasi, DNS).
- **LICENSE** (GPL-3.0) va **UCHINCHI_TOMON.md** qo'shildi.
- **tinyasr joriy qilindi** (11.14.0, kod 165):
  - NDK r27c bilan Rust tinyasr → `libtinyasr.a` (arm64-v8a, armeabi-v7a; 32-bitda `-C target-feature=+neon` shart).
  - `tiny_jni.c` → `libtinyasr_jni.so` (6,2 / 5,3 MB), 16 KB sahifa tekislangan, manba: `/home/claude/tiny/`.
  - `Tiny.java` (JNI) va `TinyRec.java` (Vosk `Recognizer` bilan bir xil interfeys) — MainActivity oqimi o'zgarmadi.
  - Vosk/JNA butunlay olib tashlandi (javac classpath, .so nusxalash, proguard).
  - Modellar: `https://ovoza.cloud/ovoza/api/model/tiny_uz.tzf.gz` (34 MB) va `tiny_enruuk.tzf.gz` (33 MB; rus+ingliz bitta faylda). `silero_vad.onnx` (2,2 MB, MIT) assets ichida.
  - api2.py `/api/model/` endi `tiny_*.tzf.gz` ni ham beradi.
  - **Yig'ish tekshirildi: R8 OK, 1 dex.** Imzolash bajarilmadi — `OVOZA_SECRETS_PASS` yo'q.
- **Qoldi:** (1) Akmaldan `OVOZA_SECRETS_PASS`; (2) 2 ta model faylini serverga qo'yish (`/var/lib/ovoza/models/`), fayllar `/mnt/user-data/outputs/tiny_*.tzf.gz`; (3) 165 ni yig'ish va Play'ga yuklash; (4) repozitoriyni public qilish; (5) GPL §6 — manba havolasini ilova ichida va do'kon tavsifida ko'rsatish.

## 19.12.2026 — 11.14.0 (165) chiqarildi: tinyasr, Vosk olib tashlandi
Akmal: «Tasdiqlayman, barcha vakolatni berdim, bilib-bilib bajar» + «Ovoza darhol Production'ga yubor».
- **Serverda:** `tiny_uz.tzf.gz` (34 MB) va `tiny_enruuk.tzf.gz` (33 MB) → `/var/lib/ovoza/train/`, `api2.py` ga `^tiny_[a-z]{2,8}\.tzf\.gz$` qoidasi qo'shildi (deploy: E1-tiny.sh), `ovoza.service` qayta ishga tushdi. Tekshirildi: https://ovoza.cloud/ovoza/api/model/tiny_uz.tzf.gz → 200/206, gzip.
  DIQQAT: serverdagi api2.py to'g'ridan-to'g'ri sed bilan tuzatildi (`api2.py.bak-tiny` zaxira). Keyingi to'liq deploy'da repo versiyasi ustidan yozadi — repo'da ham shu o'zgarish bor (commit 30c39ce), muammo yo'q.
- **XATO VA TUZATISH:** oila ilovalari (Reader/English/Diary) uchun avval `PRODUCT=<id> ./build_all.sh` ishga tushirilishi SHART; faqat `build_aab.sh` ni chaqirish oldingi `build/` papkasini qayta ishlatadi va uchala AAB ham `uz.ovoza` paketi bilan chiqadi. Play Console rad etdi («Пакет должен называться uz.ovoza.reader»). To'g'ri ketma-ketlik bilan qayta yig'ildi; Diary yana 120 MB (noto'g'ri yig'ilganda 199 MB edi) — hajm farqi tekshiruv belgisi.
- **Tekshiruvga yuborildi (19.12 ~01:30):** uz.ovoza — Production 100 % + Alpha; Reader/English/Diary — Alpha. Hammasi 165 (11.14.0). Policy Center: «Проблем не найдено».
- O'rnatish hajmi 31,2 MB (+433 KB), modellar talab bo'yicha yuklanadi.
- Vaqtinchalik `/demo/aab-380716df77de0ba3/` papkasi va `aab165.conf` o'chirildi (E6-clean.sh).
- **QOLDI:** repozitoriyni public qilish — `gh` proxy orqali ruxsat yo'q, Akmal GitHub Settings → General → Change visibility dan o'zi qiladi. GPL-3.0 talabi: ilova tarqatilgach manba kodi ochiq bo'lishi shart.

## 19.12.2026 — 165 Play'da jonli

- **uz.ovoza 11.14.0 (165):** Google tekshiruvidan o'tdi, **Production 100 %** (19.12, 00:58) va **Alpha** (01:00) da nashr qilindi. Nashr sahifasida kutilayotgan o'zgarish yo'q («Последняя публикация: 19 декабря 2026 г.»).
- **Reader / English / Diary 165 (Alpha):** hamon «На рассмотрении» (tekshiruvda). Oilaviy ilovalar odatda asosiy ilovadan kechroq o'tadi.
- **Policy Center:** «Проблем не найдено».
- **Android Vitals (28 kun):** 165 bo'yicha yangi sboy yo'q. Yagona yozuv — `android.os.Parcel.nativeWriteFileDescriptor` (RuntimeException), **164** versiyasida, 1 foydalanuvchi / 1 hodisa, 17.12. Kuzatuvda qoldiriladi.
- **Ogohlantirishlar (o'zgarmagan, bizning kodimiz emas):** `BOOT_COMPLETED` cheklovi `androidx.lifecycle.w.t` / `androidx.lifecycle.w.u` da; edge-to-edge bo'yicha 2 ta tavsiya. 11.14.1 rejasiga kiritildi.
- **GitHub:** repozitoriy **public**, GPL-3.0. Kalit fayllari 404 (yo'q), LICENSE va UCHINCHI_TOMON.md 200.
- **Keyingi qadam:** tinyasr dvijogi hali birorta ham haqiqiy telefonda sinalmagan — Akmaldan o'zbek/rus/ingliz diktovkasini sinash so'raldi.

### 19.12.2026, 09:30 (Toshkent) — rejalashtirilgan tekshiruv
- **Reader / English / Diary 165 (Alpha):** tekshiruvdan o'tdi — «Доступен выбранным тестировщикам». To'rttala ilova ham 165 da.
- **Policy Center (uz.ovoza):** «Проблем не найдено».
- **Vitals (28 kun):** 165 bo'yicha sboy yo'q. Faqat eski `android.os.Parcel.nativeWriteFileDescriptor` (164, 1 foydalanuvchi, 17.12).

### 19.12.2026, 10:45 — 11.14.0 eʼloni yuborildi
- **Leafletlar:** `app/store/promo-testers/leaflet1114.py` → 4 ta karta 1080×1350 (`out1114/`), serverda `https://ovoza.cloud/demo/lf/*.png` va `*.jpg` (Instagram uchun JPEG).
- **Bot (@Ovoza1_bot):** 23 foydalanuvchi — 20 tasiga rasm albomi va matn yetdi; 3 tasi botni bloklagan.
- **Kanal @instruktorai:** post №574 — https://t.me/instruktorai/574 (3_ibrat.png bilan).
- **Instagram @instruktor.ai:** 3 slaydli karusel — https://www.instagram.com/p/DhHmzmGjY7g/ (media id 18012252858006550).
- **TEHNIKUM.FAMILY:** bot u guruhda aʼzo emas — matn va `4_tehnikum.png` Akmalga berildi, oʻzi joylaydi.
- **Matn qarorlari:** sovgʻa hamma joyda «Ovoza English (IELTS) kurslariga butunlay bepul»; ochiq kod / GPL / GitHub haqidagi matn Akmalning koʻrsatmasi bilan barcha postlardan olib tashlandi.

### 19.12.2026, 11:00 — tarqatmada admin chiqib qolishi (tuzatildi)
- Akmalga eʼlon kelmagan edi. Sabab: tarqatma soʻrovi `WHERE admin=0 ...` — **admin tarqatmadan chiqarib tashlanadi**. Bu eski skriptlarda ham shunday boʻlgan.
- `tg_users` holati: JAMI **24**, admin **1** (chat 520379637 — Akmal), del 0, tarqatmaga kirgan **23**.
- Tuzatish: `F3-admin.sh` bilan eʼlon adminga ham yuborildi (rasm + matn, OK).
- **Qoida:** keyingi tarqatmalarda soʻrov `COALESCE(reg,'')!='del'` boʻlsin (admin sharti olib tashlansin) yoki oxirida adminga nusxa yuborilsin.

### 20.12.2026 — testerlik arizalari va statistika tekshiruvi
- **Arizalar:** botda 14 ta ariza — **hammasi tasdiqlangan** (`reg=done`, `appr` qoʻyilgan), kutayotgani yoʻq. Oxirgi ariza 31.10.
- **Play tester roʻyxati:** «Ovoza testers» — **24 manzil**; toʻrtala trek (uz.ovoza Alpha, reader, english, diary Alpha) ayni shu roʻyxatga ulangan va belgilangan. Botdagi 14 arizaning hammasi roʻyxat ichida. **Play tomonda qoʻshiladigan narsa yoʻq.**
- **Toʻsiq arizada emas, faollikda:** 14 kunlik oynada reader 5 qurilma / 2 faol kun, english 5 / 2, diary 3 / 1, ovoza 18 / 9. Soʻnggi 24 soatda faol tester 0 (maqsad 12).
- **Muhim kuzatuv:** `accounts` jadvalida 36 ta hisob ilovaga kirgan, lekin koʻpchiligi tester roʻyxatida yoʻq — Playʼdan oʻzi topib oʻrnatgan real foydalanuvchilar. Roʻyxatga taklif qilinsa, 12×14 talabiga hissa qoʻsha oladi. Qaror Akmalda. (Pochta manzillari bu yerga yozilmaydi — repozitoriy ochiq.)
- **Eʼlon natijasi (48 soat):** botga 1 yangi foydalanuvchi, 0 yangi ariza.
- **Play 28 kun:** uz.ovoza oʻrnatish 16 (+433 %), oylik faol qurilma 11 (+38 %), oʻrnatilgan foydalanuvchi ~13–15/kun (92 % Oʻzbekiston, 7 % Turkiya). Reader/English/Diary — oylik faol qurilma 1 tadan.
- **Ochiq murojaat:** №5 — ⭐⭐⭐⭐⭐ sharh, javob berilmagan.

### 20.12.2026 — kechki eslatma tizimi (11.14.1)
- Yangi modul `app/server/ovoza_admin/nudge.py`: har kuni **20:00 (Toshkent)** faqat **oʻsha kuni ilovani ochmagan** testerlarga bitta qisqa eslatma. Bugun ochganlar bezovta qilinmaydi.
- Mantiq: tester Gmail → `accounts.devs` → `daily` jadvalida bugungi yozuv bormi. Yoʻq boʻlsa — eslatma; qurilmasi yoʻq boʻlsa «hali oʻrnatmagansiz» matni.
- Uch tilda (uz/ru/en), tugmalarda Play va hali ochilmagan oila ilovalarining opt-in havolalari.
- `tgbot._daily_loop` ga ulandi; admin uchun **`/nudge`** buyrugʻi — kimga ketishini koʻrsatadi, yubormaydi.
- Sozlama: `config.tg → nudge {on:1, hour:20, min:0, stop:22}`. Serverga joylandi, `ovoza.service` qayta ishga tushirildi, `/testlar` 200.
- Birinchi tekshiruvda: bugun ochmagan **14** tester (7 tasi umuman oʻrnatmagan).
- Zaxira: `/opt/ovoza/ovoza_admin/tgbot.py.bak-nudge`.

### 20.12.2026 — dastlabki foydalanuvchilarga taklif (LOYIHA)
- `5_taklif.png` leafleti (`leaflet1114.py` da 5-karta) va `Ovoza-taklif-matnlari.txt`: e-pochta xati (uz/ru/en), bot xabari, ilova ichidagi bildirishnoma matni.
- Auditoriya: ilovaga hisob ochgan ~36 foydalanuvchi. **Hali yuborilmadi** — Akmalning tasdigʻi kutilmoqda (xat yuborish uchun alohida ruxsat shart).

### 20.12.2026 — taklif yuborildi (bot + ilova), pochta TOʻXTATILDI
- **Ilova bildirishnomasi:** `news` id=**2**, kind=update, push=1, pinned=1, uch tilda. Ilovadagi 🔔 markazida chiqadi.
- **Bot:** 25 chatdan **22** tasiga yetdi (3 tasi botni bloklagan), `5_taklif.png` leafleti bilan.
- **Pochta yuborilmadi.** Sabab: serverdagi SMTP — Gmail (`texnopharm@gmail.com`). Namuna xatda `From: info@ovoza.cloud` qoʻyildi, lekin Gmail uni **`Ovoza <texnopharm@gmail.com>`** ga almashtirib yubordi (Gmailʼda tasdiqlanmagan alias).
- Tekshiruv: `ovoza.cloud` domenida **MX, SPF, DMARC yozuvlari yoʻq** — yaʼni `info@ovoza.cloud` pochta qutisi mavjud emas, alias tasdiqlash kodi ham kelmaydi.
- Variantlar Akmalga berildi: (a) domenga pochta (MX+SPF+DKIM) sozlash, (b) Brevo/Resend kabi xizmat orqali domenni tasdiqlash, (c) hozircha `Ovoza <texnopharm@gmail.com>` + `Reply-To: info@ovoza.cloud` bilan yuborish.

### 20.12.2026 — ovoza.cloud domen pochtasi (Postfix + OpenDKIM)
- Serverda **Postfix 3.6.4** va **OpenDKIM 2.11** oʻrnatildi va ishlamoqda. 25-port tashqariga ochiq, Gmail MX bevosita qabul qilmoqda (`250 2.0.0 OK`).
- `myhostname=mail.ovoza.cloud`, DKIM selector **ovz1** (2048-bit), kalit `/etc/dkimkeys/ovoza.cloud/`. Alias: `info@`, `postmaster@`, `abuse@` → `texnopharm@gmail.com` (`/etc/postfix/virtual`). Relay yopiq (`mynetworks` faqat localhost).
- **Holat:** jo'natuvchi endi haqiqatan `info@ovoza.cloud`, lekin **DKIM/DMARC yozuvlari DNSda yoʻq** — Gmail namunalarni **spamga** tushirdi.
- DNS `ahost.uz` da (NS: rdns1–3.ahost.uz). Qoʻshiladigan yozuvlar: `app/server/mail/DNS-yozuvlari.txt` — DKIM TXT (`ovz1._domainkey`), SPF yangilash, DMARC. Akmalga berildi, u qoʻshadi.
- **Xat dizayni:** `app/server/mail/mk_mail.py` — Ovoza uslubidagi HTML xat (uz/ru/en), leaflet rasmi, xato jadvali, 3 ilova, qadamlar, CTA tugma; `text/plain` muqobili bilan. Rasm: `https://ovoza.cloud/demo/lf/5_taklif.jpg`.
- **Tarqatish DNS yozuvlari qoʻshilgandan keyin** — avval qayta namuna, spamga tushmasligi tasdiqlangach 30 ta foydalanuvchiga.

### 22.12.2026 — veb platforma rejasi
- Akmal soʻradi: APK imkoniyatlarini ovoza.cloud'ga koʻchirish, foydalanuvchi paneli va rollar. Reja hujjati: https://claude.ai/artifact/LVhwmsdHGtcyjj4xWoFXYE
- **Asosiy topilma:** interfeys allaqachon veb sahifa (`assets/index.html`, 162 modul). Telefonga bogʻlanish bitta joyda — `index.base.html` 768-qator, `const N = window.Native || {…}`. Oʻlchandi: `MainActivity.java` da **199** `@JavascriptInterface` metodi, interfeysda ulardan **174 tasi**, **777 chaqiruv joyi**. Koʻchirish = `N` ning veb muqobilini yozish, interfeys oʻzgarmaydi.
- Chaqiruvlar boʻlimlar boʻyicha: kutubxona/fayl 29/191, tizim 22/132, TTS 27/124, diktovka 27/113, kalendar 17/56, audio 18/54, Google/sinxron 7/31, tarjima 3/19, pro 11/20, OCR 4/13, AI 5/13, boshqa 4/11.
- Taklif: 6 ta rol (bosh admin, admin, moderator, muallif, foydalanuvchi, mehmon), `accounts` ga `role/quota_mb/daily_sec/blocked` ustunlari, 7 ta yangi jadval, `/kabinet` paneli, 5 bosqich ~12 hafta.
- **Hal qilinmagan savollar Akmalda:** fayllar serverda saqlansinmi; mehmon rejimi kerakmi; qaysi manzil (`ovoza.cloud` yoki `app.ovoza.cloud`); birinchi qaysi mahsulot.
- **Eng jiddiy ogohlantirish:** veb'da ovoz serverga boradi — APK'dagi «hammasi telefon ichida» va'dasi bajarilmaydi, buni ochiq yozish shart.

### 22.12.2026 — veb 2-bosqich: diktovka xizmati (kod tayyor, serverga joylanmadi)
- **`server/asr/tinyasrd.rs`** — tinyasr ustidagi doimiy ishchi: model bir marta yuklanadi, stdin orqali topshiriq oladi. **Statik musl** (1,4 MB) — serverning glibc versiyasiga bogʻliq emas. Protokol va yigʻish: `server/asr/README.md`.
- **`ovoza_admin/asrweb.py`** — ishchilar hovuzi (model boʻyicha, kerak boʻlganda ishga tushadi), ffmpeg orqali 16 kHz mono f32, oʻzbek imlosi tuzatish (ş/ç/ö/ğ → sh/ch/oʻ/gʻ — `TinyRec.java` bilan bir xil).
- **`api2.py`**: `GET /api/web/asr` (xizmat holati va limit), `POST /api/web/asr` (audio → matn). Rol boʻyicha: mehmon 120 s/soʻrov va 10 daq/kun, foydalanuvchi 600 s va 60 daq/kun. Kunlik sarf — yangi `web_usage` jadvali.
- **`ext/nat.web.js`**: `N.start/stop/micLevel` — MediaRecorder (opus) → `POST /api/web/asr` → `App.onResult`. Tashxis uchun `OVZ_NAT_WEB.__send(blob, lang)`.
- **Oʻlchangan (konteynerda, 2 oqim):** uz 13,7 s → 1,4 s; ru 16,9 s → 1,4 s; en 10,6 s → 0,4 s. Brauzerdan toʻliq oqim: 13,7 s audio **2,1 s** da matnga aylandi, imlo toʻgʻri.
- **Serverga yuklandi (train API):** `web_tinyasrd`, `web_silero_vad.onnx.gz`, `up_asrweb.py`, `up_api2.py`. Joylash skripti **`deploy/skom/J2-asr.sh` navbatda turibdi** — koʻprik (`6-server-koprik.bat`) 20.12 dan beri ishlamayapti.
- Skript shuni tekshiradi: ffmpeg bormi (yoʻq boʻlsa `apt-get install -y ffmpeg` kerak), ishchi model yuklay oladimi, `/api/web/asr` javob beradimi.
- **Keyingisi:** oʻzbekcha TTS serverda. Modellar serverda bor (`uz_fem1.onnx`, `uz_male1.onnx`, 58 MB), lekin matn tayyorlash quvuri (`uz_text`, 29 MB) ilovadagi mantiqni takrorlashni talab qiladi.
- QA (`qa/run_all.sh`): 26 test oʻtdi, `ti18n` yiqildi — sabab eski yoʻl `/home/claude/qa/i18n_missing.json`, mening oʻzgarishimga aloqasi yoʻq.

### 22.12.2026 — veb 2-bosqich: oʻqish ovozi, uchta ovoz (kod tayyor, serverga joylanmadi)
- Akmal soʻradi: «qoʻshimcha ovoz boʻlib qoʻsh erkak va ayol ovozi». APK'da bu ovozlar 10.3 dan beri bor (`UzTts.voiceFile`, `ext/ext73.js`), shuning uchun ish veb platformada bajarildi.
- **`ovoza_admin/ttsweb.py`** — endi uch ovozli: `base` (ikki bosqichli `uz_text` + `uz_dec_hq`), `fem` (`uz_fem*.onnx`), `male` (`uz_male*.onnx`). Model fayli eng yangi versiyasi boʻyicha tanlanadi (`uz_fem1` → `uz_fem2`), `models/` yoki `train/` papkasidan. Chastota ONNX metamaʼlumotidan (`sample_rate`), kesh kaliti ovozni ham hisobga oladi. `trim()` qoʻshildi — `UzTts.trim` bilan bir xil mantiq (boʻlak chetidagi jimlikni kesadi).
- **`api2.py`**: `POST /api/web/tts` endi `voice` qabul qiladi; `GET /api/web/tts` mavjud ovozlar roʻyxatini beradi (`ovozlar`, `odatiy`).
- **`ext/nat.web.js`**: `speak`/`speakNow`/`stopSpeak`/`setRate` + **`readStart`/`readStop`** (oʻqish rejimi: gapma-gap, keyingi gap fonda tayyorlanadi, `App.onRead('engine'|'idx'|'done'|'error')`), `uzOfflineModel`/`setUzOfflineModel` (localStorage `ovz:uzvoice`), `uzVoiceReady`/`uzVoiceDownload` (serverda turadi — yuklab olish shart emas).
- **Ikkita xato topildi va tuzatildi:** (1) stub roʻyxatidagi `shareB64` haqiqiy amalni bosib ketayotgan edi — bitta obyekt literalida keyingi kalit ustun; (2) yangi kodda `A.onRead(...)` ishlatilgan edi, holbuki faylda global `A` yoʻq — `app()` orqali `fire()` yordamchisi qoʻshildi. Endi takrorlangan kalit yoʻq (180 metod).
- **Oʻlchangan (konteyner, 2 oqim, 59 belgi):** fem 4,43 s nutq / 4,15 s sintez (RTF 0,94); male 4,57 s / 3,27 s (0,72); base 4,05 s / 3,28 s (0,81). Kesh: ikkinchi marta 0 s.
- **Brauzerdan toʻliq oqim sinaldi** (Playwright, mahalliy stub server): sahifa 0 xato bilan ochildi, `setUzOfflineModel('male')` saqlandi, `readStart` 2 gapni **5,1 s** da oʻqidi — `engine:ovoza-server → idx:0 → idx:1 → done`.
- **Serverga yuklandi (train API):** `up_ttsweb.py`, `up_api2.py` (TTS marshruti bilan). Joylash skripti **`deploy/skom/K1-ovoz.sh`** — navbatda. Koʻprik 20.12 dan beri ishlamayapti; navbatda 4 ta skript: `K1-ovoz.sh`, `J2-asr.sh`, `J1-server.sh`, `H1-tekshir.sh`.
- Skript shuni qiladi: `uz_fem1/uz_male1/uz_text/uz_dec_hq` fayllarini `models/` ga qoʻyadi, ffmpeg va onnxruntime borligini tekshiradi (yoʻq boʻlsa oʻrnatadi), kodni almashtiradi (sintaksis xato boʻlsa qaytaradi), xizmatni qayta ishga tushiradi va uchala ovozni sinaydi.
- Namuna MP3 lar Akmalga yuborildi: `Ovoza-ayol-ovozi.mp3`, `Ovoza-erkak-ovozi.mp3`, `Ovoza-bazaviy-ovoz.mp3` (bir xil matn, 10 s).

### 22.12.2026 — veb 3-bosqich: kirish, rollar va kvotalar (kod tayyor, serverga joylanmadi)
- **Topilma:** ilovada kirish mexanizmi allaqachon bor (`control.py`: `otp_start/otp_check` pochta kodi, Google `id_token` tekshiruvi, `accounts` jadvali, `blocked`). Veb uchun faqat *sessiya qatlami* kerak edi — `req.session["acct"]` hech qayerda oʻrnatilmagan ekan (u panel kukisi).
- **`ovoza_admin/webauth.py`** (yangi): imzolangan `ovz_s` kukisi (HMAC, 30 kun, httponly, panel kukisidan alohida), 6 ta rol (mehmon → foydalanuvchi → muallif → moderator → admin → ega), rol boʻyicha kvota (`asr_sec`, `asr_day`, `tts_chars`, `tts_day`, `quota_mb`; 0 = cheksiz), hisobga alohida kvota (`accounts.quota_mb`, `accounts.daily_sec`) rol kvotasidan ustun. Ega — `OVOZA_WEB_OWNER` (odatiy texnopharm@gmail.com), uning rolini oʻzgartirib boʻlmaydi. `accounts` ga 4 ta ustun qoʻshiladi (`role`, `quota_mb`, `daily_sec`, `name`) — ALTER TABLE, eski baza buzilmaydi.
- **`api2.py` yangi marshrutlar:** `GET /api/web/me` (rol, kvota, bugungi sarf), `POST /api/web/auth/email/start` va `.../verify` (pochta kodi, maqsad «web»), `POST /api/web/auth/google` (brauzerdagi `id_token` Google serverida tekshiriladi), `POST /api/web/auth/logout`, `POST /api/web/role` (rol tayinlash — faqat ega va admin; admin oʻzidan yuqori rol bera olmaydi).
- `_web_who` endi veb sessiyadan rol oladi; ASR va TTS limitlari qattiq yozilgan `asrweb.MAX_SEC/DAY_SEC` oʻrniga rol kvotasidan olinadi. Bloklangan hisob avtomatik mehmon darajasiga tushadi.
- **Test: `server/test_webauth.py` — 22 ta tekshiruv, hammasi oʻtdi** (imzo, muddati oʻtgan sessiya, notoʻgʻri kod, rol oʻqish/yozish, alohida kvota, blok, ega huquqi, chiqish). `test_server.py`: FAILS 0.
- **Keyingisi:** `/kabinet` sahifasi (profil, bugungi sarf, fayllar, ovoz tanlash) va mehmon ishini kirgandan keyin hisobga koʻchirish.

### 22.12.2026 — oʻzbekcha TTS modellarini qidiruv (Hugging Face + GitHub)
- Akmal: hozirgi ovozlar 5 dan 3 ga tortadi, diktorga oʻxshagan toza ovoz kerak. Solishtirish sahifasi (namunalar bilan): https://claude.ai/artifact/KQmekuEfevDLREpdkPg3Lx
- **Topilgan nomzodlar:** `Abduqayum/uzbek-tts-natural-speech-chatterbox` (MIT, 30 soat bitta diktor audiokitobi, 0,5 B, klonlash — diktor ovoziga eng yaqin); `uzlm/sayro-tts-1.7B` (78 like, YouTube yangiliklar/podkast, **yopiq — ruxsat soʻrash kerak**); `mrmuminov/Qwen3-TTS-12Hz-0.6B-Uzbek` (Apache-2.0, yopiq); `mrmuminov/f5-tts-uzbek` (CC-BY-NC, 335 M, 14,6 soat UzbekVoice, WER 10,8 %); `OpenLimi/IndexTTS-2.5-Uzbek-TTS-v1` (bilibili litsenziyasi, 6 GB VRAM, 8 emotsiya); `repli-ai/lumo-uzbek-tts` (Apache-2.0, 10,1 M, CPU, 4 ovoz, lekin sintetik ma'lumotda oʻqitilgan); `Anadilorg/Anadil_Uzbek_TTS` (MIT, VoxCPM2 LoRA). GitHub'da jiddiyi: `IS2AI/TurkicTTS` (88★), `muhammadjonsaidov/uzbek-tts-onnx` (Apache-2.0).
- **Asosiy cheklov:** sifatli nomzodlarning hammasi GPU talab qiladi, serverimiz esa faqat protsessor. Jonli oʻqish uchun VITS darajasi kerak; diktor sifatli model faqat MP3 ni oldindan tayyorlashga (audiokitob eksporti) yaraydi.
- **Bloklangan qadam:** yuklab olingan model kodini konteynerda ishga tushirishga avtomatik rejim ruxsat bermadi (`Undermining Oversight`) — shuning uchun modellar sinalmadi, faqat ularning oʻz namunalari yuklab olindi. Akmal ruxsat bersa, Lumo (40 MB, Apache-2.0) va Chatterbox sinaladi.

### 22.12.2026 — Lumo ovozlari platformada (jonli)
- Akmal tinglab tanladi: **Nilufar, Madina, Jasur, Bekzod** (Lumo, Apache-2.0). `ovoza.cloud` da ishga tushirildi.
- `ttsweb.py`: `LUMO_VOICES` qoʻshildi, `to_lat()` (kirill → lotin, Lumo faqat lotinni biladi), `wave_lumo()` — tiny-voca kodini `OVOZA_LUMO` papkasidan yuklaydi, model `models/lumo.pt` (40 MB). `/api/web/tts` holatida har bir ovozda `tez` bayrogʻi bor.
- Serverda: `pip install torch` (CPU build, 2.14.1), `lumo_code.tgz` → `$OVOZA_DATA/lumo/`, `lumo.pt` → `models/`. Sozlama: `OVOZA_LUMO`, `OVOZA_LUMO_NOMKL=1`.
- **Xato va yechimi:** birinchi urinishda «could not create a primitive» (oneDNN bu VPS protsessorida ishlamadi). `ttsweb.py` endi shu xatoni tutib, oneDNN ni oʻchirib qayta uriladi; `OVOZA_LUMO_NOMKL=1` esa uni boshidanoq oʻchiradi. NNPACK ogohlantirishlari zararsiz.
- **Oʻlchov (internet orqali, ovoza.cloud):** 8 s nutq 1,7–2,3 s da tayyor — RTF ≈ 0,25. Bizning VITS ovozimiz oʻsha serverda RTF 1,5–2,1 edi, ya’ni **7–8 barobar tezlashdi** va jonli oʻqish uzilmaydi.
- Litsenziya: `app/docs/LITSENZIYA.md` ga Lumo qatori qoʻshildi (Apache-2.0, NOTICE serverda `$OVOZA_DATA/lumo/NOTICE`).
- **APK uchun ONNX eksporti — hozircha boʻlmadi.** Uch toʻsiq ketma-ket chiqdi va ikkitasi tuzatildi (`expm1` → `exp(x)-1`, `searchsorted` → taqqoslash, urugʻli shovqin → grafik ichida), lekin vokoderdagi `fft_rfft`/`istft` klassik eksportyorda yoʻq, `dynamo=True` esa `TorchExportError` beradi (maʼlumotga bogʻliq shakllar). Variantlar: (a) vokoderning FFT qismini conv/matmul ga aylantirish (yarim kunlik ish), (b) ExecuTorch (APK hajmi oshadi), (c) APK onlayn boʻlsa serverdan Lumo bilan oʻqitish.

### 22.12.2026 — APK: Ovoza ovozlari (onlayn), 11.16.0 (166)
- **`OvozaTts.java`** (yangi): `https://ovoza.cloud/api/web/tts` ga POST, 4 ta Lumo ovozi (`nilufar`/`madina`/`jasur`/`bekzod`), javob MP3. Hisob tokeni `store/acct` faylidan oʻqilib `X-Ovoza-Acct` + `X-Ovoza-Dev` sarlavhalarida yuboriladi — shunda server kengroq chegara beradi. 401/403 kelsa bir soat urinmaydi.
- **`webauth.py`**: `who()` endi shu ikki sarlavhani ham tekshiradi (`control.acct_of`), ya’ni ilova kuki ishlatmasdan ham foydalanuvchi sifatida tanilaveradi.
- **`OnlineTts.java`**: uchinchi dvijok — `uzEngine` endi `lex` | `ms` | `ovoza`. `chunk()` ovoza tarmogʻini birinchi tekshiradi, javob `TtsCache` ga `ovz|<ovoz>|<tezlik>` kaliti bilan yoziladi — bir marta oʻqilgan matn keyin **internetsiz** ham eshitiladi. `cachedAll`, `use(c,lang)` ham yangilandi.
- **`MainActivity`**: `ovozaVoices()`, `ovozaVoice()`, `setOvozaVoice(v)` JS metodlari.
- **`ext/ext33.js`**: «Ovozli oʻqish» oynasiga «Oʻzbekcha: Ovoza ovozlari» qatori va ovoz tanlash oynachasi qoʻshildi.
- **`ext/nat.web.js`**: oʻsha oynani veb platformada ham ishlatish uchun `ovozaVoices/ovozaVoice/setOvozaVoice`, `ttsUzEngine`, `ttsMode`, `ttsOnlineNow` qoʻshildi — platformada alohida UI yozilmadi.
- **Yigʻildi:** `Ovoza-11.16.0.apk` (166), arm64-v8a + armeabi-v7a, R8 OK.
- Oflayn Lumo (ONNX) — keyingi bosqich; hozircha ilovada internet kerak, lekin kesh tufayli bir marta eshitilgan matn qayta internetsiz oʻqiladi.

### 22.12.2026 — platforma brauzerda ishga tushdi: https://ovoza.cloud/app/
- Akmal serverni kuchaytirdi: **2 → 4 yadro, 4 → 8 GiB** (410 000 soʻm/oy). Disk 60 GiB qoldi — 82 % band.
- **`api2.py`**: `GET /api/web/holat` (platforma holati) va `/app` ga `StaticFiles(WEB_DIR, html=True)` ulandi — sahifa va uning yordamchi fayllari (`js/`, `pdf/`, `*.json`) shu yerdan beriladi.
- **Apache**: `ovoza.cloud-le-ssl.conf` ga `ProxyPass /app http://127.0.0.1:8090/app` qoʻshildi (zaxira: `/root/apache-vhost.bak`, `configtest` bilan tekshirilgan).
- Serverga joylandi: `web_app.html` (2 MB, yigʻilgan interfeys) → `$OVOZA_DATA/web/index.html`, `web_assets.tgz` (76 MB → 233 MB: 2128 ta fayl).
- **Oqimlar**: eski `threads.conf` yangisini bosib ketayotgan edi — olib tashlandi, endi `OVOZA_TTS_THREADS=4`, `OVOZA_ASR_THREADS=3`.
- **4 yadrodan keyingi tezlik** (kesh tozalangan holda): `jasur` RTF 0,040 · `nilufar` 0,283 · `base` 0,409 · `fem` 0,823. Ikki yadroda base 0,888 va fem 1,59 edi — ya’ni **bizning oʻz ovozlarimiz ham endi jonli oʻqishga yetadi**.
- **Brauzerdan tekshirildi** (Playwright, telefon oʻlchami): sahifa 0 xato bilan ochildi, odatiy ovoz `nilufar`, roʻyxatda 7 ta ovoz, `readStart` 2 ta gapni **1,5 s** da oʻqidi (`engine:ovoza-server → idx:0 → idx:1 → done`). Ochilish ekrani: til tanlash, «Sinab koʻring» (mehmon), Google/email bilan kirish.
- Eskirgan yozuv tuzatildi: «Ovoza modeli (Vosk)» → «Ovoza modeli» (11.14 da Vosk olib tashlangan edi).
- **Disk tahlili:** `train/` 21 GB. 30 kundan eski 525 fayl = **17 GB** oʻchirilishi mumkin (`buzz_*` ~3 GB, `nav_*` 7,7 GB, oraliq `*_g*.pt` ~5 GB, `p_data`/`seam` ~1,3 GB); `b_last.pt.*` va sozlamalar saqlanadi. Roʻyxat: `deploy/skom/U2-tozalash-royxat.sh`. **Akmalning ruxsati kutilmoqda.**
- Jurnal fayllarini (fail2ban, btmp, systemd) tozalash skriptini avtomatik xavfsizlik tekshiruvi bloklab qoʻydi — bu toʻgʻri, ular xavfsizlik jurnallari. Oʻrniga `logrotate` sozlanadi.

### 22.12.2026 — disk tozalandi va bosh sahifaga «Ovozani ochish» tugmasi
- Akmal ruxsati bilan (shart: Kaggle'da qayta yaratish mumkin boʻlsin) `train/` dan **525 fayl, 16,2 GB** oʻchirildi. Disk **82 % → 53 %**, `train/` 21 GB → 4,6 GB. Roʻyxat: `app/server/deploy/train-tozalash-20261222.txt` (serverda ham: `train/_ochirilgan-20261222.txt`).
- Saqlandi: `b_last.pt.*` va `d_last.pt.*` (oʻqitishni davom ettirish nuqtasi), barcha `.json/.py/.sh/.txt`, ishlatilayotgan modellar. Qayta yaratish yoʻli: `training/navoiy/gen_nav.py` + `nav_texts.json` (Kaggle) va `training/base/*` — hammasi git da.
- Tekshirildi: tozalashdan keyin `ovoza` va `apache2` faol, `/app/` 200, ASR `ok:true`, TTS 200.
- **`static/home.html`**: ikkita yangi havola — sarlavhada «Ovozani ochish» (yashil, asosiy) va hero'da katta sariq «Brauzerda ochish — oʻrnatmasdan». Ikkalasi ham `/app/` ga. Tarjimalari (`webapp`, `webapp2`) ru va en uchun qoʻshildi. Brauzerda tekshirildi: kompyuter va telefon oʻlchamida ikkalasi ham koʻrinadi.

### 22.12.2026 — platformaning kompyuter koʻrinishi (1-bosqich dizayn)
- Akmal: «dizayn ancha sifatsiz, oʻta yaxshilash talab qiladi». Shu sababli **`ext/web.ui.js`** yozildi — faqat brauzerda ishlaydi (`if (window.Native) return`), interfeysning oʻz kodiga tegilmaydi.
- Qiladigan ishi: (1) `body.ovzweb` — markazlashtirilgan 880px ustun, atrofida sahifa foni, ustunning oʻzi oq (`body::before` bilan); (2) ≥1080px da chapda doimiy menyu (`#ovzrail`, 268px) — ilovaning **oʻz** tugmalarini bosadi va **oʻz belgilarini** (svg) koʻchirib oladi; (3) oʻsha kenglikda pastki panel yashiriladi (`:has(>[data-t="hub"])` va `.ovzbar`), ekranlar `left:268px;height:100vh`; (4) sichqoncha uchun hover va `:focus-visible` holatlari.
- Menyu tarkibi: Ovozli daftar, Bosh menyu, Kutubxona, Lugʻat, Qaydlar, Profil (`[data-t=...]` tugmalari) + «Tezkor» boʻlimi (`#q80read`, `#q80conv`, `#q80cap`) + Sozlamalar.
- `#onb` (ochilish ekrani) tegilmaydi — oʻzi 560px kartani markazlaydi; dastlab uni ham cheklaganda matn 148px ga siqilib qolgan edi.
- `ext/build.py`: `web.ui.js` oxirgi `</body>` dan oldin qoʻshiladi (`rindex` — yigʻilgan faylda `</body>` ikki marta uchraydi).
- Brauzerda tekshirildi (1440, 1180 va 390 px): menyu 268px, ustun 880px, telefonda hech narsa oʻzgarmaydi (panel joyida, menyu yoʻq).
- **Keyingisi:** ekranlar ichini (kutubxona, lugʻat, sozlamalar) kompyuterga moslash; soʻng audio → matn → uch tilga tarjima → ovoz.

### 22.12.2026 — platformada kirish tuzatildi, logotip almashtirildi
- **Sabab:** `nat.web.js` da `N.api` stub edi — kirish soʻrovlari umuman yuborilmasdi, shundan «Server bilan aloqa yoʻq». Endi `api(id, yoʻl, json)` → `fetch('/api' + yoʻl)` → `App.onApi(id, javob)` (ilovadagi bilan bir xil shartnoma), `apiDevice()` esa brauzerda bir marta yasalib saqlanadigan qurilma belgisini beradi (`^[A-Za-z0-9-]{16,64}$`).
- Jonli tekshirildi: `POST /api/ping` → `{"ok":true}`, `POST /api/auth/email/login` → yoʻq hisob uchun `{"ok":false,"err":"nouser"}`. Parol bilan kirish ishlaydi.
- **Logotip:** `.gtlogo` koʻk-feruza gradient va «O» harfi edi — oʻrniga ilovaning haqiqiy belgisi SVG sifatida qoʻyildi (`ext66.js` + `ext66.css`); APK'da ham oʻzgaradi. Brauzerda tasdiqlandi.
- **Google bilan kirish:** `googleClient(c)` va `googleSignIn(id)` yozildi (Google Identity Services); server tomoni `/api/auth/google` allaqachon bor.
- **Ikki toʻsiq serverdagi xavfsizlik sarlavhalarida** (`ovoza_admin/app.py`, `_SecHeaders`):
  1. `Permissions-Policy: microphone=()` — brauzerda **diktovka ishlamaydi**;
  2. `script-src 'self'` — Google kirish skripti yuklanmaydi (konsolda CSP xatosi).
  Yechim `/app` yoʻli uchun alohida sarlavhalar boʻlardi. Oʻzgarish **joylanmadi**: avtomatik rejim xavfsizlik sarlavhasini oʻzgartirishni bloklab qoʻydi — bu toʻgʻri qaror, Akmalning ruxsati kerak. Mahalliy fayl tahrirlangan, lekin commit qilinmagan.
- Google Cloud konsolida `https://ovoza.cloud` ham **Authorized JavaScript origins** roʻyxatiga qoʻshilishi kerak.

## 22.12.2026 — /app uchun xavfsizlik sarlavhalari va Google bilan kirish

**Google Cloud.** `ovoza-511710` → «Ovoza server (web)» OAuth mijozining **Authorised JavaScript
origins** roʻyxatiga `https://ovoza.cloud` qoʻshildi (avval boʻsh edi). Redirect URI
`https://ovoza.cloud/ovoza/auth/callback` oʻzgarmadi.

**Server sarlavhalari.** `_SecHeaders` da `/app` uchun alohida CSP va Permissions-Policy:
mikrofon (`microphone=(self)`), `accounts.google.com` skripti, `blob:` manbalar. Panel va bosh
sahifa oldingidek qattiq qoladi.
- **Tuzoq 1:** ASGI yoʻli `root_path` tufayli `/ovoza/app/` boʻlib kelishi mumkin. Shuning uchun
  tekshiruv yoʻl boʻlaklari boʻyicha: birinchi boʻlak `ovoza` boʻlsa tashlab yuboriladi.
- **Tuzoq 2:** Apache vhost ham `Permissions-Policy` qoʻyadi — ikkita sarlavha boʻlganda brauzer
  eng qattiqini oladi, yaʼni mikrofon baribir yopiq qoladi. Yechim: `app/server/deploy/apache-app-perm.conf`.
- **Tuzoq 3:** `/etc/apache2/sites-enabled/ovoza.cloud-le-ssl.conf` — simvolik havola EMAS, alohida
  nusxa. `sites-available` dagini tahrirlash hech narsani oʻzgartirmaydi.
- Zaxiralar serverda: `/root/app.bak.csp`, `/root/app.bak.csp2`, `/root/apache-enabled.bak.perm`.

**`nat.web.js`.** `googleSignIn` endi client ID ni `/api/config` dan oʻzi oladi (ilova `googleClient()`
ni chaqirmagan boʻlsa ham ishlaydi), va One Tap koʻrinmasa haqiqiy «Sign in with Google» tugmasi
chiqadi — brauzerda ishonchliroq yoʻl.

**Tekshirildi (Playwright, ovoza.cloud/app/):** `featurePolicy.allowsFeature('microphone')` = true;
GIS skripti CSP tufayli bloklanmaydi; sahifada 0 xato; mikrofondan yozuv → `POST /api/web/asr` → 200;
`/api/auth/email/login` serverdan haqiqiy javob qaytaradi (avval `N.api` stub boʻlgani uchun
«Server bilan aloqa yoʻq» chiqardi).

## 22.12.2026 (davomi) — platformaning kompyuter koʻrinishi, 2-bosqich

**Mehmon rejimi.** `nat.web.js` brauzerda `OVZ_PRODUCT.authRequired` ni `false` qiladi (setter orqali,
chunki `OVZ_PRODUCT` bizdan keyin eʼlon qilinishi mumkin). APK'ga taʼsir qilmaydi: u yerda
`window.Native` bor va blok umuman ishlamaydi. Natijada kirish oynasida «Keyinroq» tugmasi chiqadi
va ilova hisobsiz ishlaydi — Akmal soʻragan mehmon rejimi.

**Ichki ekranlar tartibi.** Asosiy sabab: `ext30.css` `section.screen>*:not(.top)` ga
`padding:max(14px,calc((100% - 720px)/2))` qoʻyadi, lekin foiz EKRAN enligidan hisoblanadi.
Ekran 1172 px boʻlgani uchun yon boʻshliq 226 px chiqib, 880 px li ustun ichida tarkib 428 px ga
siqilardi — Sozlamalar roʻyxatida sarlavhalar uch qatorga boʻlinib, izohlar «...» bilan kesilgan edi.
Yechim: kompyuterda `section.screen` ning OʻZI ustunga aylanadi (`width:min(100%,880px)`, markazda,
yon chiziqlar bilan), yon boʻshliq esa 30 px ga tushadi. Shu bilan birga ekranning oq foni butun
enlikni bosib, markazdagi ustunni koʻrinmas qilayotgani ham tuzaldi.

Qoʻshimcha: `#setBody`/`#pfBody` roʻyxati (`.nav97`) ikkala ustunni egallaydi va 660 px da
markazlashadi; chiplar qatori kompyuterda keyingi qatorga oʻtadi (telefonda yon surilishi qoladi);
kirish oynasi kartaga oʻxshab markazlashtirildi.

**Tuzatilgan xato.** Lugʻatdagi «**undefined** soʻz va ibora · izoh, misol, transkripsiya» —
`ext97.js` da `I` bor, lekin `I.n` yoʻq holat hisobga olinmagan edi (`I` → `I&&I.n`).

**Tekshirildi:** 1440 px (ustun koʻrinadi, Sozlamalar/Lugʻat/Kutubxona toʻgʻri), 1024 px va 390 px
(telefon tartibi oʻzgarmagan, chap menyu chiqmaydi), har uchalasida 0 ta sahifa xatosi.

## 22.12.2026 (davomi) — tarjima zanjiri: ovoz → matn → uch til → ovoz

**Model.** NLLB-200-distilled-600M `ct2-transformers-converter` bilan **CTranslate2 int8** ga
oʻgirildi (635 MB). Sabab: ONNX Runtime bilan oʻsha model 1 755 MB operativ xotira olgan va sekin
ishlagan; CT2 da xotira ~1 030 MB va protsessorda bir necha barobar tez.

**Tokenizator — `transformers` EMAS.** `sentencepiece` toʻgʻridan-toʻgʻri ishlatiladi
(`[src_lang] + boʻlaklar + </s>`, chiqish prefiksi `[dst_lang]`). Natija bir xil, lekin xotira
1 511 MB oʻrniga 1 032 MB va serverda `transformers` oʻrnatish shart emas.

**Serverda:** `trweb.py` + `/api/web/tr` (GET — holat, POST — tarjima). Rol boʻyicha kvota
`webauth.py` LIMITS ga `tr_chars`/`tr_day` sifatida qoʻshildi (mehmon 1 500 / 20 000 belgi),
kunlik sarf `web_tr` jadvalida. Model: `/var/lib/ovoza/nllb` (sha256 tekshirilgan).

**Brauzerda:** `nat.web.js` da `translate(id,text,src,dst)` va `hasMt()` — ilovadagi
`Translator.java` bilan bir xil interfeys, shuning uchun «Suhbat tarjimoni» va qolgan ekranlar
kodiga tegilmadi. Qoʻshimcha `translateAll(id,text,src)` → `App.onTrAll` (uchala til birdan).

**TUZATILGAN XATO:** `fire(n,a,b)` faqat IKKITA argument uzatardi, `onTr(id, ok, matn)` esa
uchta kutadi — natijada tarjima «undefined» boʻlib qaytardi. Endi `apply` bilan hammasi uzatiladi.

**Oʻlchangan (ovoza.cloud, haqiqiy FLEURS audiosi):**
| Qadam | Vaqt |
|---|---|
| 13,7 s audio → matn | 4,6 s (serverda tanish 0,53 s) |
| matn → rus + ingliz | 2,4 s (serverda 1,25 s) |
| matn → ovoz (Nilufar, 5,7 s nutq) | 2,8 s |

Namuna: «Siz shuningdek oʻzingiznikidan boshqa hukumatlar maslahatini olishni xohlashingiz
mumkin» → «Вы также можете обратиться за советом к другим правительствам» / «You may also want
to seek advice from governments other than your own».

**Hali yoʻq:** rus va ingliz NUTQI brauzerning oʻz ovozida chiqadi (sifati qurilmaga qarab
oʻzgaradi). Serverda faqat oʻzbekcha ovozlar bor. Keyingi qadam — sherpa-onnx + Piper (MIT)
ovozlarini qoʻshish.

## 22.12.2026 (davomi) — rus va ingliz nutqi serverda (Piper)

Avval rus/ingliz nutqi brauzerning oʻz ovozida chiqardi — sifati har qurilmada boshqacha edi.
Endi uchala til ham serverda oʻqiladi.

**Ovozlar** (hammasi tijoratga ruxsat etilgan, tanlovdan oldin har birining MODEL_CARD'i
tekshirildi): `ru_natasha` CC BY 4.0, `ru_denis` CC0, `en_linda` (LJSpeech) public domain,
`en_mike` CC0. **Rad etilgan:** irina (noaniq), ruslan/ryan/hfc_female (CC BY-NC-SA),
amy/kusal (noaniq), lessac (Blizzard 2013 cheklovlari). Tafsilot: `app/docs/LITSENZIYA.md`.

**Serverda:** `ttsweb.py` ga `PIPER` roʻyxati, `wave_piper()` va `voice_for(lang, voice)`
qoʻshildi; modellar `/var/lib/ovoza/piper` (4 × 63 MB, sha256 tekshirilgan); `pip install piper-tts`.
`/api/web/tts` endi `lang` ni ham qabul qiladi — shu til uchun mos ovoz oʻzi tanlanadi.

**Brauzerda:** `uzSpeak()` oʻrniga `srvSpeak(text, lang)`. Server javob bermasa rus/ingliz uchun
brauzer ovoziga qaytiladi (zaxira yoʻl saqlandi).

**Oʻlchangan (ovoza.cloud/app/, brauzerdan):** bitta jumla uch tilga tarjima + uchala tilda ovoz —
oʻzbekcha 1,88 s, ruscha 0,79 s, inglizcha 0,76 s; sahifada 0 xato. Serverda RTF ≈ 0,1
(real vaqtdan 10 barobar tez). Xotira: 1 238 MB band, 3 985 MB boʻsh.

**Litsenziya eslatmasi:** NLLB-200 — **CC-BY-NC**, yaʼni tarjima faqat bepul rejimda. Ovoza
hozir butunlay bepul, shuning uchun cheklov buzilmaydi; tarjima pullik IELTS kurslariga
kiritilsa, model tijorat ruxsatli muqobil bilan almashtirilishi shart.

## 22.12.2026 (davomi) — «Suhbat tarjimoni» brauzerda ishga tushdi

**Sinov usuli.** Chromium soxta mikrofoni haqiqiy fayl bilan: `--use-fake-device-for-media-stream`
va `--use-file-for-fake-audio-capture=<48 kHz mono 16-bit wav>`. Shu bilan butun zanjir —
mikrofon → yozuv → server → tarjima → ovoz — odam ishtirokisiz tekshiriladi.

**TOPILGAN XATO (ext81).** Telefonda Vosk/Android yakuniy natijani `N.stop()` dan OLDIN beradi,
brauzerda esa nutq serverda tanilgani uchun natija `N.stop()` dan KEYIN keladi. `stop()` esa
`C.buf` ni oʻsha zahoti oʻqirdi — brauzerda u boʻsh boʻlgani uchun **hech narsa chiqmasdi**, va
kechikkan natija `C.mute` tufayli yutib yuborilardi. Tuzatildi: buf boʻsh boʻlsa 10 soniyagacha
kechikkan natija kutiladi (`C.wait`), tugma «Tarjima qilinmoqda…» ga oʻtadi. Telefonga zarari
yoʻq: u yerda buf toʻla boʻladi va eski yoʻl ishlaydi.

**Kompyuter koʻrinishi.** Telefonda ekranning yuqori yarmi 180° aylantirilgan — stol ustida
qarshingizda oʻtirgan odam uchun. Monitor qarshisida hech kim oʻtirmaydi, shuning uchun brauzerda
aylantirilmaydi; uzun matn kesilib qolmasligi uchun har ikkala yarim aylantiriladigan qilindi.

**Oʻlchangan (ovoza.cloud/app/, 13,7 s oʻzbekcha audio):** ASR 200 → oʻzbekcha matn → tarjima 200
(0,58 s) → ruscha matn qarshi tarafda → TTS 200, ovoz chiqdi. Sahifada 0 xato.

## 22.12.2026 (davomi) — QA tuzatildi

To‘liq QA ikkita kamchilik koʻrsatdi, ikkalasi ham oʻz oʻzgarishlarimizdan:

1. **`ti18n_leaks`** — 11.16/11.14 da qoʻshilgan ikkita satr lugʻatga kiritilmagan edi, yaʼni
   rus va ingliz tilida oʻzbekcha matn chiqib qolardi: «Nilufar, Madina, Jasur, Bekzod —
   ovoza.cloud serverida sintez qilinadi…» (`ext33.js`) va «Har doim internetsiz; telefon ichida
   ishlaydi» (`ext111.js`). Tarjimalari qoʻshildi, shu bilan birga «Oʻzbekcha: Ovoza ovozlari»
   va «Oflayn model (Ovoza)» ham.
2. **`t117`** — test hamon «Ovoza modeli (Vosk)» yorligʻini kutardi, 11.14 da esa Vosk olib
   tashlanib yorliq «Ovoza modeli» boʻlgan. **Kod toʻgʻri, test eskirgan** — test moslandi.
   (Bu ikkinchi marta: 21.11 da `t126_testers` ham shunday eskirgan edi. Yorliq yoki matn
   oʻzgartirilganda `qa/` ni ham qarab chiqish kerak.)

**Kuzatuv (hal qilinmagan):** `ti18n_leaks` ning maʼlumot darajasidagi jurnali 91 ta ekranni
aylanib chiqqanda 2 ta «Cannot set properties of null (setting textContent)» xatosini qayd etdi.
Test oʻtadi, qaysi ekran ekani aniqlanmadi — cv81 va TTS tanlash oynasida qayta chiqarib
boʻlmadi. Kuzatuvda qoldi.

## 22.12.2026 (kechqurun) — 11.17.0 (167) yigʻildi

**Oflayn ovoz — toʻliq zanjir ishlaydi.**
- Server: `lumo_enc.onnx` / `lumo_dec.onnx` `/var/lib/ovoza/lumo_dl` da, `MODELS_DEFAULT` ga
  qoʻshildi, `/api/model/<nom>` ularni beradi (sha256 tekshirilgan).
- Ilova: `LumoTts.download()` ikkalasini yuklab oladi va sha256 bilan tekshiradi; `lumoState`,
  `lumoDownload`, `lumoDelete` JS interfeysi; `ext33.js` da «Ovoza ovozi» oynasida yuklab olish
  va oʻchirish qatorlari (ru/en tarjimalari bilan).
- `OnlineTts.chunk()`: model bor boʻlsa avval **oflayn**, boʻlmasa server.

**Rus va ingliz ham Ovoza ovozlarida.** `OvozaTts.synth(..., lang)` serverga `lang` yuboradi,
server shu til uchun oʻz ovozini tanlaydi (Piper). Server javob bermasa — eski yoʻl (Microsoft).

**Android 15 ogohlantirishlari — tegilmadi.** `BOOT_COMPLETED` cheklovi `androidx.lifecycle`
kutubxonasi kodida (bizning `Reminder` faqat eslatma soatlarini tiklaydi, fon xizmati
ishga tushirmaydi). Kutubxona versiyasini koʻtarish alohida ish, hozircha ogohlantirish holicha.

**DIQQAT — sinovdan oʻtmagan joy:** oflayn sintez haqiqiy Android telefonda hali ishlamagan.
Kompyuterda ORT bilan tekshirilgan (Java kodining oʻzi, RTF 0,143), lekin ARM protsessorda
tezlik va xotira boshqacha boʻlishi mumkin. Shuning uchun avval Alpha tavsiya etiladi.

---

## 23.12.2026 — CHALA, BAJARILMAGAN VA SIFATSIZ ISHLAR ROʻYXATI

Akmal soʻrovi boʻyicha tuzilgan umumiy reestr. Har bir qadam bajarilgach shu yerda belgilanadi.

### A. Chala qolgan (boshlangan, tugamagan)
| № | Ish | Holat |
| --- | --- | --- |
| A1 | Reader / English / Diary 11.17.0 (167) | Diary yigʻilmoqda; Reader va English AAB fayllari nom xatosi tufayli bir-birini bosib ketgan — qayta yigʻish kerak. Play'ga yuklanmagan |
| A2 | 167 uchun mapping (deobfuskatsiya) fayli | Yuklanmagan. Qayta yigʻib, AAB sha256 `471ff7c3…` bilan mos kelishini tekshirish kerak |
| A3 | Serverdagi vaqtinchalik `/demo/aab` + CORS sarlavhasi | Oʻchirilmagan (zaxira `/root/vhost.bak.cors`) |
| A4 | Platforma dizayni (ovoza.cloud/app) | Ichki ekranlar (kutubxona, lugʻat, sozlamalar) qisman tuzatildi; toʻliq kompyuter tartibi yoʻq |
| A5 | Foydalanuvchi fayllarini serverda saqlash, kvota, zaxira | Qaror qabul qilingan, kod yozilmagan |
| A6 | Admin paneli va rol tayinlash interfeysi | API tayyor, interfeys yoʻq |
| A7 | Mehmon ishini kirgandan keyin hisobga koʻchirish | Rejada, bajarilmagan |
| A8 | NLLB tarjima modeli CC-BY-NC | IELTS pullik boʻlsa, tijorat ruxsatli modelga almashtirish shart |
| A9 | Oflayn Lumo haqiqiy Android telefonda | Hech sinalmagan — faqat kompyuterda ORT bilan |
| A10 | Lumo int8/fp16 (46 MB → 17–23 MB) | Ikkalasi ham ovozni buzdi / grafni sindirdi; README da qoldirildi |

### B. Umuman bajarilmagan yoki toʻsiqda
| № | Ish | Toʻsiq |
| --- | --- | --- |
| B1 | DKIM yozuvi `ovz1._domainkey` | Akmal DNS'ga qoʻshmagan → 30 foydalanuvchiga pochta tarqatish toʻxtab turibdi |
| B2 | Google Cloud qarzi 33,75 $ | Hisob toʻxtatilgan |
| B3 | TEHNIKUM.FAMILY posti | Bot guruhda aʼzo emas |
| B4 | Botdagi spam akkaunt (ID 5392071899) | Oʻchirishga ruxsat soʻralgan, javob yoʻq |
| B5 | Mamurov Kamol ⭐⭐⭐⭐⭐ sharhi | Javob berilmagan |
| B6 | Android 15: BOOT_COMPLETED va edge-to-edge | androidx.lifecycle kutubxonasida; versiya koʻtarish kerak |
| B7 | Nativ debug-belgilar (symbols) | Hech bir relizga yuklanmagan |
| B8 | `tdec148` testi uchun onnx | setup_env.sh ga qoʻshilmagan |
| B9 | logrotate | Sozlanmagan (~1,4 GB jurnal) |
| B10 | Testerlar: Reader 0/12, English 0/12, Diary 1/12 | Production yopiq; Ovoza 13/12 lekin 0/14 kun |
| B11 | IELTS paywall va daromad | Yoqilmagan; 0 obuna, 0 daromad |
| B12 | sherpa-onnx (boshqa tillar uchun) | Oʻrganildi, joriy qilinmadi |
| B13 | Oʻz oʻzbek ASR modelini oʻqitish (GigaAM SSL asosida) | Taklif qilindi, boshlanmadi |
| B14 | Navoiy oʻquv toʻplami (`nav_*`, 7,7 GB) | Serverdan oʻchirildi; ovozlar qayta oʻqitilsa Kaggle'da qayta yaratish shart |

### C. Sifatsiz bajarilgan ishlar (xatolar reestri)
| № | Xato | Oqibat / holat |
| --- | --- | --- |
| C1 | `build_aab.sh` nomni `AAB_NAME` dan oladi, `PRODUCT` dan emas | Oila AAB fayllari bir-birini bosib ketdi (5.12 da ham, 22.12 da ham). 23.12: skript tuzatildi |
| C2 | `fire()` faqat 2 argument uzatardi | Tarjima javobi `undefined` qaytdi |
| C3 | `shareB64` stub haqiqiy metodni bosib ketdi | Ulashish ishlamay qoldi |
| C4 | ext33 da `T()` chaqirilgan (toʻgʻrisi `t18()`) | Rus/ingliz tilida sozlamalar oynasi ochilmasdi |
| C5 | Ikkita satr lugʻatga kiritilmadi (11.14, 11.16) | Rus/ingliz interfeysida oʻzbekcha matn |
| C6 | QA testlari ikki marta eskirib qoldi (`t126_testers`, `t117`) | Bir oy sezilmay yiqilib turdi |
| C7 | Veb adapterda `N.api` umuman yozilmagan edi | Kirish ishlamadi; xatoni Akmal topdi |
| C8 | Tarqatmada `WHERE admin=0` | Akmal oʻz eʼlonlarini hech qachon koʻrmagan; xatoni Akmal topdi |
| C9 | 164 AAB'lari notoʻgʻri paket bilan yigʻildi | Play rad etdi, qayta yigʻildi |
| C10 | Fon vazifasi `nohup &` bilan ajratib yuborildi | Ovoza'ning mapping fayli oʻchib ketdi, qayta ishga tushirildi |
| C11 | i18n tekshiruvidagi 2 ta `null.textContent` | Manbasi topilmadi, kuzatuvda |
| C12 | Haqiqiy mikrofon bilan jonli sinov | Faqat soxta mikrofon (fayl) bilan sinaldi |
| C13 | 19.12 eʼloni, leafletlar, IG/TG postlari | 48 soatda atigi 1 yangi bot foydalanuvchisi, 0 yangi ariza — natija bermadi |

---

## 23.12.2026 — 11.17.1 (168): 167 bekor qilindi, toza reliz yuborildi

**Sabab.** 11.17.0 (167) AAB'ida QA vaqtinchalik fayllari qolib ketgan edi:
`assets/_t101_ovoza.html`, `_t101_reader.html`, `_t101_english.html` — jami ~6,2 MB
(AAB ichida ~2 MB). Ular `qa/run_all.sh` build bilan bir vaqtda ishlagani uchun
`cp -r assets` orqali paketga tushgan. Akmal qaroriga koʻra 167 tekshiruvdan
olib tashlandi va oʻrniga toza 11.17.1 (168) yuborildi.

| | 167 | 168 |
| --- | --- | --- |
| Oʻrnatish hajmi | 33,2 MB (+2,03 MB) | **31,2 MB (+30,3 KB)** |
| Yangilanish hajmi | 3,24 MB | **1,25 MB** |
| `assets/_*` fayllari | 3 ta | **0** |

**Tuzatishlar (ikkalasi ham commit qilindi):**
- `build_all.sh`: `cp -r assets` dan keyin `rm -f $B/apk/assets/_*` — QA fayllari
  boshqa hech qachon paketga tushmaydi.
- `build_aab.sh`: `AAB_NAME` berilmasa, nom `PRODUCT` dan olinadi
  (`reader` → `Ovoza-Reader`). Ilgari oila ilovalari bir xil `Ovoza-<ver>.aab`
  nomi bilan chiqib, bir-birining faylini bosib ketardi — 5.12 va 22.12 da shu
  sabab AAB fayllari yoʻqolgan.

**Play holati (23.12, 00:50):** `uz.ovoza` 168 (11.17.1) — Production 100 % +
Alpha, ikkalasi ham tekshiruvda. `sha256 77d3d762…`, 199 306 633 bayt.
**ReTrace mapping fayli yuklandi** (12,9 MB, `mapping.txt`) — bu safar AAB bilan
bir xil buildan, shuning uchun sboy tahlili ishlaydi. Nativ debug-belgilar hamon
yoʻq (uchinchi tomon `.so` fayllari stripped).

**Yuklash usuli:** Play Console brauzerdan 200 MB faylni qabul qilmaydi; fayl
`ovoza.cloud/demo/aab/` ga qoʻyilib, sahifaning oʻzi `fetch` bilan oladi va
`DataTransfer` orqali `input[type=file]` ga beriladi. Buning uchun Apache'da
faqat `/demo/aab` yoʻliga CORS sarlavhasi qoʻshilgan (zaxira `/root/vhost.bak.cors`).
Mapping fayli uchun ham shu usul kerak boʻldi: Play'ning input'i faqat `.txt,.map`
qabul qiladi, brauzer kengaytmasi esa 10 MB gacha fayl yuklaydi.

**Yakuniy holat (23.12, 01:30).** Toʻrtala ilova ham 168 (11.17.1) bilan
tekshiruvda: `uz.ovoza` — Production 100 % + Alpha; Reader, English, Diary — Alpha.
Oilaviy ilovalar birinchi marta toʻgʻri nom bilan yigʻildi (`Ovoza-Reader-…`,
`Ovoza-English-…`, `Ovoza-Diary-…`), uchalasida ham `assets/_*` fayllari yoʻq.

**Tozalandi:** serverdagi `pub/demo/aab/` papkasi va `train/` dagi boʻlaklar
oʻchirildi, Apache'dagi vaqtinchalik `<Location /demo/aab>` CORS bloki olib
tashlandi (`demo/aab` endi 404; `/app` 200, `microphone=(self)` saqlandi).
Disk 55 %.

**A roʻyxatidan bajarilganlar:** A1 (oila 168), A2 (mapping — faqat 168 uchun;
167 niki yoʻqolgan edi, lekin 167 endi nashr qilinmaydi), A3 (tozalash).

---

## 23.12.2026 (kechasi) — platforma ergonomikasi va dizayni (11.18, web.ui)

**Deploy yoʻli (MUHIM).** `/app` Apache orqali `127.0.0.1:8090/app` ga proxy qilinadi,
sahifa esa `DATA/web/index.html` dan oʻqiladi (`api2.py`, `WEB_DIR`). `pub/app/` ga
nusxa koʻchirish HECH NARSA bermaydi — bir sikl shunga ketdi.

**Tekshirilgan holat (Playwright, 1440 / 1680 / 390 px, 0 ta sahifa xatosi):**

| Muammo | Yechim |
| --- | --- |
| Yon menyu kirish va tanishtiruv ekranlarida ham turardi | `html.gated` va `#onb.on` boʻlsa yashiriladi, karta butun ekran markazida |
| Pastdagi «Boshlash» paneli matnni kesib qoʻyardi | `#onbBody` ga 104px, panel ustida oq soʻnish (gradient) |
| `#gtH` sarlavhasi atrofida fokus chizigʻi | `outline:none` (dastur bergan fokus uchun) |
| Til chiplari kompyuterda «Oʻzbe…» boʻlib kesilardi | `#langs` kengligi erkin, `text-overflow:clip` |
| Ustun 880px — keng ekranda boʻsh joy koʻp | 980px (≥1280), 1080px (≥1600) |
| Bosh menyu plitkalari yigʻiq va 6 tor ustun | keng ekranda bir marta ochiladi, 4–5 ustun |
| Yon menyudagi belgi — koʻk mikrofon | ilovaning haqiqiy yashil logotipi |
| Klaviatura bilan ishlash yoʻq edi | Alt+1…Alt+6, «Tarkibga oʻtish» havolasi, chipda eslatma |
| Sichqoncha uchun holat oʻzgarishi yoʻq edi | karta/plitka koʻtariladi, nozik aylantirish chizigʻi |
| Ekran ochilmay qolsa boʻsh sahifa | har 2 soniyada tekshiruv — bosh menyu ochiladi |

**Hali ochiq (platforma boʻyicha):** tanishtiruvdagi oʻng yuqoridagi «Keyinroq»
kirish oynasini qayta ochadi (ichkariga kiritmaydi); qisqa ekranlarda pastda boʻsh
oq maydon qoladi; telefonda til chipi hamon kesiladi (ilovaning oʻz dizayni).

**Ikkinchi aylanish (23.12, ~02:30).** Ichki ekranlar tekshirildi:

| Muammo | Yechim |
| --- | --- |
| Pastdan chiqadigan varaq (`#pkSheet>.pkb`) butun ekran boʻylab yoyilardi | Kompyuterda markazdagi muloqot oynasi: 640px, 22px burchak, soya, fon qoraytirilgan |
| Profil roʻyxati 430px tor ustunda, oʻng yarmi boʻsh | `#pfBody`/`#setBody` — bitta markazlashgan 720px ustun (`!important` kerak boʻldi) |
| Sozlamalar 660px, Profil 894px — bir xil emas edi | Ikkalasi 720px |
| «Yordam va ilova haqida» da `11.15.0-web` turardi | `ext/build.py` endi `OVZ_VER` muhit oʻzgaruvchisidan versiyani yozadi: `OVZ_VER=11.17.1 python3 ext/build.py` → `11.17.1-web` |

Kutubxona ekrani kompyuterda allaqachon toʻgʻri edi (chiplar oʻraladi, qidiruv keng).

---

## 23.12.2026 — A6: veb boshqaruv paneli (11.18)

**Sahifa:** https://ovoza.cloud/app/admin.html — `ovoza_admin/web_admin.html` dan
`DATA/web/admin.html` ga koʻchiriladi (`/app` — `StaticFiles(WEB_DIR, html=True)`,
shuning uchun alohida marshrut kerak emas). Kirish `ovz_s` kukisi orqali, platformaniki
bilan bir xil.

**Yangi API (`api2.py`):**
- `GET /api/web/admin/users?q=&limit=&offset=` — pochta, rol, qoʻshilgan va oxirgi
  faollik sanasi, kirish usuli, blok holati; qidiruv va sahifalash. Faqat `admin`/`owner`.
- `POST /api/web/admin/block {email, blok}` — bloklash/ochish. Egani va oʻzini
  bloklab boʻlmaydi (400). Har oʻzgarish `audit()` ga yoziladi.
- Rol tayinlash avvaldan bor: `POST /api/web/role` (administrator `admin`/`owner`
  rolini bera olmaydi).

**Tekshirildi (serverda, ega kukisi bilan):** roʻyxat 47 hisob, qidiruv ishlaydi,
egani bloklash urinishi 400 qaytardi; kirmasdan `GET .../users` → 403; sahifa 200;
mehmon koʻrinishi 1200 va 390 px da 0 xato bilan chizildi.

**DIQQAT — tekshirish kerak:** `accounts` jadvalidagi hisoblarning koʻpi bir xil
naqshdagi gmail manzillariga oʻxshaydi (ingliz ism-familiyasi + nuqta + 5 raqam).
Bu bot roʻyxatdan oʻtishi boʻlishi mumkin. Manzillar bu yerga yozilmaydi — repozitoriy
ochiq; roʻyxatni /app/admin.html panelidan koʻrish mumkin. Akmalning qaroridan keyin
tozalanadi yoki roʻyxatdan oʻtishga cheklov qoʻyiladi.

---

## 23.12.2026 — A5: foydalanuvchi fayllari serverda (11.18)

**Yangi modul `ovoza_admin/filesweb.py`.** Fayllar `DATA/userfiles/<hisob papkasi>/<id>`
da yotadi — diskda fayl nomi ishlatilmaydi, shuning uchun nomdagi hech qanday belgi
yoʻlga taʼsir qilmaydi. Maʼlumot `web_files` jadvalida (id, email, nom, hajm, turi,
sana, sha256, kind).

**Kvota** rol boʻyicha (`webauth.LIMITS[...]['quota_mb']`): mehmon — saqlay olmaydi,
foydalanuvchi 500 MB, muallif 2 GB, moderator 4 GB, administrator 10 GB, ega — cheksiz.
Bitta fayl eng koʻpi **64 MB**. Soatiga 60 ta yuklash cheklovi.

**API (`api2.py`):**
- `GET /api/web/files` — roʻyxat va kvota holati (mehmonga ham ochiq, `ruxsat:false` bilan)
- `POST /api/web/files?nom=&turi=&kind=` — tanasi faylning oʻzi (**multipart emas**,
  shuning uchun serverga `python-multipart` kerak emas)
- `GET /api/web/files/{id}` — yuklab olish, faqat egasiga
- `DELETE /api/web/files/{id}`
- Hisob oʻchirilganda fayllar ham oʻchadi (`filesweb.remove_all`)

**Serverda tekshirildi:** mehmon yuklay olmadi (401), ega 200 KB fayl yukladi →
roʻyxatda koʻrindi → yuklab olinganda **mazmuni bayt-bayt bir xil** → oʻchirildi,
kvota hisobi 0 ga qaytdi; notoʻgʻri id — 404; eski yoʻllar (me, tts, /app, admin) 200.

**Sahifa:** https://ovoza.cloud/app/files.html (`ovoza_admin/web_files.html`) — kvota
chizigʻi, sudrab tashlash, bir nechta faylni ketma-ket yuklash, yuklab olish, oʻchirish.
Yon menyuga «Hisob» boʻlimi qoʻshildi: **Fayllarim** va **Boshqaruv** havolalari
(`web.ui.js`, `.rlink`).

**Hali bogʻlanmagan:** Kutubxona (`libPick/libParse/libRange/libSize`) hamon serverdan
foydalanmaydi — buning uchun serverda PDF/EPUB tahlil qiluvchi kutubxona kerak
(`pypdf`, `ebooklib` yoki `pdftotext`). Akmalning qarori kutilmoqda.

---

## 23.12.2026 — Kutubxona serverda: matn ajratish va havoladan olish (11.18)

### Litsenziya qarori — EbookLib ISHLATILMAYDI
`EbookLib` (EPUB uchun eng mashhur kutubxona) **AGPL-3.0** ekan: tarmoq orqali xizmat
koʻrsatganda alohida majburiyat yuklaydi va IELTS kurslarini pullik qilish rejasiga
xalal berishi mumkin. Shuning uchun oʻrnatilgandan keyin **olib tashlandi**. EPUB —
oddiy ZIP, uni standart `zipfile` + `beautifulsoup4` bilan oʻqiymiz.

Serverga oʻrnatilganlar: **pypdf 6.21** (BSD-3), **python-docx 1.2** (MIT),
**beautifulsoup4 4.15** (MIT), **lxml 6.2** (BSD-3). venv 1,2 GB, disk 57 %.

### `ovoza_admin/libweb.py`
- `kind_of()` — pdf, epub, docx, fb2, html, txt
- `parse(email, fid)` — matnni ajratadi, `<id>.txt` boʻlib yoniga saqlanadi,
  `web_files` ga `parsed/text_chars/pages/parse_err` ustunlari qoʻshiladi
- EPUB: `container.xml` → OPF → **spine tartibi** boʻyicha; `<script>/<style>` tashlanadi
- PDF: pypdf; DOCX: paragraf va jadvallar; eng koʻpi 4 MB matn
- Buzuq fayl xizmatni toʻxtatmaydi — xato `parse_err` ga yoziladi

**API:** `POST /api/web/lib/parse/{id}`, `GET /api/web/lib/text/{id}?dan=&gacha=`
(bir soʻrovda eng koʻpi 200 000 belgi), `GET /api/web/lib`.

**Tekshirildi (serverda, haqiqiy fayllar bilan):** PDF — matn aynan chiqdi, 1 sahifa;
EPUB — ikki bob toʻgʻri tartibda, `<script>` tashlandi, `Oʻ` harfi saqlandi;
roʻyxatda `tahlil=1`; oʻchirilganda matn ham oʻchdi.

### `ovoza_admin/netget.py` — Google Drive / OneDrive havolasidan olish
Hisobni toʻliq ulash (OAuth) uchun Google Cloud va Azure da ilova roʻyxatdan oʻtishi
kerak — hozircha **ulashish havolasi** orqali ishlaydi.
- Google Drive: havoladan fayl id si olinadi → `drive.usercontent.google.com/download`
- OneDrive / SharePoint: rasmiy `api.onedrive.com/v1.0/shares/u!<base64>/root/content`
- **SSRF himoyasi:** faqat ruxsat etilgan xostlar; har bir qayta yoʻnaltirishda xost
  qayta tekshiriladi; xost IP ga aylantirilib, **ichki tarmoq manzillari rad etiladi**;
  64 MB va 90 s chegara; HTML qaytsa — «fayl ochiq emas» deb aytiladi
- `POST /api/web/import {havola}` — saqlaydi va kitob boʻlsa matnini ham ajratadi

**Tekshirildi:** begona xost, ichki manzil va `http://` rad etildi; mavjud boʻlmagan
Drive fayli uchun Google dan HTTP 404 keldi (ya'ni haqiqiy yoʻl ishlaydi);
kirmasdan 401.

**Sahifa:** `/app/files.html` ga «Havoladan olish» maydoni qoʻshildi.

### Hali qilinmagan
- Ilovaning oʻz Kutubxona ekrani (`libPick/libParse/libRange`) hamon serverdan
  foydalanmaydi — keyingi qadam shu.
- Google/Microsoft hisobini **toʻliq ulash** (barcha fayllarni koʻrish): Google Cloud
  da `drive.readonly` ruxsati va tekshiruv, Azure da ilova roʻyxati kerak.
  Google Cloud hisobi hozir qarz tufayli toʻxtatilgan.

---

## 23.12.2026 — Kutubxona ilovaga ulandi, 12 ta fayl turi (11.18)

### Qoʻshilgan turlar
`pdf, epub, docx, fb2, html, txt (md ham), pptx, xlsx, doc, ppt, xls, djvu`

Serverga oʻrnatildi: **openpyxl 3.1.5** (MIT), **python-pptx 1.0.2** (MIT) — pip;
**catdoc** (catdoc/catppt/xls2csv — eski Office) va **djvulibre-bin** (djvutxt) —
apt. Bu ikkisi GPL-2, lekin **alohida jarayon** boʻlib chaqiriladi (`subprocess`),
kodimizga bogʻlanmaydi — shuning uchun litsenziya muammosi yoʻq.

**Tuzoq:** `openpyxl` faylni **kengaytmasi** boʻyicha tekshiradi, bizda esa fayl
diskda `id` bilan (kengaytmasiz) yotadi → `InvalidFileException`. Yechim: faylni
`io.BytesIO` orqali berish. `python-pptx` va `python-docx` bunday tekshirmaydi.

**Tekshirildi:** xlsx → `— Jadval — / Nom Qiymat / Oʻzbek matni 42`;
pptx → `— 1-slayd — / Sinov slayd / Slayddagi oʻzbek matni`; md → toʻgʻri;
binarlar (catdoc, catppt, xls2csv, djvutxt) oʻrnatilgan.

### `ext/nat.web.js` — `LIBW` moduli
Telefonda kitobni Java ochadi; brauzerda endi:
- `libPick()` — fayl tanlash → `/api/web/files` ga yuklash → `/api/web/lib/parse`
  → kitob obyekti `App.onLibAdd` orqali ilovaga beriladi
- `libParse(uri,name,req)` — matnni `/api/web/lib/text` dan 200 000 belgidan
  boʻlaklab oladi, ~6000 belgilik boblarga ajratadi, keshlaydi → `App.onLibParsed`
- `libParsed(uri)` — keshdan **sinxron** JSON (ilova shunday kutadi)
- `libRescan()` — serverdagi kutubxonani qayta olib keladi
- Ilova tayyor boʻlgach `LIBW.sync()` bir marta chaqiriladi — kitoblar istalgan
  qurilmada roʻyxatda koʻrinadi

**Muhim qaror:** kitob obyektida `ext:'txt'` beriladi. Sabab: `ext34.js` da
`R.kind = fx(b)==='pdf' ? 'pdf' : 'text'`, PDF yoʻli esa `libSize`/`libRange`
(sinxron bayt oʻqish) talab qiladi — brauzerda bu mumkin emas. Shuning uchun
brauzerda hamma kitob **matn rejimida** ochiladi; asl turi `author` maydonida
(`PDF · serverda`) koʻrinadi.

**Brauzerda tekshirildi:** `lib*` stublaridan birortasi qolmadi (`__missing()` boʻsh),
Kutubxona ekrani endi «Fayl tanlash» va «Papka qoʻshish» tugmalarini koʻrsatadi
(«faqat telefonda ishlaydi» yoʻq), notoʻgʻri uri uchun toʻgʻri xato qaytadi,
sahifada 0 xato.

**Qolgan cheklov:** brauzerda PDF sahifa koʻrinishi yoʻq (faqat matn);
DjVu uchun matn qatlami boʻlsa oʻqiladi, skan boʻlsa — yoʻq (OCR qoʻyilmagan).

### 23.12 — toʻliq funksional sinov (ovoza.cloud/app)

Haqiqiy brauzerda (Playwright, 1440×900), **kirgan foydalanuvchi sifatida**: sinov
hisobi `sinov.web.qa@ovoza.cloud` (rol `user`) yaratilib, `ovz_s` kukisi bilan
kirildi. **Ish tugagach hisob va uning fayllari oʻchiriladi.**

| Sinov | Natija |
|---|---|
| kirish, rol | ✅ user |
| 6 ta fayl yuklash (pdf/epub/docx/xlsx/pptx/md) | ✅ |
| har biridan matn ajratish | ✅ 6/6 (46–3291 belgi) |
| kitob ilova bazasida (`lib_books.json`) | ✅ |
| kitob ochildi, matn chiqdi | ✅ |
| `libParse` xato yoʻlida | ✅ «Bu kitob serverda emas» |
| TTS (nilufar) | ✅ 200 |
| tarjima uz→ru va uchala til | ✅ 1,18 s / 0,33 s |
| Fayllarim sahifasi, kvota | ✅ 73,5 KB / 500 MB |
| Boshqaruv `user` uchun yopiq | ✅ «Ruxsat yoʻq» |
| sahifa xatolari | ✅ 0 |

**TUZOQ (ikki marta aldadi):** `/app/*.html` sahifalari **`DATA/web/`** dan
beriladi, `/opt/ovoza/ovoza_admin/` dan EMAS. `web_files.html` va `web_admin.html`
ni faqat `$A` ga nusxalagan skript hech narsa oʻzgartirmaydi — fayl `$D/web/files.html`
va `$D/web/admin.html` ga ham qoʻyilishi shart.

### 23.12 — ergonomika (11.18)
- **Sana formati:** `toLocaleDateString('uz-UZ')` Chromium'da «2026 M12 23» beradi.
  Fayllarim va Boshqaruvda qoʻlda `dd.mm.yyyy` yozildi.
- **Oʻqish ustuni:** kompyuterda 760px (bir qatorda ~100 belgi) edi — koʻz
  charchaydi. `#krText{max-width:34em}` → 646px (~70 belgi), markazda.
  `em` tanlandi: foydalanuvchi shrift oʻlchamini oshirsa, ustun ham kengayadi.
- Oʻqigichning pastki paneli matn ustida turadi — bu ataylab (matnga 140px
  pastki boʻshliq berilgan, oxirgi qatorlar yashirinmaydi).

### 23.12 (ikkinchi aylanish) — yon menyu auditi

Har bir yon-menyu tugmasi bosilib, qaysi ekran ochilgani oʻlchandi. Topilgani:

| Kamchilik | Holat |
|---|---|
| Yon menyuda **joriy boʻlim belgilanmasdi** — foydalanuvchi qayerdaligini bilmasdi | ✅ tuzatildi |
| «Tezkor» tugmalari boshqa ekran ustiga **ekran ustiga ekran** qalardi | ✅ Bosh menyuga qaytib bosadi |
| Maslahat lentasi `#tipC` butun oyna boʻylab yoyilib, **yon menyuni bosib ketardi** | ✅ ustun ichida |

**`aria-current` nega ishlamasdi:** ilovaning oʻz yorliqlar paneli faol yorliqqa
hech qanday sinf yoki atribut qoʻymaydi, biz esa oʻshanga tayangan edik. Endi
yon menyu **ochiq ekranning oʻzidan** aniqlaydi (`section.screen.on` eng ustkisi,
hech biri boʻlmasa — `main`, ya'ni ovozli daftar), har 700 ms tekshiriladi.

**Tekshirildi:** 6 ta boʻlim ketma-ket — har birida bitta va toʻgʻri tugma
belgilandi; qorongʻi mavzu (menyu foni L=35, matn L=232); `files.html` va
`admin.html` telefon kengligida (390px) — chetga chiqish yoʻq.

**DIQQAT — soxta «kamchilik»lar:** sinov skriptim «Ovozli daftar» va «Matnni
oʻqib ber» oʻlik deb koʻrsatdi. Ikkalasi ham **toʻgʻri ishlayapti**: ovozli
daftar `section.screen` emas, ilovaning `<main>` elementi; «Matnni oʻqib ber»
esa `navTo('kt')` + `readSheet()` — varaq ochadi, varaq esa `section` emas.
Yangi ekran qidirishdan oldin varaq (`.pkb`) va `<main>` ni ham tekshirish kerak.

### 23.12 (uchinchi aylanish) — tezkor tugmalar, xato yoʻllari, sahifalararo havolalar

**Yopilgan ikki «kamchilik» aslida ishlayotgan edi:**
- `Alt+1…6` — oltitasi ham toʻgʻri boʻlimga oʻtadi va belgilanadi (A17 ✅)
- Tanishtiruvdagi «Keyinroq» — ichkariga kiritadi, yon menyu paydo boʻladi (A11 ✅)

**Xato yoʻllari tekshirildi** (kirgan foydalanuvchi, haqiqiy soʻrovlar):

| Holat | Javob |
|---|---|
| 68 MB fayl | 400 · «fayl juda katta (eng koʻpi 64 MB)» |
| `.bin` (nomaʼlum tur) | yuklanadi (200), `kind` boʻsh |
| uni tahlil qilish | 400 · «bu turdagi fayl oʻqilmaydi» |
| tahlil qilinmagan matnni soʻrash | 404 · «matn yoʻq — avval tahlil qiling» |
| `example.com` havolasi | 400 · «faqat Google Drive yoki OneDrive havolasi» |

Hammasi oʻzbekcha va tushunarli — 500 xatosi yoʻq.

**Sahifalararo havolalar:** `files.html` ga «Boshqaruv» (faqat admin/ega koʻradi),
`admin.html` ga «Fayllarim» qoʻshildi. Oddiy foydalanuvchida Boshqaruv havolasi
yashirin ekani tekshirildi.

**TESTDAN OʻTMAGAN:** boshqaruv panelida **rolni oʻzgartirish** brauzerda
sinalmadi — sinov hisobini administrator qilish uchun bazaga yozish kerak edi,
avtomatik xavfsizlik tekshiruvi buni bloklab qoʻydi (toʻgʻri qaror).
API darajasida rad etish yoʻllari tekshirilgan (403, 400), lekin muvaffaqiyatli
rol oʻzgartirish faqat Akmalning oʻz hisobi bilan sinaladi.

**Sinov skriptim xatolari (4-marta):** `POST /api/web/files` javobi
`{ok, fayl:{id,…}, holat:{…}}` — id `j.fayl.id` da, `j.id` da emas.

### 23.12 (toʻrtinchi aylanish) — boshqaruv paneli brauzerda sinaldi

Akmalning ruxsati bilan ikkita vaqtinchalik hisob yaratildi: `sinov.admin.qa@`
(administrator) va `sinov.nishon.qa@` (nishon). **Ikkalasi ham ish tugagach
oʻchirildi** — bazada 49 ta haqiqiy hisob qoldi, sinov hisoblari 0.

| Sinov | Natija |
|---|---|
| Administrator panelni ochdi | ✅ 50 qator |
| Rolni `user` → `author` oʻzgartirish | ✅ serverda saqlandi |
| Bloklash | ✅ `bloklangan: true` |
| Blokdan chiqarish | ✅ |
| Rolni qaytarish | ✅ `user` |
| Oʻzini bloklash | ✅ 400 · «bu hisobni bloklab boʻlmaydi» |

**Tuzatilgan ergonomika:** qidiruv faqat **Enter** bilan ishlardi — yozib turib
kutgan odam hech nima koʻrmasdi. Endi 350 ms kechikish bilan oʻzi qidiradi
(Enter ham ishlayveradi). Tekshirildi: 50 → 1 qator, tozalanganda 50 ga qaytadi.

**Sinov usuli haqida:** panel `confirm()` ishlatadi, shuning uchun Playwright'da
`page.on('dialog', d => d.accept())` boʻlmasa bloklash tugmasi sahifani
qotiradi — bu sinovning sharti, ilovaning kamchiligi emas.

### 23.12 — foydalanuvchilar tahlili: nega eʼlonlar natija bermadi

| Raqam | Qiymat |
|---|---|
| Jami hisob | 49 |
| 30 kunda faol | **33** |
| Play tester roʻyxatida | 23 |
| Faol, lekin tester EMAS | **31** |
| Ulardan Telegram botda bor | **0** |

**Xulosa:** 19.12 dagi eʼlon, leafletlar, IG va kanal postlari botdagi 23 kishiga
ketdi. Haqiqiy foydalanuvchilar esa — 31 ta faol odam — **botda umuman yoʻq**,
ular faqat ilova ichidagi pochta hisobi bilan bogʻlangan. Shuning uchun
tarqatmalar ularga yetmagan: muammo matnda emas, **kanalda** edi.

Ularga yetish yoʻllari: (1) **ilova ichidagi bildirishnoma** (`notices.py`,
push bilan) — DKIM ga bogʻliq emas, darhol ishlaydi; (2) pochta — DKIM yozuvi
qoʻshilgandan keyin.

**TUZATISH — oldingi xato maʼlumot:** 22.12 da «47 hisobning koʻpi bot
koʻrinishida» deb yozgan edim. Tekshirildi: **bu notoʻgʻri**. Naqshga mos
atigi 4 ta hisob bor, ularning hammasida haqiqiy qurilma bor, birortasi
toʻda boʻlib yaratilmagan, qurilmasiz hisob umuman yoʻq. 49 tasi ham haqiqiy.

### 23.12 (beshinchi aylanish) — PDF sahifa koʻrinishi brauzerda (A14 ✅)

Ilovaning oʻz PDF oʻquvchisi (PDF.js) `N.libSize` va `N.libRange` ni **sinxron**
chaqiradi, tarmoq esa hamisha asinxron — shu sababli veb'da PDF faqat matn
rejimida ochilardi. Yechim: kichik PDF fayllarni **fonda butunligicha xotiraga
olish**, soʻng ikkala chaqiruvga xotiradan javob berish.

- `LIBW.bytes` — uri → Uint8Array; chegaralar: bitta fayl 25 MB, jami 60 MB
- `LIBW.prefetch()` — `sync()` dan va fayl yuklangandan keyin ishga tushadi,
  bittadan yuklaydi, tugagach `sync(false)` bilan roʻyxatni yangilaydi
- `book()` endi baytlar xotirada boʻlsa `ext:'pdf'`, aks holda `ext:'txt'`
- `libSize` / `libRange` — xotiradan (base64, 32 KB lik boʻlaklar bilan)

Chegaradan katta yoki hali yuklanmagan PDF **matn rejimida ochilaveradi** —
foydalanuvchi hech narsa yoʻqotmaydi, sahifa koʻrinishi keyin oʻzi paydo boʻladi.

**Tekshirildi:** PDF yuklandi → 30 soniyada `ext` `txt` dan `pdf` ga oʻtdi →
`libRange(0,8)` `%PDF-` qaytardi → kitob ochilganda **canvas 918px** bilan
chizildi, sarlavhada «PDF · serverda · 1 sahifa», pastda sahifa boshqaruvi.
Sahifada 0 xato.

### A12 ✅ — `OVZ_VER` endi `build_all.sh` dan keladi
`OVZ_VER=$VER` qoʻshildi: ichki «Brauzer versiyasi» yozuvi build bilan hamisha
bir xil boʻladi, qoʻlda berish kerak emas.

### 23.12 (oltinchi aylanish) — qaydlar qurilmalar orasida sinxronlanadi (A7 ✅)

Telefonda yozilgan qayd kompyuterda koʻrinmasdi: hamma narsa `N.save` orqali
localStorage'da yotardi.

**Ilovada tayyor mexanizm bor ekan** — buni qayta yozish shart emas edi:
`window.__o42.qdPack()` barcha qaydni (indeks, matnlar, rasmlar, qoʻlyozma)
bitta obyektga yigʻadi, `__o42.qdMerge(R)` esa ikkitasini birlashtiradi —
har bir qayd `updated` vaqti boʻyicha, oʻchirilganlar (`gone`) qaytmaydi,
soʻng roʻyxatni qayta chizadi. Biz faqat tashishni qoʻshdik.

**Server:** yangi `syncweb.py` — `web_state(email, name, data, rev, at, size)`.
Marshrutlar: `GET /api/web/sync` (holat), `GET|PUT /api/web/sync/{nom}`.
Nomlar roʻyxati qatʼiy (`qaydlar`, `sozlamalar`, `lugat`), bitta toʻplam ≤ 8 MB,
faqat toʻgʻri JSON saqlanadi, mehmonga 401. Hisob oʻchirilsa toʻplamlar ham oʻchadi.

**Brauzer (`nat.web.js` → `SYNC`):**
- `backupChanged()` (ilova qayd saqlaganda chaqiradi) → 3 soniya kechikish → `push()`
- ishga tushganda `boot()`: `/api/web/me` → kirgan boʻlsa `pull()` → `qdMerge()` → 1,5 s dan keyin `push()`
- bir xil nusxa qayta yuborilmaydi (`oxirgi`), mehmonda sinxron umuman yoqilmaydi

**Tekshirildi (ikki alohida brauzer konteksti, bitta hisob):** A qurilmada qayd
yaratildi → server qabul qildi (rev 4, 552 bayt) → B qurilma ochilganda qayd
oʻzi paydo boʻldi, matni aynan bir xil, ekranda koʻrindi. Ikkala tomonda ham
0 xato.

**Qolgan cheklov:** kitoblar (`lib_books.json`) allaqachon serverdan keladi,
lekin oʻqilgan sahifa va xatcho'plar hali sinxronlanmaydi.

### 23.12 (yettinchi aylanish) — oʻqilgan sahifa va xatchoʻplar sinxroni (A19 ✅)

Kitob holati `lbState` (`prog`, `fav`, `tags`, `recent`, `open`) va `lbNotes`
(xatchoʻp, belgi, qayd) kalitlarida — **toʻgʻridan-toʻgʻri localStorage'da**,
`N.save` orqali emas. Shuning uchun `backupChanged` chaqirilmaydi va
oʻzgarishni oʻzimiz kuzatamiz: har 8 soniyada nusxa solishtiriladi, sahifa
yashirilganda ham yuboriladi.

- Yangi toʻplam nomi: `kutubxona` (`syncweb.OK_NAMES` ga qoʻshildi)
- `ext34.js` ga bitta funksiya qoʻshildi — `stReload()`: tashqi sinxron
  localStorage'ni yangilagach, xotiradagi `ST` va `NOTES` ni qayta oʻqiydi va
  roʻyxatni qayta chizadi. Busiz boshqa qurilmadagi joy faqat sahifani qayta
  yuklagandan keyin koʻrinardi.

**Ikkita xato topildi va tuzatildi** (ikkalasi ham sinovda chiqdi):

1. **Boʻsh yozuv haqiqiy joyni bosib ketardi.** Kitob ochilganda ilova
   `prog[id] = {ts}` yozuvini qoʻyadi — joyning oʻzi yoʻq. Faqat `ts` ni
   solishtirgan birlashtirish shu boʻsh, lekin yangiroq yozuvni tanlardi.
   Endi avval «oʻqilganmi» tekshiriladi (`pct>0 || pg>1 || ch>0 || y>0`),
   keyingina vaqt solishtiriladi.
2. **Oxirgi yozgan qurilma yutardi.** `kpush` endi yuborishdan OLDIN
   `kpull` qiladi: serverdagi nusxa olinadi, birlashtiriladi, soʻng natija
   yuboriladi. Busiz kitobni ochgan, lekin oʻqimagan qurilma boshqasining
   joyini oʻchirib yuborardi.

**Tekshirildi (ikki brauzer konteksti, toza hisob):** A kitobni oʻqidi
(`pct 1`) va xatchoʻp qoʻydi → B qurilmada **aynan oʻsha yozuv** paydo boʻldi
(`ts`, `ch`, `y`, `pct` bir xil) va xatchoʻp ham koʻchdi. 0 xato.

**Sinov haqida saboq:** sinov hisobi qayta ishlatilganda serverda eski
toʻplam qolib, natijani chalkashtirdi. Sinxron sinovlari **har safar toza
hisobda** oʻtkazilishi kerak (`BC-toza-hisob.sh` shuni qiladi).

### 23.12 (sakkizinchi aylanish) — skanerlangan kitoblar uchun OCR (A15 ✅)

Rasm koʻrinishidagi PDF va DjVu dan matn umuman chiqmasdi — na oʻqib, na
qidirib boʻlardi.

**Serverga oʻrnatildi:** `tesseract-ocr` 4.1.1 (Apache-2.0) + `uzb`, `uzb_cyrl`,
`rus`, `eng` tillari, `poppler-utils` (`pdftoppm`). `ddjvu` allaqachon bor edi.
Disk 57 % da qoldi.

**`libweb.py` ga qoʻshilgani:**
- `ocr_boshla(email, fid, kind)` — fon ishini boshlaydi
- `_ocr_pdf` — `pdftoppm -r 200 -gray -png` → sahifa rasmlari → `tesseract`
- `_ocr_djvu` — `ddjvu -format=pgm` bittalab → `tesseract`
- Chegaralar: 30 sahifa, sahifaga 60 soniya, DPI 200
- `_OCR_LOCK` — bir vaqtda faqat bitta kitob tanib olinadi (4 yadro toʻlib
  qolmasin), ishlayotganlari `_OCR_BUSY` da

**Qachon ishga tushadi:** `parse()` matn ajratgandan keyin tekshiradi —
matn yoʻq yoki sahifasiga 40 belgidan oz boʻlsa, fayl PDF yoki DjVu boʻlsa,
OCR fonda boshlanadi. HTTP javobi kutdirilmaydi: `{ocr: true}` qaytadi.

**Brauzer tomoni:** `LIBW.ocrKuz()` — «skan aniqlandi, matn tanilmoqda…»
xabari, soʻng har 10 soniyada holat soʻraladi (6 daqiqagacha). Tayyor boʻlgach
«matn tayyor (N belgi)» deb aytadi va kutubxonani yangilaydi.

**Tekshirildi:** matn qatlami **butunlay yoʻq** PDF (faqat rasm) yuklandi →
OCR oʻzi ishga tushdi → **252 belgi tanildi**, matn aynan toʻgʻri chiqdi
(«Dori vositalari sifati davlat farmakopeyasi talablariga muvofiq…»).
Sahifada 0 xato.

**Eslatma:** bitta sahifa 3–6 soniya oladi, shuning uchun 30 sahifalik skan
taxminan 2–3 daqiqada tayyor boʻladi.

### 23.12 (toʻqqizinchi aylanish) — mobil tajriba va «Bosh ekranga qoʻshish»

**Topilgani (Pixel 7 emulyatsiyasi):** manifest yoʻq, ikonka yoʻq,
`theme-color` yoʻq → Chrome «Ilovani oʻrnatish» ni taklif qilmasdi; bitta
tegish nishoni 36px (barmoq uchun kam); `user-scalable=no` — kitob oʻqiyotgan
odam kattalashtira olmasdi.

**Qoʻshilgani** (`app/server/webpwa/` → serverda `DATA/web/`):
- `manifest.webmanifest` — standalone, uchta ikonka (192, 512, maskable),
  yashil `theme_color`
- `icon-*.png` — ilova belgisidan chizilgan (yashil kvadrat, oq nurlar, sariq markaz)
- `sw.js` — xizmat ishchisi: **avval tarmoq, boʻlmasa kesh**. Shunday qilib
  yangi versiya hamisha koʻrinadi, lekin internet uzilsa ham ilova ochiladi.
  `/api/` hech qachon keshlanmaydi.
- `web.ui.js` → `pwa()` ishchini roʻyxatdan oʻtkazadi (faqat https)
- `build.py` → veb buildga manifest/meta va boshqa viewport qoʻyadi

**Veb viewport APK nikidan farq qiladi:**
`interactive-widget=resizes-content` — ekran klaviaturasi ochilganda sahifa
qisqaradi, pastki panel klaviatura ostida qolmaydi; `maximum-scale=5` —
kitob oʻqiyotganda barmoq bilan kattalashtirish mumkin (APK da eski holicha).

**MUHIM:** `OVZ_VER` endi `build_all.sh` da APK uchun ham beriladi, shuning
uchun veb-maxsus qoʻshimchalar **`OVZ_WEB=1`** bayrogʻiga bogʻlandi. Veb
sahifasini yigʻish: `OVZ_WEB=1 OVZ_VER=<versiya> python3 ext/build.py`.
Busiz manifest va yangi viewport APK ga ham tushib ketardi.

**Tekshirildi:** manifest toʻgʻri (standalone, 3 ikonka), xizmat ishchisi
roʻyxatdan oʻtdi, **internet uzilganda sahifa qayta ochildi**, tegish
nishonlari ≥40px, yon tomonga burilganda chetga chiqish yoʻq, 0 xato.

### 23.12 (oʻninchi aylanish) — ikki qaror rasmiylashtirildi

**1. Tarjima hamisha bepul (Akmal tasdiqlagan).** NLLB-200 CC-BY-NC boʻlgani
uchun tarjima pullik mahsulotning bir qismiga aylansa litsenziya buziladi.
Qaror `app/docs/LITSENZIYA.md` ga yozildi va `/api/web/tr` marshrutining
hujjat satriga ogohlantirish qoʻyildi — kelgusi sessiyalar bilmay paywall
orqasiga qoʻymasin. Rol boʻyicha kvota qoladi, lekin u **suiisteʼmolga qarshi
chora**, sotuv emas.

Tekshirilgan muqobillar: `training/mt/README.md` — sinalgan Apache-2.0
modellarning hech biri oʻzbek uchun NLLB oʻrnini bosmadi.

**2. Lumo ovozlari toʻliq sifatda qoladi.** Kvantlash ovozni buzgani uchun
46 MB model oʻzgarmaydi. Kichraytirilgan nusxalar (`onnx_small/`) **hech qayerga
joylanmadi** — faqat tajriba uchun edi, repozitoriyda yoʻq.

**Pauzadan keyin tekshiruv (7 ovoz):** base, fem, male, nilufar, madina, jasur,
bekzod — **yettitasi ham HTTP 200**, nutq 2,6–3,4 s. Yangi sintez 1,5–2,0 s,
keshdan 0,2 s. `lumo.pt` (40,6 MB) joyida. Xotira 5,9 GB boʻsh.
Tarjima ham ishlayapti: «Salom dunyo» → «Здравствуйте» (0,94 s).

**3. Lumo modeli gzip bilan uzatiladi (yoʻqotishsiz).** Kvantlash ovozni
buzgani uchun model oʻzgarmadi, lekin `/api/model/{name}` endi oldindan siqilgan
`.gz` nusxani beradi — faqat mijoz `Accept-Encoding: gzip` yuborsa va `Range`
soʻramasa. Protsessor band boʻlmaydi: siqish bir marta, qoʻlda bajarilgan.

| Fayl | Diskda | Simda | Tejaldi |
| --- | --- | --- | --- |
| lumo_enc.onnx | 14,8 MB | 13,6 MB | 8 % |
| lumo_dec.onnx | 29,2 MB | 24,0 MB | 18 % |
| **Jami** | **44,0 MB** | **37,6 MB** | **14,5 %** |

Tekshirildi: gzip ochilgandan keyin sha256 **aynan bir xil**
(`2152cf76a4241abf…`), `Range` hamon 206 qaytaradi, `/app/`, `/api/web/me`,
`/api/models.json` — 200. `LumoTts.download` oqimni toʻliq oʻqiydi va
`Range` ishlatmaydi, shuning uchun HttpURLConnection gzip'ni shaffof ochadi:
saqlangan faylning hajmi ham, sha256 ham oʻzgarmaydi, foiz hisobi ham toʻgʻri.
Zaxira: `/root/api2.bak.gzip`. **Yangi APK kerak emas** — oʻzgarish faqat serverda.

**Diqqat:** modelni almashtirganda `.gz` nusxasini ham yangilash kerak
(`gzip -9 -k -f <fayl>`), aks holda eski nusxa berilaveradi.

### 23.12 (oʻn birinchi aylanish) — mehmon ishi hisobga koʻchishi tekshirildi

**Natija: ishlaydi.** Mehmon sifatida qayd yozilib, soʻng hisobga kirilganda
qayd ham, oʻqilgan joy ham serverga koʻchdi (`nMEHMON1`, `prog.sinovkitob`).
Sabab: `SYNC.boot()` kirgan foydalanuvchida `kpull` dan keyin 2 soniyada
`kpush` qiladi, u esa `localStorage` dan oʻqiydi — mehmon vaqtida yozilgani
oʻsha yerda turadi. Kirish oldidan hech narsa yoʻqolmaydi.

**Sinov yozishda tuzoq (men uch marta shunga tushdim):**
1. Qaydlar `localStorage.lbNotes` da **massiv**, `lbState.notes` da emas.
   `lbState` da faqat `prog`, `fav`, `tags`, `open`, `recent` boʻladi.
2. `GET /api/web/sync/<nom>` javobida **`data` — matn**, obyekt emas:
   `JSON.parse(j.data)` qilish shart. Busiz tekshiruv «boʻsh» deb koʻrinadi.
3. Mehmon rejimiga oʻtish uchun tugma **yoʻq** — kirish ixtiyoriy, ilova
   darhol asosiy ekranni ochadi. «Keyinroq» tugmasini qidirgan sinov yiqiladi.
4. Serverda `control` ni toʻgʻridan-toʻgʻri import qilish aylanma importga
   olib keladi: avval `from ovoza_admin import webauth`, keyin `control`.

**Tozalandi:** `sinov.%` hisoblari ham, ularning `web_state` toʻplamlari ham
oʻchirildi (eski sinovlardan 2 ta qoldiq qolgan ekan — SQL bilan oʻchirganimda
`web_state` qolib ketgan; ilovaning oʻz `/api/account/delete` yoʻli ikkalasini
ham oʻchiradi: `filesweb.remove_all` + `syncweb.remove_all`). Bazada 50 hisob,
sinov qoldigʻi 0.

### 23.12 (oʻn ikkinchi aylanish) — qisqa oynada tanishtiruv sahifasi

**Shubha:** 1280×620 oynada tanishtiruv kartasi kesilib qoladi, Google tugmasini
«Boshlash» paneli bosib turadi, email maydoni ekrandan tashqarida — ya'ni
noutbukda kirish mumkin emasdek koʻrindi.

**Tekshirgach — xato yoʻq ekan.** `#onbBody` (`.scroll.onbBody`, `flex:1`,
`overflow:auto`) 412 px aylanadi va oxirigacha aylantirilganda Google tugmasi,
email maydoni va «Emailga kod yuborish» — uchalasi ham toʻliq ochiladi, ustida
hech narsa turmaydi. Mening sinovim **boshqa** `.scroll` elementini aylantirgan
edi (sahifada bir nechta bor), shuning uchun «yetib boʻlmaydi» degan xulosa
chiqdi. Tuzilma soz: `#onb` = flex ustun, `.onbTop` 58 px + `.onbBody` 490 px +
`.onbFoot` 72 px.

**Shunday boʻlsa ham bitta ergonomika kamchiligi bor edi:** qisqa oynada matn
oxirgi qatorning oʻrtasidan tekis kesilib, sahifa shu yerda tugagandek
koʻrinardi — pastda yana oʻqiladigan joy borligi bilinmasdi. Endi
`#onbBody` da aylantiriladigan joy qolsa, `.onbFoot` ustida yumshoq soya chiziq
chiqadi va oxirga yetilganda yoʻqoladi (`#onb.ovzmore`, `web.ui.js`).

Tekshirildi: 620 px — boshida `ovzmore` yoqilgan (412 px qolgan), oxirida
oʻchgan; 900 px — xuddi shunday (132 px); ikkalasida ham 0 ta xato.
**Faqat brauzerda** (`body.ovzweb`), APK'ga tegmaydi.

**Sinov tuzogʻi (yana bittasi):** sahifada bir nechta `.scroll` bor.
Tanishtiruv sahifasini aylantirish uchun aynan `#onbBody` ni olish kerak,
«birinchi aylanadigan `.scroll`» emas.

### 23.12 (oʻn uchinchi aylanish) — bosh sahifa va DKIM

**1. Bosh sahifa eskirgan edi.** `ovoza.cloud` hamon **Ovoza uchun** tester
chaqirardi, holbuki Ovoza 23.12 dan beri Production'da hammaga ochiq. Testerlar
kerak boʻlgan uchta ilova esa sahifada umuman yoʻq edi.

Yangilandi (uch tilda — oʻzbek, rus, ingliz):
- yorliq «Yopiq test ochiq» → «Google Play’da · bepul»;
- sarlavhadagi va pastdagi «yopiq testga qoʻshilish» havolalari Ovoza'ning
  doʻkon sahifasiga va yangi boʻlimga yoʻnaltirildi;
- yangi boʻlim **`#test3`** — «Uchta yangi ilova testerlar kutmoqda»: Reader,
  English, Diary, har birida opt-in havolasi va «🎁 14 kun sinaganlarga —
  Ovoza English (IELTS) kurslariga butunlay bepul» yozuvi;
- `q4` savoli ham toʻgʻrilandi (avval «Ovoza nega ochiq emas» deb turardi).

**Yoʻl-yoʻlakay oʻzim kiritgan xato va tuzatish:** avval opt-in havolalarini
tarjima qilinadigan `<span data-t="...">` ichiga qoʻygan edim — tarjima
`textContent` ni almashtirgani uchun **havolalar yoʻqolardi** (rus va ingliz
tilida 0 ta havola). Havolalar alohida `<a data-t="t3lnk">` ga chiqarildi.
Uch tilda tekshirildi: uchala havola ham joyida, 0 ta xato. Sovgʻa yozuvi juda
och rangda edi — sariq fon va toʻq matn berildi.

**2. DKIM — kalit serverda tayyor, faqat DNS yozuvi yoʻq.** `opendkim` va
`postfix` ishlab turibdi, selektor `ovz1`, kalit
`/etc/dkimkeys/ovoza.cloud/ovz1.private`, KeyTable va SigningTable sozlangan.
DNS holati: SPF **bor** (`v=spf1 +a +mx +ip4:185.196.212.52 ~all` — `+a` bizning
178.218.207.185 ni qamraydi), DMARC **bor** (`p=none`), MX **bor**, DKIM
**yoʻq**. Akmalga tayyor yozuv berildi (`ovoza-DKIM-yozuvi.txt`).
Qoʻyilgandan keyin tekshirish: `opendkim-testkey -d ovoza.cloud -s ovz1 -vvv`.

**Oʻn uchinchi aylanish — tuzatishlar.** Bosh sahifadagi yangi boʻlim telefonda
tekshirilganda ikkita kamchilik chiqdi va tuzatildi:
1. «Testga qoʻshilish» havolalari **26 px** balandlikda edi — barmoq uchun kam.
   Endi `min-height:44px` (nishon oʻlchami standartga mos).
2. «3 qadamda boshlang» boʻlimi hamon **Ovoza** haqida edi («Ovoza'ni yuklab
   oling», «Kutubxona → kitob → ▶»). Endi uchta sinov ilovasiga moslandi:
   «Testga qoʻshiling» → «Ilovani oʻrnating» → «14 kun ishlating» (uch tilda).

Tekshirildi: telefon (390 px, uz va ru) va kompyuter (1280 px, en) — havolalar
44 px, yon tomonga chiqish yoʻq, 0 ta xato.

`ovoza.cloud/ovoza/testlar` sahifasi tekshirildi — u **allaqachon toʻgʻri**:
Ovoza uchun «Google Play'da hamma uchun ochiq», qolgan uchtasi uchun hisob va
test havolasi koʻrsatiladi. Oʻzgartirish kerak emas.

**Mening xatom:** `re.subn` natijasini teskari oʻqidim (u avval **matnni**,
keyin sonni qaytaradi) — birinchi urinish yiqildi, fayl oʻzgarmadi. Zarar
boʻlmadi, lekin bir sikl behuda ketdi.

### 23.12 (oʻn toʻrtinchi aylanish) — K5, K6 va yon menyu

**K5 — OCR endi 30 sahifada toʻxtamaydi.** `libweb.py`: sahifalar bittalab
taniladi (`_ocr_bitta`), ikki bosqichda: birinchi `OCR_PAGES=30` sahifadan keyin
matn saqlanadi va kitob ochiladi; qolganlari `OCR_BOLAK=10` tadan davom etadi,
har boʻlakdan keyin matn yangilanadi va `_OCR_LOCK` boʻshatiladi (boshqa
foydalanuvchining kitobi kutib qolmaydi). Chegara `OCR_MAX=600` sahifa yoki
`MAX_CHARS`. Jarayonlar `nice -n 10` bilan. Sinov: 40 sahifali skan PDF —
**40 tadan 40 tasi tanildi** (1…40-sahifa matnda bor). Zaxira: `/root/libweb.bak.ocr2`.
Cheklov: server qayta ishga tushsa, fon ishi toʻxtaydi — tanilgan qismi qoladi,
davomi oʻzi tiklanmaydi (qayta `parse` chaqirish kerak).

**K6 — 25 MB dan katta PDF sahifa koʻrinishida ochiladi.** `nat.web.js`
`LIBW.big/blok/rng/fill`: katta fayl 512 KB boʻlaklab **sinxron XHR + Range**
bilan oʻqiladi (oxirgi 24 boʻlak eslab qolinadi), ochilgan kitob esa fonda
toʻliq olinadi (`fill`) — tayyor boʻlgach sahifalar xotiradan ochiladi.
Sinov (31,7 MB, 40 sahifa): `libSize` toʻgʻri, `%PDF-1.4`/`%%EOF` oʻqildi,
Range javobi bayt-bayt bir xil, oʻquvchi «PDF · 40 sahifa» ochdi; fon yuklash
tugagach 35-sahifaga oʻtishda **0 ta** yangi soʻrov. Birinchi sahifa mening
sekin kanalimda ~30 s chiqdi (sinxron soʻrovlar paytida sahifa qotib turadi) —
haqiqiy tarmoqda tezroq boʻlishi kerak, lekin oʻlchanmagan.

**Yon menyu:** «Boshqaruv» havolasi har kimga, «Fayllarim» mehmonga ham
koʻrinardi. Endi `/api/web/me` ga qarab: mehmon — boʻlim yoʻq; foydalanuvchi —
faqat «Fayllarim»; admin/ega — ikkalasi. (Ega koʻrinishi kuki yoʻqligi uchun
brauzerda sinalmagan.)

**K4 — nativ debug-belgilar.** Topilma: `libtinyasr_jni.so` APK'ga **debug
maʼlumoti bilan** (6,2 MB) kirib kelgan, tozalangani 1,76 MB. `.so` siqilmay
saqlangani uchun bu toʻgʻridan-toʻgʻri oʻrnatish hajmi edi.
- `build_all.sh`: `llvm-strip --strip-unneeded` (farq > 4 KB boʻlsa; ORT allaqachon
  toza), asl nusxalar `build/sym/<abi>/` da. JNI eksportlari 16/16, LOAD align 0x4000 saqlangan.
- `build_aab.sh`: belgilar AAB ichiga (`BUNDLE-METADATA/com.android.tools.build.debugsymbols/
  <abi>/<nom>.so.dbg`) va `…-native-debug-symbols.zip` ga.
- Sinov yigʻish **11.19.0 (169)**: AAB OK, arm64 `libtinyasr_jni.so` 6 235 024 → 1 763 160,
  armv7 5 262 744 → 1 257 892 (har ABI ≈ −4,5 / −4,0 MB). **Nashr qilinmagan** — Akmal ruxsati kerak.
- 168 uchun `native-debug-symbols-168.zip` (3,72 MB) Play'ga **toʻrtala ilovada** yuklandi
  (App bundle explorer → Скачанные файлы). Usul: dialog ochilgach DOM dagi `file-input` ga
  `file_upload`. Qator tugmasini ref bilan bosish notoʻgʻri dialogni (ReTrace) ochishi mumkin —
  koordinata bilan bosib, dialog sarlavhasini tekshirish kerak.

**K7 — yopildi (xato emas).** Telefonda internet yoʻq boʻlsa rus/ingliz oʻqish
Android tizim ovoziga oʻtadi (`ReadAloud`: «Onlayn ovozga ulanib boʻlmadi — oflayn ovoz
bilan davom etilmoqda»). Piper'ni ilovaga qoʻshish espeak-ng + ≈120 MB model talab qiladi — foydasi kam.

**C6 — kechki eslatma natijasi (audit):** 20–23.12: 12/14, 12/14, 11/13, 12/14 —
har kuni oʻsha ~14 kishi ochmagan boʻlib chiqyapti, yaʼni eslatma xulqni oʻzgartirmayapti.
Bundan tashqari u **Ovoza** testerlariga ketadi, Ovoza esa Production'da — Play uchun endi
ahamiyati yoʻq. Akmalga taklif: oʻchirish yoki uchta sinov ilovasiga qaratish.

**K1 — DNS ahost.uz da** (`rdns1-3.ahost.uz`, kabinet `clients.ahost.uz`). Kirish sahifasi
ochildi, parol bilan kirishni Akmal bajaradi; soʻng TXT `ovz1._domainkey` qoʻshiladi.

### 23.12 (kech, 23:00–23:40) — DKIM qoʻyildi, 11.19.0 (169) Alpha'ga yuborildi

**DKIM (K1) — bajarildi.** DNS ahost.uz da (`clients.ahost.uz` → Мои домены →
ovoza.cloud → DNS-хостинг → DNS-менеджер). Akmal oʻzi kirdi, TXT `ovz1._domainkey`
qoʻshildi (TTL 14440, «Добавить запись» darhol saqlaydi). Tekshiruv:
dns.google — qiymat 420 belgi, kalit bilan **aynan mos**; serverda
`opendkim-testkey -d ovoza.cloud -s ovz1` → **key OK** («key not secure» — DNSSEC
yoʻqligi, odatiy). Postfix: `smtpd_milters` va `non_smtpd_milters` =
`inet:localhost:8891`, opendkim tinglayapti. **Xat yuborilmagan** — haqiqiy
DKIM=pass ni koʻrish uchun bitta sinov xati kerak (Akmal ruxsati bilan).
Zonada ahost shabloni qoldiqlari bor: `default._domainkey` (ahost kaliti) va SPF'dagi
`ip4:185.196.212.52` (= rdns1.ahost.uz). Zarari yoʻq, tegilmadi.

**11.19.0 (169) — `uz.ovoza` Alpha, tekshiruvga yuborildi** (Production EMAS:
tozalangan `.so` haqiqiy telefonda sinalmagan; Akmal Alpha'da diktovkani sinagach
Production'ga oʻtkaziladi). sha256 `ad0e350a503d8476…`, 200 873 597 bayt.
Play koʻrsatkichi: yuklab olish 30,1 MB (−1,1 MB), yangilanish 980 KB, qurilmalar
oʻzgarmadi. Ogohlantirish 2 tadan 1 taga tushdi — nativ belgilar AAB ichidan oʻzi
olindi (3,84 MB); qolgan «mapping yoʻq» ogohlantirishi uchun `mapping.txt` (12,9 MB)
bundle explorer orqali yuklandi. Izohlar en-US/ru-RU.
Yuklash usuli avvalgidek (`/demo/aab` + CORS faqat `https://play.google.com` uchun);
ish tugagach papka va CORS bloki olib tashlandi (`demo/aab` 404, `/app` 200,
`microphone=(self)` joyida; zaxira `/root/vhost.bak.cors169`).
Reader/English/Diary uchun 169 yigʻilmagan.

### 27.12.2026 — 11.19.0 (169) Production'ga, sinov xati yuborildi (SPAMga tushdi), taklif xati yangilandi

**Production.** Akmal Alpha'dagi 169 ni telefonda sinab tasdiqladi → `uz.ovoza`
Production trekida yangi reliz (releases/7): kutubxonadan 169 (11.19.0), 100 % joriy
etish, izohlar en-US/ru-RU («Smaller install size…»). ~12:05 da «Отправить 1
изменение на проверку» → **«Изменения на проверке»**. Natija kuzatilishi kerak.

**Server koʻprigi oʻchiq edi** (oxirgi `.out` 23.12). `deploy\6-server-koprik.bat`
File Explorer orqali qayta ishga tushirildi (Akmal ruxsati bilan, fon rejimida);
konsol oynasi ochiq qolishi kerak. Eslatma: `/var/log/mail.log` YOʻQ — pochta jurnali
faqat `journalctl -u 'postfix*'`; serverda `dig` oʻrnatilmagan (DNS tekshiruvi
`dns.google/resolve` orqali).

**Sinov xati (bitta, Akmalning oʻz manziliga)** — `CP-sinovxat.sh`: mahalliy postfix
(`127.0.0.1:25`), `From: Ovoza <info@ovoza.cloud>`, mavzu `[NAMUNA] …`, yangilangan
taklif matni (uz). Natija:
- postfix: `relay=gmail-smtp-in.l.google.com … status=sent (250 2.0.0 OK)`, navbat boʻsh;
- **Gmail xatni SPAM jildiga soldi** (Gmail qidiruvi: 1 ta natija, sababi SPAM).
- opendkim jurnalida «DKIM-Signature field added» yoʻq — bu imzo yoʻq degani EMAS:
  `opendkim.conf` da `SyslogSuccess` yoqilmagan. Haqiqiy `dkim=pass` ni faqat Gmail'da
  «Показать оригинал» koʻrsatadi (Akmal tekshiradi).
- **Topilgan asosiy nuqson: `178.218.207.185` uchun PTR (teskari DNS) yozuvi yoʻq**
  (NXDOMAIN). Gmail talabi: joʻnatuvchi IP ning PTR yozuvi boʻlishi va u koʻrsatgan
  nom shu IP ga qaytishi shart; aks holda rad etish yoki spam
  (https://support.google.com/mail/answer/81126). IP TURON-NET tarmogʻida
  (RIPE `178.218.200.0–207.255`) — PTR ni server provayderi qoʻyadi:
  `178.218.207.185 → mail.ovoza.cloud` (`mail.ovoza.cloud` A yozuvi bor, shu IP ga
  qaraydi). SPF (`+a`), DMARC (`p=none`), MX, DKIM kaliti DNS'da joyida.
- Xulosa: **sinov oʻtmadi → 30 kishiga yuborish TOʻXTATILDI** (Akmal sharti:
  «sinov oʻtgach yubor»). Tartib: PTR → `SyslogSuccess yes` → qayta bitta sinov →
  Inbox'ga tushsa, Akmal matnni tasdiqlagach yuboriladi.
- Yana bir ehtimoliy nuqson: `Reply-To: info@ovoza.cloud` — MX shu serverga qaraydi,
  `mydestination` da `ovoza.cloud` bor; `info` mahalliy qutisi/aliasi borligi
  tekshirilmagan (javob xatlari qaytib ketishi mumkin).

**Taklif xati yangilandi** (`app/store/promo-testers/mk_mail.py` — uz/ru/en HTML+matn
generatori, endi repoda; `leaflet_mail1227.py` → `out1114/5_taklif_v2.png|jpg`,
serverda `https://ovoza.cloud/demo/lf/5_taklif_v2.jpg`; eski `5_taklif.jpg` joyida):
- «11.14.0» hamma joydan olib tashlandi (sarlavha, rasm, `p1` → «Dekabr yangilanishida»);
- «sanoqli foydalanuvchilardan» → «dastlabki foydalanuvchilaridan»;
- preheader «xato 3 barobar» → «2,5 barobar» (28,8→11,1 = 2,6×; 3× oshirib yozilgan edi);
- yangi bandlar: 4 ta oʻzbekcha ovoz (Nilufar, Madina, Jasur, Bekzod), `ovoza.cloud/app`;
- «butunlay bepul, obuna yoʻq» → «asosiy imkoniyatlar (ovozli oʻqish, diktovka,
  tarjima, qaydlar) bepul, reklama yoʻq» (bosh sahifa matniga mos; obuna keyin
  joriy qilinishi mumkin — vaʼda berilmaydi);
- «Ovozaning oʻzi Play'da hamma uchun ochiq, uchta yangi ilova yopiq sinovda»;
- 4-qadam «kuniga bir marta oching» → «14 kun oʻchirmang, vaqti-vaqti bilan oching»;
- sovgʻa: «14 kun sinaganlarga — Ovoza English (IELTS) kurslariga butunlay bepul».
Qadamlar hamon bot orqali (`@Ovoza1_bot?start=pochta` → Gmail → havola), chunki
yopiq test roʻyxati pochta manzili boʻyicha. Serverda `train/lf_mail_payload2.json`.

**Chala / kutilmoqda:** PTR yozuvi (provayder); Gmail'da `dkim=pass` ni koʻrish;
30 kishiga yuborish (Akmal tasdigʻi + sinov oʻtishi); Production 169 tekshiruvi
natijasi; kechki 20:00 eslatma boʻyicha qaror; oila ilovalari uchun 169.

### 27.12.2026 (kunduzi) — Production nashr qilindi, kechki eslatma qayta qaratildi, oila 169 yigʻildi

**Production: `uz.ovoza` 11.19.0 (169) NASHR QILINDI.** Play Console → Обзор публикации:
«Последняя публикация: 27 декабря 2026 г.», tekshiruvda qolgan oʻzgarish yoʻq. Yaʼni
tozalangan `.so` lar bilan versiya hamma foydalanuvchilarga chiqa boshladi.

**Pochta — DKIM ishlayotgani TASDIQLANDI.** `opendkim.conf` ga `SyslogSuccess yes` va
`LogWhy yes` qoʻshildi (zaxira `/root/opendkim.conf.bak.20261227`), opendkim qayta
ishga tushirildi. Shundan keyin serverning oʻziga yuborilgan sinov xatida:
`opendkim: DKIM-Signature field added (s=ovz1, d=ovoza.cloud)`, xat sarlavhasida
`DKIM-Signature: v=1; a=rsa-sha256; c=relaxed/simple; d=ovoza.cloud; s=ovz1` turibdi.
Kalit DNS bilan mos (`opendkim-testkey` → key OK), demak Gmail'da `dkim=pass` kutiladi.
`info@ovoza.cloud` — virtual alias, `texnopharm@gmail.com` ga yoʻnaltirilgan, yaʼni
`Reply-To` boʻyicha xavotir oʻrinsiz: javoblar Akmalga keladi.

**Qolgan yagona nuqson — PTR.** `dig -x 178.218.207.185` → NXDOMAIN. Provayderga
yuboriladigan xat loyihasi (rus + oʻzbek) tayyor: `/mnt/user-data/outputs/PTR-sorovi-provayderga.txt`
(soʻralayotgan yozuv: `178.218.207.185 → mail.ovoza.cloud`). Server AS59668 Turon Media,
ehtimol tcloud.uz. Yozuv qoʻyilgach — yana bitta sinov xati, Inbox'ga tushsa 30 kishiga
taklif (Akmal 27.12 da matnni tasdiqlagan).

**Kechki eslatma (nudge) — oila ilovalariga qaratildi.** Sabab: Ovoza 23.12 dan
Production'da, uning kundalik zanjiri endi kerak emas, lekin eslatma aynan «Bugun Ovoza
ochilmadi» deb yozardi.
- `nudge.py`: `_active_today` endi `(dev, app)` juftlarini oladi; yangi sof funksiya
  `split(devs, dev_app, opened)` → (oʻrnatilgan-bugun ochilmagan, umuman oʻrnatilmagan)
  oila ilovalari. `pending()` faqat Reader/English/Diary boʻyicha qaraydi; `miss` va
  `apps` alohida maydon. Matnlar uch tilda yangilandi («Sinov ilovasi bugun ochilmadi»,
  «Sinov ilovalari hali oʻrnatilmagan» + «Ovozaning oʻzi endi hamma uchun ochiq» izohi).
  Tugmalar: ochilmaganga doʻkon havolasi, oʻrnatilmaganga opt-in havolasi; Ovoza tugmasi
  olib tashlandi.
- Yangi `due_none()` + `NONE_EVERY = 3`: hali hech narsa oʻrnatmaganlarga bir xil
  «oʻrnating» xabari har kuni emas, **3 kunda bir marta** ketadi (bloklash xavfi).
  Sozlanadi: `config.tg.nudge.none_every`, holat `last_none`.
- `tgbot.py` `/nudge` admin koʻrinishi: endi kimga nima sababdan ketishini koʻrsatadi.
- Yangi test `qa/t127_nudge.py` (23 ta tekshiruv, `run_all.sh` ga qoʻshildi) — hammasi OK.
- Serverga joylandi (zaxiralar `/root/nudge.bak.family.py`, `/root/tgbot.bak.family.py`),
  `ovoza` qayta ishga tushdi, `/testlar` 200.

**MUHIM TOPILMA (yangi eslatma birinchi oʻlchovi):** botdagi **14 ta testerning hech biri
uchta sinov ilovasidan birortasini ham oʻrnatmagan** (`ornatmaganlar: 14`,
`ornatgan-ochmaganlar: 0`). Yaʼni 20–23.12 dagi «12/14» raqami aslida «Ovozani bugun
ochmaganlar» edi va yopiq sinovga aloqasi yoʻq edi. Reader/English/Diary nolda turishining
sababi shu — eslatma emas, **opt-in qilgan odam yoʻq**. Play Console: «Ovoza testers»
roʻyxatida 34 ta manzil bor, lekin roʻyxatda boʻlish ≠ oʻrnatish.

**Oila ilovalari uchun 11.19.0 (169) yigʻildi** (`PRODUCT=<id> ./build_aab.sh 11.19.0 169`):
`Ovoza-Reader-11.19.0.aab` 200 873 596 b, `Ovoza-English-11.19.0.aab` 200 858 866 b,
`Ovoza-Diary-11.19.0.aab` 200 858 868 b + har biriga `-mapping.txt`. **Play'ga
yuklanmadi** — nashr Akmal ruxsatini talab qiladi, u soʻralmagan.

**Chala / kutilmoqda:** PTR (provayder, xat tayyor); Gmail'da `dkim=pass` ni koʻrish
(«Показать оригинал»); 30 kishiga yuborish (PTR + qayta sinovdan keyin); oila 169
AAB larini Alpha'ga yuklash (ruxsat kerak); testerlar: opt-in qilgan odam yoʻq —
taklif xati shu muammoni hal qilishi kerak; Google Cloud 33,75 $ qarz; TEHNIKUM posti;
Mamurov Kamol sharhiga javob; botdagi shubhali akkaunt.

### 27.12.2026 (kechki) — sinov xati tahlili, edge-to-edge nuqsoni, B-roʻyxati tozalandi

**SINOV XATI — AUTENTIFIKATSIYA TOʻLIQ ISHLAYDI.** Gmail'dagi «Показать оригинал»:
`SPF: PASS (178.218.207.185)`, `DKIM: 'PASS', домен ovoza.cloud`, `DMARC: 'PASS'`.
Spamga tushish sababi PTR emas — Gmail oʻz izohida aytdi: «Ранее фильтры распознавали
аналогичные письма как спам», yaʼni 20.12 dagi urinishlar (oʻshanda `From` Gmail alias
sifatida almashtirilgan edi) shu qutida spam deb belgilangan. Bu Akmalning **oʻz
hisobidagi tarix**, boshqa qabul qiluvchilarga tegishli emas. Xat «Не спам» qilindi,
Gmail: «Последующие письма от этого отправителя будут помещаться в папку Входящие».
PTR baribir kerak (Gmail'ning barcha joʻnatuvchilar uchun talabi), lekin u endi
spamning sababi emas.

**PTR — provayder aniqlandi.** 178.218.207.185 = AS59668 Turon Media = **tcloud.uz**
(TCloud, «TURON MEDIA», Turon Telecom infratuzilmasi). Kоʻmak: Telegram
`@tcloud_supports_bot` (eng tez), tel. +998 95 636-04-24 (24/7), `info@tcloud.uz`,
kabinet `my.tdc.uz` yoki `bill.tcloud.uz`. Xat loyihasi (rus + oʻzbek, sinov natijalari
bilan): `/mnt/user-data/outputs/PTR-sorovi-provayderga.txt`.

**YANGI NUQSON TOPILDI VA TUZATILDI — `viewport-fit=cover` yoʻq edi.**
`MainActivity` `setDecorFitsSystemWindows(false)` qiladi (edge-to-edge), CSS'da
`env(safe-area-inset-*)` **42 joyda** ishlatilgan (ext22/34/36/38/103/110/118/119...),
lekin `ext/index.base.html` dagi viewport metasida `viewport-fit=cover` yoʻq edi.
Usiz WebView'da `env(safe-area-inset-*)` **har doim 0** qaytaradi — yaʼni barcha pastki
varaqlar va panellar navigatsiya paneli ostida qolishi mumkin edi. Bir qatorlik tuzatish
kiritildi; yangi test `qa/t128_edge.py` (6 tekshiruv) `run_all.sh` ga qoʻshildi.
Shu sababli **11.19.1 (170)** yigʻildi — toʻrtala ilova uchun.

**Play Console ogohlantirishi (B6) tahlil qilindi — BOOT_COMPLETED qismi notoʻgʻri
pozitiv.** Ogohlantirish: «BOOT_COMPLETED bilan cheklangan turdagi faol xizmatlarni
ishga tushirish Android 15 da taqiqlangan». Tekshirildi: AAB manifestida BOOT_COMPLETED
ni faqat `uz.ovozxat.Reminder` qabul qiladi; uning `onReceive` i alarm qayta
rejalashtiradi va bildirishnoma koʻrsatadi, `startForegroundService` CHAQIRMAYDI
(`DictService.start` / `PlaybackService` faqat `MainActivity` dan chaqiriladi).
Yaʼni ilova Android 15 da bu sababdan yiqilmaydi. Ikkinchi ogohlantirish
(edge-to-edge) esa haqiqiy edi — yuqoridagi `viewport-fit` tuzatishi aynan shu.

**Testerlar fikri (B5) — ikkita ⭐⭐⭐⭐⭐ sharh javobsiz turibdi:**
- Alibek Abdunazarov, 22.12.2026 12:20, Samsung Galaxy A52, Android 11, 11.14.0 (165),
  ruscha: «Отличное приложение. Спасибо разработчикам».
- Murodilla, 23.11.2026 20:20, Galaxy Note20 Ultra 5G, Android 13, 11.0.0 (160),
  asl tili oʻzbekcha: «очень полезная программа».
HANDOVER'dagi «Mamurov Kamol» nomi notoʻgʻri — Play'da bunday sharh yoʻq; Ovoza'ning
ommaviy sharhlari 0 ta. Javob matnlari tayyorlandi, Akmal tasdigʻi kutilmoqda
(ommaviy nashr).

**B4 — botdagi spam akkaunt belgilandi (oʻchirilmadi).** `tg_users` chat 5392071899,
nomi «买USDT请联系 @Beer4455», `n=0` (bironta xabar yubormagan, faqat /start bosgan).
`cat='spam'` qoʻyildi. Jami 27 ta bot foydalanuvchisi, 1 tasi spam.

**B8 — allaqachon bajarilgan ekan:** `tools/setup_env.sh` 39–41-qatorlarda
`onnx onnxruntime sherpa-onnx` oʻrnatiladi, `tdec148` QA'da oʻtyapti. HANDOVER eskirgan edi.

**B9 — logrotate BAJARILMADI.** Jurnal 1,5 GB (journal 1,3 GB, journald cheklovi yoʻq).
Tayyor buyruqlar: `/mnt/user-data/outputs/Server-jurnal-tozalash.txt`. Skript avtomatik
xavfsizlik tekshiruvi tomonidan **bloklandi** (jurnal oʻchirish = xavfsizlik yozuvlarini
oʻchirish). Akmal oʻzi bajaradi yoki aniq ruxsat beradi.

**Oʻsish koʻrsatkichlari (Production'dan keyin):** oʻrnatishlar 23 (+113 %), oyiga faol
qurilmalar 18 (+197 %), joriy etish 100 %.

### 27.12.2026 (kechqurun) — 11.19.1 (170) toʻrtala ilovada tekshiruvga yuborildi

**Akmal 15:31 da uchta ruxsat berdi:** 170 ni Play'ga yuklash, Play sharhlariga javob,
serverdagi jurnalni tozalash. Hammasi bajarildi.

**Jurnal tozalandi (B9 yopildi).** `journald.conf` ga `SystemMaxUse=300M` va
`MaxRetentionSec=30day` (zaxira `/root/journald.conf.bak.20261227`), journald qayta
ishga tushirildi, `journalctl --vacuum-size=300M`. Natija: `/var/log` **1,5 GB → 394 MB**,
journal 1,3 GB → 288 MB, diskda ~1,1 GB boʻshadi (64 % band). Apache jurnallari
oʻzining `logrotate.d/apache2` qoidasi bilan kunlik rotatsiya qilinadi (`rotate 14`),
qoʻlda majburlash shart emas (`logrotate` PATH da yoʻq — cron oʻzi `/usr/sbin/` dan
chaqiradi).

**Play sharhlariga javob berildi (B5 yopildi).** Ikkalasi ham 27.12, 15:51–15:52:
Alibek Abdunazarov'ga ruscha, Murodilla'ga **oʻzbek kirill** (Akmalning doimiy qoidasi).
Matnlarda dekabr yangilanishi (xato 2,5 barobar kam, tinish belgilari, 4 ta yangi ovoz)
va `@Ovoza1_bot` havolasi.

**MUHIM BUILD XATOSI TOPILDI VA TUZATILDI.** Birinchi urinishda `./build_aab.sh 11.19.1 170`
chaqirildi, lekin **`build_aab.sh` ikkinchi argumentni (versionCode) umuman olmaydi** —
u `build/` papkasidagi tayyor manifestni ishlatadi, uni esa `build_all.sh` yozadi.
Natijada AAB ichida 169 qoldi va Play rad etdi: «Код версии 169 уже использован».
Toʻgʻri tartib: **`./build_all.sh <ver> <code>` → `./build_aab.sh <ver>`**. Shu bilan
birga aniqlandiki, 169 da yigʻilgan oila AAB lari ham notoʻgʻri edi (`build_all.sh`
PRODUCT bilan chaqirilmagani uchun ular boshqa ilovaning assetlarini olgan: Diary
200 MB chiqqandi, toʻgʻrisi 122 MB — 22 ta asset fayli, 97 MB). Ular yuklanmagan,
zarar yoʻq.

**Yuborilgan relizlar (hammasi «Изменения на проверке»):**
| Ilova | Trek | Versiya | AAB | Yuklab olish |
|---|---|---|---|---|
| uz.ovoza | **Production** 100 % | 170 (11.19.1) | 200 875 436 b | 30,1 MB |
| uz.ovoza.reader | Alpha | 170 (11.19.1) | 200 875 672 b | 30,1 MB |
| uz.ovoza.english | Alpha | 170 (11.19.1) | 200 860 969 b | 181 MB (PAD yoʻq) |
| uz.ovoza.diary | Alpha | 170 (11.19.1) | 122 464 878 b | — |
Izohlar ikki tilda (en-US, ru-RU): edge-to-edge tuzatishi haqida. Reliz nomi «11.19.1 (170)».

**Oila ilovalarini Production'ga chiqarib boʻlmadi.** Reader'ning Production sahifasi:
«Сейчас вы не можете опубликовать рабочую версию… Отправить заявку можно через панель
управления» — yaʼni Google'ning 12 tester × 14 kun talabi bajarilmagan (hozir opt-in
qilgan tester 0 ta). Shuning uchun uchalasi **Alpha** (yopiq sinov) trekiga yuborildi.
Production'ga oʻtish uchun avval testerlar kerak — taklif xati shuni hal qilishi lozim.

**AAB yuklash usuli (ishlab turgan tartib):** AAB ni 90 MB boʻlaklab train API ga PUT →
koʻprik skripti `pub/demo/aab/` da yigʻadi va Apache'ga vaqtinchalik CORS bloki qoʻshadi
(`Access-Control-Allow-Origin: https://play.google.com`) → Play sahifasida
`javascript_tool` orqali `fetch` → `File` → `DataTransfer` → `input[accept=".aab"]` +
`change` hodisasi. Bitta AAB uchun fetch ~4 daqiqa. Ish tugagach papka va CORS bloki
olib tashlandi (`DB-toza.sh`; zaxira `/root/vhost.bak.after170`), tekshirildi:
`demo/aab` 404, `/app` 200, `/ovoza/testlar` 200, `demo/lf/5_taklif_v2.jpg` 200.

**Qolgan ogohlantirish:** har bir relizda «С типом App Bundle не связан ни один файл
деобфускации» — mapping fayllari (`*-mapping.txt` chiqish papkasida bor) hali
yuklanmagan. Yuklash joyi: Bundle Explorer → versiya → «Загрузить файл деобфускации».

**Chala / kutilmoqda:** PTR (tcloud.uz, xat tayyor); 30 kishiga taklif (Akmal matnni
tasdiqlagan, PTR dan keyin); toʻrtala relizning Google tekshiruvi natijasi; mapping
fayllari; testerlar 0 — opt-in kerak; Google Cloud 33,75 $; TEHNIKUM posti.

**Mapping fayllari yuklandi (27.12, 17:10–17:14).** Toʻrtala 170 relizi uchun ReTrace
fayli (har biri 12 905 734 b, bir xil — bitta kod bazasi) Play'ga qoʻyildi. Yoʻli:
Play Console → ilova → **Все наборы App Bundle** → 170 qatori → **«Скачанные файлы»**
yorligʻi (`?tab=downloads`) → «Файл сопоставления ReTrace» qatoridagi yuklash belgisi →
dialogdagi `input[accept=".txt,.map"]` ga JS bilan `fetch` → `File` → `DataTransfer`.
AAB dagi kabi vaqtinchalik `pub/demo/map/` + CORS bloki ishlatildi, soʻng tozalandi
(`DD-maptoza.sh`, zaxira `/root/vhost.bak.aftermap`): `demo/map` 404, `demo/aab` 404,
`/app` 200, `/ovoza/testlar` 200, `demo/lf` 200.
Nativ otladka belgilari (native-debug-symbols.zip, 3,84 MB) toʻrtalasida ham AAB dan
avtomatik olingan — alohida yuklash shart emas. «С типом App Bundle не связан ни один
файл деобфускации» ogohlantirishi endi yoʻq.

### 27.12.2026 (kechqurun) — brauzer versiyasi (ovoza.cloud/app) kritik tekshiruvi

Akmal: «brauzer variantida ovoz diktovkasi ishlamadi, yozmayapti; lugʻatlar ham chiqmayapti».
Tekshirildi — **uchta mustaqil nuqson** topildi, uchalasi ham `ext/nat.web.js` da.

**1. `asset()` har doim boʻsh qaytarardi — Katta lugʻat shuning uchun yoʻq edi.**
`asset: function () { return '[]'; }` — argument ham olmasdi. Vaholanki lugʻat fayllari
serverda joyida: `/app/lx_idx.json` (7 069 b, **387 121 soʻz**, 684 shard), `lx_<xx>.json`
(1 356 ta fayl, 317 MB; 25 tasi tasodifiy tekshirildi — hammasi 200). `ext90.js` ularni
`N.asset('lx_idx.json')` orqali soʻraydi, javob boʻsh boʻlgani uchun «Hammasi · 0» va
«Hech narsa topilmadi» chiqardi.
Tuzatish: `asset(name)` endi sinxron XHR bilan sahifa yonidan oʻqiydi (ilova javobni
darhol kutadi, shuning uchun sinxron; fayllar 7–30 KB) va natijani `ASSET` keshida saqlaydi.
Tekshirildi: «Hammasi · **15 406**», darajalar A1 791 / A2 1 600 / B1 2 981 / B2 4 253 /
C1 2 433 / C2 3 348; «pharmacopoeia» qidiruvi — transkripsiya /fɑː.mə.kəˈpi.ə/, Tibbiyot
yorligʻi, UZ «farmakopeya», RU «фармакопея», ikkita inglizcha taʼrif, kross-havolalar.

**2. «Tinglanmoqda» holati mikrofon ochilishidan OLDIN qoʻyilardi — diktovka «yozmasdi».**
`start()` da `state('listening')` `getUserMedia` dan oldin turardi. Brauzer ruxsat soʻrab
turganda ilova allaqachon «yozilmoqda» koʻrsatardi, foydalanuvchi gapirardi, lekin
MediaRecorder hali yoʻq edi → `RECbuf` boʻsh → `send()` serverga **hech narsa yubormasdi**
(tekshirildi: yozuv-toʻxtatish tsiklida `/api/web/asr` ga bironta ham soʻrov ketmadi).
Ruxsat oynasi javobsiz qolsa Promise umuman hal boʻlmaydi va ilova abadiy «yozilmoqda»
holatida qolardi.
Tuzatish: `getUserMedia` oldidan `thinking`, `MediaRecorder.start()` dan keyin `listening`;
20 soniyalik kutish chegarasi, tugasa mikrofon boʻshatiladi va «Mikrofon ochilmadi — brauzer
ruxsatini tekshiring» deyiladi. Tekshirildi (javob bermaydigan mikrofon bilan):
`thinking` → 20 s → `idle` + xabar.

**3. Rejim chipi «Ovoza modeli» (oflayn) deb turardi — yozuvda «oflayn» yorligʻi.**
`asrInfo().engine` `'tinyasr-server'` edi; `ext117.js` dagi `active()` bu nomni tanimay,
oxirgi tarmoqqa tushib `{id:'vosk', name:'Ovoza modeli'}` qaytarardi. Shuning uchun
foydalanuvchi onlayn rejimda ham «oflayn» koʻrardi (Akmal rasmida ham shunday edi).
Tuzatish: `engine: 'srv'`; `ext117.js` ga `if(eng==='srv')` tarmogʻi — chip endi
«Ovoza serveri». Brauzerda qurilma modeli yoʻq, shuning uchun «Onlayn / Internetsiz»
almashtirgichi yashirildi (u hech narsani oʻzgartirmasdi).

**Yoʻl-yoʻlakay:** `padState()` stub `'{}'` qaytarib, `ext90.js` ni «Katta lugʻat
yuklanmoqda — 0%» bannerini osishga majburlashi mumkin edi → endi `{"s":"ready"}`
(brauzerda Play Asset Delivery yoʻq, assetlar sahifa yonida). `uzLexGet()` stub `'{}'`
qaytarib, `ext35.js` ni foydalanuvchining talaffuz lugʻatini oʻchirishga olib kelishi
mumkin edi → endi `localStorage`.

**Server tomoni toza:** `/api/web/asr` ga TTS bilan yasalgan audio yuborilib tekshirildi —
«Assalomu alaykum. Bugun havo juda yaxshi.» (0,19 s, audio 3,3 s). `/api/web/tr` ham ishlaydi
(uz→en «Hello world», uz→ru «Здравствуйте»). Yaʼni nuqsonlar faqat mijoz tomonida edi.

Yangi test: `qa/t129_web.py` (19 tekshiruv) — `run_all.sh` ga qoʻshildi.
Veb versiya serverga joylandi (`web_app.html` → `/var/lib/ovoza/web/index.html`,
zaxira `/root/web_index.bak.*`), 2 096 225 bayt, sahifada 11.19.2.

### 27.12.2026 (kech) — brauzerda real vaqtda diktovka, lugʻat preview, dizayn

Akmal: «diktovka matni APK dagidek real vaqtda koʻrinsin — hozir tugma oʻchirilganda chiqyapti;
lugʻatda soʻz ustiga sichqoncha kelganda preview chiqsin; dizaynni keskin yaxshila».

**1. Real vaqtda diktovka (`ext/nat.web.js`).**
Avval butun yozuv bitta blob qilib toʻplanib, `stop()` bosilgandagina serverga ketardi —
shuning uchun matn faqat oxirida chiqardi. Serverda oqimli (streaming) tanish yoʻq, lekin
kutish ham shart emas: **jim pauza boʻyicha boʻlaklash** joriy qilindi.
- `level()` har 100 ms da mikrofon sathini oʻlchaydi; shu yerdan `vad()` chaqiriladi.
- Boʻlak kamida 1,1 s boʻlgach, 600 ms jimlik sezilsa (yoki 13 s toʻlsa) `cut()` joriy
  `MediaRecorder` ni yopadi va `mkRec()` darhol yangisini boshlaydi — oqim uzilmaydi.
- Har boʻlak oʻz webm sarlavhasi bilan toʻliq fayl, shuning uchun mustaqil tanilaveradi;
  kesim jimlikda boʻlgani uchun soʻz boʻlinmaydi.
- `segPush`/`segPump` — bittalab navbat (tartib saqlanadi), har javob darhol `onResult` ga
  beriladi va matn maydoniga qoʻshiladi. `SEGgen` eskirgan yozuvning javobini tashlaydi.
- Toʻxtatishdagi ovozsiz qisqa boʻlak (< 2 600 bayt, VAD ovoz sezmagan) serverga yuborilmaydi.
- Server hisobi oʻzgarmaydi: audio soniyalari bir marta sanaladi (toʻplanib qayta yuborilmaydi).

Brauzerda soxta mikrofon bilan uchdan-uchga sinaldi (TTS bilan ikki jumla + 1,3 s jimlik,
`getUserMedia` almashtirildi): `thinking` 1 ms → `listening` 101 ms →
«Assalomu alaykum.» **2 748 ms** da (audio hali davom etayotganda) → «Bugun havo juda yaxshi.»
**6 141 ms** da. `/api/web/asr` ga 2 ta soʻrov (7 099 va 8 889 bayt). Avval matn faqat
`stop()` dan keyin chiqardi.

**2. Lugʻatda hover-preview (`ext/web.ui.js`).**
Sichqoncha soʻz ustida 260 ms turganda ixcham karta chiqadi: soʻz, transkripsiya, daraja,
UZ/RU tarjima, birinchi taʼrif. Maʼlumot ilovaning oʻz lugʻatidan (`__o90.lookup`, oʻzbek/rus
soʻzga `__o90r.revLookup`) — tarmoqqa chiqilmaydi. Nishonlar: `.w97` (Katta lugʻat roʻyxati),
`.xrl` (sinonim/antonim/kross-havolalar — bitta soʻz kartasida 223 ta), `.xw` (taʼrif va
misollardagi soʻzlar), `.fxw`, `.lxw`. Faqat `(hover:hover) and (pointer:fine)` da va
≥1080px da ishlaydi; karta `pointer-events:none`, ekrandan chiqmaydi (tagiga sigʻmasa
tepaga oʻtadi, u ham sigʻmasa oynaga qisiladi). Raqamli `data-w` (ext46/72/81) ajratiladi.

**3. Dizayn (`ext/web.ui.js`, faqat brauzer, ≥1080px).**
- Sahifa foni — ikkita yumshoq radial gradient; ustun endi chegara chiziq emas, **karta**:
  yuqorisi 18px yumaloq, `0 18px 48px -24px` soya, 14px tepadan. Asosiy ekran (ovozli daftar)
  `section.screen` emas — u `body` ning oʻzida yashaydi, shuning uchun kartani `::before` beradi.
- Qoplama ekranlarda (`section.screen`) sarlavha yopishqoq + blur. Asosiy ekranda yopishqoq
  QILINMADI: sinovda u til yorliqlarini (`#langs`) bosib qoldi, u ekran esa aylanmaydi.
- Raqamlar bir xil enlikda (`tabular-nums`), sarlavhalar zich (`letter-spacing:-.015em`).
- Maydonlar 12px yumaloq, fokusda 3px halqa; chiplar — tabletka shakli.
- Yon menyu: faol boʻlim yonida 3px koʻrsatkich chizigʻi va soya, guruhlar orasi havodor.

Yangi test: `qa/t130_stream.py` (31 tekshiruv) — `run_all.sh` ga qoʻshildi.

**Oldingi hisobotdagi xato tuzatilsin:** «`lxf_`, `lxt_`, `lxc_` fayllari yoʻq» deb yozilgandi —
ular aslida `lf_idx.json` (6 517 b), `li_idx.json` (853 b), `lt_idx.json` (1 797 b) deb nomlanadi
va serverda bor. Brauzerda tekshirildi: soʻz shakllari (`formOf('running')` → `["run","pr"]`),
teskari qidiruv (`revLookup('kitob')` → `["bk.","book"]`), `uzRu('kitob')` → `["книга","книжный"]`,
mavzular indeksi — hammasi ishlaydi. Shuningdek barcha ekranlar aylanib chiqilib,
`[nat.web] vebʼda hali yoʻq` ogohlantirishi **bitta ham** chiqmadi.

### 27.12.2026 (tun) — brauzer versiyasining toʻliq sinovi va tuzatishlar

Akmal: «chala va bajarilmagan qolganlarni oʻzing sina, kamchiliklarni bartaraf et».
Chrome'da soxta mikrofon bilan (TTS nutqi → `MediaStreamDestination` → `getUserMedia`
almashtirildi) uchdan-uchga sinaldi. Topilgan **toʻrtta nuqson tuzatildi**.

**1. Shovqinli xonada diktovka umuman boʻlaklanmasdi (`ext/nat.web.js`).**
VAD chegarasi qatʼiy 0,045 edi. Fon sathi 0,115 boʻlgan sinovda jimlik hech qachon
sezilmadi: 6 soniyada bitta ham soʻrov ketmadi, matn faqat 13 s chegara yoki `stop()`
dan keyin chiqardi. Endi chegara **fonga moslashadi**: oxirgi 3 soniyaning (100 ms × 30)
eng past 4 sathidan 4-chisi (≈10-foizlik) fon deb olinadi, chegara `max(0,045; fon×1,6+0,02)`,
ovoz esa chegaradan 1,35 barobar yuqori boʻlganda tasdiqlanadi (gisterezis).
Eng pastini emas, 10-foizlikni olish sababi: mikrofonning bir lahzalik uzilishi
(Bluetooth, shovqin bostirgich) fonni nolga tushirib, 3 soniya kesimni toʻxtatib qoʻyardi.
Sinov natijasi (ikki jumla, 1,6 s pauza):

| Holat | Avval | Keyin |
|---|---|---|
| Jim xona | 2 boʻlak | 2 boʻlak, birinchi matn 4,3 s |
| Shovqin 0,05 | **0 boʻlak** | 2 boʻlak, 4,3 s |
| Shovqin + har 2 s da 150 ms uzilish | — | 2 boʻlak, 4,2 s |
| Kuchli shovqin 0,10 | — | 3 boʻlak, 3,9 s |

**2. Uzluksiz nutqda birinchi matn juda kech chiqardi.** Boʻlak choʻzilgani sari pauza
talabi qisqaradi: 5 s dan keyin 380 ms, 8 s dan keyin 260 ms (avval doim 600 ms).
Kesim baribir jimlikka tushadi — soʻz boʻlinmaydi. 25 soniyalik uzluksiz nutq sinovida
5 jumlaning hammasi toʻliq va toʻgʻri tanildi.

**3. TTS ilovaga holat yubormasdi (`srvSpeak`).** Ovoz chiqardi, lekin `App.onTts`
hech qachon chaqirilmasdi: «Tinglash» tugmasi holatini koʻrsatmas, ikkinchi bosishda
toʻxtatish oʻrniga **ikkinchi ovoz ustiga qoʻshilib ketardi**. Endi `onTts('start')`,
`onTts('done')` (tugash, xato, `stopSpeak`) va `onTts('error', xabar)` yuboriladi;
brauzer ovozi (`SpeechSynthesisUtterance`) uchun ham. Tekshirildi: start → tugmada
`on` sinfi, done → qaytadi; toʻxtatishda ham `done`.

**4. Kutubxonaga kitob qoʻshib boʻlmasdi — `libSaveText` umuman yoʻq edi.**
«Buferdan» va «Yozish» yoʻllari `nat('libSaveText', …)` ni SINXRON chaqiradi;
funksiya yoʻqligi uchun `nat()` `undefined` qaytarar va «Saqlab boʻlmadi» chiqardi.
Avvalgi tekshiruvim buni sezmagan edi, chunki `miss()` ogohlantirishi faqat *stub*
mavjud boʻlganda chiqadi — bu funksiyalar obyektda umuman yoʻq edi.

Shuning uchun **barcha ext fayllardagi `nat('…')` va `N.…()` chaqiruvlari**
`nat.web.js` kalitlari bilan solishtirildi: **17 ta funksiya yetishmayotgan ekan**.
Hammasi qoʻshildi (endi 0 ta):
`libSaveText`, `libDeleteLocal`, `libCoverGet`, `libCoverPut`, `libCacheSize`,
`libClearCache`, `libFolders`, `libRemoveFolder`, `libRes`, `libPendingView`,
`libOpenExternal`, `playMeta`, `uzWarm`, `noticesConfig`, `lumoState`,
`lumoDownload`, `lumoDelete`.

Matn kitoblar brauzer xotirasida saqlanadi (`ovz:txtb:<id>`), uri `file:txt/<id>` —
ilovaning oʻz `removeBook()` si shunday uri'ni oʻchirishda `libDeleteLocal` ni
chaqiradi, demak qoldiq qolmaydi. `LIBW.parse()` bu uri'ni serverga bormasdan,
toʻgʻridan-toʻgʻri boblarga boʻlib ochadi. Muqovalar `ovz:cv:<id>` da (200 KB chegara).
Sinaldi: kitob saqlandi → oʻquvchida ochildi → ovozli oʻqish karaoke belgilash bilan
ishladi → sahifa qayta yuklangandan keyin ham joyida.

**Sinalgan va ishlayotgani tasdiqlangan:** Jonli subtitr (ikkala jumla ham chiqdi),
Suhbat tarjimoni (uz→ru tarjima bilan), Ovozli daftar (uz va ru), Kutubxona (matn
kitob qoʻshish, oʻqish, TTS), Lugʻat va Katta lugʻat (hover-preview bilan), Qaydlar
(yangi qayd yaratish), bosh sahifa https://ovoza.cloud/.
Barcha ekranlar aylanib chiqilganda konsolda **bitta ham xato yoki
«vebʼda hali yoʻq» ogohlantirishi yoʻq**.

`qa/t130_stream.py` kengaytirildi (31 → 53 tekshiruv), shu jumladan ilova chaqiradigan
HAMMA native funksiya `nat.web.js` da borligini avtomatik tekshiradigan sinov —
kelgusida yana bir funksiya unutilsa, test darhol koʻrsatadi.

### 27.12.2026 (kech, 21:30) — jonli (oraliq) diktovka va UI/UX

Akmal: «diktovka qilganimni men koʻrmayapman, sinxron ravishda yozuvlar koʻz oldimda
paydo boʻlmayapti… gapirayotgan gaplar shundoq koʻrinib tursin, qizil yozuvlari bilan
chiqib»; «UI/UX ni keskin yaxshila, hozir juda oddiy, kam funksional».

**1. Oraliq (jonli) natija — server (`server/ovoza_admin/api2.py`).**
`POST /api/web/asr?partial=1` qoʻshildi: natijani qaytaradi, lekin `_web_usage` ga
**yozmaydi** (aks holda bitta diktovka kunlik chegarani bir necha barobar tez tugatardi)
va chegarasi kengroq (daqiqasiga 150, oddiy soʻrovda 30). Xato boʻlsa jurnalga
yozmasdan boʻsh matn qaytaradi. Serverga joylandi, `systemctl restart ovoza` — active.

**2. Oraliq natija — mijoz (`ext/nat.web.js`).**
Har `MediaRecorder` ichida 1,2 soniyalik taymer: boʻlak yopilishini kutmasdan,
shu boʻlakning hozirgacha yigʻilgan audiosi `?partial=1` bilan yuboriladi va
`onPartial` orqali ekranga chiqadi. Bir vaqtda bitta soʻrov (`pbusy`), eskirgan
javob tashlanadi (`mr !== RECmr`), bir xil matn qayta yuborilmaydi. Boʻlak
oʻlchami 400 ms ga tushirildi (avval 1000 ms) — birinchi oraliq tezroq chiqadi.

Oʻlchangan natija (bitta 7 soniyalik jumla):

| Vaqt | Ekranda |
|---|---|
| 2,9 s | «Farmatsevtika mahsuloti.» |
| 4,1 s | «…mahsulotlari xavfsizligi» |
| 5,5 s | «…xavfsizligi markazi davlat» |
| 7,0 s | «…markazi davlat farmakopeyasini ishlab» |
| 7,9 s | **yakuniy, toʻliq va tuzatilgan matn** |

`#live` matni 0 → 26 → 53 → 81 belgi boʻlib oʻsgani DOM da tasdiqlandi.

**3. «oflayn» yorligʻi yana bir joyda qolgan edi.** Yozuv ustidagi soat
«00:16 · oflayn» deb turardi: ilova `state('listening', msg)` dagi msg `'online'`
boʻlsagina «onlayn» yozadi, bizda msg boʻsh edi. Tuzatildi.

**4. UI/UX (`ext/web.ui.js`, faqat brauzer).**
- **Jonli matn kartasi**: `#live` endi uzuq chegarali qizil karta, chap tomonida
  urib turuvchi nuqta, oxirida miltillovchi kursor. Qizil rang ataylab: tasdiqlanmagan
  matn tayyor matndan darhol ajralib turadi.
- **Mikrofon halqasi**: tugma atrofidagi halqa ovoz sathiga qarab kengayadi
  (`--ovz-lvl`, 120 ms da bir yangilanadi) — mikrofon eshitayotgani koʻrinib turadi.
- **«0:12 Yozilmoqda» soati** — oʻng pastki burchakda, qaysi ekranda boʻlsangiz ham.
  Tanish paytida «Tanilmoqda…» ga oʻtadi.
- **Ctrl+K buyruq paneli** — boʻlimlar va tezkor amallar bitta qidiruvdan ochiladi
  (↑↓ va Enter bilan). Yon menyu pastida «Qidirish va ochish Ctrl K» tugmasi.
- **Ctrl+Shift+D** — diktovkani boshlash/toʻxtatish (matn maydonida turganda ham).
- **Shift+/ (?)** — klaviatura yorliqlari varaqasi.
- **Ustma-ust tushish tuzatildi**: «Tuzatish» paneli chiqqanda «Lotin → Кирилл» va
  «Bayonnoma» tugmalari uning ustiga tushardi — panelga 58px joy ajratildi.

`qa/t130_stream.py` 53 → 75 tekshiruv; `t129_web` yangi `state('listening','online')` ga moslandi.

### 27.12.2026 (22:00) — Kutubxona: PDF sahifa koʻrinishi, OPDS kataloglari, mehmon holati

Akmal: «kutubxonada APK dagi singari PDF, DOCX kitoblar ochilmayapti, koʻp funksiyalar
yoʻq, bor boʻlsa ham ishlamayapti».

**Avval serverni tekshirdim** — matn ajratish sogʻlom. Sinov fayllari serverda yasalib,
`libweb` funksiyalariga berildi:

| Fayl | kind | Belgi | Natija |
|---|---|---|---|
| t.pdf | pdf | 146 | ✓ matn toʻliq |
| t.docx | docx | 145 | ✓ |
| t.epub | epub | 145 | ✓ |
| t.txt / t.html / t.fb2 | — | 145–196 | ✓ |

(pptx/xlsx sinovim buzuq fayl boʻlgani uchun oʻtmadi — kutubxona kodining kamchiligi emas.)
OCR (tesseract) serverda oʻrnatilgan.

**Demak nuqsonlar mijozda edi — uchtasi topildi va tuzatildi.**

**1. PDF matn rejimida ochilardi, APK dagidek sahifa koʻrinishida emas.**
`LIBW.book()` da `ext` faqat `bytes`/`big` da yozuv boʻlsa `'pdf'` boʻlardi, ular esa
`sync()`/`prefetch()` dan keyin toʻlardi. Natijada **endigina yuklangan PDF hamisha
matn rejimida** ochilar, sahifa koʻrinishi faqat sahifa qayta yuklangandan keyin paydo
boʻlardi. Endi `kind === 'pdf'` boʻlsa darhol `'pdf'`, hajmi esa `big` ga yoziladi —
`blok()` kerakli 512 KB ni Range soʻrovi bilan sinxron oladi. `fill()` ga chegara
qoʻshildi: 50 MB dan katta fayl butunlay xotiraga tortilmaydi.

**2. «Tarmoq» (OPDS kataloglari) umuman ishlamasdi — `libHttp` stub edi.**
Brauzer boshqa saytdan CORS tufayli oʻqiy olmaydi. Serverga `GET /api/web/net?url=…`
vositachisi qoʻshildi; `netget.fetch()` ga `ochiq=True` rejimi qoʻshildi — xostlar
roʻyxati bilan cheklanmaydi, lekin **https majburiy** va har bir qadamda xost ommaviy
IP ga qarashi tekshiriladi (SSRF himoyasi saqlanadi). Tekshirildi:
`http://127.0.0.1:8090/` → «faqat https havola», `https://localhost/` → «ruxsat
etilmagan manzil», `https://m.gutenberg.org/ebooks.opds/` → 200.
`libDownload` ham joriy qilindi (`/api/web/import` + `ochiq:1`).

Brauzerda uchdan-uchga sinaldi: Tarmoq → Project Gutenberg → Popular → muqovalari
bilan haqiqiy kitoblar roʻyxati (Pride and Prejudice, Moby Dick, Frankenstein…).

**Oʻlik katalog manzillari almashtirildi** (`ext/ext34.js` — APK ga ham tegishli):
Feedbooks `public_domain.atom` → **404**, Internet Archive `bookserver.archive.org`
→ **umuman javob bermaydi**. Endi: Project Gutenberg, Project Gutenberg (eng koʻp
yuklanganlar), Feedbooks `catalog/index.atom` — uchalasi tekshirildi.

**3. Mehmon kitob qoʻsha olmaydi, lekin buni bilmasdi.**
Mehmonda server kvotasi 0 (`/api/web/me` → `quota_mb: 0`). Avval foydalanuvchi
«Fayl tanlash» ni bosib, faylni tanlab boʻlgandan keyin **«kirish kerak»** degan
tushunarsiz xato olardi. Endi: (a) `LIBW.pick()` fayl oynasini ochishdan oldin
tekshiradi va sababni aytadi; (b) Kutubxona ekranining oʻzida «Kirish» tugmasi bilan
izoh chiqadi — diktovka, lugʻat va matn qaydlari kirishsiz ham ishlashi aytiladi.

**4. «Papka qoʻshish» fayl tanlash bilan bir xil edi** — endi haqiqiy papka tanlash
(`webkitdirectory`), ichidan faqat oʻqiladigan formatlar olinadi (eng koʻpi 50 ta).
**`libConvert`** (DjVu→PDF) stub oʻrniga tushunarli xabar beradi.

`qa/t130_stream.py` 75 → 97 tekshiruv.

### 27.12.2026 (22:45) — Audiolar boʻlimi vebda, Google Drive, kirish/kvota xatosi

Akmal: «kirgan holatda PDF/DOCX yuklashni sinash imkoni boʻlmadi, kirmagansan deyapti…
Gmail orqali kirsa Google disk orqali fayllarni ochish imkoni ham boʻlsin» + Audiolar
boʻlimini ham qilish.

**1. Kvota mantigʻida xato — kirganlarga ham yuklashni toʻsardi.**
Serverda `quota_mb = 0` **«cheksiz»** degani (`webauth.LIMITS`: ega va admin uchun 0),
men esa uni «joy yoʻq» deb oʻqib, oldingi tuzatishda tekshiruv qoʻyib yuborgandim.
Ega/admin hisobida kitob yuklash shu sababdan toʻsilardi. Tuzatildi: faqat `kirgan`
tekshiriladi, mehmonda esa serverning oʻzi yuklashni taqiqlaydi (`quota_bytes` → -1).
Kirish oynasining oʻzi sogʻlom: Google tugmasi, email+parol, 6 xonali kod — hammasi
joyida, `googleClientId` ham bor.

**2. Google Drive / OneDrive havolasi.**
Avval «Veb-sahifa (havola)» bandi disk havolasini **sahifa matni** sifatida olishga
urinardi — natijada hujjat emas, Google ning HTML sahifasi qoʻshilardi. Endi:
- `ext34` ga `DRIVE` namunasi va `driveBook()` qoʻshildi — disk havolasi fayl sifatida
  olinadi (`/api/web/import`, serverda netget havolani toʻgʻridan-toʻgʻri yuklash
  manziliga oʻgiradi);
- «Kutubxonaga qoʻshish» menyusiga **«Google Drive / OneDrive havolasi»** bandi qoʻshildi;
- «Veb-sahifa (havola)» ga disk havolasi kiritilsa ham avtomatik shu yoʻlga oʻtadi;
- `libDownload` endi ajratadi: disk havolasi → `ochiq:0` (netget oʻgiradi),
  OPDS katalogi → `ochiq:1`.

**3. Audiolar boʻlimi — 18 ta `au*` stub oʻrniga ishlaydigan pleyer.**
Ilovada bu boʻlim Java bilan ishlangan, brauzerda esa hammasi `miss()` edi: «Audiolar»
ochilmas, hujjatdan MP3 yasab boʻlmasdi. Butun boʻlim brauzer vositalari bilan qayta
qurildi (`ext/nat.web.js`, ~250 qator):
- **Ovoz** — serverdagi TTS, gap-gap sintez (`onAuProg(i,n)` bilan jarayon koʻrsatiladi);
- **Saqlash** — IndexedDB (`ovz_au`): yozuv metama'lumoti + har gap uchun alohida MP3.
  localStorage yaramaydi — bitta audio bir necha MB;
- **Ijro** — bitta `<audio>`, boʻlaklar ketma-ket qoʻyiladi. MP3 larni yelimlab
  qoʻyilsa sarlavhasiz faylda `currentTime` ishonchsiz boʻlardi — shuning uchun
  boʻlaklab ijro: **izlash aniq ishlaydi**.
- Joriy qilindi: `auList, auMeta, auOpen, auPlay, auPause, auStop, auSeek, auSpeed,
  auLoop, auState, auTitle, auRename, auDelete, auEditSeg, auShare, auSynth,
  auSynthCancel, auSynthStopKeep`.

Brauzerda uchdan-uchga sinaldi (3 gapli matn):

| Qadam | Natija |
|---|---|
| Sintez | `prog 0/3 → 1/3 → 2/3 → saved`, jami **12 197 ms** |
| Boblar | 0–3266, 3266–7662, 7662–12197 ms |
| Ijro 2,5 s | `pos 2453`, `playing: true` |
| `auSeek(9000)` | 1,4 s dan keyin `pos 10399` ✓ |
| `auSpeed(1.5)` | tezroq oldinga siljidi ✓ |
| `auPause` | `playing: false` ✓ |

Ekranda: sarlavha, vaqt belgilari bilan gaplar roʻyxati (joriy gap ajratib
koʻrsatiladi), har gap yonida tahrir qalami, «Nomini oʻzgartirish / Matnni nusxalash /
Oʻchirish», izlash chizigʻi, −10/+10, tezlik 0,5×–2×, takrorlash rejimlari.
Sana xatosi ham tuzatildi (roʻyxatda `created` yoʻqligidan 01.01.1970 chiqardi).

`qa/t130_stream.py` 97 → 136 tekshiruv. Ilova chaqiradigan **barcha** native
funksiyalar mavjud (yetishmaydigan: 0).

### 27.12.2026 (23:30) — fayl oynasi, «koʻz» rejimidagi sakrash, alohida manzillar

Akmal: «ovozli daftar matnini ham ovozlash; koʻz rejimida oʻzidan-oʻzi Bosh menyuga
oʻtib ketyapti; Papka qoʻshish orqali fayllarni ochib boʻlmayapti; ishchi oyna chala
ochilib menyu tugmalari kesilyapti; alohida menyular alohida sahifada ochilishi kerak».

**1. ASOSIY SABAB topildi: fayl tanlash oynasi umuman ochilmasdi.**
11.19.7 da qoʻshgan kirish tekshiruvim `pick()` ni asinxron qilib qoʻygandi:
```
tekshir().then(function(){ ... self.pick2(); })   // ← xato
```
Brauzer fayl oynasini foydalanuvchi bosishi bilan bogʻlaydi va **tarmoq soʻrovidan
keyin bloklaydi** — shuning uchun «Fayl tanlash» ham, «Papka qoʻshish» ham jim
qolardi. Endi kirish holati **keshda** (`LIBW.me`, `meYangila()` start va har
bosishdan keyin yangilaydi), `pick()` esa sinxron. Brauzerda oʻlchandi: ikkala oyna
ham **1 ms** ichida ochiladi (`accept` filtri bilan fayl oynasi, `webkitdirectory`
bilan papka oynasi).

**2. «Koʻz» rejimida Bosh menyuga sakrash — mening regressiyam.**
`watchdog()` ekran boʻshligini `#text` koʻrinishi boʻyicha tekshirardi. «Lugʻat
koʻrinishi» (`#wvT`, rangli markerlar) yoqilganda matn maydoni yashirilib, oʻrniga
qoplama (`#textV`) chiqadi — tekshiruv ekranni «boʻsh» deb hisoblab, ishlayotgan
odamni **2 soniyada** Bosh menyuga tashlardi. Endi `textV`, `srcPane`, `langs`,
`mode117` va `main` ham hisobga olinadi, qaror esa **10 soniya** ketma-ket
boʻshlikdan keyin qabul qilinadi. Sinov: koʻz rejimida 16 soniya — sakramadi.

**3. Ishchi oyna kesilishi.** Ustun kengligi qatʼiy 980/1080px edi; 1100–1300px li
oynada yon menyu (268px) bilan birga sigʻmay, sahifa yon tomonga siljir va menyu
tugmalari kesilardi. Endi kenglik oynaga moslashadi
(`min(880px, 100vw − rail − 40px)` va h.k.), `overflow-x:hidden` qoʻshildi.

**4. Diktovka matnini ovozlash.** Ilovadagi «Tinglash» faqat TARJIMA maydonini
oʻqiydi. Matn maydoni ustidagi asboblar qatoriga alohida karnaycha tugmasi qoʻshildi
(`#ovzspk`): matnni serverdagi TTS bilan oʻqiydi, til `#langs` dan aniqlanadi,
ijro paytida tugma yonadi, ikkinchi bosishda toʻxtaydi. Sinaldi.

**5. Har boʻlim — alohida manzil.**
`/app/bosh`, `/app/kutubxona`, `/app/lugat`, `/app/qaydlar`, `/app/profil`,
`/app/audiolar`, `/app/katta-lugat`, `/app/suhbat`, `/app/subtitr`, `/app/sozlamalar`.
Mijozda History API (`history.pushState` + `popstate` — **orqaga tugmasi ishlaydi**),
serverda esa StaticFiles ning `get_response` i qayta aniqlangan: boʻlim nomi 404
boʻlsa `index.html` beriladi.

⚠️ **Muhim tajriba:** avval buni alohida `@app.get("/app/{slug}")` yoʻli bilan qilgandim —
u bir boʻgʻinli **hamma** manzilni ushlab, `lx_idx.json`, `sw.js` va lugʻat
shardlarini 404 qilib qoʻydi. StaticFiles ning oʻzida ushlash toʻgʻri yoʻl.
Tekshirildi: `/app/kutubxona` 200, `/app/yoq-sahifa` 404, `/app/lx_idx.json` 200,
`/app/lx_aa.json` 200, `/app/sw.js` 200.

`qa/t130_stream.py` 136 → 160 tekshiruv.

### 27.12.2026 (23:55) — «Tanish xizmati javob bermadi» xatosining asl sababi

Akmal: «audio yozganda oʻrtada yozmasdan "tanish xizmati javob bermadi" xatosi chiqdi».

**Ikki sabab topildi — ikkalasi ham tuzatildi.**

**1. Xato xabari notoʻgʻri edi (asosiy sabab).**
Server kunlik chegara tugaganda `429 {"detail":"kunlik chegara tugadi"}` qaytaradi.
Mijoz esa xatoni shunday tekshirardi:
```
toast(m.indexOf('429') >= 0 ? 'Kunlik chegara tugadi' : 'Tanish xizmati javob bermadi')
```
`m` — javob MATNI (`{"detail":"kunlik chegara tugadi"}`), unda «429» yoʻq, holat kodi
esa umuman olinmasdi. Shuning uchun **chegara tugaganda ham «Tanish xizmati javob
bermadi»** chiqardi. Endi kod `err.kod` ga olinadi va sabab aniq aytiladi:
- `429` + «kunlik» → «Kunlik ovoz chegarasi tugadi. Hisobga kirsangiz chegara
  kattaroq boʻladi» va yozuv toʻxtatiladi (behuda davom etmaydi);
- `429` + «juda koʻp soʻrov» → 0,9 s kutib qayta urinadi;
- `413` → «Yozuv juda uzun — qisqaroq gapiring»;
- boshqalari → bir marta qayta urinish, soʻng xabar.
Soxta javoblar bilan uchala yoʻl sinaldi — har biri toʻgʻri xabar beradi.

**Diqqat:** mehmon chegarasi **IP boʻyicha** hisoblanadi (`web_usage.who = ip:…`).
27.12 kuni shu IP dan 602,4 soniya sarflangan (chegara 600) — yaʼni mening
sinovlarim va Akmalning yozuvlari **bitta hisobni** boʻlishgan. Shuning uchun
xato uning yozuvi oʻrtasida chiqqan. Kirgan foydalanuvchida hisob email boʻyicha
yuritiladi (`user`: 3600 s/kun, `owner`: cheksiz).

**2. Oraliq soʻrovlar yakuniy soʻrovni ochdan oʻldirardi.**
Serverda ASR hovuzida atigi **2 ta ishchi** bor (`OVOZA_ASR_WORKERS=2`, 4 yadroli
server, har ishchi 2 oqim). Oraliq (jonli) soʻrovlar har 1,2 soniyada kelib,
oʻsib boruvchi audioni dekodlaydi va ikkala ishchini egallaydi; yakuniy soʻrov
esa `q.get(timeout=30)` da turib, 30 soniyadan keyin xato berardi.
Tuzatildi:
- **serverda** — oraliq soʻrov ishchini atigi **2 soniya** kutadi va boʻsh
  natija qaytaradi (`recognise(..., wait=2, max_sec=24)`); yakuniy soʻrov
  avvalgidek 30 soniya kutadi, yaʼni **ustuvorlik yakuniyda**;
- **mijozda** — yakuniy boʻlak navbatda yoki tanilayotgan boʻlsa (`SEGbusy ||
  SEGq.length`) oraliq soʻrov umuman yuborilmaydi; boʻlak 9 soniyadan oshsa ham
  yuborilmaydi (u tez orada yopiladi).

**3. Qolgan chegara koʻrinadigan boʻldi.** Server har yakuniy javobda `qolgan`
soniyani beradi; 120 soniyadan kam qolganda ogohlantirish chiqadi, yozuv
soatida esa «Yozilmoqda · 2:30 qoldi» deb turadi.

`qa/t130_stream.py` 160 → 171 tekshiruv.

## 28.12.2026 — chegaralar 20×/50× va Chrome kengaytmasi

### Chegaralar (`server/ovoza_admin/webauth.py`)
Akmal: «Mehmon uchun 20 barobar, roʻyxatdan oʻtganlarga 50 barobar, menga chegara yoʻq».

| Rol | `asr_day` (eski → yangi) | `tts_day` | `tr_day` |
| --- | --- | --- | --- |
| guest | 600 → **12 000** (20×) | 20 000 → 400 000 | 20 000 → 400 000 |
| user | 3 600 → **180 000** (50×) | 200 000 → 10 000 000 | 200 000 → 10 000 000 |
| author / moderator | 300 000 / 400 000 | 20 / 30 mln | 20 / 30 mln |
| admin | 0 (cheksiz) | 0 | 0 |
| **owner** (`OVOZA_WEB_OWNER`, odatiy texnopharm@gmail.com) | **0 — cheksiz** | 0 | 0 |

- `asr_sec` (bitta soʻrovdagi audio) kunlik chegara kabi koʻtarilmadi: ASR hovuzida 2 ta
  ishchi bor, 40 daqiqalik bitta fayl ularni uzoq band qilardi. Brauzer diktovkasi
  baribir ≤13 soniyalik boʻlaklar yuboradi. Ega uchun `asr_sec=0` → `_cap` 36 000 s.
- `limits_of()` da yangi qoida: **rol `owner` boʻlsa, hisobdagi `daily_sec`/`quota_mb`
  ustunlari ustun turmaydi** — egaga chegara qoʻyib boʻlmaydi.
- `who()` ga uchinchi yoʻl qoʻshildi: `X-Ovoza-Web` sarlavhasi (kuki qiymati).
  Sabab: kuki `SameSite=lax`, Chrome kengaytmasidan yuborilmasligi mumkin.
  Tekshirildi: sarlavha bilan `rol=owner`, sarlavhasiz `rol=guest`.

### Chrome kengaytmasi — `app/extension/chrome/`
MV3. Yuklab olish: https://ovoza.cloud/app/ovoza-chrome.zip (≈30 KB),
sahifa: https://ovoza.cloud/app/kengaytma.html, ДФ rail'ida «Kengaytma» bandi.

| Fayl | Vazifasi |
| --- | --- |
| `manifest.json` | activeTab, scripting, storage, sidePanel, downloads, contextMenus, cookies, offscreen; host: ovoza.cloud |
| `background.js` | yon panelni ochish, content.js ni talab boʻyicha joylash, `/api/web/tts` dan gap-gap ovoz olish, ijro navbati |
| `content.js` | matnni gaplarga ajratish, sichqoncha bilan boshlanish nuqtasi, joriy gapni belgilash (CSS Custom Highlight), zaxira ijro |
| `offscreen.js/html` | ovozni kengaytma hujjatida ijro etish — sahifaning avtomatik-ijro siyosati toʻsmasligi uchun |
| `panel.js/html/css` | til (uz/ru/en), ovoz (11 ta, ayol/erkak filtri), tezlik 0,6–2×, ton 0,75–1,35×, MP3 yuklab olish, hisob holati |

**Ton usuli:** serverdan `speed = S/P` soʻraladi, ijro `playbackRate = P` +
`preservesPitch = false`. Brauzerda sinaldi: P=1,25 da server 7,70 s beradi,
1,25× ijroda 6,16 s eshitiladi — P=1 dagi 6,17 s bilan bir xil temp, ton esa baland.

**Gaplarga ajratish:** qisqa parchalar («(yun.», «1952 y.») bitta blok ichida
oldingi gapga qoʻshiladi. uz.wikipedia.org/wiki/Farmakopeya da 27 → 15 gap,
oʻrtacha 114 belgi.

**MP3:** boʻlaklar `new Blob(parts,{type:'audio/mpeg'})` bilan ulanadi —
`decodeAudioData` 7,23 s (boʻlaklar yigʻindisi 7,10 s), toʻliq ijro etiladi.
MV3 xizmat ishchisida `URL.createObjectURL` yoʻq, shuning uchun MP3 **panelda** yigʻiladi.

### Chala qolganlar
- Chrome Web Store va Microsoft (Word) doʻkoniga joylash — hisob, toʻlov va
  tasdiqlash kerak, Claude oʻzi qila olmaydi.
- Kengaytma Chrome'da jonli sinalmagan: `chrome://extensions` kengaytma
  tomonidan boshqarilmaydi, «Load unpacked» ni Akmal oʻzi bajaradi.
- Word uchun Office add-in hali yozilmagan (manifest + taskpane kerak).

## 28.12.2026 (2) — kengaytma nosozligi, Word, do'kon va qolgan ishlar

### Kengaytma v1.1.0 — nima buzilgan edi
Akmal: «rasshireniya ishlamadi, ovoz chiqmadi». Sabab: `manifest.json` da faqat
`https://ovoza.cloud/*` ruxsati bor edi. `chrome.scripting.executeScript` kun.uz
sahifasiga `content.js` ni joylay olmadi, xato esa `async` IIFE ichida yoʻqoldi —
`reply()` chaqirilmay, panel «Matn tayyorlanmoqda…» da qotib qoldi.

Tuzatildi:
- `host_permissions: ["<all_urls>", "https://ovoza.cloud/*"]`
- fon xizmatidagi barcha xabarlar `try/catch` bilan oʻralgan, har doim javob
  qaytadi; `xatoMatn()` tushunarli xabar beradi
- **oldindan yuklash:** joriy gap ijro etilayotganda keyingisi yuklanadi.
  Oʻlchandi (ovoza.cloud, 4 gap): 1-gap 742 ms, 2–4-gaplar **0 ms** kutish
- matn ajratish: `ROOTS` roʻyxati (article, [itemprop=articleBody] va b.) +
  `havolaBlok()` — faqat havoladan iborat bloklar (sarlavhalar roʻyxati, menyu)
  oʻqilmaydi; `h1` sarlavha boshiga qoʻshiladi.
  kun.uz maqolasida: 30 gap (menyu va «oʻxshash xabarlar» bilan) → **4 gap**, sof matn
- panelda «Tashxis» tugmasi: varaq, sahifaga kirish, ruxsat, yashirin hujjat,
  kuki, server javobi (ms), rol
- `chrome.tabs.onActivated` — varaq almashsa panel yangilanadi

### Word qoʻshimchasi — `app/extension/word/`
`https://ovoza.cloud/app/word/taskpane.html` (Office.js). Butun hujjat / kursordan /
tanlangan matn; oʻqilayotgan xatboshi `par.select()` bilan belgilanadi; MP3.
Serverda ikkita toʻsiq olib tashlandi:
- `app.py` `_SecHeaders`: `/app/word` uchun `X-Frame-Options` qoʻyilmaydi,
  `CSP_WORD` da office.js manbalari ochiq
- Apache vhost (`OVOZA_WORD_FRAME`): `<Location /app/word>` da `Header unset
  X-Frame-Options` — Apache ham oʻz sarlavhasini qoʻshardi
- Hisob: `/api/web/ext/token` (faqat kuki bilan) + `ulash.html` + Office dialogi;
  token `localStorage.ovzTok` da, soʻrovlarda `X-Ovoza-Web`

### Chrome Web Store — `app/extension/store/`
`sahna.py` va `plitka.py` Playwright bilan haqiqiy `panel.html`/`panel.css` dan
render qiladi: 5 ta 1280×800 skrinshot + 440×280, 920×680, 1400×560 plitkalar.
`DOKON.md` — kartochka matnlari, **ruxsatlar izohi** (review da eng koʻp
soʻraladigan `<all_urls>` uchun tayyor javob), maxfiylik boʻlimi javoblari.
`privacy.html` ga 7a boʻlimi qoʻshildi (kengaytma va Word).

### Sinovdan oʻtkazilgan eski «chala» ishlar
| Ish | Natija |
| --- | --- |
| Kirgan holatda PDF/DOCX yuklash | **Ishlaydi.** Ega tokeni bilan sinaldi: docx 210 belgi / 2 sahifa, pdf 201 belgi / 2 sahifa |
| pptx / xlsx | **Ishlaydi.** pptx «— 1-slayd —», xlsx «— Sheet —» sarlavhalari bilan |
| DjVu | **Ishlaydi.** Matn qatlamisiz DjVu (2 sahifa) yuklandi → OCR fonda 25 soniyada 203 belgi berdi |
| Kalendar (`cal*`) | **Vebda kerak emas** — `ext110/119/120` boshida `if(PID!=='diary')return`, yaʼni kalendar faqat Ovoza Diary mahsulotida. Veb qurilmasi `ovoza` mahsuloti |
| Play 11.19.1 (170) | **Jonli** — Play sahifasi «Oxirgi yangilanish: 27-dek, 2026» |
| PTR | **Yoʻq** — `socket.gethostbyaddr('178.218.207.185')` xato beradi. Xat loyihasi: `app/docs/XATLAR.md` |

### Audiolarni sinxronlash (yangi)
`/api/web/sync/audio` orqali faqat yozuv tavsifi (id, nomi, matni, tili, tezligi,
sanasi) yuboriladi — MP3 boʻlaklari emas (bir bob oʻnlab MB, kvotani yeb qoʻyardi).
Boshqa qurilmada yozuv roʻyxatda koʻrinadi, ochilganda `AUD.rebuild()` ovozni shu
yerda qayta yasaydi. Oʻchirish «qabr toshi» (`ochirilgan`, 30 kun) bilan tarqaladi.

### Boʻlim manzillari
`/app/audiolar` Bosh sahifaga otib yuborardi: `routePush` har 600 ms da ishga
tushib, `routeOpen` (900 ms) dan oldin manzilni almashtirardi; ustiga `au` uchun
tabbar tugmasi yoʻq edi (u «Qaydlar» ga almashtirilgan). Tuzatildi: `routeOpen`
6 soniyagacha urinadi va `ROUTE.boot` ungacha yoqilmaydi; Audiolar `scr('au')`,
Jonli subtitr `__o86.open()`, Suhbat `__o81.open()`, Sozlamalar `#hubSet`.
`slugNow` ustma-ust ochilgan ekranlardan joriysini saqlaydi.
Jonli sinaldi: audiolar, subtitr, sozlamalar, kutubxona, lugat, qaydlar, profil,
katta-lugat, suhbat, bosh.

### Chala qolganlar
- Chrome Web Store va AppSource ga joylash — hisob va toʻlov Akmalda
- Kengaytma Word va Chrome'da Akmal tomonidan jonli sinalishi kerak
- PTR xati yuborilmagan; 30 kishiga taklif xati yuborilmagan (ruxsat kutilmoqda)
- Audiolar sinxronini ikki qurilmada jonli sinash kerak (kirgan hisob bilan)

## 28.12.2026 (3) — qolgan ishlar bajarildi

- **syncweb.py** `OK_NAMES` ga `audio` qoʻshildi (ilgari server «nomaʼlum toʻplam
  nomi» deb rad etardi — sinxron umuman ishlamasdi).
- **nat.web.js** `syncPull`: oʻchirilganlarni olib tashlashda roʻyxat nusxasi
  boʻyicha yuriladi. Ilgari `del()` `self.recs` ni qaytadan yigʻar, aylanish esa
  oʻsha roʻyxat boʻyicha borardi — har oʻchirishda keyingi yozuv oʻtkazib
  yuborilardi.
- Sinov (ega tokeni bilan, ikki «qurilma»): A yuboradi → B oʻqiydi (282 bayt,
  ovoz boʻlaklari yoʻq) → B a1 ni oʻchirib a3 qoʻshadi → A da `['a2','a3']` va
  `ochirilgan: ['a1']`. Mehmon 401.
- **Word qoʻshimchasi oʻrnatish fayli**: `extension/word/Ovoza-Word-ornatish.reg`
  (va `...-ochirish.reg`). Office qoʻshimchalarni
  `HKCU\Software\Microsoft\Office\16.0\WEF\Developer` kalitidan oʻqiydi
  (Microsoft Learn: «The Data value for each entry is the path to the add-in's
  manifest… When an Office application launches, it reloads all add-ins listed
  in this key»). Lenta tugmasini fonda bosib boʻlmadi (Office ruxsat bermaydi),
  shuning uchun registr yoʻli tanlandi.
- Akmalning kompyuteriga yozildi: `C:\Users\texno\Downloads\Ovoza-kengaytma\`
  (v1.1.0, Load unpacked uchun) va `C:\Users\texno\Downloads\Ovoza-Word\`.
- Gmail qoralamalari (yuborilmagan): tcloud.uz ga PTR xati (info@tcloud.uz),
  sinovchilarga taklif xati (qabul qiluvchisiz).

## 28.12.2026 (4) — jonli sinovlar va PTR xati

- **PTR xati yuborildi** → info@tcloud.uz (Gmail, 28.12 02:10). tcloud.uz da
  `support@` yoʻq; muqobil yoʻl — Telegram @tcloud_supports_bot, +998 95 636-04-24.
- **`auSync()`** ochiq funksiya qoʻshildi (pull + push). Brauzerda soxta server
  bilan sinaldi:
  1) bulutdan 2 ta yozuv keldi → roʻyxat 1 → 3 ta, `parts: 0` (ovoz yoʻq, ochilganda
     qayta yasaladi);
  2) ketma-ket ikkita «qabr toshi» (b1, b2) — ikkalasi ham oʻchdi, mahalliy yozuv
     qoldi. Eski kodda ikkinchisi oʻtkazib yuborilardi;
  3) push 373 bayt, ichida `blob/durs/segments` yoʻq, `ochirilgan: [b1, b2]`.
- **Word .reg ni oʻzim ishga tushirib boʻlmadi**: File Explorer kompyuter
  boshqaruvida «click» darajasida beriladi (Windows qobigʻi orqali fayl ishga
  tushirish toʻsilgan), `regedit.exe` esa UAC talab qiladi — UAC himoyalangan
  ish stolida chiqadi va unga hech qanday avtomatlashtirish tegmaydi. Fayl
  joyida, bir marta ikki marta bosish kifoya. Hech narsa oʻzgartirilmadi
  (regedit ishga tushmagan).
- **chrome://extensions** ham ikkala vosita uchun yopiq (Chrome kompyuter
  boshqaruvida faqat «read»).

## 28.12.2026 (5) — TTS daqiqalik chegarasi

### Topilgan nosozlik: uzun sahifada MP3 ishlamasdi
`/api/web/tts` da `limited("wtts:"+who, 40, 60)` — daqiqasiga 40 ta soʻrov.
Kengaytma va Word qoʻshimchasi matnni gap-gap yuboradi; «MP3 qilib yuklab olish»
esa ketma-ket soʻraydi, shuning uchun 40 tadan uzun maqolada 429 bilan toʻxtardi.

- Server: chegara **120/60** ga koʻtarildi (asosiy himoya — kunlik belgi kvotasi,
  u 11.20 da allaqachon 400 000 belgiga chiqarilgan).
- Mijozlar (veb `auTts`, kengaytma `tts` va MP3 halqasi, Word `tts`): 429 kelganda
  6 → 10 → 14 soniya kutib 3 martagacha qayta urinadi. Kunlik chegara boshqa matn
  qaytargani uchun ajratiladi va qayta urinilmaydi.
- Sinov (serverda, ketma-ket 60 ta soʻrov): **200 — 60 ta, 429 — 0 ta**.
  Ilgari 41-soʻrovdan boshlab 429 boʻlardi.

### Xatlar yuborildi
- PTR soʻrovi → tcloud.uz qoʻllab-quvvatlash xizmati (28.12 02:10).
- Sinovchilarga taklif → 22 manzil (1 ta To + 21 BCC), 28.12 02:42. Roʻyxat
  Akmalda, bu yerda saqlanmaydi (repozitoriy ochiq). Uchtasi mail.ru domenida —
  Play yopiq sinovi Google hisobini talab qiladi, shuning uchun xatda Gmail
  manzilini soʻrash qadami birinchi oʻringa qoʻyildi.

### Word qoʻshimchasi
`Ovoza-Word-ornatish.reg` Akmal tomonidan ishga tushirildi — registrga muvaffaqiyatli
qoʻshildi (Registry Editor tasdigʻi). Word qayta ochilgandan keyin:
Вставка → Надстройки → Мои надстройки → РАЗРАБОТЧИК → Ovoza.

### Kengaytma v1.1.1
Akmalning kompyuteridagi `Downloads\Ovoza-kengaytma\` yangilandi — `chrome://extensions`
da ↻ bosilsa yetarli.

## 28.12.2026 (6) — kengaytma sahifasi va reklama materiallari

- `/app/kengaytma.html` endi ikkala qoʻshimchani qamraydi: yuqorida «Ikkita
  qoʻshimcha» kartasi, Word uchun alohida boʻlim (`#word`) — uch rejim, xatboshi
  belgilanishi, MP3, sideload tartibi va `manifest.xml` havolasi.
- `app/marketing/` — leflet va eʼlon matnlari:
  `leflet.html` (manba, QR kod ichiga base64 bilan joylangan),
  `ovoza-leflet-1.png` va `-2.png` (1080×1350, Telegram/Instagram uchun),
  `ovoza-leflet.pdf` (A4, 2 bet, bosma uchun),
  `MATNLAR.md` — Telegram posti, pochta xati, TEHNIKUM guruhi uchun matn,
  kanal/sayt uchun toʻliq tavsif va qisqa sarlavhalar.
  Render: Playwright (`python3 -c` bilan `leflet.html` dan).
- Asosiy xabar: «Ishxonada tayyorla — yoʻlda tingla» — Word/Chrome qoʻshimchasi
  bilan hujjatni MP3 qilib, mashinada tinglash.

## 28.12.2026 (7) — ovozlar filtri, Word paketi, leflet v2

- **Oʻzbek ovozlari.** Kengaytma va Word panelida endi faqat `nilufar, madina,
  jasur, bekzod` koʻrsatiladi (`UZ_OVOZ` roʻyxati, `ovozOk()`): eski
  «Ovoza bazaviy/ayol/erkak» modellari sifat boʻyicha mos kelmadi. Rus va ingliz
  ovozlari oʻzgarmadi. Server roʻyxatni toʻliq qaytaraveradi — filtr mijozda.
- **Word paketi** `/app/ovoza-word.zip`: `manifest.xml`, `OQING.md` va
  `Ovoza-Word-ornatish.bat` / `-ochirish.bat`. `.bat` `%~dp0manifest.xml` ishlatadi,
  shuning uchun istalgan papkadan ishlaydi va administrator huquqi talab qilmaydi
  (`.reg` fayllarida yoʻl qatʼiy edi — ular faqat Akmalning nusxasida qoldi).
  Sahifada ham yuklab olish tugmasi bor.
- **Leflet v2** — birinchi variant «imkoniyatlarni ochmadi» deb qaytarildi.
  Yangi variantda haqiqiy ekran koʻrinishlari ishlatildi: 1-betda kengaytma ish
  paytida (brauzer + panel), 2-betda platformaning lugʻat ekrani (Playwright
  bilan `https://ovoza.cloud/app/lugat` dan olindi). Sarlavha: «Oʻqishga vaqt
  yoʻqmi? Tinglang.» Uch qadamli ssenariy: ishxonada → yoʻlda → majlisda.

## 28.12.2026 — jonli trafik tahlili va 1.1.6 tuzatishlari

**Nega tekshirildi.** Eʼlonlar 300+ odamga ketgandan keyin server
birinchi marta tekshirildi: xizmatlar ishlayapti, yuk 0,00, xotira
5,4 GB boʻsh, disk 19 GB boʻsh, 5xx yoʻq.

**Jurnal qayerda.** Ovoza vhost `/var/log/apache2/ovoza-access.log` ga
yozadi (`access.log` boʻsh — notoʻgʻri faylni tahlil qilib, «bugun 0
soʻrov» degan xato xulosa chiqarilgandi).

**28.12 raqamlari:** 1270 soʻrov, 164 noyob IP, TTS 244×200.
`kengaytma.html` 44, `ovoza-chrome.zip` 12, `ovoza-word.zip` 5,
`/privacy` 38 marta ochilgan. `74.125.208.44–46` dan 16 ta koʻrish,
referer `webstore-prod.corp.google.com` — Chrome Web Store
tekshiruvchisi sahifani oʻqigan.

**Topilgan nosozlik (bitta haqiqiy foydalanuvchi, 14:37, Chrome 159).**
`POST /api/web/tts` → 503. Audit jurnalida sabab:
`xato: oʻqiladigan matn yoʻq` (`ttsweb.py:357/384/420`). Yaʼni boʻlakda
oʻqiladigan soʻz boʻlmagan, lekin server 503 «ovoz xizmati javob
bermadi» qaytargan — foydalanuvchiga server buzilgandek koʻringan.

**Undan ogʻirrogʻi.** Bitta boʻlak xato bersa:
- `background.js` — `st.playing = false` → **butun oʻqish toʻxtardi**;
- `panel.js` — `throw` → bir necha daqiqalik **MP3 butunlay bekor**;
- `word/taskpane.js` — ikkalasi ham xuddi shunday.

Yaʼni 478 gapdan bittasida belgi boʻlsa, foydalanuvchi hech narsa olmasdi.

**TTS nimani oʻqiy oladi (serverda jonli sinalgan, taxmin emas):**

| Boʻlak | Natija |
| --- | --- |
| `[1][2][3]`, `1952`, `12.`, `1952 y.`, `A`, `A1` | 200 — oʻqiydi |
| `— — —`, `•••`, `()`, `👍👍` | 503 — oʻqiy olmaydi |

Raqam oʻqiladi, shuning uchun filtr sharti — **harf YOKI raqam**:
`/[\p{L}\p{N}]/u`. 15 ta holatda serverdagi natija bilan 100% mos.

**Kiritilgan tuzatishlar (kengaytma 1.1.6):**
1. `chrome/content.js` — `HARF` filtri: belgilardan iborat boʻlak
   serverga umuman yuborilmaydi.
2. `chrome/background.js` — 422 da gap oʻtkazib yuboriladi, oʻqish davom etadi.
3. `chrome/panel.js` — 422 da boʻlak oʻtkaziladi, MP3 bekor boʻlmaydi
   (`otkaz` bayrogʻi); barcha boʻlak oʻtib ketsa aniq xabar.
4. `word/taskpane.js` — uchala tuzatish.
5. `server/ovoza_admin/api2.py` — «oʻqiladigan matn yoʻq» endi 503 emas,
   **422 «bu boʻlakda oʻqiladigan soʻz yoʻq»**.

**Serverda aniqlangan qoʻshimcha.** Birinchi urinishda 422 ishlamadi:
tez (Lumo) ovozlar xatoni boshqacha beradi — `wave_lumo` uni
`Lumo xatosi: nothing in the text could be read: this model reads Uzbek
written in the Latin alphabet` deb oʻraydi va `if not outs:` satriga
umuman yetib bormaydi. Shart ikkala matnni tekshiradigan qilindi.

**Kirill tekshirildi — muammo yoʻq.** Xato matni «Latin alphabet» desa
ham, Lumo modellari kirillni oʻgiradi: `Ўзбекистон Республикаси Соғлиқни
сақлаш вазирлиги` — nilufar/madina/jasur/bekzod/base/fem/male hammasi
200; bitta kirill soʻz, aralash matn va hatto ruscha matn ham 200.

**Fayl yoʻllari (eslab qolish uchun).** Kengaytma arxivlari
`/var/lib/ovoza/web` da (`WEB_DIR = DATA / "web"`, api2.py:1372), **`/var/www`
da emas** — Apache `/app` ni FastAPI ga proksilaydi.

**Yakuniy holat (29.12.2026, 00:45).** api2.py oʻrnatildi, xizmat qayta
ishga tushdi, sayt arxivi 1.1.6. Jonli sinov: belgilar → 422 «bu boʻlakda
oʻqiladigan soʻz yoʻq», matn/raqam/kirill → 200, 4 ta ovoz ishlayapti.
Chrome Web Store: 1.1.6 nashr etilgan (00:00, rad etishsiz; tekshiruv 37 daqiqa).

## 29.12.2026 — yopiq test nega siljimayapti: sabab topildi

**Belgisi.** `/testlar` sahifasi: Reader 0/12, English 1/12, Diary 1/12
tester, uchalasida 0/14 kun. Lekin bazada oʻsha ilovalarda 12 / 13 / 11
ta qurilma ping yuborgan. Yaʼni odamlar ilovani **ishlatyapti**, ammo
tester sifatida sanalmayapti.

**Sabab (kod boʻyicha tasdiqlangan).** `closedtest.progress()` da
qurilma faqat egasi orqali hisobga olinadi:

```python
for day, dev, app in daily:
    e = owner.get(dev)
    if i is None or not e:
        continue        # hisobga olinmaydi
```

`owner` esa `accounts.devs` dan quriladi, u esa faqat **ilovada hisobga
kirilganda** toʻldiriladi (`control.acct_upsert(email, dev, via)`, 166-satr —
`login_ok` dan chaqiriladi). Kirmagan qurilma `accounts.devs` ga
tushmaydi → `owner[dev]` boʻsh → kunlik faolligi **umuman sanalmaydi**.

**Nega aynan bu uchta ilovada.** `ext114.js:6`: «Hisob — Google yoki
email + 6 xonali kod (ext115). Kirish majburiy boʻlsa (ext66
`__o66.required()`) — «Boshlash» kirishni soʻraydi». Uchala sinov
ilovasida kirish majburiy emas («Hisobsiz ham ishlaydi»), shuning uchun
testerlar oʻrnatib, kirmasdan ishlatyapti. uz.ovoza da 13/12 tester bor —
u yerda kirish oʻz vaqtida boʻlgan, demak mexanizmning oʻzi soz.

**Tuzatish (ikki qadam).**
1. Testerlarga aytish: ilovani ochib, botga yozgan Gmail bilan bir marta
   kirish («Google bilan davom etish» yoki Gmail + 6 xonali kod).
2. Reader/English/Diary da kirishni majburiy qilish (`ext66
   __o66.required()`), aks holda yangi testerlar ham xuddi shunday
   sanalmay qoladi.

**Pochta autentifikatsiyasi — tekshirildi, hammasi joyida.**
28.12 dagi «DKIM qoʻshilmagan» degan xulosa **notoʻgʻri** edi: serverda
`dig`/`host`/`nslookup`/`dnspython` yoʻq, konteyner esa faqat A yozuvini
beradi, shuning uchun boʻsh natija chiqqan. DNS-over-HTTPS orqali
(`https://dns.google/resolve`, Cloudflare bilan qiyoslab) aniqlandi:

| Yozuv | Holati |
| --- | --- |
| `ovz1._domainkey.ovoza.cloud` | **bor** — `v=DKIM1; h=sha256; k=rsa; p=…` (420 belgi, RSA) |
| `ovoza.cloud` SPF | **bor** — `v=spf1 +a +mx +ip4:185.196.212.52 ~all` |
| `_dmarc.ovoza.cloud` | **bor** — `v=DMARC1; p=none;` (hisobot manzili `rua=` yoʻq) |

Eslatma: konteynerdan DNS tekshirish uchun `curl https://dns.google/resolve?name=…&type=TXT`
ishlaydi; `dig` kerak emas.

## 30.12.2026 — «bitta boʻlak butun ishni bekor qiladi» nosozligi: qolgan ikki joy

28.12 da kengaytmada tuzatilgan nosozlik turi butun kod boʻylab qidirildi.
Yana ikki joyda topildi — ikkalasi ham kengaytmadagidan **ogʻirroq**, chunki
bu yerda gap butun hujjatdan audiokitob yasash haqida.

**1. Veb-platforma — `ext/nat.web.js` (ikki halqa).**
`auTts()` 429 dan boshqa har qanday holatda `throw`, chaqiruvchi halqa esa
`.catch(… fire('onAuErr', 'Ovoz xizmati javob bermadi'))` bilan butun
sintezni toʻxtatardi. Uzun kitobda bitta belgili boʻlak bir necha
daqiqalik ishni yoʻqqa chiqarardi, foydalanuvchi esa server buzilgan deb
oʻylardi. Gaplarga ajratishda ham faqat `.filter(Boolean)` bor edi — boʻsh
satrni olib tashlaydi, `«— — —»` ni emas.

Tuzatildi: `auOqilar()` filtri (harf yoki raqam), `auTts` xatosiga
`err.kod` qoʻshildi, ikkala halqa 422 da boʻlakni oʻtkazib yuboradi,
hammasi oʻtkazilsa boʻsh yozuv saqlanmaydi. `\p{L}` ishlatilmadi — bu fayl
eski WebView'larda ham ishlashi kerak, shuning uchun aniq belgilar sinfi.
Eslatma: `nat.web.js` faqat brauzerda ishlaydi (APK'da `window.Native` bor).

**2. APK, oflayn oʻzbek ovozi — `DocAudio.synthUz`.**
Eng muhimi: bu Oʻzbek foydalanuvchilar uchun asosiy yoʻl.
`UzTts.pcm()` chaqiruvi `try/catch` siz edi. `UzTts.pcm()` (182–191-satrlar)
boʻlakdagi har bir belgini lugʻatdan qidiradi; lugʻatda birorta belgi
boʻlmasa `ids` faqat bitta boʻsh tokendan iborat qoladi — bu serverdagi
«nothing in the text could be read» holatining aynan oʻzi. Xato butun
metoddan chiqib ketib, audiokitobni bekor qilardi.

Diqqatga sazovor: boshqa ikki yoʻlda himoya **bor edi** — telefon ovozida
`fails++; continue` (139–141-satrlar), onlayn ovozda 3 marta qayta urinish
va aniq xabar. Faqat oflayn oʻzbek ovozi himoyasiz qolgan.

Tuzatildi: `try/catch (Throwable th) { fails++; }`, hech narsa yozilmagan
gap uchun segment qoʻshilmaydi (`t0 == t1` segmenti ijroda notoʻgʻri
matnni belgilardi) va `ms == 0` boʻlsa aniq xabar beriladi.

**Tekshiruv.**
- `javac -source 17 -target 17` bilan `DocAudio.java` toza kompilyatsiya
  boʻldi (SDK `tools/setup_env.sh` bilan tiklandi, android-36 + libs/)
- `python3 ext/build.py` → «JS syntax OK», 97 ta fayl
- `qa/t129_web`, `qa/tm3`, `qa/t130_stream` — oʻtdi
- Yangi doimiy test: **`qa/t131_tts422.py`** (`run_all.sh` roʻyxatiga
  qoʻshildi). Statik, tarmoq kerak emas. Filtrni serverda 29–30.12 da
  JONLI sinalgan 17 ta holatga solishtiradi. Qasddan buzib tekshirildi:
  ikkala tuzatish olib tashlanganda test FAILS: 2 beradi, tiklangach 0.

**Hali tasdiqlanmagan.** Yopiq testdagi «12 qurilma ping yuboradi, 0 tester
sanaladi» masalasi ochiq. 29.12 dagi «sinov ilovalarida kirish majburiy
emas» degan taxmin **notoʻgʻri** edi: `ext66.js:32` da `REQ` sukut boʻyicha
`true`, hech bir `products/*.json` da `authRequired: false` yoʻq, demak
APK'da kirish majburiy (brauzerda esa mehmon rejimi — `nat.web.js:10`).
Qurilma ID si ham ilovaga xos (`Pro.device()` — `UUID.randomUUID()`
SharedPreferences da), shuning uchun `daily(day,dev)` cheklovi ham sabab
emas. Qolgan ehtimol: qurilma hisobga ulanmagan yoki ulangan email
testerlar roʻyxatida yoʻq. Bazaga kirmasdan hal qilib boʻlmaydi —
koʻprik kerak.

## 30.12.2026 — Gmail nuqtalari: tester jim ravishda sanalmay qolardi

**Topilish yoʻli.** «12 qurilma ping yuboradi, 0 tester sanaladi» masalasini
bazasiz tekshirib boʻlmaydi, shuning uchun kodda jim buziladigan nuqtalar
qidirildi. Bittasi aniq topildi.

**Nosozlik.** Testerlar roʻyxati bilan solishtirish hamma joyda faqat
`.lower()` orqali edi. Gmail esa nuqtalarni va «+qoʻshimcha» ni eʼtiborga
olmaydi: `a.b@gmail.com`, `ab@gmail.com` va `ab+x@gmail.com` — bitta hisob.

Amaldagi oqibat: tester botga Gmail'ini **qoʻlda** yozadi
(«akmal.zaynidinov@gmail.com»), ilovaga esa **Google tugmasi** orqali
kiradi va u yerda manzil boshqacha yozilgan boʻlishi mumkin
(«akmalzaynidinov@gmail.com»). Qurilma hisobga ulangan, ping kelyapti,
lekin `closedtest.progress()` da `e.lower() in tset` mos kelmaydi →
`owner[dev]` toʻlmaydi → kunlik faollik **umuman sanalmaydi**. Hech qanday
xato xabari yoʻq, `/testlar` da «0/12 tester» turaveradi.

**Tuzatish.** `closedtest.canon_email()` qoʻshildi: Gmail va googlemail
uchun nuqtalar olib tashlanadi, `+` dan keyingisi kesiladi, domen
`gmail.com` ga keltiriladi; **boshqa domenlarda nuqta saqlanadi** (u yerda
nuqta muhim). Saqlangan maʼlumot oʻzgarmaydi — faqat solishtirish uchun.

Oʻtkazilgan joylar: `closedtest.progress()` (tset va hisob emaillari),
`tgbot.testers()`, optin tekshiruvi, `tester_chats()`, `reg_finish()` va
`has_account()` (bu oxirgisi admin koʻrinishida «ilovada hisob yoʻq» deb
notoʻgʻri koʻrsatardi — aynan shu masalani tashxislashda chalgʻitardi).

**Tekshiruv.** Yangi doimiy test **`qa/t132_email.py`** (`run_all.sh` ga
qoʻshildi): statik, baza va tarmoq kerak emas. `canon_email` ni 7 ta
holatda, `progress()` ni haqiqiy maʼlumot bilan sinaydi va boshqa domenda
nuqta farq qilishini ham talab qiladi. Qasddan eski kodga qaytarib
tekshirildi: nuqsonli holatda **«tester soni 0»** chiqadi — yaʼni test
aynan `/testlar` dagi muammoni qayta hosil qiladi.

**Diqqat.** Bu nosozlik **isbotlangan**, lekin u 0/12 ning yagona sababi
ekani **isbotlanmagan** — buni faqat bazadagi haqiqiy emaillarni koʻrib
tasdiqlash mumkin. Koʻprik ishga tushganda tekshirish kerak:
`SELECT email FROM accounts` va testerlar roʻyxatini kanonik shaklda
solishtirib, nechtasi shu sababdan tushib qolganini sanash.

## 30.12.2026 — jim nosozlikni koʻrinadigan qilish (`/testlar` tashxisi)

**Muammoning muammosi.** Yopiq test kunlab «Reader 0/12 tester» boʻlib
turdi, bazada esa oʻsha ilovada 12 ta qurilma ping yuborayotgan edi.
Sahifa faqat nolni koʻrsatardi va NEGA nol ekanini aytmasdi. Sabab
kunlab aniqlanmaganining asosiy sababi aynan shu — oʻlchov asbobi
jim edi.

**Tuzatish.** `closedtest.progress()` endi hisobga olinmagan qurilmalarni
sanaydi va sababini ajratadi:

| Maydon | Maʼnosi |
| --- | --- |
| `nomos_kirilmagan` | qurilma hech qaysi hisobga ulanmagan (ilovada kirilmagan) |
| `nomos_begona` | ulangan, lekin egasining Gmail'i testerlar roʻyxatida yoʻq |
| `nomos` | ikkisining yigʻindisi |

`templates/testers.html` da sariq ogohlantirish qatori chiqadi:
«⚠️ N ta qurilma ilovani ishlatyapti, lekin hisobga olinmayapti: X ta —
ilovada hisobga kirilmagan, Y ta — kirgan, lekin Gmail'i testerlar
roʻyxatida yoʻq». Hammasi joyida boʻlsa qator umuman chiqmaydi.

Shu raqam bilan 29.12 da bir necha soat ketgan tekshiruv bir qarashda
hal boʻlardi: «kirilmagan» koʻp boʻlsa — testerlarga «hisobga kiring»
deyish kerak; «begona» koʻp boʻlsa — Gmail mos kelmayapti (nuqta
masalasi, yuqoriga qarang).

**Test:** `qa/t133_tashxis.py` (`run_all.sh` ga qoʻshildi) — uchala
holatni (toʻgʻri tester, kirilmagan qurilma, begona qurilma) bitta
chaqiruvda tekshiradi va sahifada koʻrsatilishini ham talab qiladi.
