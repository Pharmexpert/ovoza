"""listing.json per app (en-US, ru-RU, uz-UZ) with length checks.  python3 listing.py"""
import json, os
OUT = '/home/claude/ovoza/app/store/play-11.13'
PKG = {'ovoza': 'uz.ovoza', 'reader': 'uz.ovoza.reader', 'english': 'uz.ovoza.english', 'diary': 'uz.ovoza.diary'}
IELTS_EN = 'IELTS is a registered trademark of the British Council, IDP and Cambridge University Press & Assessment. Ovoza is not affiliated with or endorsed by them.'
IELTS_RU = 'IELTS — зарегистрированный товарный знак British Council, IDP и Cambridge University Press & Assessment. Ovoza не связана с ними.'
IELTS_UZ = 'IELTS — British Council, IDP va Cambridge University Press & Assessment roʻyxatdan oʻtkazgan savdo belgisi. Ovoza ular bilan bogʻliq emas.'

L = {}
# ============================ OVOZA ============================
L['ovoza'] = {
'en-US': dict(title='Ovoza: Dictation & Reader',
short='Uzbek, Russian & English dictation, read-aloud and a 387,000-entry dictionary',
full=f"""Ovoza turns your voice into text and text into voice — in Uzbek, Russian and English. Dictate, listen to books, translate, take notes and learn new words in one app.

DICTATION
• Speak and the text appears with punctuation and capital letters
• Uzbek, Russian and English — switch with one tap
• Voice commands: "period", "comma", "new line"
• In Uzbek, times, numbers and phone numbers are written as digits
• Unclear words are marked, with up to 3 suggestions to fix them
• Online and offline engines; the active one is always shown
• Keeps recording in the background; home-screen widget and quick tile

READ ALOUD
• PDF, EPUB, DjVu, FB2, DOCX, TXT and more
• Offline Uzbek voice — no internet needed
• Sentence highlighting, speed 0.5–2×, sleep timer
• Add a web page by link or a photo of a page (OCR)
• Tap any word in a book to see its translation

TRANSLATION
• Conversation translator: each person speaks in their own language and the phone translates aloud
• Translate text between Uzbek, Russian and English

DICTIONARY AND LEARNING
• Full dictionary: about 387,000 English words and phrases with Uzbek and Russian translations, definitions, examples, IPA, synonyms and 46 topics
• Linked cards: tap a word in a definition or example to open its card
• Study deck of 15,406 words from A1 to C2
• Flashcards, exercises, placement test and pronunciation practice with a score
• "Review today": saved words return after 1, 3, 7, 14 and 30 days

NOTES
• Voice notes, folders, templates, photos, handwriting and reminders
• Export to TXT, Word (DOCX) and PDF; Cyrillic ↔ Latin in one tap
• Meeting minutes: decisions, tasks and deadlines collected into a document
• Lock private notes with PIN or fingerprint

YOUR DATA
• Notes, books, recordings and vocabulary are stored on your phone
• Backup to a file or Google Drive, optionally encrypted with your password
• Sign in once to keep your progress when you change phones
• Anonymous statistics can be turned off in Settings

Optional Ovoza Premium adds extras such as audiobook export. Dictation, translation, the dictionary and notes stay free.

{IELTS_EN}"""),
'ru-RU': dict(title='Ovoza: диктовка и чтение',
short='Диктовка и чтение вслух на узбекском, русском, английском. Словарь 387 000',
full=f"""Ovoza превращает голос в текст, а текст — в голос: на узбекском, русском и английском. Диктовка, чтение вслух, перевод, заметки и изучение слов — в одном приложении.

ДИКТОВКА
• Говорите — текст появляется с пунктуацией и заглавными буквами
• Узбекский, русский и английский — переключение одним касанием
• Голосовые команды: «точка», «запятая», «новая строка»
• В узбекском время, числа и номера телефонов пишутся цифрами
• Неясные слова отмечаются, есть до 3 вариантов исправления
• Онлайн- и офлайн-распознавание; активный движок всегда виден
• Запись в фоне, виджет и кнопка в быстрых настройках

ЧТЕНИЕ ВСЛУХ
• PDF, EPUB, DjVu, FB2, DOCX, TXT и другие форматы
• Узбекский голос без интернета
• Подсветка предложений, скорость 0,5–2×, таймер сна
• Добавление веб-страницы по ссылке или фото страницы (OCR)
• Нажмите на слово в книге — увидите перевод

ПЕРЕВОД
• Переводчик беседы: каждый говорит на своём языке, телефон переводит вслух
• Перевод текста между узбекским, русским и английским

СЛОВАРЬ И ОБУЧЕНИЕ
• Большой словарь: около 387 000 английских слов и выражений с узбекским и русским переводом, определениями, примерами, транскрипцией, синонимами и 46 темами
• Связанные карточки: нажмите на слово в определении или примере — откроется его карточка
• Учебный набор из 15 406 слов от A1 до C2
• Карточки, упражнения, тест уровня и тренировка произношения с оценкой
• «Повторить сегодня»: сохранённые слова возвращаются через 1, 3, 7, 14 и 30 дней

ЗАМЕТКИ
• Голосовые заметки, папки, шаблоны, фото, рукописный ввод и напоминания
• Экспорт в TXT, Word (DOCX) и PDF; кириллица ↔ латиница одним касанием
• Протокол встречи: решения, задачи и сроки собираются в документ
• Блокировка личных заметок PIN-кодом или отпечатком пальца

ВАШИ ДАННЫЕ
• Заметки, книги, записи и словарь хранятся на телефоне
• Резервная копия в файл или на Google Диск, по желанию — с шифрованием паролем
• Войдите один раз, чтобы сохранить прогресс при смене телефона
• Анонимную статистику можно отключить в настройках

Ovoza Premium (по желанию) добавляет, например, экспорт аудиокниг. Диктовка, перевод, словарь и заметки остаются бесплатными.

{IELTS_RU}"""),
'uz-UZ': dict(title='Ovoza: diktovka va oʻqish',
short='Oʻzbek, rus va ingliz tilida diktovka, ovozli oʻqish va 387 000 soʻzlik lugʻat',
full=f"""Ovoza ovozingizni matnga, matnni esa ovozga aylantiradi — oʻzbek, rus va ingliz tillarida. Diktovka, kitob tinglash, tarjima, qaydlar va soʻz oʻrganish — bitta ilovada.

DIKTOVKA
• Gapiring — matn tinish belgilari va bosh harflar bilan yoziladi
• Oʻzbek, rus va ingliz tillari — bir bosishda almashadi
• Ovozli buyruqlar: «nuqta», «vergul», «yangi qator»
• Oʻzbekchada vaqt, son va telefon raqamlari raqam bilan yoziladi
• Noaniq soʻzlar belgilanadi, tuzatish uchun 3 tagacha variant
• Onlayn va internetsiz tanish; faol dvigatel doim koʻrinadi
• Fonda yozish, bosh ekran vidjeti va tezkor sozlama tugmasi

OVOZLI OʻQISH
• PDF, EPUB, DjVu, FB2, DOCX, TXT va boshqa formatlar
• Internetsiz ishlaydigan oʻzbekcha ovoz
• Gaplar belgilanib boradi, tezlik 0,5–2×, uyqu taymeri
• Veb-sahifani havola orqali yoki sahifa rasmini (OCR) qoʻshish
• Kitobdagi soʻzga bosing — tarjimasi chiqadi

TARJIMA
• Suhbat tarjimoni: har kim oʻz tilida gapiradi, telefon ovoz chiqarib tarjima qiladi
• Oʻzbek, rus va ingliz tillari orasida matn tarjimasi

LUGʻAT VA OʻRGANISH
• Katta lugʻat: 387 mingga yaqin inglizcha soʻz va ibora — oʻzbekcha va ruscha tarjima, taʼrif, misollar, transkripsiya, sinonimlar va 46 mavzu
• Bogʻlangan kartalar: taʼrif yoki misoldagi soʻzga bosing — uning kartasi ochiladi
• A1 dan C2 gacha 15 406 soʻzlik oʻquv toʻplami
• Kartochkalar, mashqlar, daraja testi va baholanadigan talaffuz mashqi
• «Bugun takrorlash»: saqlangan soʻzlar 1, 3, 7, 14 va 30 kundan keyin qaytadi

QAYDLAR
• Ovozli qaydlar, papkalar, shablonlar, rasm, qoʻlyozma va eslatmalar
• TXT, Word (DOCX) va PDF eksport; kirill ↔ lotin bir bosishda
• Majlis bayonnomasi: qarorlar, topshiriqlar va muddatlar hujjatga yigʻiladi
• Shaxsiy qaydlarni PIN yoki barmoq izi bilan qulflash

MAʼLUMOTLARINGIZ
• Qaydlar, kitoblar, yozuvlar va lugʻat telefoningizda saqlanadi
• Faylga yoki Google Diskka zaxira, xohlasangiz — parol bilan shifrlangan
• Telefon almashtirganda natijalar saqlanib qolishi uchun bir marta kiring
• Anonim statistikani Sozlamalarda oʻchirish mumkin

Ixtiyoriy Ovoza Premium, masalan, audiokitob eksportini qoʻshadi. Diktovka, tarjima, lugʻat va qaydlar bepul qoladi.

{IELTS_UZ}"""),
}
# ============================ READER ============================
L['reader'] = {
'en-US': dict(title='Ovoza Reader — listen',
short='Listen to PDF, EPUB, DjVu and FB2 in a natural Uzbek voice — even offline.',
full="""Ovoza Reader reads books, documents and articles aloud in a natural Uzbek voice — even without the internet. Tap any word for an instant translation.

LISTEN
• Offline Uzbek voice; Russian and English with your phone's voices
• Sentence-by-sentence highlighting so you can follow along
• Speed 0.5–2× and adjustable pauses between sentences
• Picks up where you stopped
• Sleep timer: 15, 30, 60 minutes or to the end of the chapter, with "+15 min"
• Large-button listening mode, lock-screen and Bluetooth controls

YOUR LIBRARY
• PDF, EPUB, DjVu, FB2, DOCX, TXT, MOBI, RTF, ODT and CBZ
• Covers, folders, recent books and favourites
• Web page by link — menus and ads are removed, the article stays
• Photo or scan (OCR): text is recognised on the phone, without the internet
• Text from the clipboard

TRANSLATE WHILE YOU READ
• Tap a word — its Uzbek and Russian meaning appears at once
• Tap again to open the full dictionary card
• Full dictionary of about 387,000 English words and phrases with Uzbek and Russian translations, definitions and examples
• Save words to your notebook; "Review today" brings them back after 1, 3, 7, 14 and 30 days

NOTES ON DOCUMENTS
• Highlighter, pen and text notes on PDF pages
• Bookmarks and notes in every book

Your books stay on your phone. Part of the Ovoza family."""),
'ru-RU': dict(title='Ovoza Reader — слушай',
short='Слушайте PDF, EPUB, DjVu и FB2 живым узбекским голосом — даже офлайн.',
full="""Ovoza Reader читает книги, документы и статьи вслух живым узбекским голосом — даже без интернета. Нажмите на любое слово — и сразу увидите перевод.

СЛУШАЙТЕ
• Узбекский голос без интернета; русский и английский — голосами телефона
• Подсветка предложений, чтобы следить за текстом
• Скорость 0,5–2× и настраиваемые паузы между предложениями
• Продолжение с места остановки
• Таймер сна: 15, 30, 60 минут или до конца главы, кнопка «+15 мин»
• Режим крупных кнопок, управление с экрана блокировки и Bluetooth

ВАША БИБЛИОТЕКА
• PDF, EPUB, DjVu, FB2, DOCX, TXT, MOBI, RTF, ODT и CBZ
• Обложки, папки, недавние книги и избранное
• Веб-страница по ссылке — меню и реклама убираются, остаётся статья
• Фото или скан (OCR): текст распознаётся на телефоне, без интернета
• Текст из буфера обмена

ПЕРЕВОД ПРИ ЧТЕНИИ
• Нажмите на слово — сразу появится узбекское и русское значение
• Повторное касание открывает полную карточку словаря
• Большой словарь: около 387 000 английских слов и выражений с узбекским и русским переводом, определениями и примерами
• Сохраняйте слова в тетрадь; «Повторить сегодня» вернёт их через 1, 3, 7, 14 и 30 дней

ЗАМЕТКИ В ДОКУМЕНТАХ
• Маркер, ручка и текстовые заметки на страницах PDF
• Закладки и заметки в каждой книге

Ваши книги хранятся на телефоне. Часть семейства Ovoza."""),
'uz-UZ': dict(title='Ovoza Reader — tinglash',
short='PDF, EPUB, DjVu va FB2 ni jonli oʻzbekcha ovozda tinglang — internetsiz ham.',
full="""Ovoza Reader kitob, hujjat va maqolalarni jonli oʻzbekcha ovozda oʻqib beradi — internetsiz ham. Istalgan soʻzga bosing — tarjimasi darhol chiqadi.

TINGLANG
• Internetsiz oʻzbekcha ovoz; rus va ingliz tillari — telefon ovozlari bilan
• Gaplar belgilanib boradi — matnni kuzatib borasiz
• Tezlik 0,5–2× va gaplar orasidagi pauzani sozlash
• Qayerda toʻxtagan boʻlsangiz, oʻsha joydan davom etadi
• Uyqu taymeri: 15, 30, 60 daqiqa yoki bob oxirigacha, «+15 daqiqa»
• Katta tugmali tinglash, bloklangan ekran va Bluetooth tugmalari

KUTUBXONANGIZ
• PDF, EPUB, DjVu, FB2, DOCX, TXT, MOBI, RTF, ODT va CBZ
• Muqovalar, papkalar, oxirgi kitoblar va saralanganlar
• Veb-sahifa havola orqali — menyu va reklama olib tashlanadi, maqola qoladi
• Rasm yoki skaner (OCR): matn telefonning oʻzida, internetsiz taniladi
• Bufer xotiradagi matn

OʻQIB TURIB TARJIMA
• Soʻzga bosing — oʻzbekcha va ruscha maʼnosi darhol chiqadi
• Yana bosilsa — lugʻatning toʻliq kartasi ochiladi
• Katta lugʻat: 387 mingga yaqin inglizcha soʻz va ibora — oʻzbekcha va ruscha tarjima, taʼrif va misollar
• Soʻzlarni daftarga saqlang; «Bugun takrorlash» ularni 1, 3, 7, 14 va 30 kundan keyin qaytaradi

HUJJATLARDA QAYDLAR
• PDF sahifasida marker, qalam va matnli izoh
• Har bir kitobda xatchoʻp va qaydlar

Kitoblaringiz telefoningizda saqlanadi. Ovoza oilasining bir qismi."""),
}
# ============================ ENGLISH ============================
L['english'] = {
'en-US': dict(title='Ovoza English — learn English',
short='English in 10 minutes a day, explained in Uzbek. Pronunciation score included.',
full=f"""Ovoza English teaches English with explanations in Uzbek. Ten minutes a day: new words, pronunciation and listening — today's plan is ready when you open the app.

TODAY'S PLAN · 10 MINUTES
• 5 new words, a pronunciation exercise and a listening dictation
• Progress for the day at a glance; a streak keeps you going

PRONUNCIATION
• Say a word or sentence — each word gets a score
• Unclear words are highlighted, with tips for tricky sounds: th, w/v, -ed, -ing, h and final consonants
• "Hard words" list and a separate practice
• Results for the last 14 days and the weekly average

VOCABULARY
• Study deck of 15,406 words from A1 to C2, sorted by level and topic
• Uzbek and Russian translations, example sentences with translations
• Full dictionary: about 387,000 English words and phrases with definitions, examples, IPA, synonyms and antonyms
• Linked cards: tap any word in a definition or example to open it

REMEMBER FOR LONGER
• Spaced repetition (FSRS) with four answer grades
• "Review today": saved words return after 1, 3, 7, 14 and 30 days
• Exercises: gap fill, meaning, reverse, typing and listening
• Daily reminder at the time you choose

MORE
• Course lessons step by step from A1
• Grammar topics explained in Uzbek
• Reading texts and IELTS vocabulary
• Placement test to find where to start
• Knowledge index, streak and weekly activity

The app interface is available in Uzbek, Russian and English. Part of the Ovoza family.

{IELTS_EN}"""),
'ru-RU': dict(title='Ovoza English — английский',
short='Английский за 10 минут в день с объяснениями на узбекском и оценкой речи.',
full=f"""Ovoza English учит английскому с объяснениями на узбекском языке. Десять минут в день: новые слова, произношение и аудирование — план на сегодня готов при открытии приложения.

ПЛАН НА СЕГОДНЯ · 10 МИНУТ
• 5 новых слов, упражнение на произношение и диктант на слух
• Прогресс дня одним взглядом; серия дней помогает не бросать

ПРОИЗНОШЕНИЕ
• Произнесите слово или фразу — каждое слово получает оценку
• Неясные слова подсвечиваются, есть советы по трудным звукам: th, w/v, -ed, -ing, h и конечные согласные
• Список «трудных слов» и отдельная тренировка
• Результаты за 14 дней и средний балл за неделю

СЛОВА
• Учебный набор из 15 406 слов от A1 до C2 по уровням и темам
• Узбекский и русский перевод, примеры с переводом
• Большой словарь: около 387 000 английских слов и выражений с определениями, примерами, транскрипцией, синонимами и антонимами
• Связанные карточки: нажмите на слово в определении или примере — откроется его карточка

ЗАПОМИНАЙТЕ НАДОЛГО
• Интервальное повторение (FSRS) с четырьмя оценками
• «Повторить сегодня»: сохранённые слова возвращаются через 1, 3, 7, 14 и 30 дней
• Упражнения: пропуски, значение, обратный перевод, написание и аудирование
• Ежедневное напоминание в удобное время

ЕЩЁ
• Уроки курса шаг за шагом с уровня A1
• Грамматика с объяснениями на узбекском
• Тексты для чтения и лексика IELTS
• Тест уровня, чтобы понять, с чего начать
• Индекс знаний, серия дней и активность за неделю

Интерфейс приложения — на узбекском, русском и английском. Часть семейства Ovoza.

{IELTS_RU}"""),
'uz-UZ': dict(title='Ovoza English — ingliz tili',
short='Ingliz tili kuniga 10 daqiqa, oʻzbekcha tushuntirish va talaffuz bahosi bilan.',
full=f"""Ovoza English ingliz tilini oʻzbek tilida tushuntirib oʻrgatadi. Kuniga 10 daqiqa: yangi soʻzlar, talaffuz va tinglash — ilovani ochganingizda bugungi reja tayyor turadi.

BUGUNGI REJA · 10 DAQIQA
• 5 ta yangi soʻz, talaffuz mashqi va eshitib yozish
• Kunlik natija bir qarashda; seriya toʻxtab qolmaslikka yordam beradi

TALAFFUZ
• Soʻz yoki gapni ayting — har bir soʻz baholanadi
• Noaniq soʻzlar ajratib koʻrsatiladi, qiyin tovushlar boʻyicha maslahat: th, w/v, -ed, -ing, h va oxirgi undoshlar
• «Qiyin soʻzlar» roʻyxati va alohida mashq
• Soʻnggi 14 kun natijalari va haftalik oʻrtacha ball

SOʻZLAR
• A1 dan C2 gacha 15 406 soʻzlik oʻquv toʻplami — daraja va mavzular boʻyicha
• Oʻzbekcha va ruscha tarjima, tarjimasi bilan misol gaplar
• Katta lugʻat: 387 mingga yaqin inglizcha soʻz va ibora — taʼrif, misollar, transkripsiya, sinonim va antonimlar
• Bogʻlangan kartalar: taʼrif yoki misoldagi soʻzga bosing — uning kartasi ochiladi

UZOQ ESDA SAQLANG
• Oraliqli takrorlash (FSRS), 4 xil baho bilan
• «Bugun takrorlash»: saqlangan soʻzlar 1, 3, 7, 14 va 30 kundan keyin qaytadi
• Mashqlar: boʻsh joy, maʼno, teskari tarjima, yozma va tinglab yozish
• Siz tanlagan vaqtda kunlik eslatma

YANA
• A1 dan boshlab bosqichma-bosqich kurs darslari
• Oʻzbekcha izohli grammatika mavzulari
• Oʻqish matnlari va IELTS soʻzlari
• Qayerdan boshlashni aniqlaydigan daraja testi
• Bilim indeksi, seriya va haftalik faollik

Ilova interfeysi oʻzbek, rus va ingliz tillarida. Ovoza oilasining bir qismi.

{IELTS_UZ}"""),
}
# ============================ DIARY ============================
L['diary'] = {
'en-US': dict(title='Ovoza Diary — voice journal',
short='Speak your diary: Uzbek speech becomes text. Calendar sync and weekly summary.',
full="""Ovoza Diary is a voice journal for days when there is no time to type. Tap the microphone and speak — your words become text with punctuation, in Uzbek, Russian or English.

SPEAK YOUR DIARY
• Dictation in Uzbek, Russian and English with punctuation and capital letters
• Voice commands: "period", "comma", "new line"
• Mood for every entry (5 levels) and #tags
• Templates for a diary entry, meeting, to-do list and ideas
• Photos, handwriting and PDF inside an entry

CALENDAR
• Month view with your entries, mood and events
• Works with the calendars on your phone: Google, Samsung, Exchange/Outlook and CalDAV
• Create and edit events: all day, time, place, calendar, reminder and repeat
• Day agenda and quick add for any date
• Voice events: say "Tomorrow at 10 am dentist" — the form is filled in, you check it and tap Save

LOOK BACK
• Weekly summary every Monday: entries, mood, events and top tags
• Monthly mood and tags
• "On this day": entries from the same date in past years

PRIVATE AND SAFE
• Lock the diary with a PIN or fingerprint; entries are stored encrypted
• Backup to a file or Google Drive, optionally encrypted with your password
• Export as a PDF booklet

Your entries stay on your phone. Part of the Ovoza family."""),
'ru-RU': dict(title='Ovoza Diary — дневник голосом',
short='Ведите дневник голосом: речь становится текстом. Календарь и итоги недели.',
full="""Ovoza Diary — голосовой дневник для дней, когда некогда печатать. Нажмите на микрофон и говорите — речь превращается в текст с пунктуацией, на узбекском, русском или английском.

ДНЕВНИК ГОЛОСОМ
• Диктовка на узбекском, русском и английском с пунктуацией и заглавными буквами
• Голосовые команды: «точка», «запятая», «новая строка»
• Настроение для каждой записи (5 уровней) и #теги
• Шаблоны: запись дня, встреча, список дел и идеи
• Фото, рукописный ввод и PDF внутри записи

КАЛЕНДАРЬ
• Месячный вид с записями, настроением и событиями
• Работает с календарями телефона: Google, Samsung, Exchange/Outlook и CalDAV
• Создание и изменение событий: весь день, время, место, календарь, напоминание и повтор
• План на день и быстрое добавление на любую дату
• События голосом: скажите «Завтра в 10 утра стоматолог» — форма заполнится, проверьте и нажмите «Сохранить»

ОГЛЯНИТЕСЬ НАЗАД
• Итоги недели каждый понедельник: записи, настроение, события и популярные теги
• Настроение и теги за месяц
• «В этот день»: записи с той же даты в прошлые годы

ЛИЧНОЕ И НАДЁЖНОЕ
• Блокировка дневника PIN-кодом или отпечатком пальца; записи хранятся в зашифрованном виде
• Резервная копия в файл или на Google Диск, по желанию — с шифрованием паролем
• Экспорт в PDF-книжку

Ваши записи хранятся на телефоне. Часть семейства Ovoza."""),
'uz-UZ': dict(title='Ovoza Diary — ovozli kundalik',
short='Kundalikni gapirib yozing: nutq matnga aylanadi. Kalendar va haftalik xulosa.',
full="""Ovoza Diary — yozishga vaqt boʻlmagan kunlar uchun ovozli kundalik. Mikrofonni bosing va gapiring — nutqingiz tinish belgilari bilan matnga aylanadi: oʻzbek, rus yoki ingliz tilida.

KUNDALIKNI GAPIRIB YOZING
• Oʻzbek, rus va ingliz tillarida diktovka — tinish belgilari va bosh harflar bilan
• Ovozli buyruqlar: «nuqta», «vergul», «yangi qator»
• Har bir yozuv uchun kayfiyat (5 daraja) va #teglar
• Shablonlar: kundalik, uchrashuv, vazifalar roʻyxati va gʻoyalar
• Yozuv ichida rasm, qoʻlyozma va PDF

KALENDAR
• Yozuvlar, kayfiyat va tadbirlar bilan oylik koʻrinish
• Telefondagi kalendarlar bilan ishlaydi: Google, Samsung, Exchange/Outlook va CalDAV
• Tadbir yaratish va tahrirlash: kun boʻyi, vaqt, joy, kalendar, eslatma va takrorlash
• Kun jadvali va istalgan sanaga tez qoʻshish
• Ovoz bilan tadbir: «Ertaga soat 10 da shifokor» deng — maydonlar toʻldiriladi, tekshirib «Saqlash»ni bosasiz

ORTGA NAZAR
• Har dushanba haftalik xulosa: yozuvlar, kayfiyat, tadbirlar va asosiy teglar
• Oylik kayfiyat va teglar
• «Shu kuni»: oʻtgan yillardagi shu sanadagi yozuvlar

SHAXSIY VA XAVFSIZ
• Kundalikni PIN yoki barmoq izi bilan qulflash; yozuvlar shifrlab saqlanadi
• Faylga yoki Google Diskka zaxira, xohlasangiz — parol bilan shifrlangan
• PDF kitobcha sifatida eksport

Yozuvlaringiz telefoningizda saqlanadi. Ovoza oilasining bir qismi."""),
}
LIM = {'title': 30, 'short': 80, 'full': 4000}
CAT = {'ovoza': 'Productivity', 'reader': 'Books & Reference', 'english': 'Education', 'diary': 'Productivity'}
bad = []
for pid, locs in L.items():
    out = {'package': PKG[pid], 'version': '11.13.0', 'category': CAT[pid], 'limits': LIM, 'listings': {}, 'char_counts': {}}
    for loc, d in locs.items():
        out['listings'][loc] = d
        cc = {k: len(v) for k, v in d.items()}; out['char_counts'][loc] = cc
        for k, v in cc.items():
            if v > LIM[k]: bad.append((pid, loc, k, v))
        print(pid, loc, cc)
    os.makedirs(os.path.join(OUT, pid), exist_ok=True)
    json.dump(out, open(os.path.join(OUT, pid, 'listing.json'), 'w'), ensure_ascii=False, indent=1)
print('OVER LIMIT:', bad)
