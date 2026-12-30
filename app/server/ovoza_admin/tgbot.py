"""10.1.4 · Testerlar uchun Telegram bot: tester yozadi → murojaat (tickets, ch='tg') → administratorlarga Telegram'da bildirishnoma;
admin bildirishnomaga «Reply» qilsa yoki paneldagi «Murojaatlar» boʻlimida javob yozsa — javob testerga darhol Telegram'da boradi.

Sozlash (faqat bosh administrator): panel → Sozlamalar → «Telegram bot» — @BotFather bergan tokenni administratorning oʻzi kiritadi;
server getMe + setWebhook (maxfiy yoʻl va X-Telegram-Bot-Api-Secret-Token bilan) qiladi. Admin chatlari bir martalik «/admin KOD» bilan ulanadi.
Token $OVOZA_DATA/tg.token faylida (0600) saqlanadi, bazada va loglarda koʻrinmaydi."""
import csv, hmac, html, io, json, re, secrets, time
from pathlib import Path

from fastapi import File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response

from .app import DATA, TPL, admin, app, audit, check_csrf, db, get_cfg, is_super, limited, page
from .tgbot_info import FAQ, FEAT, SITE
from . import closedtest as CT

TOKF = DATA / "tg.token"
FILES = DATA / "tg"; FILES.mkdir(exist_ok=True)
API = "https://api.telegram.org"
CATS = {"bug": "Xato", "idea": "Taklif", "q": "Savol", "fb": "Fikr / baho", "other": "Boshqa"}
BOT = "https://t.me/Ovoza1_bot"
# Bosh administrator (egasi): Telegram @techno_pharmacy. Birinchi yozganda uning raqamli chat ID si saqlanadi va shundan keyin
# faqat ID boʻyicha tan olinadi (username oʻzgarsa yoki boshqa birov egallasa ham admin huquqi oʻtib ketmaydi).
OWNER_UNAME = "techno_pharmacy"
PLAY_TEST = "https://play.google.com/apps/testing/uz.ovoza"

TXT = {
    "start": {"uz": "Assalomu alaykum, {name}! 👋\n\nBu — Ovoza ilovasining rasmiy boti (testerlar va foydalanuvchilar uchun).\n\n✨ Imkoniyatlar va 📖 FAQ — ilova haqida qisqacha;\n📲 Oʻrnatish / yangilash — yopiq testga qoʻshilish;\n🐞 Xato · 💡 Taklif · ❓ Savol — skrinshot bilan yozing, javob shu chatga keladi;\n⭐ Baho va fikr — ilovani baholang.\n\nTestga qoʻshilish: https://play.google.com/apps/testing/uz.ovoza",
              "ru": "Здравствуйте, {name}! 👋\n\nЭто официальный бот приложения Ovoza (для тестировщиков и пользователей).\n\n✨ Возможности и 📖 FAQ — коротко о приложении;\n📲 Установить / обновить — как попасть в закрытый тест;\n🐞 Ошибка · 💡 Идея · ❓ Вопрос — пишите со скриншотом, ответ придёт в этот чат;\n⭐ Оценка и отзыв — оцените приложение.\n\nПрисоединиться к тесту: https://play.google.com/apps/testing/uz.ovoza",
              "en": "Hello, {name}! 👋\n\nThis is the official bot of the Ovoza app (for testers and users).\n\n✨ Features and 📖 FAQ — the app in brief;\n📲 Install / update — join the closed test;\n🐞 Bug · 💡 Idea · ❓ Question — write with a screenshot, the reply comes to this chat;\n⭐ Rate & review — rate the app.\n\nJoin the test: https://play.google.com/apps/testing/uz.ovoza"},
    "got": {"uz": "✅ Rahmat! Murojaat #{id} qabul qilindi ({cat}). Javob shu yerga keladi.", "ru": "✅ Спасибо! Обращение #{id} принято ({cat}). Ответ придёт сюда.", "en": "✅ Thank you! Request #{id} received ({cat}). The reply will come here."},
    "more": {"uz": "➕ #{id} murojaatga qoʻshildi.", "ru": "➕ Добавлено к обращению #{id}.", "en": "➕ Added to request #{id}."},
    "reply": {"uz": "💬 Murojaat #{id} boʻyicha javob:\n\n{text}", "ru": "💬 Ответ по обращению #{id}:\n\n{text}", "en": "💬 Reply to request #{id}:\n\n{text}"},
    "code": {"uz": "🎁 Testerlar uchun Premium kodi: {code}\nIlovada: Profil → Premium → «Kodni kiritish».", "ru": "🎁 Premium-код для тестировщиков: {code}\nВ приложении: Профиль → Premium → «Ввести код».", "en": "🎁 Premium code for testers: {code}\nIn the app: Profile → Premium → “Enter code”."},
    "nocode": {"uz": "Hozircha kod berilmagan.", "ru": "Код пока не выдаётся.", "en": "No code is available yet."},
    "rate": {"uz": "⏳ Juda koʻp xabar. Birozdan keyin yozing.", "ru": "⏳ Слишком много сообщений. Напишите чуть позже.", "en": "⏳ Too many messages. Please try again a bit later."},
    "help": {"uz": "Xabaringizni yozing yoki skrinshot yuboring yoki pastdagi menyudan tanlang. Buyruqlar: /features, /faq, /install, /bug, /idea, /q, /rate, /profile, /my, /code.",
             "ru": "Напишите сообщение, пришлите скриншот или выберите пункт меню ниже. Команды: /features, /faq, /install, /bug, /idea, /q, /rate, /profile, /my, /code.",
             "en": "Type a message, send a screenshot or pick from the menu below. Commands: /features, /faq, /install, /bug, /idea, /q, /rate, /profile, /my, /code."},
    "cat": {"uz": "Keyingi xabaringiz «{cat}» sifatida qayd etiladi. Yozing (skrinshot qoʻshsangiz yanada yaxshi):", "ru": "Следующее сообщение будет записано как «{cat}». Напишите (лучше со скриншотом):", "en": "Your next message will be logged as “{cat}”. Go ahead (a screenshot helps):"},
    "install": {"uz": "📲 Oʻrnatish va yangilash\n\nYangi tester:\n1) Play Market'dagi Gmail bilan oching: https://play.google.com/apps/testing/uz.ovoza → «Become a tester / Стать тестировщиком».\n2) Shu sahifadagi Google Play havolasi orqali Ovoza'ni oʻrnating.\n\nOʻrnatgan boʻlsangiz — yangilang: Play Market → Ovoza → «Yangilash» (talab qilinadigan versiya: 10.1.5). Kirish endi Google hisobi bilan.\n\n«App not available» chiqsa — 👤 Profilim boʻlimida Gmail manzilingizni kiriting, roʻyxatga qoʻshamiz.",
                "ru": "📲 Установка и обновление\n\nНовый тестировщик:\n1) Откройте под своим Gmail из Play Маркета: https://play.google.com/apps/testing/uz.ovoza → «Стать тестировщиком».\n2) Установите Ovoza по ссылке Google Play на той же странице.\n\nУже установлено — обновите: Play Маркет → Ovoza → «Обновить» (требуется версия 10.1.5). Вход теперь через аккаунт Google.\n\nЕсли видите «App not available» — укажите свой Gmail в разделе 👤 Мой профиль, мы добавим вас в список.",
                "en": "📲 Install and update\n\nNew tester:\n1) Open with your Play Store Gmail: https://play.google.com/apps/testing/uz.ovoza → “Become a tester”.\n2) Install Ovoza from the Google Play link on that page.\n\nAlready installed — update: Play Store → Ovoza → “Update” (required version: 10.1.5). Sign-in is now with a Google account.\n\nIf you see “App not available”, add your Gmail in 👤 My profile and we will add you to the list."},
    "lang": {"uz": "Tilni tanlang:", "ru": "Выберите язык:", "en": "Choose a language:"},
    "lang_set": {"uz": "✅ Til: oʻzbekcha", "ru": "✅ Язык: русский", "en": "✅ Language: English"},
    "none": {"uz": "Sizda hali murojaat yoʻq.", "ru": "У вас пока нет обращений.", "en": "You have no requests yet."},
    # 10.1.6 roʻyxatdan oʻtish
    "reg_fio": {"uz": "📝 Tanishib olaylik — bu javoblarni aniq sizga yetkazish va testerlar roʻyxatiga qoʻshish uchun kerak.\n\n1/3. Familiya, ism, sharifingizni yozing (masalan: Karimov Akmal Rustamovich):",
                "ru": "📝 Давайте познакомимся — это нужно, чтобы ответы приходили именно вам и чтобы добавить вас в список тестировщиков.\n\n1/3. Напишите фамилию, имя и отчество (например: Каримов Акмал Рустамович):",
                "en": "📝 Let’s get acquainted — this lets replies reach you and lets us add you to the testers list.\n\n1/3. Please type your full name (e.g. Akmal Karimov):"},
    "reg_email": {"uz": "2/3. Email manzilingiz. Play Market'dagi Gmail boʻlsa — darhol testerlar roʻyxatiga qoʻshamiz:", "ru": "2/3. Ваш e-mail. Если это Gmail из Play Маркета — сразу добавим вас в тестировщики:", "en": "2/3. Your e-mail. If it is your Play Store Gmail, we will add you to the testers right away:"},
    "reg_email_bad": {"uz": "Bu email manzilga oʻxshamaydi. Play Market’ga ulangan Gmail’ni yozing, masalan: ism.familiya@gmail.com", "ru": "Это не похоже на e-mail. Напишите Gmail, привязанный к Play Маркету, например: imya.familiya@gmail.com", "en": "That does not look like an e-mail. Type the Gmail linked to your Play Store, e.g. name.surname@gmail.com"},
    "reg_email_need": {"uz": "📧 Gmail manzili majburiy: aynan u Google Play testerlar roʻyxatiga qoʻshiladi, usiz ilova Play Market’da koʻrinmaydi. Play Market’ga ulangan Gmail’ingizni yozing:", "ru": "📧 Gmail обязателен: именно его добавляют в список тестировщиков Google Play, без него приложение не видно в Play Маркете. Напишите Gmail, привязанный к Play Маркету:", "en": "📧 A Gmail address is required: it is what gets added to the Google Play testers list — without it the app is not visible in the Play Store. Type the Gmail linked to your Play Store:"},
    "reg_phone": {"uz": "3/3. Telefon raqamingiz (ixtiyoriy) — muhim yangilanishlarda bogʻlanish uchun. Pastdagi tugmani bosing yoki «⏭ Oʻtkazib yuborish».", "ru": "3/3. Номер телефона (необязательно) — для связи по важным обновлениям. Нажмите кнопку ниже или «⏭ Пропустить».", "en": "3/3. Your phone number (optional) — so we can reach you about important updates. Tap the button below or “⏭ Skip”."},
    "reg_share": {"uz": "📱 Raqamni yuborish", "ru": "📱 Отправить номер", "en": "📱 Share my number"},
    "reg_done": {"uz": "🎉 Rahmat, {name}! Roʻyxatdan oʻtdingiz.{gm}\n\nEndi pastdagi menyudan foydalaning: xato, taklif, savol yoki ⭐ baho yuboring.", "ru": "🎉 Спасибо, {name}! Вы зарегистрированы.{gm}\n\nТеперь пользуйтесь меню ниже: присылайте ошибки, идеи, вопросы или ⭐ оценку.", "en": "🎉 Thank you, {name}! You are registered.{gm}\n\nNow use the menu below: send bugs, ideas, questions or a ⭐ rating."},
    "reg_gm": {"uz": "\n📧 {email} — 24 soat ichida testerlar roʻyxatiga qoʻshamiz va shu yerga xabar beramiz.", "ru": "\n📧 {email} — добавим в список тестировщиков в течение 24 часов и сообщим здесь.", "en": "\n📧 {email} — we will add it to the testers list within 24 hours and tell you here."},
    "reg_note": {"uz": "🔒 Maʼlumotlaringiz faqat Ovoza jamoasida, qoʻllab-quvvatlash va test uchun ishlatiladi; ularni istalgan vaqtda 👤 Profilim → «Oʻchirish» orqali oʻchirasiz.", "ru": "🔒 Данные видит только команда Ovoza и использует их только для поддержки и теста; удалить их можно в любой момент: 👤 Мой профиль → «Удалить».", "en": "🔒 Only the Ovoza team sees your data and uses it solely for support and testing; delete it any time via 👤 My profile → “Delete”."},
    "reg_remind": {"uz": "📝 Javoblar aniq sizga yetishi uchun roʻyxatdan oʻting (1 daqiqa):", "ru": "📝 Чтобы ответы точно дошли до вас, пройдите регистрацию (1 минута):", "en": "📝 To make sure replies reach you, please register (1 minute):"},
    "reg_btn": {"uz": "📝 Roʻyxatdan oʻtish", "ru": "📝 Регистрация", "en": "📝 Register"},
    "prof": {"uz": "👤 Profilim\n\nFISh: {fio}\nEmail: {email}\nTelefon: {phone}\nTil: {lang}\nMurojaatlar: {n}\nBaho: {rate}", "ru": "👤 Мой профиль\n\nФИО: {fio}\nE-mail: {email}\nТелефон: {phone}\nЯзык: {lang}\nОбращений: {n}\nОценка: {rate}", "en": "👤 My profile\n\nName: {fio}\nE-mail: {email}\nPhone: {phone}\nLanguage: {lang}\nRequests: {n}\nRating: {rate}"},
    "prof_edit": {"uz": "✏️ Yangilash", "ru": "✏️ Изменить", "en": "✏️ Edit"},
    "prof_del": {"uz": "🗑 Oʻchirish", "ru": "🗑 Удалить", "en": "🗑 Delete"},
    "prof_deleted": {"uz": "🗑 FISh, email va telefon oʻchirildi. Murojaatlar tarixi saqlanadi.", "ru": "🗑 ФИО, e-mail и телефон удалены. История обращений сохранена.", "en": "🗑 Name, e-mail and phone deleted. Your request history is kept."},
    "rate_ask": {"uz": "⭐ Ovoza’ni qanday baholaysiz?", "ru": "⭐ Как вы оцениваете Ovoza?", "en": "⭐ How would you rate Ovoza?"},
    "rate_got": {"uz": "Rahmat! Bahoyingiz: {stars}\n\nNima yoqdi va nimani yaxshilash kerak? Bir-ikki gap yozing (yoki «⏭ Oʻtkazib yuborish»):", "ru": "Спасибо! Ваша оценка: {stars}\n\nЧто понравилось и что улучшить? Напишите пару предложений (или «⏭ Пропустить»):", "en": "Thank you! Your rating: {stars}\n\nWhat did you like and what should we improve? A sentence or two (or “⏭ Skip”):"},
    "rate_done": {"uz": "🙏 Rahmat! Fikringiz jamoaga yetkazildi.", "ru": "🙏 Спасибо! Ваш отзыв передан команде.", "en": "🙏 Thank you! Your feedback has reached the team."},
    "feat_site": {"uz": "🌐 Saytda batafsil", "ru": "🌐 Подробнее на сайте", "en": "🌐 More on the website"},
    "faq_more": {"uz": "Savolni tanlang 👇 Javob topilmasa — ❓ Savol tugmasi orqali yozing.", "ru": "Выберите вопрос 👇 Не нашли ответ — напишите через ❓ Вопрос.", "en": "Pick a question 👇 Not there? Ask via ❓ Question."},
    "back": {"uz": "◀️ Savollar", "ru": "◀️ Вопросы", "en": "◀️ Questions"},
    "ask": {"uz": "❓ Savol berish", "ru": "❓ Задать вопрос", "en": "❓ Ask a question"},
    "nores": {"uz": "—", "ru": "—", "en": "—"},
    "appr": {"uz": "✅ Arizangiz tasdiqlandi! {email} Ovoza testerlari roʻyxatiga qoʻshildi.\n\nEndi:\n1️⃣ Telefoningizda shu Gmail bilan oching: https://play.google.com/apps/testing/uz.ovoza → «Become a tester / Стать тестировщиком».\n2️⃣ Ovoza’ni Google Play’dan oʻrnating yoki yangilang: https://play.google.com/store/apps/details?id=uz.ovoza\n3️⃣ Ilovaga shu Google hisobi bilan kiring — barcha imkoniyatlardan foydalanishingiz mumkin.\n\nGoogle tomonida roʻyxat 15 daqiqagacha yangilanishi mumkin. Savol boʻlsa — shu botga yozing.",
             "ru": "✅ Ваша заявка одобрена! {email} добавлен в список тестировщиков Ovoza.\n\nДальше:\n1️⃣ Откройте на телефоне под этим Gmail: https://play.google.com/apps/testing/uz.ovoza → «Стать тестировщиком».\n2️⃣ Установите или обновите Ovoza в Google Play: https://play.google.com/store/apps/details?id=uz.ovoza\n3️⃣ Войдите в приложение под этим аккаунтом Google — можно пользоваться всеми возможностями.\n\nСписок у Google может обновляться до 15 минут. Вопросы — пишите в этот бот.",
             "en": "✅ Your request is approved! {email} has been added to the Ovoza testers list.\n\nNext:\n1️⃣ On your phone, open with this Gmail: https://play.google.com/apps/testing/uz.ovoza → “Become a tester”.\n2️⃣ Install or update Ovoza from Google Play: https://play.google.com/store/apps/details?id=uz.ovoza\n3️⃣ Sign in to the app with this Google account — all features are available.\n\nGoogle may take up to 15 minutes to update the list. Questions? Write to this bot."},
}
CATN = {"bug": {"uz": "Xato", "ru": "Ошибка", "en": "Bug"}, "idea": {"uz": "Taklif", "ru": "Предложение", "en": "Idea"}, "fb": {"uz": "Fikr", "ru": "Отзыв", "en": "Feedback"},
        "q": {"uz": "Savol", "ru": "Вопрос", "en": "Question"}, "other": {"uz": "Boshqa", "ru": "Другое", "en": "Other"}}
