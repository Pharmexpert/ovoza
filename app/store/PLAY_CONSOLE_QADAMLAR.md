# Ovoza — Play Console'da ilovani sozlash (qadam-baqadam, 9.0)

Hisob: texnopharm@gmail.com · shaxsiy hisob · ID 6949011632100771675

## 0. Hisobni tasdiqlash (faqat siz)
1. **Shaxsni tasdiqlash** → «Начать»: pasport/ID-karta rasmi. Ism `Akmalkhodja Zaynidinov` bilan bir xil boʻlsin. Hujjatni tahrirlamang.
2. **Android qurilma** → telefonga «Google Play Console» ilovasi: https://play.google.com/store/apps/details?id=com.google.android.apps.playconsole → texnopharm@gmail.com bilan kiring.
3. **Telefon raqami** → shaxs tasdiqlangach SMS-kod.

Tasdiqlash davomida ham quyidagi 1–6-qadamlarni bajarish mumkin.

## 1. Ilova yaratish — «Создать приложение»
| Maydon | Qiymat |
|---|---|
| Название приложения | `Ovoza: Dictation & Reader` |
| Язык по умолчанию | English (United States) – en-US |
| Приложение или игра | Приложение |
| Платное или бесплатное | Бесплатное (obuna ichida boʻladi) |
| Deklaratsiyalar | Ikkala belgi: Правила для разработчиков ✓, Экспортное законодательство США ✓ |

## 2. «Настройте приложение» boʻlimi (Panel → «Задачи»)
| Boʻlim | Javob |
|---|---|
| Политика конфиденциальности | `https://ovoza.cloud/privacy` |
| Доступ к приложению | «Все функции доступны без ограничений» (Premium hozir oʻchiq — panelda paywall=off) |
| Реклама | Нет, приложение не содержит рекламы |
| Возрастные ограничения (IARC) | Toifa: «Справочные, образовательные и прочие». Hamma savolga «Нет» (zoʻravonlik, qimor, foydalanuvchilar muloqoti yoʻq). Email: texnopharm@gmail.com |
| Целевая аудитория | 13–15, 16–17, 18+ (13 yoshdan kichiklar belgilanMAYDI) · «Привлекательно для детей?» → Нет |
| Новостное приложение | Нет |
| Отслеживание контактов COVID-19 | Нет |
| Безопасность данных | `docs/PLAY_TAYYORGARLIK.md` → 3-boʻlim (jadval tayyor) |
| Приложения госучреждений | Нет |
| Финансовые функции | Нет |
| Здоровье | Нет (tibbiy funksiya yoʻq) |
| Категория | Образование (Education) · Теги: Education, Productivity, Language learning |
| Контакты | Email `texnopharm@gmail.com` · Сайт `https://ovoza.cloud` |

## 3. Sahifa (Основная страница в Google Play)
- Matnlar: `store/LISTING.md` (en-US asosiy; «Переводы» → uz va ru-RU qoʻshiladi).
- Значок: `store/icon-512.png` (512×512).
- Баннер: `store/feature-1024x500.png`.
- Скриншоты телефона: `store/shots/en_*.png` (en-US), `uz_*.png` (uz), `ru_*.png` (ru-RU) — har biri 1080×1920, 7 tadan.

## 4. Yopiq sinov
Тестирование → Закрытое тестирование → «Создать трек» → релиз → `Ovoza-9.0.aab` (kod 120) yuklash.
- Название выпуска: `9.0 (120)` · Примечания (en-US): «Annotated PDF export, new reader toolbar, help & support, up to 300,000 sentences.»
- Тестировщики: Google Group (masalan ovoza-testers@googlegroups.com), 12+ kishi, 14 kun. Reja: `docs/YOPIQ_SINOV.md`.
- Play App Signing: «Использовать ключ, созданный Google» — tavsiya.

## 5. Obuna (Монетизация → Подписки) — Play Billing profili tasdiqlangach
- ID: `ovoza_premium`; asosiy rejalar: `monthly` (1 oy), `quarterly` (3 oy), `yearly` (12 oy). Narxlar: `docs/OBUNA_TAKLIF.md`.

## 6. Ishlab chiqarishga ruxsat
14 kunlik yopiq sinovdan keyin: Панель → «Подать заявку на доступ к рабочей версии».
