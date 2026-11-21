# Google Play store assets — Ovoza family 11.13.0

Generated 21.11.2026 from the real 11.13 UI (`PRODUCT=<id> python3 ext/build.py`, Playwright, mock bridges from `qa/`), neutral demo data only.

## Folder layout

```
play-11.13/
  <app>/listing.json                 title / short / full for en-US, ru-RU, uz-UZ + char_counts
  <app>/<locale>/phone-NN-*.png       phone screenshots 1080×1920 (9:16)
  <app>/<locale>/feature-1024x500.png feature graphic
  <app>/<locale>/contact-sheet.png    review only — do NOT upload
  tools/                              generators (see below)
```

`<app>` = `ovoza` (uz.ovoza), `reader` (uz.ovoza.reader), `english` (uz.ovoza.english), `diary` (uz.ovoza.diary).
`<locale>` = `en-US`, `ru-RU`, `uz-UZ` (uz-UZ screenshots are an extra; the family apps' default listing language is Uzbek).

## Upload order (Play Console → Grow → Store presence → Main store listing → each language)

1. App name, Short description, Full description — copy from `<app>/listing.json` → `listings.<locale>`.
2. Feature graphic — `<app>/<locale>/feature-1024x500.png`.
3. Phone screenshots — `<app>/<locale>/phone-01…` in numeric order (the first 2–3 are shown in search results).
   - uz.ovoza: 8 (01-dictation, 02-read-aloud, 03-dictionary, 04-conversation, 05-tap-translate, 06-learn-words, 07-notes, 08-home)
   - Reader: 6 (01-read-aloud, 02-tap-translate, 03-library, 04-import, 05-dictionary, 06-sleep-timer)
   - English: 6 (01-daily-plan, 02-pronunciation, 03-dictionary, 04-review, 05-progress, 06-learn-words)
   - Diary: 6 (01-voice-entry, 02-calendar, 03-voice-event, 04-weekly-summary, 05-day-agenda, 06-encrypted-backup)
4. Icon — unchanged (`store/icon-512.png`, `store/family/<id>/icon-512.png`).

Publishing in Play Console is done only after Akmal's approval.

## Character counts

| App | Locale | Title (≤30) | Short (≤80) | Full (≤4000) |
|---|---|---|---|---|
| uz.ovoza | en-US | 25 | 77 | 2259 |
| uz.ovoza | ru-RU | 24 | 74 | 2262 |
| uz.ovoza | uz-UZ | 25 | 78 | 2295 |
| Reader | en-US | 21 | 74 | 1311 |
| Reader | ru-RU | 21 | 69 | 1304 |
| Reader | uz-UZ | 23 | 76 | 1342 |
| English | en-US | 29 | 78 | 1606 |
| English | ru-RU | 26 | 73 | 1643 |
| English | uz-UZ | 27 | 78 | 1635 |
| Diary | en-US | 27 | 78 | 1242 |
| Diary | ru-RU | 29 | 74 | 1317 |
| Diary | uz-UZ | 29 | 77 | 1343 |

## Regenerating

```bash
cd app/store/play-11.13/tools
python3 capture.py [ovoza reader english diary] --loc en,ru,uz [--only 03-voice-event]   # raw UI → tools/raw/<app>/<lang>/
python3 compose.py [apps] --loc en,ru,uz                                                 # frames, feature graphic, contact sheet
python3 listing.py                                                                       # listing.json + length check
```
Headlines/sublines: `tools/texts.py`. Demo books, covers and notes: `tools/content.py`; neutral calendar: `tools/harness.py` (`CALN`).
Temporary builds are `assets/_play_<id>.html` and are deleted on exit.

## UI text fixed only in the screenshots (should be fixed in the app)

- Diary event editor: label `Takrorlash` (repeat) shows as "Review"/"Повторение" (global i18n map wins over ext110's own map) — shown as "Repeat"/"Повтор".
- Diary quick add placeholder `21-Novga qoʻshish` is built untranslated in ext110.js:52 — shown as "Add to 21 Nov" / "Добавить на 21 нояб.".
- Diary calendar 🎙 button (`#c119mic`, ext119): icon colour equals the button colour (blue on blue) — icon made white.
- Review today (ext121): `Yana` shows as "More"/"Ещё" — shown as "Again"/"Ещё раз".
- Reader sleep timer: the "off" item `Oʻchirish` shows as "Delete" — shown as "Turn off" ("Выключить" in ru).
- English pronunciation: line `Eshitildi: «…»` (index.base.html:1769) is untranslated — hidden; counter `urinish` is also untranslated (left as is, small).