STATN = {"open": "🟠 ochiq", "answered": "🟢 javob berilgan", "closed": "⚪ yopilgan"}

# Standart javob shablonlari (panelda tahrirlanadi). Oʻzgaruvchilar: {name} — tester ismi, {id} — murojaat raqami, {ver} — joriy versiya.
TPL_SEED = [
    ("thanks", "Qabul qilindi",
     "Assalomu alaykum, {name}! #{id} murojaatingiz uchun rahmat — koʻrib chiqyapmiz. Natija shu chatga keladi.",
     "Здравствуйте, {name}! Спасибо за обращение #{id} — мы его изучаем. Результат придёт в этот чат.",
     "Hello {name}! Thank you for request #{id} — we are looking into it. The result will come to this chat."),
    ("details", "Batafsil maʼlumot soʻrash",
     "Rahmat, {name}! Muammoni takrorlashimiz uchun yozing: 1) qaysi boʻlimda va nima qildingiz, 2) nima kutgan edingiz, 3) nima boʻldi; telefon modeli va ilova versiyasi (Profil → Ilova haqida). Skrinshot yoki ekran yozuvi juda yordam beradi.",
     "Спасибо, {name}! Чтобы воспроизвести проблему, напишите: 1) в каком разделе и что вы делали, 2) что ожидали, 3) что произошло; модель телефона и версию приложения (Профиль → О приложении). Скриншот или запись экрана очень помогут.",
     "Thanks, {name}! To reproduce it, please tell us: 1) which screen and what you did, 2) what you expected, 3) what happened; your phone model and app version (Profile → About). A screenshot or screen recording helps a lot."),
    ("fixed", "Tuzatildi — yangilang",
     "Xushxabar, {name}! #{id} da yozgan muammoingiz {ver} versiyada tuzatildi. Play Market → Ovoza → «Yangilash». Tekshirib, natijani yozib yuborsangiz xursand boʻlamiz.",
     "Хорошие новости, {name}! Проблема из обращения #{id} исправлена в версии {ver}. Play Маркет → Ovoza → «Обновить». Будем рады, если проверите и напишете результат.",
     "Good news, {name}! The issue from request #{id} is fixed in version {ver}. Play Store → Ovoza → “Update”. We would be glad if you check and let us know."),
    ("known", "Maʼlum muammo — ustida ishlayapmiz",
     "Rahmat, {name}! Bu muammo bizga maʼlum va ustida ishlayapmiz — tuzatish keyingi yangilanishda chiqadi. Chiqishi bilan shu yerga xabar beramiz.",
     "Спасибо, {name}! Эта проблема нам известна, мы над ней работаем — исправление выйдет в следующем обновлении. Сообщим здесь, как только оно выйдет.",
     "Thanks, {name}! This is a known issue and we are working on it — the fix ships in the next update. We will let you know here as soon as it is out."),
    ("idea", "Taklif uchun rahmat",
     "Ajoyib gʻoya, {name}! Taklifingizni rejaga qoʻshdik (#{id}). Amalga oshirilganda sizga birinchi boʻlib xabar beramiz.",
     "Отличная идея, {name}! Мы добавили предложение в план (#{id}). Когда реализуем — сообщим вам первым.",
     "Great idea, {name}! We have added it to our roadmap (#{id}). We will tell you first when it ships."),
    ("added", "Gmail testerlar roʻyxatiga qoʻshildi",
     "{name}, Gmail manzilingiz testerlar roʻyxatiga qoʻshildi ✅\n1) Shu Gmail bilan oching: https://play.google.com/apps/testing/uz.ovoza → «Become a tester / Стать тестировщиком».\n2) Shu sahifadagi havola orqali Ovoza’ni oʻrnating (bir necha daqiqa kutish kerak boʻlishi mumkin).",
     "{name}, ваш Gmail добавлен в список тестировщиков ✅\n1) Откройте под этим Gmail: https://play.google.com/apps/testing/uz.ovoza → «Стать тестировщиком».\n2) Установите Ovoza по ссылке на той же странице (может понадобиться несколько минут).",
     "{name}, your Gmail has been added to the testers list ✅\n1) Open with that Gmail: https://play.google.com/apps/testing/uz.ovoza → “Become a tester”.\n2) Install Ovoza from the link on that page (it may take a few minutes)."),
    ("update", "Ilovani yangilash kerak",
     "{name}, iltimos, ilovani {ver} versiyaga yangilang: Play Market → Ovoza → «Yangilash». Eski versiyalarda bu muammo boʻlishi mumkin, yangisida tuzatilgan.",
     "{name}, пожалуйста, обновите приложение до версии {ver}: Play Маркет → Ovoza → «Обновить». В старых версиях эта проблема возможна, в новой она исправлена.",
     "{name}, please update the app to version {ver}: Play Store → Ovoza → “Update”. Older versions may have this issue; it is fixed in the new one."),
    ("feedback", "Baho uchun rahmat",
     "Bahoyingiz va fikringiz uchun katta rahmat, {name}! Har bir fikrni oʻqiymiz — Ovoza aynan siz kabi testerlar yordamida yaxshilanmoqda. 🙏",
     "Большое спасибо за оценку и отзыв, {name}! Мы читаем каждый отзыв — Ovoza становится лучше благодаря таким тестировщикам, как вы. 🙏",
     "Thank you so much for your rating and feedback, {name}! We read every review — Ovoza gets better thanks to testers like you. 🙏"),
    ("closed", "Murojaat yopildi",
     "#{id} murojaat yopildi. Yana savol yoki muammo boʻlsa — shu yerga yozing, {name}. Ovoza’ni sinab koʻrayotganingiz uchun rahmat!",
     "Обращение #{id} закрыто. Если появятся вопросы или проблемы — пишите сюда, {name}. Спасибо, что тестируете Ovoza!",
     "Request #{id} is closed. If anything else comes up, just write here, {name}. Thanks for testing Ovoza!"),
]


