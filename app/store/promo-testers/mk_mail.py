# -*- coding: utf-8 -*-
"""Ovoza taklif xati — HTML (bizning uslub) + oddiy matn, uch tilda."""
import io, json

BOT = "https://t.me/Ovoza1_bot?start=pochta"
LF = "https://ovoza.cloud/demo/lf/5_taklif_v2.jpg"
SITE = "https://ovoza.cloud"
PLAY = "https://play.google.com/store/apps/details?id=uz.ovoza"

T = {
 "uz": dict(
  subj="Ovoza yangilandi — va sizni dastlabki sinovchilikka taklif qilamiz",
  pre="Nutqni tanish dvijogi almashtirildi: xato 2,5 barobar kamaydi. Uchta yangi ilovani birinchilardan boʻlib sinang.",
  hi="Assalomu alaykum!",
  lead="Siz Ovoza ilovasining dastlabki foydalanuvchilaridan birisiz. Shuning uchun bu xatni avval sizga yozyapmiz.",
  h1="Nutqni tanish dvijogi butunlay almashtirildi",
  p1="Dekabr yangilanishida ilovaning «qulogʻi» almashtirildi. Google FLEURS sinov toʻplamida oʻlchangan natija:",
  thl=("Til", "Avval", "Hozir"),
  rows=[("Oʻzbekcha", "28,8 %", "11,1 %"), ("Ruscha", "21,8 %", "8,5 %"), ("Inglizcha", "22,7 %", "9,1 %")],
  feats=["<b>Tinish belgilari va bosh harflar</b> endi avtomatik qoʻyiladi — avval matn kichik harfda, vergulsiz, bir uzun qatorda chiqardi.",
         "Imlo aniqroq: <b>sh, ch, oʻ, gʻ</b> harflari toʻgʻri yoziladi.",
         "Model 3 barobar kichraydi: <b>102 MB → 34 MB</b>.",
         "Diktovka <b>butunlay telefon ichida</b> ishlaydi — internet shart emas, ovozingiz hech qayerga yuborilmaydi.",
         "Toʻrtta yangi oʻzbekcha ovoz — <b>Nilufar, Madina, Jasur, Bekzod</b> — matn va kitoblarni internetsiz ham oʻqib beradi.",
         "Ovoza endi brauzerda ham ishlaydi: <b>ovoza.cloud/app</b>."],
  note="Raqamlar sokin muhitda oʻlchangan. Koʻchada yoki shovqinda natija boshqacha boʻlishi mumkin.",
  h2="Uchta yangi ilova tayyor",
  apps=[("Ovoza Reader", "Kitob, PDF va hujjatlarni oʻzbekcha ovozda tinglash"),
        ("Ovoza English", "Kuniga 10 daqiqa ingliz tili, talaffuzingizni ilova baholaydi"),
        ("Ovoza Diary", "Kundalikni gapirib yozish, kalendarga avtomatik tadbir")],
  free="Ovozaning asosiy imkoniyatlari — ovozli oʻqish, diktovka, tarjima va qaydlar — <b>bepul</b>, reklama yoʻq. Uchta yangi ilovani sinash ham bepul.",
  h3="Nega aynan sizga yozyapmiz",
  p3="Ovozaning oʻzi Google Playʼda hamma uchun ochiq. Uchta yangi ilova esa hozir yopiq sinovda — ularni faqat taklif qilingan foydalanuvchilar oʻrnata oladi. Siz Ovozadan allaqachon foydalanayotganingiz uchun imkoniyat avval sizga berilmoqda.",
  steps=["Telegramda <b>@Ovoza1_bot</b> ni oching",
         "Play Marketʼga ulangan <b>Gmail</b> manzilingizni yozing",
         "Bot yuborgan havolada «<b>Become a tester</b>» tugmasini bosing",
         "Ilovani oʻrnating, <b>14 kun oʻchirmang</b> va vaqti-vaqti bilan ochib turing"],
  why="Google talabi: har bir ilovani kamida <b>12 kishi 14 kun</b> sinashi kerak. Shundan keyingina ular hamma uchun ochiladi. Yaʼni ilovalar Play Marketʼga chiqishi bevosita sizga bogʻliq.",
  gift="🎁 <b>14 kun sinaganlarga — Ovoza English (IELTS) kurslariga butunlay bepul.</b>",
  cta="Testerlikka qoʻshilish",
  fb="Fikr, taklif va topilgan xatolaringizni botga yozing — har biriga javob beramiz.",
  sign="Hurmat bilan, Ovoza jamoasi",
  unsub="Bu xatlarni olishni istamasangiz, botga «toʻxtat» deb yozing."),
 "ru": dict(
  subj="Ovoza обновилась — приглашаем вас в число первых тестировщиков",
  pre="Движок распознавания заменён: ошибок в 2,5 раза меньше. Попробуйте три новых приложения одними из первых.",
  hi="Здравствуйте!",
  lead="Вы — один из первых пользователей приложения Ovoza. Поэтому это письмо мы отправляем в первую очередь вам.",
  h1="Движок распознавания речи полностью заменён",
  p1="В декабрьском обновлении заменён «слух» приложения. Результат на тестовом наборе Google FLEURS:",
  thl=("Язык", "Было", "Стало"),
  rows=[("Узбекский", "28,8 %", "11,1 %"), ("Русский", "21,8 %", "8,5 %"), ("Английский", "22,7 %", "9,1 %")],
  feats=["<b>Знаки препинания и заглавные буквы</b> расставляются автоматически — раньше текст выходил строчными, без запятых, одной длинной строкой.",
         "Точнее орфография.",
         "Модель втрое меньше: <b>102 МБ → 34 МБ</b>.",
         "Диктовка работает <b>полностью на телефоне</b> — интернет не нужен, голос никуда не отправляется.",
         "Четыре новых узбекских голоса — <b>Нилуфар, Мадина, Жасур, Бекзод</b> — читают тексты и книги вслух и без интернета.",
         "Ovoza теперь работает и в браузере: <b>ovoza.cloud/app</b>."],
  note="Цифры измерены в тихой обстановке. На улице или в шуме результат может отличаться.",
  h2="Готовы три новых приложения",
  apps=[("Ovoza Reader", "Слушать книги, PDF и документы узбекским голосом"),
        ("Ovoza English", "10 минут английского в день, приложение оценивает произношение"),
        ("Ovoza Diary", "Дневник голосом, события сразу в календарь")],
  free="Основные возможности Ovoza — чтение вслух, диктовка, перевод и заметки — <b>бесплатны</b>, рекламы нет. Тестировать три новых приложения тоже бесплатно.",
  h3="Почему именно вам",
  p3="Сама Ovoza уже открыта для всех в Google Play. Три новых приложения пока в закрытом тестировании: установить их могут только приглашённые. Вы уже пользуетесь Ovoza, поэтому возможность даётся вам первым.",
  steps=["Откройте <b>@Ovoza1_bot</b> в Telegram",
         "Отправьте свой <b>Gmail</b>, привязанный к Google Play",
         "По ссылке от бота нажмите «<b>Стать тестировщиком</b>»",
         "Установите приложение, <b>не удаляйте его 14 дней</b> и время от времени открывайте"],
  why="Требование Google: каждое приложение должно тестировать не менее <b>12 человек в течение 14 дней</b>. Только после этого они становятся доступны всем.",
  gift="🎁 <b>Тем, кто тестировал 14 дней, — курсы Ovoza English (IELTS) полностью бесплатно.</b>",
  cta="Стать тестировщиком",
  fb="Отзывы, предложения и найденные ошибки пишите боту — отвечаем на каждое.",
  sign="С уважением, команда Ovoza",
  unsub="Если не хотите получать такие письма, напишите боту «стоп»."),
 "en": dict(
  subj="Ovoza has been updated — you're invited as one of the first testers",
  pre="The speech engine has been replaced: 2.5 times fewer errors. Be among the first to try three new apps.",
  hi="Hello,",
  lead="You're one of Ovoza's first users. That's why we're writing to you first.",
  h1="The speech recognition engine has been replaced",
  p1="The December update gave the app a new «ear». Measured on Google's FLEURS test set:",
  thl=("Language", "Before", "Now"),
  rows=[("Uzbek", "28.8 %", "11.1 %"), ("Russian", "21.8 %", "8.5 %"), ("English", "22.7 %", "9.1 %")],
  feats=["<b>Punctuation and capital letters</b> are now added automatically — text used to come out lowercase, without commas, in one long line.",
         "More accurate spelling.",
         "The model is three times smaller: <b>102 MB → 34 MB</b>.",
         "Dictation runs <b>entirely on your phone</b> — no internet needed, your voice is never sent anywhere.",
         "Four new Uzbek voices — <b>Nilufar, Madina, Jasur, Bekzod</b> — read texts and books aloud, offline too.",
         "Ovoza now also works in the browser: <b>ovoza.cloud/app</b>."],
  note="These figures were measured in quiet conditions. Results in noisy places may differ.",
  h2="Three new apps are ready",
  apps=[("Ovoza Reader", "Listen to books, PDFs and documents in an Uzbek voice"),
        ("Ovoza English", "10 minutes of English a day, with pronunciation scoring"),
        ("Ovoza Diary", "Speak your journal, events go straight to your calendar")],
  free="Ovoza's core features — read-aloud, dictation, translation and notes — are <b>free</b>, with no ads. Testing the three new apps is free too.",
  h3="Why we're writing to you",
  p3="Ovoza itself is already open to everyone on Google Play. The three new apps are still in closed testing — only invited users can install them. You already use Ovoza, so you're being offered this first.",
  steps=["Open <b>@Ovoza1_bot</b> on Telegram",
         "Send the <b>Gmail</b> address linked to your Google Play",
         "Tap «<b>Become a tester</b>» on the link the bot sends",
         "Install the app, <b>keep it for 14 days</b> and open it now and then"],
  why="Google requires at least <b>12 testers for 14 days</b> per app before it can be released to everyone.",
  gift="🎁 <b>Testers who stay 14 days get the Ovoza English (IELTS) courses completely free.</b>",
  cta="Become a tester",
  fb="Send feedback, ideas and bugs to the bot — we answer every one.",
  sign="Best regards, the Ovoza team",
  unsub="If you'd rather not receive these emails, reply «stop» to the bot.")}

