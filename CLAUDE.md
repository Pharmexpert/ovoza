# Ovoza — loyiha yo'riqnomasi (Claude bulut sessiyalari uchun)

**Ovoza: Dictation & Reader** (`uz.ovoza`) — o'zbekcha diktovka va o'qib beruvchi Android ilova. Egasi: Akmal (texnopharm@gmail.com).
Batafsil tarix, qarorlar va navbat: [`app/HANDOVER.md`](app/HANDOVER.md) — har sessiya boshida o'qing.

## Muloqot qoidalari (majburiy)
- Akmal bilan **faqat o'zbek tilida**, har xabarda havola va aniq tafsilotlar.
- Ruxsatsiz: Play'da nashr, xat/xabar yuborish, to'lov, shartlarni qabul qilish, hisob sozlamalarini o'zgartirish — **yo'q**. Avval so'raladi.
- Litsenziyasi noaniq yoki qaroqchilik ma'lumotlari (Mutolaa/Telegram audiokitoblar va h.k.) ishlatilmaydi.
- Panel paroli va tokenlar chatda takrorlanmaydi.

## Tuzilma
| Papka | Mazmuni |
| --- | --- |
| `app/` | Android ilova: `src/` (Java), `ext/` (UI modullari, `python3 ext/build.py` → `assets/index.html`), `qa/` (Playwright testlari, `bash qa/run_all.sh`), `server/` (ovoza.cloud FastAPI: `ovoza_admin/api2.py`, `stt_worker.py`), `docs/LITSENZIYA.md` |
| `training/base/` | VITS (finetune-hf-vits asosida) o'qitish: `train_base.py`, `nav_run.py` (Kaggle/Colab yuritgich), `export_base.py` (→ ONNX) |
| `training/navoiy/` | Navoiy TTS bilan o'quv nutqini yaratish (`gen_nav.py`), Kaggle navbati (`kaggle_job.py`), matnlar `nav_texts.json` |
| `training/stt/` | Tutuq belgisini tiklash (`uzfix.py` + `uzlex.json`), serverda ishlaydi |
| `third_party/` | ORT 1.30.0, Vosk 0.3.75, JNA 5.18.1, jump3r 1.0.5, bundletool |
| `tools/setup_env.sh` | Yangi sessiyada SDK va kutubxonalarni tiklash |
| `secrets-2026-11.tar.gz.enc` | Shifrlangan (12.11.2026): YANGI yuklash kaliti (jks + parol + upload_certificate.pem), server train tokeni. Parol — Akmal kompyuterida `Ovozxat-APK\Kalit-zaxira\yangi-2026-11\ovoza-upload-2026-11-parol.txt` (chatda takrorlanmaydi). Reader/Diary/English shu kalit bilan; `uz.ovoza` uchun Play'da yuklash kalitini almashtirish so'rovi kerak |
| `secrets.tar.gz.enc` | ESKI to'plam (eski imzo kaliti, grant_ec.pem, play_sa.json) — paroli yo'qolgan; ochish uchun `OVOZA_SECRETS_FILE=secrets.tar.gz.enc` |

## Yangi sessiyada ishga tushirish
```bash
bash tools/setup_env.sh                                  # SDK + kutubxonalar (~300 MB yuklab olinadi)
OVOZA_SECRETS_PASS='<Akmaldan>' bash tools/setup_env.sh  # imzolangan APK/AAB kerak bo'lsa
cd /home/claude/app && python3 ext/build.py && bash qa/run_all.sh
./build_all.sh 10.3.0 150          # APK → /mnt/user-data/outputs ; LITE=1 — modelsiz
./build_aab.sh 10.3.0 150          # Play uchun AAB (keys/ kerak)
```

## Server va o'qitish
- Server: https://ovoza.cloud (178.218.207.185). Train API: `https://ovoza.cloud/ovoza/api/train` — `/ls`, `/f/{nom}` GET/PUT, sarlavha `X-Train-Token: $(cat ~/.ovoza_train_token)`; bo'lak ≤ 95 MB.
- Serverga deploy: Akmalning kompyuteridagi `6-server-koprik.bat` ko'prigi (`deploy\skom\NN-x.sh` → `.out`). Skriptlar bo'sh qatordan boshlanadi; stdin yo'naltirilmaydi (`ffmpeg -nostdin`, `< /dev/null`).
- Kaggle (GPU T4×2, haftasiga 30 soat): `akmalkhodja/notebook51bfd1d1dc` (ayol ovozi, `n_` prefiks), `akmalkhodja/notebook25eb009eb3` (erkak ovozi ma'lumoti `nav_dsm`, so'ng `m_`). Ishga tushirish: Save Version → Save & Run All (Commit). Skriptlar har safar serverdan olinadi — tuzatishni serverga PUT qilish kifoya.
- Model chiqarish: `export_base.py n_last.pt uzfem.onnx` → baholash (CER ≤ 8%, UTMOS ≥ 3,5) → Akmal tinglab tasdiqlaydi → `api2.py` MODELS_DEFAULT ga `uz_fem`/`uz_male` (url, sha256, size).

## Litsenziya
MMS, NLLB, Ovozxat UZ v2 — CC-BY-NC (faqat bepul rejim). Navoiy TTS (Apache-2.0) va Seamless referensi — Akmal ruxsat olgan (24.10.2026). Premium MP3 faqat tijorat ruxsatli ovoz bilan (`ext/ext73.js`). Tafsilot: `app/docs/LITSENZIYA.md`.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
