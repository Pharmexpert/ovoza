"""Bot uchun maʼlumot: Imkoniyatlar va FAQ — https://ovoza.cloud sayti (static/home.html) matnlaridan, 3 tilda + botga xos savollar."""
SITE = 'https://ovoza.cloud'
FEAT = {
 "uz": {
  "head": "Bitta ilovada — oʻqish, yozish va oʻrganish",
  "sub": "Asosiy imkoniyatlar bepul va internetsiz ishlaydi. Kitoblar, yozuvlar va qaydlar faqat telefoningizda qoladi.",
  "items": [
   [
    "🎧",
    "Tabiiy ovozda oʻqish",
    "Oʻzbek, rus va ingliz tillarida, gapma-gap ajratib. Oʻzbekcha ovoz internetsiz ishlaydi, ekran oʻchganda ham davom etadi, uyqu taymeri bor."
   ],
   [
    "📚",
    "Kutubxona",
    "EPUB, FB2, PDF, DOCX, DjVu, CBZ — muqovalar, «Davom ettirish», xatchoʻplar. Kitobni MP3 audiokitobga aylantirish."
   ],
   [
    "📖",
    "Lugʻat va IELTS",
    "16 000+ soʻz maʼnosi CEFR A1–C2 boʻyicha, tarjima, sinonim, misollar va oraliq takrorlash."
   ],
   [
    "🔎",
    "Skanerlangan matn (OCR)",
    "Rasm yoki skanerlangan PDF sahifasidagi matnni taniydi — keyin uni tinglash va tarjima qilish mumkin."
   ],
   [
    "🎙",
    "Ovozdan matn",
    "Gapiring — matn oʻzi yoziladi: oʻzbek, rus, ingliz. Tinish belgilari avtomatik, matnni nusxalash, ulashish yoki qayd qilib saqlash mumkin."
   ],
   [
    "🖍",
    "PDF ga qaydlar",
    "Marker, qalam va izohlar toʻgʻridan-toʻgʻri sahifada. Qaydlar faylning oʻziga yoziladi va istalgan PDF oʻquvchida koʻrinadi."
   ]
  ]
 },
 "ru": {
  "head": "В одном приложении — чтение, письмо и обучение",
  "sub": "Основные функции бесплатны и работают без интернета. Книги, записи и заметки остаются только на вашем телефоне.",
  "items": [
   [
    "🎧",
    "Чтение естественным голосом",
    "На узбекском, русском и английском, по предложениям. Узбекский голос работает без интернета, продолжает читать при выключенном экране, есть таймер сна."
   ],
   [
    "📚",
    "Библиотека",
    "EPUB, FB2, PDF, DOCX, DjVu, CBZ — обложки, «Продолжить», закладки. Книгу можно превратить в аудиокнигу MP3."
   ],
   [
    "📖",
    "Словарь и IELTS",
    "16 000+ значений слов по уровням CEFR A1–C2: перевод, синонимы, примеры и интервальное повторение."
   ],
   [
    "🔎",
    "Распознавание текста (OCR)",
    "Распознаёт текст на фото и сканах PDF — его можно слушать и переводить."
   ],
   [
    "🎙",
    "Голос в текст",
    "Говорите — текст пишется сам: узбекский, русский, английский. Знаки препинания автоматически; текст можно скопировать, отправить или сохранить как заметку."
   ],
   [
    "🖍",
    "Пометки в PDF",
    "Маркер, перо и комментарии прямо на странице. Пометки записываются в сам файл и видны в любой программе для PDF."
   ]
  ]
 },
 "en": {
  "head": "One app to read, write and learn",
  "sub": "Core features are free and work offline. Books, recordings and notes stay on your phone.",
  "items": [
   [
    "🎧",
    "Natural-voice reading",
    "In Uzbek, Russian and English, sentence by sentence. The Uzbek voice works offline, keeps reading with the screen off and has a sleep timer."
   ],
   [
    "📚",
    "Library",
    "EPUB, FB2, PDF, DOCX, DjVu, CBZ — covers, “Continue”, bookmarks. Turn a book into an MP3 audiobook."
   ],
   [
    "📖",
    "Vocabulary and IELTS",
    "16,000+ word meanings by CEFR level A1–C2 with translation, synonyms, examples and spaced repetition."
   ],
   [
    "🔎",
    "Scanned text (OCR)",
    "Recognises text in photos and scanned PDFs so you can listen to it and translate it."
   ],
   [
    "🎙",
    "Speech to text",
    "Speak and the text writes itself: Uzbek, Russian, English. Automatic punctuation; copy, share or save the text as a note."
   ],
   [
    "🖍",
    "Notes on PDFs",
    "Highlighter, pen and comments right on the page. Notes are saved inside the file and show up in any PDF reader."
   ]
  ]
 }
}
FAQ = {
 "uz": {
  "head": "Koʻp beriladigan savollar",
  "items": [
   [
    "Ovoza bepulmi?",
    "Ha. Ovozli oʻqish, diktovka, lugʻat va qaydlar bepul, reklama yoʻq. Ixtiyoriy Premium obuna audiokitob eksporti, skaner va onlayn neyron ovoz kabi qoʻshimchalarni beradi."
   ],
   [
    "Internetsiz ishlaydimi?",
    "Ha. Oʻzbekcha ovoz bir marta yuklanganidan keyin internetsiz ishlaydi. Kitoblar, lugʻat va qaydlar telefonda saqlanadi."
   ],
   [
    "Maʼlumotlarim qayerda saqlanadi?",
    "Kitoblar, yozuvlar va qaydlar faqat telefoningizda. Ilovaga Google hisobi bilan kiriladi (Premium va qurilmalarni bogʻlash uchun); hisobni Profil → Sozlamalar → Hisob → Hisobni oʻchirish orqali istalgan vaqtda oʻchirish mumkin."
   ],
   [
    "Nega ilova Google Play’da hali hammaga ochiq emas?",
    "Google yangi ilovani hammaga ochishdan oldin kamida 12 kishi uni 14 kun sinab koʻrishini talab qiladi. Hozir yopiq test davom etmoqda — qoʻshilib, bizga yordam bering."
   ],
   [
    "Qaysi telefonlarda ishlaydi?",
    "Android 8.0 va undan yuqori. Oflayn oʻzbekcha ovoz uchun ≈60 MB boʻsh joy kerak."
   ],
   [
    "Ilovani qanday yangilayman?",
    "Play Market → Ovoza → «Yangilash». Hozirgi talab qilinadigan versiya — 10.1.5. «Yangilash» tugmasi koʻrinmasa: Play Market → profil rasmi → «Ilovalar va qurilmani boshqarish» → «Yangilanishlar». Hali testga qoʻshilmagan boʻlsangiz: https://play.google.com/apps/testing/uz.ovoza"
   ],
   [
    "«Item not found» / «App not available» chiqyapti",
    "Ilova hali hammaga ochiq emas — sahifa faqat testerlarga koʻrinadi. 1) Play Market’dagi hisob (yuqori oʻng burchakdagi rasm) testerlar roʻyxatidagi Gmail bilan bir xil boʻlsin. 2) Shu Gmail bilan https://play.google.com/apps/testing/uz.ovoza ni oching va «Become a tester» ni bosing. 3) Soʻng shu sahifadagi «download it on Google Play» havolasi orqali oʻrnating yoki yangilang. Ilova APK fayldan oʻrnatilgan boʻlsa, avval uni oʻchiring. Gmail roʻyxatda boʻlmasa — 👤 Profilim orqali kiriting."
   ],
   [
    "Nega endi hisob bilan kirish majburiy?",
    "10.1.5 dan boshlab har bir foydalanuvchi Google hisobi bilan kiradi: Premium va testerlar kodi qurilmalar orasida saqlanadi, murojaatlaringizga javob aniq sizga boradi. Kitob va qaydlaringiz baribir faqat telefonda qoladi."
   ],
   [
    "Xato haqida qanday yaxshi xabar beraman?",
    "🐞 Xato tugmasini bosing va yozing: 1) nima qildingiz, 2) nima kutgan edingiz, 3) nima boʻldi. Skrinshot yoki ekran yozuvini qoʻshing. Ilova versiyasi: Profil → Ilova haqida."
   ]
  ]
 },
 "ru": {
  "head": "Частые вопросы",
  "items": [
   [
    "Ovoza бесплатное?",
    "Да. Чтение вслух, диктовка, словарь и заметки бесплатны, рекламы нет. Необязательная подписка Premium добавляет экспорт аудиокниг, сканер и онлайн-нейроголос."
   ],
   [
    "Работает без интернета?",
    "Да. После однократной загрузки узбекский голос работает офлайн. Книги, словарь и заметки хранятся на телефоне."
   ],
   [
    "Где хранятся мои данные?",
    "Книги, записи и заметки — только на вашем телефоне. Вход выполняется через аккаунт Google (для Premium и привязки устройств); аккаунт можно удалить в любой момент: Профиль → Настройки → Аккаунт → Удалить аккаунт."
   ],
   [
    "Почему приложение ещё не открыто для всех в Google Play?",
    "Google требует, чтобы перед публикацией новое приложение минимум 14 дней тестировали не менее 12 человек. Сейчас идёт закрытый тест — присоединяйтесь и помогите нам."
   ],
   [
    "На каких телефонах работает?",
    "Android 8.0 и выше. Для офлайн-голоса на узбекском нужно ≈60 МБ свободного места."
   ],
   [
    "Как обновить приложение?",
    "Play Маркет → Ovoza → «Обновить». Сейчас требуется версия 10.1.5. Если кнопки нет: Play Маркет → фото профиля → «Управление приложениями и устройством» → «Обновления». Если вы ещё не в тесте: https://play.google.com/apps/testing/uz.ovoza"
   ],
   [
    "«Item not found» / «App not available»",
    "Приложение пока не опубликовано для всех — страница видна только тестировщикам. 1) Аккаунт в Play Маркете (фото в правом верхнем углу) должен совпадать с Gmail из списка тестировщиков. 2) Под этим Gmail откройте https://play.google.com/apps/testing/uz.ovoza и нажмите «Стать тестировщиком». 3) Затем установите или обновите приложение по ссылке «download it on Google Play» на той же странице. Если Ovoza была установлена из APK-файла — сначала удалите её. Gmail не в списке — укажите его в 👤 Мой профиль."
   ],
   [
    "Почему теперь обязателен вход в аккаунт?",
    "С версии 10.1.5 все входят через аккаунт Google: Premium и код тестировщика сохраняются между устройствами, а ответы на обращения приходят точно вам. Книги и заметки по-прежнему остаются только на телефоне."
   ],
   [
    "Как правильно сообщить об ошибке?",
    "Нажмите 🐞 Ошибка и напишите: 1) что вы делали, 2) что ожидали, 3) что произошло. Приложите скриншот или запись экрана. Версия приложения: Профиль → О приложении."
   ]
  ]
 },
 "en": {
  "head": "Frequently asked questions",
  "items": [
   [
    "Is Ovoza free?",
    "Yes. Reading aloud, dictation, vocabulary and notes are free, with no ads. An optional Premium subscription adds audiobook export, the scanner and an online neural voice."
   ],
   [
    "Does it work offline?",
    "Yes. Once downloaded, the Uzbek voice works offline. Books, vocabulary and notes are stored on the phone."
   ],
   [
    "Where is my data stored?",
    "Books, recordings and notes stay on your phone only. You sign in with a Google account (for Premium and device linking); it can be deleted at any time: Profile → Settings → Account → Delete account."
   ],
   [
    "Why isn’t the app open to everyone on Google Play yet?",
    "Google requires at least 12 people to test a new app for 14 days before it goes public. The closed test is running now — join and help us."
   ],
   [
    "Which phones does it run on?",
    "Android 8.0 or later. The offline Uzbek voice needs about 60 MB of free space."
   ],
   [
    "How do I update the app?",
    "Play Store → Ovoza → “Update”. The required version is now 10.1.5. If there is no button: Play Store → profile picture → “Manage apps & device” → “Updates”. Not in the test yet? https://play.google.com/apps/testing/uz.ovoza"
   ],
   [
    "“Item not found” / “App not available”",
    "The app is not public yet — its page is visible only to testers. 1) The Play Store account (photo, top right) must be the Gmail on the testers list. 2) With that Gmail open https://play.google.com/apps/testing/uz.ovoza and tap “Become a tester”. 3) Then install or update via “download it on Google Play” on that page. If Ovoza was installed from an APK file, uninstall it first. Gmail not on the list? Add it in 👤 My profile."
   ],
   [
    "Why is signing in now required?",
    "From 10.1.5 everyone signs in with a Google account: Premium and the tester code follow you across devices, and replies to your requests reach exactly you. Books and notes still stay only on your phone."
   ],
   [
    "How do I report a bug well?",
    "Tap 🐞 Bug and write: 1) what you did, 2) what you expected, 3) what happened. Attach a screenshot or screen recording. App version: Profile → About."
   ]
  ]
 }
}
STEPS = {
 "uz": [
  [
   "Testga qoʻshiling",
   "Google hisobingiz bilan «Become a tester / Стать тестировщиком» tugmasini bosing."
  ],
  [
   "Ilovani oʻrnating",
   "Shu sahifadagi Google Play havolasidan Ovoza’ni yuklab oling."
  ],
  [
   "Kitobni oching va tinglang",
   "Kutubxona → kitob → ▶. Oʻzbekcha ovoz birinchi marta bir martalik yuklanadi (≈56 MB)."
  ]
 ],
 "ru": [
  [
   "Присоединитесь к тесту",
   "Нажмите «Стать тестировщиком» под своим аккаунтом Google."
  ],
  [
   "Установите приложение",
   "Скачайте Ovoza по ссылке на Google Play на той же странице."
  ],
  [
   "Откройте книгу и слушайте",
   "Библиотека → книга → ▶. Узбекский голос загружается один раз (≈56 МБ)."
  ]
 ],
 "en": [
  [
   "Join the test",
   "Tap “Become a tester” with your Google account."
  ],
  [
   "Install the app",
   "Download Ovoza from the Google Play link on the same page."
  ],
  [
   "Open a book and listen",
   "Library → book → ▶. The Uzbek voice downloads once (≈56 MB)."
  ]
 ]
}
