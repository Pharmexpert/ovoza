# Katta lugʻat — tayyor manbalar (qayta yigʻish uchun)

Bu papkada **uzoq vaqt talab qiladigan** oraliq natijalar saqlanadi, toki bazani
qaytadan yigʻishda ularni qayta hisoblash shart boʻlmasin.

| Fayl | Nimasi | Qayerdan | Qancha vaqt ketgan |
|---|---|---|---|
| `mt_uz.jsonl.gz` | 367 876 ta mashina tarjimasi (en→uz) | NLLB-200-600M, 2 CPU | ~3 soat |
| `mt_ru.jsonl.gz` | mashina tarjimasi (en→ru) | NLLB-200-600M | ~2,5 soat |
| `ru_layer.json.gz` | 59 358 soʻz: ruscha taʼrif, ikki tilli misol, IPA | kaikki.org ruwiktionary | ~10 daq |
| `wn_rel.json.gz` | 143 122 soʻzga sinonim/antonim/giperonim | Open English WordNet 2024 | ~5 daq |
| `ipa_us.txt.gz` | 125 927 transkripsiya | open-dict-data/ipa-dict (MIT) | ~1 daq |
| `uz_pairs.json` | 2 488 en→uz juftlik | kaikki.org Uzbek | ~1 daq |
| `wiki_uz.json` | 11 091 en→uz atama | uzwiki page + langlinks dump | ~15 daq |
| `uz_ru.json`, `ru_uz.json` | 18 121 oʻzbekcha-ruscha yozuv | uz.wiktionary dump | ~10 daq |

## Qayta yigʻish

`lexcore.jsonl` (230 MB) bu yerda saqlanmaydi — u juda katta. Uni qaytadan yasash:

```bash
# 1) kaikki.org English dump (3,4 GB) — tugaguncha qayta urinib yuklanadi
until [ "$(stat -c%s en-wikt.jsonl 2>/dev/null || echo 0)" -ge 3431211190 ]; do
  curl -s -C - -o en-wikt.jsonl \
    https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl
done
# 2) leksik yadro
python3 content/lex/build_lex.py en-wikt.jsonl lexcore.jsonl
# 3) shu papkadagi fayllarni yoyib, hammasini bitta buyruq bilan yigʻish
gunzip -k *.gz
SRC=<shu papka> bash content/lex/rebuild.sh
```

Mashina tarjimasini davom ettirish (uzilgan joyidan):

```bash
HF_HOME=<kesh> MT_THREADS=2 MT_BATCH=48 MT_MAXTOK=12 \
  python3 content/lex/mt_translate.py run <pack> rus_Cyrl mt_ru.jsonl
```

Litsenziyalar: Wiktionary va Vikipediya — CC BY-SA 4.0; WordNet — CC BY 4.0;
ipa-dict — MIT; NLLB natijasi — CC-BY-NC (faqat bepul rejim). Tafsilot:
`app/docs/LITSENZIYA.md` §1b.