def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS tg_users(chat INTEGER PRIMARY KEY, name TEXT, uname TEXT, lang TEXT, first INTEGER, last INTEGER, n INTEGER DEFAULT 0, cat TEXT, admin INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS tg_map(admin_chat INTEGER, msg_id INTEGER, tid INTEGER, PRIMARY KEY(admin_chat, msg_id));
        CREATE TABLE IF NOT EXISTS tg_umap(admin_chat INTEGER, msg_id INTEGER, chat INTEGER, PRIMARY KEY(admin_chat, msg_id));
        CREATE TABLE IF NOT EXISTS tg_dm(id INTEGER PRIMARY KEY AUTOINCREMENT, chat INTEGER, at INTEGER, dir TEXT, who TEXT, text TEXT);
        """)
        for col in ("tg_chat INTEGER", "updated INTEGER"):
            try:
                c.execute(f"ALTER TABLE tickets ADD COLUMN {col}")
            except Exception:
                pass
        # 10.1.6: roʻyxatdan oʻtish (FISh, email, telefon — ixtiyoriy rozilik bilan), baho, manba (deep-link ?start=…)
        for col in ("fio TEXT", "email TEXT", "phone TEXT", "reg TEXT", "rate INTEGER", "src TEXT", "regat INTEGER", "appr INTEGER"):
            try:
                c.execute(f"ALTER TABLE tg_users ADD COLUMN {col}")
            except Exception:
                pass
        try:  # hamkor promokodi: TEHNIKUM ≡ OVZ-B6W7-4GGB (muddat/bekor qilish asosiy koddan; faollashtirishlar alohida hisoblanadi)
            c.execute("INSERT OR IGNORE INTO codes(code,label,days,max_dev,created,by,note) VALUES('TEHNIKUM','Tehnikum bitiruvchilari',0,5000,?,'system','eq:OVZ-B6W7-4GGB')", (int(time.time()),))
        except Exception:
            pass
        c.execute("CREATE TABLE IF NOT EXISTS tg_tpl(k TEXT PRIMARY KEY, title TEXT, uz TEXT, ru TEXT, en TEXT, pos INTEGER DEFAULT 0, used INTEGER DEFAULT 0)")
        if not c.execute("SELECT COUNT(*) FROM tg_tpl").fetchone()[0]:
            for i, (k, t, uz, ru, en) in enumerate(TPL_SEED):
                c.execute("INSERT INTO tg_tpl(k,title,uz,ru,en,pos) VALUES(?,?,?,?,?,?)", (k, t, uz, ru, en, i))


init()


# ---------------- sozlama ----------------
def token():
    try:
        return TOKF.read_text().strip()
    except Exception:
        return ""


def tg_cfg():
    with db() as c:
        r = c.execute("SELECT v FROM config WHERE k='tg'").fetchone()
    return json.loads(r["v"]) if r else {}


def set_tg_cfg(d):
    with db() as c:
        c.execute("INSERT OR REPLACE INTO config(k,v) VALUES('tg',?)", (json.dumps(d, ensure_ascii=False),))


def call(method, **params):
    """Telegram Bot API chaqiruvi; xato boʻlsa {'ok': False} qaytaradi (hech qachon istisno chiqarmaydi)."""
    tk = token()
    if not tk:
        return {"ok": False, "description": "token yoʻq"}
    try:
        import requests
        r = requests.post(f"{API}/bot{tk}/{method}", json=params, timeout=15)
        j = r.json()
    except Exception as e:
        j = {"ok": False, "description": str(e)[:200]}
    if not j.get("ok") and method in SEND_M:
        fail_log(method, params.get("chat_id"), j.get("description", ""))
    return j


SEND_M = ("sendMessage", "sendPhoto", "copyMessage", "sendDocument", "editMessageText", "sendAudio")
LAST = {"err": ""}
FAILS = []  # oxirgi yetkazilmagan xabarlar (/diag uchun)


def fail_log(method, chat, desc):
    """Telegram xabarni qabul qilmasa — sababi bilan jurnalga (bot bloklangan, chat topilmadi, matn formati xato …)."""
    desc = str(desc)[:200]
    FAILS.append((int(time.time()), method, chat, desc)); del FAILS[:-30]
    if "message is not modified" in desc:
        return
    try:
        audit("telegram", f"YETKAZILMADI {method} → {chat}: {desc}")
    except Exception:
        pass


def L(lang):
    return lang if lang in ("uz", "ru", "en") else "uz"


def say(chat, key, lang="uz", **kw):
    t = TXT[key][L(lang)].format(**kw)
    extra = {"reply_markup": kb(lang)} if key in ("start", "got", "help", "lang_set") else {}
    return call("sendMessage", chat_id=chat, text=t, disable_web_page_preview=True, **extra)


def admins():
    with db() as c:
        a = [r[0] for r in c.execute("SELECT chat FROM tg_users WHERE admin=1")]
    own = tg_cfg().get("owner_id")
    if own and int(own) not in a:
        a.insert(0, int(own))
    return a


def dev_of(chat):
    return f"tg-{abs(int(chat)):016d}"



# ---------------- bot profili (BotFather'dagi tavsif/haqida/buyruqlar API orqali, 3 tilda) ----------------
PROFILE = {
    "uz": {"name": "Ovoza — rasmiy bot", "short": "Ovoza ilovasi: imkoniyatlar, FAQ, yangilanishlar va qoʻllab-quvvatlash. Xato, taklif va fikringizni yozing — javob shu yerga keladi.",
           "desc": "Ovoza — kitobni internetsiz oʻzbekcha ovozda tinglash, ovozdan matn yozish, OCR va CEFR darajali lugʻat ilovasi.\n\nBu botda:\n✨ imkoniyatlar va 📖 koʻp beriladigan savollar;\n📲 oʻrnatish va yangilash yoʻriqnomasi;\n🐞 xato, 💡 taklif, ❓ savol yuborish (skrinshot bilan);\n⭐ ilovaga baho va fikr;\n🎁 testerlar uchun Premium kodi.\n\nHar bir xabar murojaat sifatida qayd etiladi, javob shu chatga keladi. «Start» tugmasini bosing."},
    "ru": {"name": "Ovoza — официальный бот", "short": "Приложение Ovoza: возможности, FAQ, обновления и поддержка. Пишите ошибки, идеи и отзывы — ответ придёт сюда.",
           "desc": "Ovoza — приложение для прослушивания книг узбекским голосом без интернета, диктовки, распознавания текста и изучения слов по уровням CEFR.\n\nВ этом боте:\n✨ возможности и 📖 частые вопросы;\n📲 установка и обновление;\n🐞 ошибки, 💡 идеи, ❓ вопросы (со скриншотом);\n⭐ оценка и отзыв о приложении;\n🎁 Premium-код для тестировщиков.\n\nКаждое сообщение регистрируется как обращение, ответ придёт в этот чат. Нажмите «Старт»."},
    "en": {"name": "Ovoza — official bot", "short": "The Ovoza app: features, FAQ, updates and support. Send bugs, ideas and feedback — the reply comes right here.",
           "desc": "Ovoza is an app for listening to books in an offline Uzbek voice, dictation, text recognition and CEFR-levelled vocabulary.\n\nIn this bot:\n✨ features and 📖 FAQ;\n📲 install and update guide;\n🐞 bugs, 💡 ideas, ❓ questions (with a screenshot);\n⭐ rate the app and leave feedback;\n🎁 Premium code for testers.\n\nEvery message is logged as a request and the reply comes to this chat. Tap “Start”."},
}
CMDS = {
    "uz": [("start", "Boshlash"), ("features", "Imkoniyatlar"), ("faq", "Koʻp beriladigan savollar"), ("install", "Oʻrnatish va yangilash"), ("bug", "Xato haqida xabar"),
           ("idea", "Taklif yuborish"), ("q", "Savol berish"), ("rate", "Baho va fikr"), ("profile", "Profilim (FISh, email)"), ("my", "Mening murojaatlarim"), ("code", "Premium kodi"), ("apps", "Ilovalar oilasi — test havolalari"), ("lang", "Tilni oʻzgartirish")],
    "ru": [("start", "Начать"), ("features", "Возможности"), ("faq", "Частые вопросы"), ("install", "Установка и обновление"), ("bug", "Сообщить об ошибке"),
           ("idea", "Отправить предложение"), ("q", "Задать вопрос"), ("rate", "Оценка и отзыв"), ("profile", "Мой профиль (ФИО, e-mail)"), ("my", "Мои обращения"), ("code", "Premium-код"), ("apps", "Приложения Ovoza — ссылки на тест"), ("lang", "Сменить язык")],
    "en": [("start", "Start"), ("features", "Features"), ("faq", "FAQ"), ("install", "Install and update"), ("bug", "Report a bug"),
           ("idea", "Send an idea"), ("q", "Ask a question"), ("rate", "Rate and review"), ("profile", "My profile (name, e-mail)"), ("my", "My requests"), ("code", "Premium code"), ("apps", "Ovoza apps — test links"), ("lang", "Change language")],
}
KB = {  # doimiy pastki klaviatura: tugma matni → buyruq (KBCMD tartibida)
    "uz": [["🐞 Xato", "💡 Taklif", "❓ Savol"], ["⭐ Baho va fikr", "✨ Imkoniyatlar", "📖 FAQ"], ["📲 Oʻrnatish / yangilash", "👤 Profilim", "📋 Murojaatlarim"], ["🎁 Premium kod", "🌐 Til"]],
    "ru": [["🐞 Ошибка", "💡 Идея", "❓ Вопрос"], ["⭐ Оценка и отзыв", "✨ Возможности", "📖 FAQ"], ["📲 Установить / обновить", "👤 Мой профиль", "📋 Мои обращения"], ["🎁 Premium-код", "🌐 Язык"]],
    "en": [["🐞 Bug", "💡 Idea", "❓ Question"], ["⭐ Rate & review", "✨ Features", "📖 FAQ"], ["📲 Install / update", "👤 My profile", "📋 My requests"], ["🎁 Premium code", "🌐 Language"]],
}
KBCMD = ["/bug", "/idea", "/q", "/rate", "/features", "/faq", "/install", "/profile", "/my", "/code", "/lang"]
KBMAP = {"📲 Ilovani oʻrnatish": "/install", "📲 Установить": "/install", "📲 Install the app": "/install"}  # eski klaviatura tugmalari
for _l, rows in KB.items():
    for _cmd, _txt in zip(KBCMD, [b for r in rows for b in r]):
        KBMAP[_txt] = _cmd
SKIP = {"uz": "⏭ Oʻtkazib yuborish", "ru": "⏭ Пропустить", "en": "⏭ Skip"}
LANGKB = {"inline_keyboard": [[{"text": "🇺🇿 Oʻzbekcha", "callback_data": "lang:uz"}, {"text": "🇷🇺 Русский", "callback_data": "lang:ru"}, {"text": "🇬🇧 English", "callback_data": "lang:en"}]]}


def kb(lang):
    return {"keyboard": [[{"text": b} for b in r] for r in KB[L(lang)]], "resize_keyboard": True, "is_persistent": True,
            "input_field_placeholder": {"uz": "Xabar yoki skrinshot…", "ru": "Сообщение или скриншот…", "en": "Message or screenshot…"}[L(lang)]}


def setup_profile():
    """Bot nomi, qisqa tavsif, tavsif va buyruqlarni 3 tilda oʻrnatadi (standart — oʻzbekcha)."""
    res = []
    for lg in ("uz", "ru", "en"):
        code = "" if lg == "uz" else lg
        kw = {"language_code": code} if code else {}
        res.append(call("setMyName", name=PROFILE[lg]["name"], **kw).get("ok"))
        res.append(call("setMyShortDescription", short_description=PROFILE[lg]["short"], **kw).get("ok"))
        res.append(call("setMyDescription", description=PROFILE[lg]["desc"], **kw).get("ok"))
        res.append(call("setMyCommands", commands=[{"command": c, "description": d} for c, d in CMDS[lg]], **kw).get("ok"))
    return sum(1 for x in res if x), len(res)

# ---------------- tester → murojaat ----------------
def save_photo(file_id):
    r = call("getFile", file_id=file_id)
    if not r.get("ok"):
        return ""
    fp = r["result"].get("file_path", "")
    if not fp or r["result"].get("file_size", 0) > 10 * 2**20:
        return ""
    try:
        import requests
        b = requests.get(f"{API}/file/bot{token()}/{fp}", timeout=30).content
    except Exception:
        return ""
    name = secrets.token_hex(8) + (Path(fp).suffix.lower() if Path(fp).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") else ".jpg")
    (FILES / name).write_bytes(b)
    return name


def notify_admins(tid, head, text, photo=""):
    msg = f"{head}\n\n{text[:3500]}" + (f"\n\n📎 rasm: https://ovoza.cloud/ovoza/tgfile/{photo}" if photo else "") + "\n\n↩️ Javob berish uchun shu xabarga «Reply» qiling."
    for a in admins():
        r = call("sendMessage", chat_id=a, text=msg, disable_web_page_preview=True)
        if r.get("ok"):
            with db() as c:
                c.execute("INSERT OR REPLACE INTO tg_map VALUES(?,?,?)", (a, r["result"]["message_id"], tid))


def deliver_reply(tid, text, who):
    """Javobni Telegram orqali testerga yuborish (paneldan ham, admin Reply'dan ham)."""
    with db() as c:
        r = c.execute("SELECT tg_chat, lang FROM tickets WHERE id=?", (tid,)).fetchone()
        u = c.execute("SELECT lang FROM tg_users WHERE chat=?", (r["tg_chat"],)).fetchone() if r and r["tg_chat"] else None
    if not r or not r["tg_chat"]:
        return False
    res = say(r["tg_chat"], "reply", (u["lang"] if u else r["lang"]) or "uz", id=tid, text=text)
    return bool(res.get("ok"))


EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,120}\.[A-Za-z]{2,24}$")
PHONE_RE = re.compile(r"^\+?[0-9][0-9 ()-]{6,18}[0-9]$")
STEPS = ("fio", "email", "phone")


# Hamkor tashkilotlar: deep-link https://t.me/Ovoza1_bot?start=tehnikum yoki botga «tehnikum» deb yozish → hamkor promokodi
PARTNERS = {"tehnikum": {"code": "TEHNIKUM", "name": "Tehnikum"}}
TXT_PARTNER = {"uz": "🎓 {name} bitiruvchilari biz uchun doim alohida hurmatda — Ovoza Premium 1 yil bepul!\n\nPromokod: {code}\nIlovada: Profil → Premium → «Kodni kiritish» → {code}. Barcha imkoniyatlar ochiladi.\n\nFikr va takliflaringizni shu botga yozing — har birini oʻqiymiz 🙏",
               "ru": "🎓 Выпускники {name} у нас всегда на особом счету — год Ovoza Premium бесплатно!\n\nПромокод: {code}\nВ приложении: Профиль → Premium → «Ввести код» → {code}. Откроются все возможности.\n\nОтзывы и предложения пишите в этот бот — мы читаем каждое 🙏",
               "en": "🎓 {name} graduates always hold a special place with us — one year of Ovoza Premium free!\n\nPromo code: {code}\nIn the app: Profile → Premium → “Enter code” → {code}. All features unlock.\n\nSend feedback and ideas to this bot — we read every one 🙏"}


def src_base(src):
    """11.14: manba ilova qoʻshimchasi bilan kelishi mumkin («tehnikum_reader») — hamkor/manba qismi."""
    return CT.parse_src(src)[0]


def optin_msg(chat, lang, u=None, first=None):
    """4 ilovaning yopiq test (opt-in) havolalari. Tasdiqlanmagan boʻlsa — havola tasdiqdan keyin ishlashi haqida ogohlantirish.
    Avtomatik tasdiqlanmaydi: Gmail'ni Play roʻyxatiga admin qoʻshadi (approve)."""
    u = u or tguser(chat)
    ok = bool(u and u["appr"]) or bool(u and u["email"] and CT.canon_email(u["email"]) in testers())
    first = first or CT.parse_src(u["src"] if u else "")[1]
    return send(chat, CT.optin_text(lang, ok, first), reply_markup=kb(lang))


def partner_code(chat, lang, key):
    p = PARTNERS[key]
    return send(chat, TXT_PARTNER[L(lang)].format(name=p["name"], code=p["code"]), reply_markup=kb(lang))


def admin_note(chat, text, **kw):
    """Foydalanuvchi haqidagi bildirishnoma adminlarga; admin unga «Reply» qilsa — javob shu foydalanuvchiga toʻgʻridan-toʻgʻri boradi."""
    for a in admins():
        r = call("sendMessage", chat_id=a, text=text + f"\n🆔 {chat}\n\n↩️ Foydalanuvchiga yozish uchun shu xabarga «Reply» qiling.", disable_web_page_preview=True, **kw)
        if r.get("ok"):
            with db() as c:
                c.execute("INSERT OR REPLACE INTO tg_umap VALUES(?,?,?)", (a, r["result"]["message_id"], chat))


def dm_user(chat, text, who="admin"):
    """Admin → foydalanuvchi toʻgʻridan-toʻgʻri xabari (murojaatsiz), jurnalga yoziladi."""
    u = tguser(chat)
    lg = L(u["lang"] if u else "uz")
    head = {"uz": "💬 Ovoza jamoasidan:", "ru": "💬 От команды Ovoza:", "en": "💬 From the Ovoza team:"}[lg]
    r = call("sendMessage", chat_id=chat, text=f"{head}\n\n{text}", disable_web_page_preview=True)
    with db() as c:
        c.execute("INSERT INTO tg_dm(chat,at,dir,who,text) VALUES(?,?,?,?,?)", (chat, int(time.time()), "out", who, text[:4000]))
    audit("telegram", f"admin → {chat}: xabar yuborildi" + ("" if r.get("ok") else f" (yetkazilmadi: {str(r.get('description', ''))[:120]})"))
    LAST["err"] = "" if r.get("ok") else str(r.get("description", ""))[:150]
    return bool(r.get("ok"))


def dm_media(chat, m, who="admin"):
    """Admin yuborgan rasm/ovoz/hujjat/video/stiker — foydalanuvchiga nusxa (copyMessage), jurnalga yoziladi."""
    r = call("copyMessage", chat_id=chat, from_chat_id=m["chat"]["id"], message_id=m["message_id"])
    kind = next((k for k in ("photo", "voice", "audio", "video", "video_note", "document", "sticker", "animation") if m.get(k)), "media")
    with db() as c:
        c.execute("INSERT INTO tg_dm(chat,at,dir,who,text) VALUES(?,?,?,?,?)", (chat, int(time.time()), "out", who, f"[{kind}] " + (m.get("caption") or "")[:3900]))
    audit("telegram", f"admin → {chat}: {kind} yuborildi" + ("" if r.get("ok") else f" (yetkazilmadi: {str(r.get('description', ''))[:120]})"))
    LAST["err"] = "" if r.get("ok") else str(r.get("description", ""))[:150]
    return bool(r.get("ok"))


def reply_target(rt):
    """Admin Reply qilgan bot xabaridan foydalanuvchini aniqlash: tg_umap → «🆔 123» / «chat 123» → @username."""
    txt = rt.get("text") or rt.get("caption") or ""
    mm = re.search(r"(?:🆔|\bchat|\bID)\s*:?\s*(-?\d{3,})", txt)
    if mm:
        return int(mm.group(1))
    for un in re.findall(r"@([A-Za-z0-9_]{4,32})", txt):
        if un.lower() in (OWNER_UNAME, "ovoza1_bot"):
            continue
        with db() as c:
            r = c.execute("SELECT chat FROM tg_users WHERE lower(uname)=? AND admin=0", (un.lower(),)).fetchone()
        if r:
            return r["chat"]
    return None


def call_photo(chat, photo, caption="", **params):
    """sendPhoto: photo — fayl baytlari (bytes) yoki avval yuklangan file_id (str). Javob dict."""
    tk = token()
    if not tk:
        return {"ok": False, "description": "token yoʻq"}
    if isinstance(photo, str):
        return call("sendPhoto", chat_id=chat, photo=photo, caption=caption[:1024], **params)
    try:
        import requests
        data = {"chat_id": str(chat), "caption": caption[:1024]}
        data.update({k: (json.dumps(v) if isinstance(v, (dict, list)) else str(v)) for k, v in params.items()})
        r = requests.post(f"{API}/bot{tk}/sendPhoto", data=data, files={"photo": ("cover.jpg", photo, "image/jpeg")}, timeout=60)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)[:200]}