G, D, INK, MUT, LINE = "#0B7A5F", "#0E5E7E", "#14211d", "#5a6b66", "#e4eae8"

def html(t):
    rows = "".join(
        f'<tr><td style="padding:11px 14px;border-top:1px solid {LINE};font:600 15px/1.3 Inter,Arial,sans-serif;color:{INK}">{a}</td>'
        f'<td align="right" style="padding:11px 14px;border-top:1px solid {LINE};font:400 15px/1.3 Inter,Arial,sans-serif;color:{MUT};text-decoration:line-through">{b}</td>'
        f'<td align="right" style="padding:11px 14px;border-top:1px solid {LINE};font:700 16px/1.3 Inter,Arial,sans-serif;color:{G}">{c}</td></tr>'
        for a, b, c in t["rows"])
    feats = "".join(f'<tr><td valign="top" style="padding:0 10px 10px 0;font:700 15px/1.5 Inter,Arial,sans-serif;color:{G}">•</td>'
                    f'<td style="padding:0 0 10px;font:400 15px/1.55 Inter,Arial,sans-serif;color:{INK}">{x}</td></tr>' for x in t["feats"])
    apps = "".join(
        f'<tr><td style="padding:12px 16px;background:#f5f8f7;border-radius:12px"><div style="font:700 16px/1.3 Inter,Arial,sans-serif;color:{G}">{n}</div>'
        f'<div style="font:400 14px/1.5 Inter,Arial,sans-serif;color:{MUT};padding-top:4px">{d}</div></td></tr><tr><td height="10"></td></tr>'
        for n, d in t["apps"])
    steps = "".join(
        f'<tr><td valign="top" width="30" style="padding:0 10px 10px 0"><div style="width:26px;height:26px;background:{G};border-radius:8px;'
        f'color:#fff;font:700 14px/26px Inter,Arial,sans-serif;text-align:center">{i}</div></td>'
        f'<td style="padding:3px 0 10px;font:400 15px/1.5 Inter,Arial,sans-serif;color:{INK}">{s}</td></tr>'
        for i, s in enumerate(t["steps"], 1))
    return f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['subj']}</title></head>
