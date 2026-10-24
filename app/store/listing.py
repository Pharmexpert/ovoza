L={
'en-US':dict(
title="Ovoza: Dictation & Reader",
short="Speech-to-text, read aloud, PDF notes and vocabulary in Uzbek, Russian & English",
full="""Ovoza turns your voice into text and text into voice — in Uzbek, Russian and English.

DICTATION
• Speak and see your words appear instantly, with automatic punctuation
• Switch between Uzbek, Russian and English with one tap
• Copy, share or save your text as a note

READ ALOUD AND LIBRARY
• Open PDF, EPUB, DOCX and TXT files
• Listen to any book or document with sentence-by-sentence highlighting
• Offline Uzbek voice that works without the internet
• Turn a book into an audiobook (MP3, chapter by chapter)

NOTES ON YOUR DOCUMENTS
• Highlighter, pen and text notes directly on PDF pages
• Notes stay in place when you zoom
• Send a PDF with all your notes inside — they open in any PDF reader

NOTEBOOK
• Voice notes, scanned pages, photos and reminders in one place
• Lock private notes
• Back up and sync with your own file or Google Drive

VOCABULARY AND IELTS PRACTICE
• 15,000+ words from A1 to C2 with Uzbek and Russian translations
• Synonyms, antonyms and example sentences
• Spaced-repetition review, a placement test and IELTS vocabulary

PRIVACY FIRST
Your notes, books, recordings and vocabulary stay on your phone. No ads, no trackers. Anonymous usage statistics can be turned off in Settings.

Ovoza Premium (optional subscription) adds audiobook export, document-to-audio, the document scanner, PDF export, note locking and the online neural voice. Dictation, translation, vocabulary and notes stay free.

IELTS is a registered trademark of the British Council, IDP and Cambridge University Press & Assessment. Ovoza is not affiliated with or endorsed by them."""),
'uz':dict(
title="Ovoza: diktovka va oʻqish",
short="Ovozdan matn, matnni ovozli oʻqish, PDF qaydlar va lugʻat — 3 tilda",
full="""Ovoza ovozingizni matnga, matnni esa ovozga aylantiradi — oʻzbek, rus va ingliz tillarida.

DIKTOVKA
• Gapiring — soʻzlar darhol yoziladi, tinish belgilari avtomatik qoʻyiladi
• Oʻzbek, rus va ingliz tillari orasida bir bosishda almashish
• Matnni nusxalash, ulashish yoki qayd sifatida saqlash

OVOZLI OʻQISH VA KUTUBXONA
• PDF, EPUB, DOCX va TXT fayllarni ochish
• Har qanday kitob yoki hujjatni gapma-gap belgilab tinglash
• Internetsiz ishlaydigan oʻzbekcha ovoz
• Kitobni audiokitobga aylantirish (MP3, boblar boʻyicha)

HUJJATLARDA QAYDLAR
• PDF sahifasiga marker, qalam va matnli izoh
• Kattalashtirganda qaydlar oʻz joyida qoladi
• Qaydlari bilan PDF yuborish — istalgan PDF dasturida ochiladi

DAFTAR
• Ovozli qayd, skaner, rasm va eslatmalar bir joyda
• Shaxsiy qaydlarni qulflash
• Oʻz faylingiz yoki Google Disk orqali zaxira va sinxron

LUGʻAT VA IELTS
• A1 dan C2 gacha 15 000 dan ortiq soʻz, oʻzbekcha va ruscha tarjima bilan
• Sinonim, antonim va misol gaplar
• Takrorlash tizimi, daraja testi va IELTS soʻzlari

MAXFIYLIK
Qaydlar, kitoblar, yozuvlar va lugʻat faqat telefoningizda saqlanadi. Reklama va kuzatuvchi yoʻq. Anonim statistikani Sozlamalarda oʻchirish mumkin.

Ovoza Premium (ixtiyoriy obuna): audiokitob, hujjatdan audio, skaner, PDF eksport, qaydlarni qulflash va onlayn neyron ovoz. Diktovka, tarjima, lugʻat va qaydlar bepul qoladi.

IELTS — British Council, IDP va Cambridge University Press & Assessment kompaniyalarining roʻyxatdan oʻtgan savdo belgisi. Ovoza ular bilan bogʻliq emas."""),
'ru-RU':dict(
title="Ovoza: диктовка и чтение",
short="Голос в текст, чтение вслух, заметки в PDF и словарь — на 3 языках",
full="""Ovoza превращает голос в текст, а текст — в голос: на узбекском, русском и английском.

ДИКТОВКА
• Говорите — слова появляются сразу, знаки препинания расставляются автоматически
• Переключение между узбекским, русским и английским одним нажатием
• Копирование, отправка или сохранение текста как заметки

ЧТЕНИЕ ВСЛУХ И БИБЛИОТЕКА
• Открывает PDF, EPUB, DOCX и TXT
• Слушайте любую книгу или документ с подсветкой предложений
• Узбекский голос работает без интернета
• Книга в аудиокнигу (MP3 по главам)

ПОМЕТКИ В ДОКУМЕНТАХ
• Маркер, перо и текстовые заметки прямо на страницах PDF
• При масштабировании пометки остаются на месте
• Отправляйте PDF с пометками — они видны в любой программе

БЛОКНОТ
• Голосовые заметки, сканы, фото и напоминания в одном месте
• Блокировка личных заметок
• Резервная копия и синхронизация через свой файл или Google Диск

СЛОВАРЬ И IELTS
• Более 15 000 слов от A1 до C2 с переводом на узбекский и русский
• Синонимы, антонимы и примеры
• Интервальное повторение, тест уровня и лексика IELTS

КОНФИДЕНЦИАЛЬНОСТЬ
Заметки, книги, записи и словарь хранятся только на телефоне. Без рекламы и трекеров. Анонимную статистику можно отключить в настройках.

Ovoza Premium (необязательная подписка): аудиокниги, документ в аудио, сканер, экспорт в PDF, блокировка заметок и онлайн-нейроголос. Диктовка, перевод, словарь и заметки остаются бесплатными.

IELTS — зарегистрированный товарный знак British Council, IDP и Cambridge University Press & Assessment. Ovoza не связана с ними."""),
}
import json,sys
ok=True
for k,v in L.items():
    n=(len(v['title']),len(v['short']),len(v['full']))
    print(k,n); ok&=n[0]<=30 and n[1]<=80 and n[2]<=4000
out=[]
for k,v in L.items():
    out.append(f"## {k}\n\n**Название ({len(v['title'])}/30):**\n```\n{v['title']}\n```\n**Краткое описание ({len(v['short'])}/80):**\n```\n{v['short']}\n```\n**Полное описание ({len(v['full'])}/4000):**\n```\n{v['full']}\n```\n")
open('LISTING.md','w').write("# Ovoza — Play Market sahifasi matnlari (9.0)\n\n"+"\n".join(out))
print('OK' if ok else 'TOO LONG')