PROMO = Path(__file__).parent / "static" / "promo"


def promo_covers():
    return sorted(p.name for p in PROMO.glob("*.jpg")) if PROMO.exists() else []


def tester_chats():
    """Botga bogʻlangan testerlar: tasdiqlanganlar yoki emaili Play roʻyxatidagilar (adminlarsiz)."""
    ts = testers()
    with db() as c:
        rows = c.execute("SELECT chat, lang, email, appr FROM tg_users WHERE admin=0 AND COALESCE(reg,'')!='del'").fetchall()
    return [r for r in rows if r["appr"] or CT.canon_email(r["email"]) in ts]


def announce(text, photo=None, target="testers", buttons=True, only=None):
    """Rasmli eʼlon. target: testers | all | me. Avval adminlarga (namuna), soʻng auditoriyaga. (n_ok, n_jami, file_id) qaytaradi."""
    if target == "all":
        with db() as c:
            rows = c.execute("SELECT chat, lang FROM tg_users WHERE admin=0 AND COALESCE(reg,'')!='del'").fetchall()
        chats = [r["chat"] for r in rows]
    elif target == "testers":
        chats = [r["chat"] for r in tester_chats()]
    else:
        chats = []
    if only is not None:
        chats = [c for c in chats if c in only]
    mk = {"inline_keyboard": [[{"text": "📲 Ovoza’ni ochish", "url": "https://play.google.com/store/apps/details?id=uz.ovoza"}],
                              [{"text": "💡 Taklif yuborish", "callback_data": "ask:idea"}, {"text": "⭐ Baho berish", "callback_data": "rate:menu"}]]} if buttons else None
    long = len(text) > 1024
    fid = None
    def one(ch):
        nonlocal fid
        kw = {"parse_mode": "HTML"}
        if mk and not (photo is not None and long):
            kw["reply_markup"] = mk
        if photo is not None:
            r = call_photo(ch, fid or photo, "" if long else text, **kw)
            if r.get("ok") and not fid:
                try:
                    fid = r["result"]["photo"][-1]["file_id"]
                except Exception:
                    pass
            if r.get("ok") and long:
                r = call("sendMessage", chat_id=ch, text=text[:4000], disable_web_page_preview=True, parse_mode="HTML", **({"reply_markup": mk} if mk else {}))
        else:
            r = call("sendMessage", chat_id=ch, text=text[:4000], disable_web_page_preview=True, **kw)
        return bool(r.get("ok"))
    adm = admins()
    for a in adm:
        one(a)
    n = 0
    for ch in chats:
        if ch in adm:
            continue
        if one(ch):
            n += 1
            with db() as c:
                c.execute("INSERT INTO tg_dm(chat,at,dir,who,text) VALUES(?,?,?,?,?)", (ch, int(time.time()), "out", "eʼlon", text[:4000]))
        time.sleep(0.06)
    return n, len([c for c in chats if c not in adm]), fid


def tguser(chat):
    with db() as c:
        return c.execute("SELECT * FROM tg_users WHERE chat=?", (chat,)).fetchone()


def set_u(chat, **kw):
    with db() as c:
        c.execute("UPDATE tg_users SET " + ", ".join(f"{k}=?" for k in kw) + " WHERE chat=?", (*kw.values(), chat))


def send(chat, text, **kw):
    return call("sendMessage", chat_id=chat, text=text, disable_web_page_preview=True, **kw)


def skipkb(lang, contact=False):
    rows = ([[{"text": TXT["reg_share"][L(lang)], "request_contact": True}]] if contact else []) + [[{"text": SKIP[L(lang)]}]]
    return {"keyboard": rows, "resize_keyboard": True, "one_time_keyboard": True}


def reg_start(chat, lang):
    set_u(chat, reg="fio")
    send(chat, TXT["reg_fio"][L(lang)] + "\n\n" + TXT["reg_note"][L(lang)], reply_markup={"remove_keyboard": True})


def has_account(email):
    """Shu email bilan ilovada hisob bormi.

    Avval aniq moslik, soʻng Gmail uchun kanonik solishtirish: botga
    «a.b@gmail.com» deb yozib, ilovaga «ab@gmail.com» boʻlib kirgan odamni
    «hisob yoʻq» deb koʻrsatmaslik uchun (30.12.2026).
    """
    if not email:
        return False
    try:
        with db() as c:
            if c.execute("SELECT 1 FROM accounts WHERE lower(email)=lower(?)", (email,)).fetchone():
                return True
            ce = CT.canon_email(email)
            if not ce.endswith("@gmail.com"):
                return False
            rows = c.execute("SELECT email FROM accounts WHERE lower(email) LIKE '%@gmail.com'"
                             " OR lower(email) LIKE '%@googlemail.com'").fetchall()
            return any(CT.canon_email(r["email"]) == ce for r in rows)
    except Exception:
        return False


def testers():
    """Play Console'dagi «Ovoza testers» roʻyxatiga qoʻshilgan Gmail'lar (panel/adminlar yangilaydi).

    Kanonik shaklda qaytaradi (CT.canon_email): Gmail nuqtalari va «+qoʻshimcha»
    eʼtiborga olinmaydi. Saqlangan roʻyxat oʻzgarmaydi — faqat solishtirish
    uchun. Bu bilan botga «a.b@gmail.com» deb yozib, ilovaga «ab@gmail.com»
    boʻlib kirgan tester ham sanaladi (30.12.2026).
    """
    return {CT.canon_email(e) for e in (tg_cfg().get("testers") or [])}


def add_testers(emails):
    cfg = tg_cfg(); cur = {e.lower() for e in (cfg.get("testers") or [])}
    cur |= {e.strip().lower() for e in emails if EMAIL_RE.match(e.strip())}
    cfg["testers"] = sorted(cur); set_tg_cfg(cfg)


def approve(chat, by="admin"):
    """Arizani tasdiqlash: tester Play roʻyxatida — unga bot orqali «tasdiqlandi, foydalanishingiz mumkin» xabari."""
    u = tguser(chat)
    if not u or not u["email"]:
        return False
    add_testers([u["email"]]); set_u(chat, appr=int(time.time()))
    r = send(chat, TXT["appr"][L(u["lang"])].format(email=u["email"]) + "\n\n" + CT.optin_text(u["lang"], True, CT.parse_src(u["src"])[1]), reply_markup=kb(u["lang"]))
    audit("telegram", f"ariza tasdiqlandi: {u['email']} (chat {chat}, {by})")
    return bool(r.get("ok"))