<body style="margin:0;padding:0;background:#eef2f1">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">{t['pre']}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef2f1;padding:24px 12px">
<tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:18px;overflow:hidden">

<tr><td style="background:linear-gradient(135deg,{G},{D});background-color:{G};padding:22px 26px">
  <div style="font:800 22px/1.2 Inter,Arial,sans-serif;color:#ffffff;letter-spacing:-.3px">Ovoza</div>
  <div style="font:400 13px/1.4 Inter,Arial,sans-serif;color:#cfe6df;padding-top:3px">oʻzbekcha nutq texnologiyalari</div>
</td></tr>

<tr><td><a href="{BOT}"><img src="{LF}" width="600" alt="Ovoza" style="display:block;width:100%;max-width:600px;height:auto;border:0"></a></td></tr>

<tr><td style="padding:26px 26px 0">
  <p style="margin:0 0 12px;font:600 17px/1.5 Inter,Arial,sans-serif;color:{INK}">{t['hi']}</p>
  <p style="margin:0 0 22px;font:400 15px/1.6 Inter,Arial,sans-serif;color:{INK}">{t['lead']}</p>

  <h2 style="margin:0 0 8px;font:800 19px/1.3 Inter,Arial,sans-serif;color:{INK}">{t['h1']}</h2>
  <p style="margin:0 0 14px;font:400 15px/1.6 Inter,Arial,sans-serif;color:{MUT}">{t['p1']}</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid {LINE};border-radius:12px;border-collapse:separate">
    <tr><td style="padding:9px 14px;font:700 12px/1 Inter,Arial,sans-serif;color:{MUT};letter-spacing:.4px;text-transform:uppercase">{t['thl'][0]}</td>
        <td align="right" style="padding:9px 14px;font:700 12px/1 Inter,Arial,sans-serif;color:{MUT};letter-spacing:.4px;text-transform:uppercase">{t['thl'][1]}</td>
        <td align="right" style="padding:9px 14px;font:700 12px/1 Inter,Arial,sans-serif;color:{MUT};letter-spacing:.4px;text-transform:uppercase">{t['thl'][2]}</td></tr>
    {rows}
  </table>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="padding-top:18px">{feats}</table>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="padding:4px 14px 14px;border-left:3px solid {LINE};font:400 13px/1.55 Inter,Arial,sans-serif;color:{MUT}">{t['note']}</td></tr></table>

  <h2 style="margin:22px 0 12px;font:800 19px/1.3 Inter,Arial,sans-serif;color:{INK}">{t['h2']}</h2>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{apps}</table>
  <p style="margin:6px 0 22px;font:400 15px/1.6 Inter,Arial,sans-serif;color:{INK}">{t['free']}</p>

  <h2 style="margin:0 0 8px;font:800 19px/1.3 Inter,Arial,sans-serif;color:{INK}">{t['h3']}</h2>
  <p style="margin:0 0 16px;font:400 15px/1.6 Inter,Arial,sans-serif;color:{INK}">{t['p3']}</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{steps}</table>
  <p style="margin:8px 0 6px;font:400 15px/1.6 Inter,Arial,sans-serif;color:{INK}">{t['why']}</p>
  <p style="margin:0 0 22px;font:400 15px/1.6 Inter,Arial,sans-serif;color:{INK}">{t['gift']}</p>

  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 auto 24px">
    <tr><td style="background:{G};border-radius:12px"><a href="{BOT}" style="display:inline-block;padding:15px 34px;font:700 16px/1 Inter,Arial,sans-serif;color:#ffffff;text-decoration:none">{t['cta']} →</a></td></tr>
  </table>
  <p style="margin:0 0 22px;font:400 14px/1.6 Inter,Arial,sans-serif;color:{MUT};text-align:center">{t['fb']}</p>
</td></tr>

<tr><td style="padding:18px 26px 24px;border-top:1px solid {LINE}">
  <p style="margin:0 0 6px;font:600 14px/1.5 Inter,Arial,sans-serif;color:{INK}">{t['sign']}</p>
  <p style="margin:0 0 10px;font:400 13px/1.6 Inter,Arial,sans-serif;color:{MUT}">
    <a href="{SITE}" style="color:{G};text-decoration:none">ovoza.cloud</a> ·
    <a href="{PLAY}" style="color:{G};text-decoration:none">Google Play</a> ·
    <a href="{BOT}" style="color:{G};text-decoration:none">@Ovoza1_bot</a></p>
  <p style="margin:0;font:400 12px/1.6 Inter,Arial,sans-serif;color:#8a9793">{t['unsub']}</p>
</td></tr>
</table></td></tr></table></body></html>"""

import re
def plain(t):
    strip = lambda s: re.sub(r"<[^>]+>", "", s)
    L = [t["hi"], "", t["lead"], "", t["h1"].upper(), "", t["p1"], ""]
    L += ["  %-12s %s -> %s" % (a, b, c) for a, b, c in t["rows"]]
    L += [""] + ["  - " + strip(x) for x in t["feats"]]
    L += ["", "  " + t["note"], "", t["h2"].upper(), ""]
    L += ["  %s — %s" % (n, d) for n, d in t["apps"]]
    L += ["", strip(t["free"]), "", t["h3"].upper(), "", t["p3"], ""]
    L += ["  %d. %s" % (i, strip(s)) for i, s in enumerate(t["steps"], 1)]
    L += ["", strip(t["why"]), "", strip(t["gift"]), "", BOT, "", t["fb"], "", t["sign"], SITE, "", t["unsub"]]
    return "\n".join(L)

out = {k: {"subj": v["subj"], "html": html(v), "text": plain(v)} for k, v in T.items()}
io.open("mail_payload.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False))
for k, v in out.items():
    io.open("namuna_%s.html" % k, "w", encoding="utf-8").write(v["html"])
    print(k, "html", len(v["html"]), "| matn", len(v["text"]))