def reg_finish(chat, lang, user):
    set_u(chat, reg="done", regat=int(time.time()))
    u = tguser(chat); em = u["email"] or ""
    known = CT.canon_email(em) in testers()
    gm = TXT["reg_gm"][L(lang)].format(email=em) if em.lower().endswith("@gmail.com") and not known else ""
    send(chat, TXT["reg_done"][L(lang)].format(name=(u["fio"] or "").split()[1] if len((u["fio"] or "").split()) > 1 else (u["fio"] or ""), gm=gm), reply_markup=kb(lang))
    head = (f"📝 Roʻyxatdan oʻtdi: {u['fio'] or '—'}" + (f" (@{u['uname']})" if u["uname"] else "") + f"\n📧 {em or '⚠️ Gmail kiritilmagan'}" + (" · ilovada hisob bor ✅" if has_account(em) else " · ilovada hisob hali yoʻq")
            + f"\n📱 {u['phone'] or '—'} · til: {lang}" + (f" · manba: {u['src']}" if u["src"] else "")
            + (f"\n➕ Testerlar roʻyxatiga qoʻshing: {em} (Play Console → Yopiq test → Testerlar)" if gm else ""))
    if known:
        head += "\n✅ Bu Gmail testerlar roʻyxatida bor — avtomatik tasdiqlandi."
    admin_note(chat, head, **({} if known or not em else {"reply_markup": {"inline_keyboard": [[{"text": "✅ Play'ga qoʻshdim — tasdiqlash", "callback_data": f"appr:{chat}"}]]}}))
    if known:
        approve(chat, "avto")  # tasdiq xabarida 4 ilova havolasi bor
    elif em:
        optin_msg(chat, lang, u)  # 11.14: Gmail olindi — ilovalar oilasi havolalari (tasdiqdan keyin ishlaydi)
    if src_base(u["src"]) in PARTNERS:
        partner_code(chat, lang, src_base(u["src"]))


def reg_step(m, chat, lang, user, u, text):
    """Roʻyxatdan oʻtish bosqichi. True — xabar shu bosqichda qabul qilindi."""
    st = u["reg"]
    if st == "fio":
        if text == SKIP[L(lang)]:
            set_u(chat, reg="email"); send(chat, TXT["reg_email"][L(lang)], reply_markup={"remove_keyboard": True}); return True
        if 3 <= len(text) <= 80 and re.search(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳʻʼ']", text) and not re.search(r"[\d@/#<>:]", text) and len(text.split()) <= 5:
            set_u(chat, fio=text.strip(), reg="email")
            send(chat, TXT["reg_email"][L(lang)], reply_markup={"remove_keyboard": True}); return True
        return False  # ism emas (uzun matn, email, raqam) — oddiy murojaat sifatida qabul qilinadi
    if st == "email":
        if text == SKIP[L(lang)]:  # 10.1.6: Gmail majburiy — usiz testerlar roʻyxatiga qoʻshib boʻlmaydi
            send(chat, TXT["reg_email_need"][L(lang)], reply_markup={"remove_keyboard": True}); return True
        em = text.strip().strip(".,;<>").replace(" ", "")
        if EMAIL_RE.match(em):
            set_u(chat, email=em.lower(), reg="phone"); send(chat, TXT["reg_phone"][L(lang)], reply_markup=skipkb(lang, True)); return True
        if len(text) < 60:
            send(chat, TXT["reg_email_bad"][L(lang)]); return True
        return False
    if st == "phone":
        ct = m.get("contact")
        if ct and (not ct.get("user_id") or ct.get("user_id") == chat):
            set_u(chat, phone=str(ct.get("phone_number", ""))[:24]); reg_finish(chat, lang, user); return True
        if text == SKIP[L(lang)]:
            reg_finish(chat, lang, user); return True
        if PHONE_RE.match(text.strip()):
            set_u(chat, phone=text.strip()[:24]); reg_finish(chat, lang, user); return True
        if len(text) < 30:
            send(chat, TXT["reg_phone"][L(lang)], reply_markup=skipkb(lang, True)); return True
        return False
    return False


def features_msg(lang):
    f = FEAT[L(lang)]
    body = f"<b>✨ {html.escape(f['head'])}</b>\n<i>{html.escape(f['sub'])}</i>\n\n" + "\n\n".join(f"{i} <b>{html.escape(h)}</b>\n{html.escape(p)}" for i, h, p in f["items"])
    mk = {"inline_keyboard": [[{"text": TXT["feat_site"][L(lang)], "url": SITE + "/#imk"}], [{"text": "📖 FAQ", "callback_data": "faq:menu"}, {"text": "📲 Google Play", "url": PLAY_TEST}]]}
    return body, mk


def faq_menu(lang):
    q = FAQ[L(lang)]
    rows = [[{"text": f"{i + 1}. {it[0]}"[:60], "callback_data": f"faq:{i}"}] for i, it in enumerate(q["items"])]
    rows.append([{"text": TXT["feat_site"][L(lang)], "url": SITE + "/#savol"}])
    return f"<b>📖 {html.escape(q['head'])}</b>\n\n" + html.escape(TXT["faq_more"][L(lang)]), {"inline_keyboard": rows}


def faq_item(lang, i):
    it = FAQ[L(lang)]["items"][i]
    return f"<b>❓ {html.escape(it[0])}</b>\n\n{html.escape(it[1])}", {"inline_keyboard": [[{"text": TXT["back"][L(lang)], "callback_data": "faq:menu"}, {"text": TXT["ask"][L(lang)], "callback_data": "ask:q"}]]}


def profile_msg(u, lang):
    dash = TXT["nores"][L(lang)]
    t = TXT["prof"][L(lang)].format(fio=u["fio"] or dash, email=u["email"] or dash, phone=u["phone"] or dash, lang={"uz": "oʻzbekcha", "ru": "русский", "en": "English"}[L(lang)],
                                    n=u["n"] or 0, rate=("⭐" * u["rate"]) if u["rate"] else dash)
    return t, {"inline_keyboard": [[{"text": TXT["prof_edit"][L(lang)], "callback_data": "reg:edit"}, {"text": TXT["prof_del"][L(lang)], "callback_data": "reg:del"}], [{"text": "🌐 " + {"uz": "Til", "ru": "Язык", "en": "Language"}[L(lang)], "callback_data": "lang:menu"}]]}


def rate_kb():
    return {"inline_keyboard": [[{"text": "⭐" * i, "callback_data": f"rate:{i}"} for i in (1, 2, 3)], [{"text": "⭐" * i, "callback_data": f"rate:{i}"} for i in (4, 5)]]}


def who_of(u, user):
    nm = (u["fio"] if u and u["fio"] else ((user.get("first_name") or "") + (" " + user["last_name"] if user.get("last_name") else "")))
    return nm + (f" (@{user['username']})" if user.get("username") else "") + (f" · {u['email']}" if u and u["email"] else "")


def handle_tester(m, chat, lang, user):
    text = (m.get("text") or m.get("caption") or "").strip()
    u = tguser(chat)
    if text in KBMAP:
        text = KBMAP[text]
    cmd = text.split()[0].split("@")[0].lower() if text.startswith("/") else ""
    forced = None
    if not cmd and text.strip().lower() in PARTNERS:
        set_u(chat, src=text.strip().lower())
        return partner_code(chat, lang, text.strip().lower())
    if cmd == "/start":
        arg = text.split(" ", 1)[1].strip()[:24] if " " in text else ""
        arg = arg.lower()
        if arg and re.match(r"^[a-z0-9_-]+$", arg) and (src_base(arg) in PARTNERS or not (u and u["src"])):
            set_u(chat, src=arg)
        if not u or not u["n"]:
            admin_note(chat, f"👤 Yangi tester botga qoʻshildi: {user.get('first_name') or ''} {user.get('last_name') or ''}" + (f" (@{user['username']})" if user.get("username") else "") + f" · til: {lang}" + (f" · manba: {arg}" if arg else ""))
        if not u or (u["reg"] or "") not in ("done", "del"):
            say(chat, "start", lang, name=user.get("first_name") or "")
            return reg_start(chat, lang)
        say(chat, "start", lang, name=user.get("first_name") or "")
        if arg and u["email"]:
            optin_msg(chat, lang, first=CT.parse_src(arg)[1])  # 11.14: manba bilan qayta kirdi — ilovalar havolalari
        if src_base(arg) in PARTNERS:
            partner_code(chat, lang, src_base(arg))
        return
    if not cmd and u and u["reg"] in STEPS and (text or m.get("contact")) and not m.get("photo"):
        if reg_step(m, chat, lang, user, u, text):
            return
    if cmd:
        if u and u["reg"] in STEPS:  # menyu/buyruq bosildi — roʻyxatdan oʻtish keyinga qoldiriladi
            set_u(chat, reg="later")
        if u and u["cat"] == "fb" and cmd != "/rate":
            set_u(chat, cat=None)
    if not cmd and text == SKIP[L(lang)]:
        set_u(chat, cat=None)
        return send(chat, TXT["rate_done"][L(lang)], reply_markup=kb(lang))
    if cmd == "/install":
        say(chat, "install", lang)
        return optin_msg(chat, lang, u) if u and u["email"] else None
    if cmd in ("/apps", "/ilovalar"):
        return optin_msg(chat, lang, u)
    if cmd == "/lang":
        return call("sendMessage", chat_id=chat, text=TXT["lang"][L(lang)], reply_markup=LANGKB)
    if cmd in ("/help",):
        return say(chat, "help", lang)
    if cmd in ("/features", "/imk"):
        t, mk = features_msg(lang); return send(chat, t, parse_mode="HTML", reply_markup=mk)
    if cmd == "/faq":
        t, mk = faq_menu(lang); return send(chat, t, parse_mode="HTML", reply_markup=mk)
    if cmd in ("/profile", "/me"):
        if not u or not (u["fio"] or u["email"]):
            return reg_start(chat, lang)
        t, mk = profile_msg(tguser(chat), lang); return send(chat, t, reply_markup=mk)
    if cmd == "/register":
        return reg_start(chat, lang)
    if cmd == "/rate":
        return send(chat, TXT["rate_ask"][L(lang)], reply_markup=rate_kb())
    if cmd in ("/bug", "/idea", "/q"):
        cat = cmd[1:]
        with db() as c:
            c.execute("UPDATE tg_users SET cat=? WHERE chat=?", (cat, chat))
        rest = text[len(cmd):].strip()
        if not rest:
            return say(chat, "cat", lang, cat=CATN[cat][L(lang)])
        text = rest; forced = cat
    if cmd == "/code":
        if u and src_base(u["src"]) in PARTNERS:
            return partner_code(chat, lang, src_base(u["src"]))
        code = (get_cfg().get("tester_code") or "").strip()
        return say(chat, "code", lang, code=code) if code else say(chat, "nocode", lang)
    if cmd == "/my":
        with db() as c:
            ts = c.execute("SELECT id, cat, status, substr(text,1,60) t FROM tickets WHERE tg_chat=? ORDER BY id DESC LIMIT 10", (chat,)).fetchall()
        if not ts:
            return say(chat, "none", lang)
        return call("sendMessage", chat_id=chat, text="\n".join(f"#{t['id']} · {STATN.get(t['status'], t['status'])} · {t['t']}" for t in ts))
    photo = ""
    if m.get("photo"):
        photo = save_photo(m["photo"][-1]["file_id"])
    elif m.get("document") and str(m["document"].get("mime_type", "")).startswith("image/"):
        photo = save_photo(m["document"]["file_id"])
    mkind = next((k for k in ("voice", "audio", "video", "video_note", "document", "sticker", "animation") if m.get(k)), "") if not photo else ""
    if not text and not photo and not mkind:
        return say(chat, "help", lang)
    if limited("tg:" + str(chat), 20, 3600):
        return say(chat, "rate", lang)
    u = tguser(chat)
    body = text + (f"\n[rasm: {photo}]" if photo else "") + (f"\n[{mkind}]" if mkind else "")
    t = int(time.time()); forced = forced or (u["cat"] if u and u["cat"] else None); cat = forced or "other"
    if cat == "fb":
        body = ("⭐" * (u["rate"] or 0) + " " if u and u["rate"] else "") + body
    who = who_of(u, user)
    with db() as c:
        cur = c.execute("SELECT id FROM tickets WHERE tg_chat=? AND status<>'closed' AND COALESCE(updated,at)>? ORDER BY id DESC LIMIT 1", (chat, t - 3 * 86400)).fetchone()
        if cur and not forced:
            tid = cur["id"]
            c.execute("INSERT INTO replies VALUES(?,?,?,?)", (tid, t, "tester", body[:5000]))
            c.execute("UPDATE tickets SET status='open', updated=? WHERE id=?", (t, tid))
            new = False
        else:
            tid = c.execute("INSERT INTO tickets(dev,email,cat,text,ver,lang,ch,diag,at,tg_chat,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                            (dev_of(chat), (u["email"] if u and u["email"] else ""), cat if cat in CATS else "other", f"[Telegram: {who}]\n{body}"[:5000], "", L(lang), "tg", "", t, chat, t)).lastrowid
            new = True
        c.execute("UPDATE tg_users SET n=n+1, cat=NULL WHERE chat=?", (chat,))
    if cat == "fb":
        send(chat, TXT["rate_done"][L(lang)], reply_markup=kb(lang))
    else:
        say(chat, "got" if new else "more", lang, id=tid, cat=CATN.get(cat, CATN["other"])[L(lang)])
    if u and (u["reg"] or "") not in ("done", "del", *STEPS) and not limited("tgreg:" + str(chat), 1, 86400):
        send(chat, TXT["reg_remind"][L(lang)], reply_markup={"inline_keyboard": [[{"text": TXT["reg_btn"][L(lang)], "callback_data": "reg:edit"}]]})
    gm = re.findall(r"[A-Za-z0-9._%+-]+@gmail\.com", body)
    head = f"{'🆕' if new else '➕'} #{tid} · {CATS.get(cat, 'Boshqa')} · {who}" + (f"\n📧 Testerlar roʻyxatiga qoʻshish: {', '.join(gm)}" if gm else "")
    notify_admins(tid, head, body, photo)
    if mkind or photo:  # asl rasm/ovoz/video adminga nusxa; unga Reply ham shu murojaatga javob boʻladi
        for a in admins():
            r = call("copyMessage", chat_id=a, from_chat_id=chat, message_id=m["message_id"])
            mid = (r.get("result") or {}).get("message_id") if isinstance(r.get("result"), dict) else None
            if mid:
                with db() as c:
                    c.execute("INSERT OR REPLACE INTO tg_map VALUES(?,?,?)", (a, mid, tid))


def on_callback(cq):
    data = str(cq.get("data") or ""); chat = (cq.get("from") or {}).get("id")
    msg = cq.get("message") or {}; mid = msg.get("message_id")
    call("answerCallbackQuery", callback_query_id=cq.get("id"))
    if not chat:
        return
    u = tguser(chat)
    if not u:
        return
    lang = u["lang"] or "uz"
    if data.startswith("appr:") and u["admin"] and data[5:].lstrip("-").isdigit():
        ok = approve(int(data[5:]), "admin")
        if mid:
            call("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup={"inline_keyboard": [[{"text": "✅ Tasdiqlandi" if ok else "⚠️ Yetkazilmadi", "callback_data": "noop"}]]})
        return
    if data == "noop":
        return
    if data == "mosgo" or data.startswith("mos:"):  # 23.10.2026: koʻr-koʻrona ovoz bahosi
        from . import mos, tgbot as _T
        return mos.send_clip(_T, chat) if data == "mosgo" else mos.on_cb(_T, cq, data, chat, mid)
    if data == "lang:menu":
        return call("sendMessage", chat_id=chat, text=TXT["lang"][L(lang)], reply_markup=LANGKB)
    if data.startswith("lang:") and data[5:] in ("uz", "ru", "en"):
        set_u(chat, lang=data[5:])
        return say(chat, "lang_set", data[5:])
    if data.startswith("faq:"):
        k = data[4:]
        if k == "menu":
            t, mk = faq_menu(lang)
        elif k.isdigit() and int(k) < len(FAQ[L(lang)]["items"]):
            t, mk = faq_item(lang, int(k))
        else:
            return
        r = call("editMessageText", chat_id=chat, message_id=mid, text=t, parse_mode="HTML", reply_markup=mk, disable_web_page_preview=True) if mid else {"ok": False}
        if not r.get("ok"):
            send(chat, t, parse_mode="HTML", reply_markup=mk)
        return
    if data.startswith("ask:") and data[4:] in CATN:
        set_u(chat, cat=data[4:]); return say(chat, "cat", lang, cat=CATN[data[4:]][L(lang)])
    if data == "rate:menu":
        return send(chat, TXT["rate_ask"][L(lang)], reply_markup=rate_kb())
    if data.startswith("rate:") and data[5:] in ("1", "2", "3", "4", "5"):
        n = int(data[5:]); set_u(chat, rate=n, cat="fb")
        if mid:
            call("editMessageText", chat_id=chat, message_id=mid, text=TXT["rate_ask"][L(lang)] + " " + "⭐" * n)
        send(chat, TXT["rate_got"][L(lang)].format(stars="⭐" * n), reply_markup={"keyboard": [[{"text": SKIP[L(lang)]}]], "resize_keyboard": True, "one_time_keyboard": True})
        admin_note(chat, f"⭐ Baho: {'⭐' * n} ({n}/5) · {who_of(u, cq.get('from') or {})}")
        return
    if data == "reg:edit":
        return reg_start(chat, lang)
    if data == "reg:del":
        set_u(chat, fio=None, email=None, phone=None, reg="del")
        audit("telegram", f"tester {chat}: shaxsiy maʼlumotlarini oʻchirdi")
        return send(chat, TXT["prof_deleted"][L(lang)], reply_markup=kb(lang))


def templates():
    with db() as c:
        return [dict(r) for r in c.execute("SELECT * FROM tg_tpl ORDER BY pos, k")]


def cur_ver():
    try:
        with db() as c:
            r = c.execute("SELECT ver FROM releases ORDER BY at DESC LIMIT 1").fetchone()
        return (r[0] if r else "") or "10.1.5"
    except Exception:
        return "10.1.5"


def tpl_user(k, chat):
    """Shablon — murojaatsiz foydalanuvchiga (Reply bildirishnomaga): uning tilida, {name} toʻldiriladi."""
    with db() as c:
        t = c.execute("SELECT * FROM tg_tpl WHERE k=?", (k,)).fetchone()
        u = c.execute("SELECT * FROM tg_users WHERE chat=?", (chat,)).fetchone()
    if not t:
        return ""
    lg = L(u["lang"] if u else "uz"); body = (t[lg] if lg in t.keys() and t[lg] else t["uz"]) or ""
    nm = ((u["fio"] or "").split() + [""])[1 if u and len((u["fio"] or "").split()) > 1 else 0] if u and u["fio"] else ((u["name"] or "").split(" ")[0] if u else "")
    return body.replace("{name}", nm or "").replace("{id}", "").replace("{ver}", "")


def tpl_text(k, tid, count=True):
    """Shablon matni murojaat egasining tilida, {name}/{id}/{ver} toʻldirilgan."""
    with db() as c:
        t = c.execute("SELECT * FROM tg_tpl WHERE k=?", (k,)).fetchone()
        tk = c.execute("SELECT tg_chat, lang FROM tickets WHERE id=?", (tid,)).fetchone()
        u = c.execute("SELECT * FROM tg_users WHERE chat=?", (tk["tg_chat"],)).fetchone() if tk and tk["tg_chat"] else None
    if not t or not tk:
        return ""
    lg = L((u["lang"] if u else None) or tk["lang"])
    nm = ""
    if u:
        p = (u["fio"] or "").split()
        nm = (p[1] if len(p) > 1 else (p[0] if p else "")) or (u["name"] or "").split(" ")[0]
    txt = t[lg] or t["uz"]
    if count:
        with db() as c:
            c.execute("UPDATE tg_tpl SET used=used+1 WHERE k=?", (k,))
    return txt.replace("{name}", nm or {"uz": "hurmatli tester", "ru": "уважаемый тестировщик", "en": "dear tester"}[lg]).replace("{id}", str(tid)).replace("{ver}", cur_ver()).replace(", !", "!")


def handle_admin(m, chat):
    text = (m.get("text") or "").strip()
    rt = m.get("reply_to_message")
    if rt:
        with db() as c:
            r = c.execute("SELECT tid FROM tg_map WHERE admin_chat=? AND msg_id=?", (chat, rt["message_id"])).fetchone()
        media = not text and any(m.get(k) for k in ("photo", "voice", "audio", "video", "video_note", "document", "sticker", "animation"))
        if r and media:  # murojaatga rasm/ovozli javob
            with db() as c:
                tc = c.execute("SELECT tg_chat FROM tickets WHERE id=?", (r["tid"],)).fetchone()
            if tc and tc["tg_chat"]:
                ok = dm_media(tc["tg_chat"], m, "admin (Telegram)")
                return call("sendMessage", chat_id=chat, text=("✅ Yuborildi" if ok else "⚠️ Yetkazilmadi: " + LAST["err"]) + f" (#{r['tid']})", reply_to_message_id=m["message_id"])
        if not r and (text or media):
            with db() as c:
                um = c.execute("SELECT chat FROM tg_umap WHERE admin_chat=? AND msg_id=?", (chat, rt["message_id"])).fetchone()
            target = um["chat"] if um else reply_target(rt)
            if target and not (text.startswith("/") and not text.startswith("/t ")):
                if text.startswith("/t "):
                    k = text.split(None, 1)[1].strip().lower(); text = tpl_user(k, target) if k else ""
                    if not text:
                        return call("sendMessage", chat_id=chat, text="Bunday shablon yoʻq. Roʻyxat: /t", reply_to_message_id=m["message_id"])
                ok = dm_user(target, text, "admin (Telegram)") if text else dm_media(target, m, "admin (Telegram)")
                why = "" if ok else ": " + (LAST["err"] or "nomaʼlum sabab")
                return call("sendMessage", chat_id=chat, text=("✅ Foydalanuvchiga yuborildi" if ok else "⚠️ Yetkazilmadi" + why) + f" (ID {target})", reply_to_message_id=m["message_id"])
            if not target:
                return call("sendMessage", chat_id=chat, reply_to_message_id=m["message_id"],
                            text="⚠️ Bu xabar hech bir foydalanuvchiga bogʻlanmagan (masalan, eʼlon namunasi). Foydalanuvchiga yozish: /msg @username matn  yoki  /msg 123456789 matn")
        if r and text:
            tid = r["tid"]
            if text.startswith("/t ") or text.startswith("/t@"):
                k = text.split(None, 1)[1].strip().lower() if len(text.split(None, 1)) > 1 else ""
                text = tpl_text(k, tid)
                if not text:
                    return call("sendMessage", chat_id=chat, text="Bunday shablon yoʻq. Roʻyxat: /t", reply_to_message_id=m["message_id"])
            with db() as c:
                c.execute("INSERT INTO replies VALUES(?,?,?,?)", (tid, int(time.time()), "admin (Telegram)", text[:5000]))
                c.execute("UPDATE tickets SET status='answered', seen=0, updated=? WHERE id=?", (int(time.time()), tid))
            ok = deliver_reply(tid, text, "tg")
            audit("telegram-admin", f"murojaat #{tid}: javob (Telegram)")
            return call("sendMessage", chat_id=chat, text=("✅ Javob yuborildi" if ok else "⚠️ Saqlandi, lekin testerga yetkazilmadi") + f" (#{tid})", reply_to_message_id=m["message_id"])
    if text.startswith("/msg"):
        parts = text.split(None, 2)
        if len(parts) < 3:
            return call("sendMessage", chat_id=chat, text="Foydalanish: /msg @username matn  yoki  /msg 123456789 matn")
        tgt = parts[1].lstrip("@").lower()
        with db() as c:
            r = c.execute("SELECT chat FROM tg_users WHERE lower(uname)=? OR CAST(chat AS TEXT)=? OR lower(email)=?", (tgt, tgt, tgt)).fetchone()
        if not r:
            return call("sendMessage", chat_id=chat, text="Bunday foydalanuvchi botda topilmadi.")
        ok = dm_user(r["chat"], parts[2], "admin /msg")
        return call("sendMessage", chat_id=chat, text="✅ Yuborildi" if ok else "⚠️ Yetkazilmadi")
    if text.startswith("/ok"):
        arg = text[3:].strip().lower()
        with db() as c:
            rows = c.execute("SELECT chat FROM tg_users WHERE lower(email)=? OR CAST(chat AS TEXT)=?", (arg, arg)).fetchall() if arg else \
                   c.execute("SELECT chat FROM tg_users WHERE admin=0 AND reg='done' AND email IS NOT NULL AND appr IS NULL").fetchall()
        if not rows:
            return call("sendMessage", chat_id=chat, text="Tasdiqlanadigan ariza topilmadi. Foydalanish: /ok email@gmail.com (yoki /ok — barcha kutayotganlar)")
        n = sum(1 for r in rows if approve(r[0], "admin /ok"))
        return call("sendMessage", chat_id=chat, text=f"✅ Tasdiqlandi va xabar yuborildi: {n}/{len(rows)}")
    if text.split("@")[0].strip() == "/t":
        return call("sendMessage", chat_id=chat, text="Javob shablonlari — bildirishnomaga Reply qilib «/t kalit» yozing:\n" + "\n".join(f"/t {t['k']} — {t['title']}" for t in templates()))
    if text.startswith("/open"):
        with db() as c:
            ts = c.execute("SELECT id, cat, substr(text,1,70) t FROM tickets WHERE status='open' ORDER BY id DESC LIMIT 15").fetchall()
        return call("sendMessage", chat_id=chat, text="Ochiq murojaatlar:\n" + ("\n".join(f"#{t['id']} · {CATS.get(t['cat'], t['cat'])} · {t['t']}" for t in ts) or "yoʻq"))
    if text.startswith("/diag"):
        w = call("getWebhookInfo").get("result", {})
        f = "\n".join(f"{time.strftime('%d.%m %H:%M', time.localtime(a))} {mt} → {ch}: {d[:90]}" for a, mt, ch, d in FAILS[-10:]) or "yoʻq"
        return call("sendMessage", chat_id=chat, text=f"🩺 Bot holati\nPolling: {'ishlayapti' if _POLL.get('run') else 'toʻxtagan'}, oxirgi: {time.strftime('%H:%M:%S', time.localtime(_POLL.get('at') or 0))}, qabul qilingan: {_POLL.get('ok', 0)}, xato: {_POLL.get('err') or 'yoʻq'}\n"
                    f"Webhook: {w.get('url') or 'yoʻq (polling)'} · navbat: {w.get('pending_update_count', 0)}\nKundalik eslatma: {daily_cfg().get('last') or '—'} · {'yoqilgan' if daily_cfg().get('on') else 'oʻchiq'}\n\nOxirgi yetkazilmaganlar:\n{f}")
    if text.startswith("/stats"):
        t = int(time.time())
        with db() as c:
            q = lambda s, *a: c.execute(s, a).fetchone()[0]
            msg = (f"Testerlar (bot): {q('SELECT COUNT(*) FROM tg_users WHERE admin=0')} · roʻyxatdan oʻtgan: {q('SELECT COUNT(*) FROM tg_users WHERE admin=0 AND reg=?', 'done')}"
                   f" · oʻrtacha baho: {q('SELECT ROUND(AVG(rate),1) FROM tg_users WHERE rate>0') or '—'}\n"
                   f"Murojaatlar 7 kunda: {q('SELECT COUNT(*) FROM tickets WHERE at>?', t - 7 * 86400)} · ochiq: {q('SELECT COUNT(*) FROM tickets WHERE status=?', 'open')}\n"
                   f"Play qurilmalari bugun: {q('SELECT COUNT(*) FROM pings WHERE ch=? AND last>?', 'play', t - 86400)}")
        return call("sendMessage", chat_id=chat, text=msg)
    return call("sendMessage", chat_id=chat, text="Admin rejimi. Murojaatga javob — bildirishnomaga Reply qiling (yoki Reply + «/t kalit» — tayyor shablon). Buyruqlar: /msg, /ok, /t, /open, /stats, /diag.")


@app.post("/api/tg/{secret}")
async def tg_webhook(secret: str, req: Request):
    cfg = tg_cfg(); sec = cfg.get("secret", "")
    hdr = req.headers.get("x-telegram-bot-api-secret-token", "")
    if not sec or not hmac.compare_digest(secret, sec) or not hmac.compare_digest(hdr, sec):
        raise HTTPException(404)
    upd = await req.json()
    return process_update(upd)


def process_update(upd):
    """Bitta Telegram yangilanishini qayta ishlash (webhook ham, long polling ham shu yerga keladi)."""
    cfg = tg_cfg()
    cq = upd.get("callback_query")
    if cq:
        try:
            on_callback(cq)
        except Exception as e:
            audit("telegram", "xato (callback): " + str(e)[:200])
        return {"ok": True}
    m = upd.get("message") or upd.get("edited_message")
    if not m or (m.get("chat") or {}).get("type") != "private":
        return {"ok": True}
    chat = m["chat"]["id"]; user = m.get("from") or {}
    lang = (user.get("language_code") or "uz")[:2]
    t = int(time.time())
    with db() as c:
        c.execute("INSERT INTO tg_users(chat,name,uname,lang,first,last) VALUES(?,?,?,?,?,?) ON CONFLICT(chat) DO UPDATE SET name=excluded.name, uname=excluded.uname, last=excluded.last",
                  (chat, ((user.get("first_name") or "") + " " + (user.get("last_name") or "")).strip()[:80], (user.get("username") or "")[:40], L(lang), t, t))
        isadm = c.execute("SELECT admin, lang FROM tg_users WHERE chat=?", (chat,)).fetchone()
    lang = isadm["lang"] or L(lang)
    text = (m.get("text") or "").strip()
    own = cfg.get("owner_id")
    if (own and int(own) == int(chat)) or (not own and (user.get("username") or "").lower() == OWNER_UNAME):
        if not own:
            cfg["owner_id"] = int(chat); set_tg_cfg(cfg); audit("telegram", f"bosh administrator chat ID bogʻlandi: @{OWNER_UNAME} → {chat}")
        if not isadm["admin"]:
            with db() as c:
                c.execute("UPDATE tg_users SET admin=1 WHERE chat=?", (chat,))
            call("sendMessage", chat_id=chat, text=f"👑 Siz Ovoza botining bosh administratorisiz (@{OWNER_UNAME}, ID {chat}).\nBarcha murojaatlar, roʻyxatdan oʻtishlar, baholar va yangi testerlar haqidagi xabarlar shu chatga keladi.\nJavob — bildirishnomaga Reply (yoki Reply + «/t kalit»). Buyruqlar: /msg, /ok, /t, /open, /stats.")
            return {"ok": True}
        isadm = {"admin": 1, "lang": isadm["lang"]}
    pair = cfg.get("pair") or {}
    if text.startswith("/admin ") and pair.get("code") and time.time() < pair.get("exp", 0) and hmac.compare_digest(text.split(" ", 1)[1].strip(), pair["code"]):
        with db() as c:
            c.execute("UPDATE tg_users SET admin=1 WHERE chat=?", (chat,))
        cfg["pair"] = {}; set_tg_cfg(cfg); audit("telegram", f"admin chat ulandi: {chat}")
        call("sendMessage", chat_id=chat, text="✅ Siz Ovoza administratori sifatida ulandingiz. Yangi murojaatlar shu yerga keladi; javob uchun Reply qiling.")
        return {"ok": True}
    try:  # 23.10.2026: koʻngilli diktorlar (yozuv qabul qilish va avtomatik tekshirish)
        from . import diktor, tgbot as _T
        if diktor.handle(_T, m, chat, bool(isadm["admin"])):
            return {"ok": True}
        from . import mos
        if mos.handle(_T, m, chat, bool(isadm["admin"])):
            return {"ok": True}
        if isadm["admin"] and (m.get("text") or "").strip() == "/nudge":
            from . import nudge as _N
            rows = _N.pending()
            d = _N.cfg()
            head = "⏰ Kechki eslatma (faqat Reader/English/Diary) — %s, soat %s:%02d\nXabar ketadi: <b>%s</b> kishiga\n\n" % (
                "YOQILGAN" if d.get("on") else "oʻchiq", d.get("hour", 20), int(d.get("min", 0)), len(rows))
            body = "\n".join("• %s — %s" % (
                r["email"] or r["chat"],
                "ochmagan: " + ", ".join(r["miss"]) if r["miss"] else "hech birini oʻrnatmagan") for r in rows[:30])
            call("sendMessage", chat_id=chat, text=head + body, parse_mode="HTML")
            return
        if isadm["admin"] and (m.get("text") or "").strip() == "/vitals":
            from . import vitals
            call("sendMessage", chat_id=chat, text=vitals.report(), disable_web_page_preview=True)
            return {"ok": True}
    except Exception as e:
        audit("telegram", "xato (diktor): " + str(e)[:200])
    try:
        if isadm["admin"]:
            handle_admin(m, chat)
        else:
            handle_tester(m, chat, lang, user)
    except Exception as e:
        audit("telegram", "xato: " + str(e)[:200])
    return {"ok": True}



# ---------------- long polling ----------------
# 10.1.6: Telegram serverlari ovoza.cloud ga webhook bilan ulana olmayapti («Connection timed out» — hosting tarmogʻi kiruvchi
# ulanishni toʻsadi), chiquvchi ulanish esa ishlaydi. Shuning uchun bot getUpdates (long polling) orqali ishlaydi: webhook oʻchiriladi,
# fon oqimi har 50 s gacha kutib yangilanishlarni oladi. Bir nechta jarayon boʻlsa ham faqat bittasi ishlaydi (fayl qulfi).
import os as _os
import threading as _th

_POLL = {"run": False, "ok": 0, "err": "", "at": 0}


# ---------------- kundalik eslatma (testerlarga, Toshkent vaqti) ----------------
def _tz_now():
    try:
        from zoneinfo import ZoneInfo
        import datetime as _dt
        return _dt.datetime.now(ZoneInfo("Asia/Tashkent"))
    except Exception:
        import datetime as _dt
        return _dt.datetime.utcnow() + _dt.timedelta(hours=5)


def daily_cfg():
    return tg_cfg().get("daily") or {}


def daily_set(**kw):
    cfg = tg_cfg(); d = cfg.get("daily") or {}; d.update(kw); cfg["daily"] = d; set_tg_cfg(cfg); return d


def daily_day(d, today):
    import datetime as _dt
    try:
        st = _dt.date.fromisoformat(d.get("start", ""))
    except Exception:
        return 0
    return (today - st).days + 1


def daily_tick(now=None):
    """Har kuni belgilangan soatda (standart 10:00) testerlarga muqovali eslatma; 14 kun. Yuborilsa kun raqamini qaytaradi."""
    d = daily_cfg()
    if not d.get("on"):
        return 0
    now = now or _tz_now(); today = now.date()
    n = daily_day(d, today); days = int(d.get("days", 14))
    if n < 1 or n > days or d.get("last") == today.isoformat():
        return 0
    h, m = int(d.get("hour", 10)), int(d.get("min", 0))
    if (now.hour, now.minute) < (h, m) or now.hour >= 21:  # server qayta ishga tushsa ham shu kuni 21:00 gacha yetkaziladi
        return 0
    daily_set(last=today.isoformat())  # avval belgilaymiz — ikki marta ketmasin
    text = (d.get("head", "📅 <b>Sinovning {n}-kuni · {days} kundan</b>").format(n=n, days=days) + "\n\n" + d.get("text", "")).strip()
    img = None
    if d.get("cover") and d["cover"] in promo_covers():
        img = (PROMO / d["cover"]).read_bytes()
    sent, tot, _ = announce(text, img, "testers", True)
    audit("telegram", f"kundalik eslatma {n}/{days}-kun: {sent}/{tot} testerga")
    if n >= days:
        daily_set(on=0)
    return n


def _daily_loop():
    while True:
        try:
            daily_tick()
        except Exception as e:
            audit("telegram", "kundalik eslatma xatosi: " + str(e)[:200])
        try:  # 10.2.1: haftalik Android Vitals hisoboti (dushanba 09:00)
            from . import vitals, tgbot as _T
            vitals.tick(_T)
        except Exception as e:
            audit("vitals", "xato: " + str(e)[:200])
        try:  # 11.14.1: bugun ilovani ochmagan testerlarga kechki eslatma (20:00)
            from . import nudge, tgbot as _T2
            nudge.tick(_T2)
        except Exception as e:
            audit("telegram", "eslatma (ochmaganlar) xatosi: " + str(e)[:200])
        time.sleep(60)


def _poll_loop():
    import fcntl, requests
    lockf = open(DATA / "tg.poll.lock", "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return  # boshqa jarayon allaqachon soʻrayapti
    _POLL["run"] = True
    _th.Thread(target=_daily_loop, name="tg-daily", daemon=True).start()  # faqat qulfni olgan bitta jarayonda
    off = None; cleared = False
    while True:
        tk = token()
        if not tk:
            time.sleep(30); continue
        try:
            if not cleared:
                requests.post(f"{API}/bot{tk}/deleteWebhook", json={"drop_pending_updates": False}, timeout=20)
                cfg = tg_cfg(); cfg["wh"] = "polling"; set_tg_cfg(cfg); cleared = True
            r = requests.post(f"{API}/bot{tk}/getUpdates", json={"timeout": 50, "offset": off, "allowed_updates": ["message", "edited_message", "callback_query"]}, timeout=65).json()
            if not r.get("ok"):
                _POLL["err"] = str(r.get("description", ""))[:200]
                if "webhook" in _POLL["err"].lower():
                    cleared = False
                time.sleep(5); continue
            for u in r.get("result", []):
                off = u["update_id"] + 1
                try:
                    process_update(u); _POLL["ok"] += 1
                except Exception as e:
                    audit("telegram", "xato (polling): " + str(e)[:200])
            _POLL["at"] = int(time.time()); _POLL["err"] = ""
        except Exception as e:
            _POLL["err"] = str(e)[:200]; time.sleep(5)


@app.on_event("startup")
def _tg_poll_start():
    if _os.environ.get("OVOZA_TG_POLL", "1") != "0":
        _th.Thread(target=_poll_loop, name="tg-poll", daemon=True).start()


# ---------------- panel ----------------
def public_base(req):
    import os
    b = os.environ.get("OVOZA_BASE_URL", "")
    if b:
        return b.rstrip("/")
    u = str(req.base_url).rstrip("/")
    return "https://ovoza.cloud/ovoza" if u.startswith("http://127.") or u.startswith("http://localhost") else u


@app.get("/telegram", response_class=HTMLResponse)
def tg_page(req: Request):
    u = admin(req); cfg = tg_cfg()
    with db() as c:
        users = [dict(r) for r in c.execute("SELECT chat, name, uname, lang, first, last, n, admin, fio, email, phone, reg, rate, src, appr FROM tg_users ORDER BY last DESC LIMIT 300")]
        emails = {r[0].lower() for r in c.execute("SELECT email FROM accounts") if r[0]}
        cats = [dict(r) for r in c.execute("SELECT cat, COUNT(*) n FROM tickets WHERE ch='tg' GROUP BY cat")]
        week = c.execute("SELECT COUNT(*) FROM tickets WHERE ch='tg' AND at>?", (int(time.time()) - 7 * 86400,)).fetchone()[0]
    info = cfg.get("bot") or {}
    pair = cfg.get("pair") or {}
    return page(req, "telegram.html", active="telegram", owner=cfg.get("owner_id"), owner_uname=OWNER_UNAME, has_token=bool(token()), bot=info, users=users, cats=cats, week=week,
                pair=pair if pair.get("exp", 0) > time.time() else {}, cfgcode=get_cfg().get("tester_code", ""), catn=CATS, wh=cfg.get("wh", ""), prof=cfg.get("profile", ""),
                tpls=templates(), emails=emails, covers=promo_covers(), daily=daily_cfg(), daily_n=daily_day(daily_cfg(), _tz_now().date()), ntest=len(tester_chats()), bot_url=BOT, msg=req.session.pop("tgmsg", ""),
                nreg=sum(1 for x in users if not x["admin"] and x["reg"] == "done"), avg=round(sum(x["rate"] for x in users if x["rate"]) / max(1, sum(1 for x in users if x["rate"])), 1))


@app.post("/telegram/token")
def tg_set_token(req: Request, tok: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403, "Faqat bosh administrator")
    tok = tok.strip()
    if not re.match(r"^\d{5,15}:[A-Za-z0-9_-]{30,60}$", tok):
        req.session["tgmsg"] = "Token formati notoʻgʻri"; return RedirectResponse(req.url_for("tg_page"), 303)
    TOKF.write_text(tok); TOKF.chmod(0o600)
    me = call("getMe")
    if not me.get("ok"):
        TOKF.unlink(missing_ok=True); audit(u, "telegram: token rad etildi")
        return RedirectResponse(req.url_for("tg_page"), 303)
    cfg = tg_cfg(); cfg["secret"] = secrets.token_urlsafe(24); cfg["bot"] = {"username": me["result"].get("username"), "name": me["result"].get("first_name")}
    url = public_base(req) + "/api/tg/" + cfg["secret"]
    if _os.environ.get("OVOZA_TG_POLL", "1") != "0":
        cfg["wh"] = "polling"  # webhook oʻrniga long polling (fon oqimi)
    else:
        wh = call("setWebhook", url=url, secret_token=cfg["secret"], allowed_updates=["message", "edited_message", "callback_query"], drop_pending_updates=False)
        cfg["wh"] = "ok" if wh.get("ok") else ("xato: " + str(wh.get("description", ""))[:120])
    set_tg_cfg(cfg)
    okn, alln = setup_profile(); cfg["profile"] = f"{okn}/{alln}"; set_tg_cfg(cfg)
    audit(u, f"telegram bot ulandi: @{cfg['bot'].get('username')} · webhook {cfg['wh']}")
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.post("/telegram/profile")
def tg_profile(req: Request, token: str = Form("")):
    """Bot nomi, tavsifi va buyruqlarini qayta oʻrnatish."""
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    okn, alln = setup_profile(); cfg = tg_cfg(); cfg["profile"] = f"{okn}/{alln}"; set_tg_cfg(cfg)
    audit(u, f"telegram: bot profili yangilandi ({okn}/{alln})")
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.post("/telegram/pair")
def tg_pair(req: Request, token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    cfg = tg_cfg(); cfg["pair"] = {"code": secrets.token_hex(4).upper(), "exp": time.time() + 600}; set_tg_cfg(cfg)
    audit(u, "telegram: admin ulash kodi yaratildi")
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.post("/telegram/code")
def tg_code(req: Request, code: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    from .app import set_cfg
    c = get_cfg(); c["tester_code"] = code.strip().upper()[:20]; set_cfg(c)
    audit(u, "telegram: testerlar kodi oʻzgartirildi")
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.post("/telegram/broadcast")
def tg_broadcast(req: Request, text: str = Form(""), token: str = Form("")):
    """Barcha bot foydalanuvchilariga eʼlon (masalan, yangi versiya chiqdi)."""
    u = admin(req); check_csrf(req, token)
    if not is_super(u) or not text.strip():
        raise HTTPException(403)
    with db() as c:
        chats = [r[0] for r in c.execute("SELECT chat FROM tg_users WHERE admin=0")]
    n = 0
    for ch in chats:
        if call("sendMessage", chat_id=ch, text=text.strip()[:3500], disable_web_page_preview=True).get("ok"):
            n += 1
        time.sleep(0.05)
    audit(u, f"telegram eʼlon: {n}/{len(chats)} ga yuborildi")
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.post("/telegram/announce")
async def tg_announce(req: Request, text: str = Form(""), target: str = Form("testers"), buttons: str = Form(""), preset: str = Form(""), token: str = Form(""), photo: UploadFile = File(None)):
    """Rasm (muqova) + matn bilan eʼlon: testerlarga / hammaga / faqat menga (namuna)."""
    u = admin(req); check_csrf(req, token)
    if not is_super(u) or not text.strip() or target not in ("testers", "all", "me"):
        raise HTTPException(403)
    img = None
    if photo is not None and photo.filename:
        img = await photo.read()
        if len(img) > 10 * 2**20:
            img = None
    elif preset and preset in promo_covers():
        img = (PROMO / preset).read_bytes()
    import anyio
    n, tot, _ = await anyio.to_thread.run_sync(lambda: announce(text.strip(), img, target, bool(buttons)))
    audit(u, f"telegram eʼlon ({target}{', rasm' if img else ''}): {n}/{tot}")
    req.session["tgmsg"] = f"Eʼlon yuborildi: {n}/{tot} (+ adminlarga namuna)"
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.post("/telegram/daily")
def tg_daily(req: Request, on: str = Form(""), hour: str = Form("10"), days: str = Form("14"), cover: str = Form(""), text: str = Form(""), restart: str = Form(""), token: str = Form("")):
    """Testerlarga kundalik eslatma jadvali (Toshkent vaqti)."""
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    kw = {"on": 1 if on else 0, "hour": max(6, min(20, int(hour or 10))), "days": max(1, min(60, int(days or 14)))}
    if cover in promo_covers():
        kw["cover"] = cover
    if text.strip():
        kw["text"] = text.strip()[:3800]
    if restart or not daily_cfg().get("start"):
        kw["start"] = _tz_now().date().isoformat(); kw["last"] = ""
    d = daily_set(**kw)
    audit(u, f"telegram: kundalik eslatma {'yoqildi' if d['on'] else 'oʻchirildi'} ({d['hour']}:00, {d['days']} kun, boshlanish {d.get('start')})")
    req.session["tgmsg"] = "Kundalik eslatma saqlandi"
    return RedirectResponse(str(req.url_for("tg_page")) + "#daily", 303)


@app.get("/telegram/users.csv")
def tg_users_csv(req: Request):
    u = admin(req)
    with db() as c:
        rows = c.execute("SELECT chat, fio, email, phone, name, uname, lang, reg, rate, n, src, first, last FROM tg_users WHERE admin=0 ORDER BY first").fetchall()
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["chat", "FISh", "email", "telefon", "telegram_ism", "username", "til", "roʻyxat", "baho", "murojaatlar", "manba", "birinchi", "oxirgi"])
    for r in rows:
        w.writerow([*(r[k] for k in ("chat", "fio", "email", "phone", "name", "uname", "lang", "reg", "rate", "n", "src")),
                    *(time.strftime("%Y-%m-%d %H:%M", time.localtime(r[k])) if r[k] else "" for k in ("first", "last"))])
    audit(u, f"telegram: foydalanuvchilar CSV eksporti ({len(rows)})")
    return Response("\ufeff" + out.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=ovoza-bot-users.csv"})


@app.post("/telegram/tpl")
def tg_tpl_save(req: Request, k: str = Form(""), title: str = Form(""), uz: str = Form(""), ru: str = Form(""), en: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    k = re.sub(r"[^a-z0-9_]", "", k.strip().lower())[:24]
    if not k or not uz.strip():
        req.session["tgmsg"] = "Shablon kaliti (lotin harflari) va oʻzbekcha matn majburiy"; return RedirectResponse(req.url_for("tg_page"), 303)
    with db() as c:
        pos = c.execute("SELECT COALESCE(MAX(pos),0)+1 FROM tg_tpl").fetchone()[0]
        c.execute("INSERT INTO tg_tpl(k,title,uz,ru,en,pos) VALUES(?,?,?,?,?,?) ON CONFLICT(k) DO UPDATE SET title=excluded.title, uz=excluded.uz, ru=excluded.ru, en=excluded.en",
                  (k, title.strip()[:80] or k, uz.strip()[:3000], ru.strip()[:3000], en.strip()[:3000], pos))
    audit(u, f"telegram: javob shabloni saqlandi ({k})")
    return RedirectResponse(str(req.url_for("tg_page")) + "#tpl", 303)


@app.post("/telegram/tpl/delete")
def tg_tpl_delete(req: Request, k: str = Form(""), token: str = Form("")):
    u = admin(req); check_csrf(req, token)
    with db() as c:
        c.execute("DELETE FROM tg_tpl WHERE k=?", (k,))
    audit(u, f"telegram: javob shabloni oʻchirildi ({k})")
    return RedirectResponse(str(req.url_for("tg_page")) + "#tpl", 303)


@app.post("/telegram/remind")
def tg_remind(req: Request, token: str = Form("")):
    """Roʻyxatdan oʻtmagan bot foydalanuvchilariga (FISh/email kiritmaganlar) eslatma."""
    u = admin(req); check_csrf(req, token)
    if not is_super(u):
        raise HTTPException(403)
    with db() as c:
        rows = c.execute("SELECT chat, lang FROM tg_users WHERE admin=0 AND COALESCE(reg,'') NOT IN ('done','del')").fetchall()
    n = 0
    for r in rows:
        lg = r["lang"] or "uz"
        if send(r["chat"], TXT["reg_remind"][L(lg)], reply_markup={"inline_keyboard": [[{"text": TXT["reg_btn"][L(lg)], "callback_data": "reg:edit"}]]}).get("ok"):
            n += 1
        time.sleep(0.05)
    audit(u, f"telegram: roʻyxatdan oʻtish eslatmasi {n}/{len(rows)}")
    req.session["tgmsg"] = f"Eslatma yuborildi: {n}/{len(rows)}"
    return RedirectResponse(req.url_for("tg_page"), 303)


@app.get("/tgfile/{name}")
def tg_file(req: Request, name: str):
    admin(req)
    if not re.match(r"^[0-9a-f]{16}\.(jpg|jpeg|png|webp)$", name) or not (FILES / name).is_file():
        raise HTTPException(404)
    return FileResponse(FILES / name)


# panel: murojaat matnidagi «[rasm: …]» belgisini rasm havolasiga aylantirish
def _tglinks(text):
    from markupsafe import Markup, escape
    return Markup(re.sub(r"\[rasm: ([0-9a-f]{16}\.(?:jpg|jpeg|png|webp))\]", r'<a href="tgfile/\1" target="_blank" rel="noopener">📎 rasm</a>', str(escape(text or ""))))


TPL.env.filters["tglinks"] = _tglinks
