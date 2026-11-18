#!/bin/bash
# Katta lugʻatni manbalardan toʻliq qayta yigʻadi.
#   SRC=<manbalar papkasi> bash content/lex/rebuild.sh [chiqish papkasi]
# Manbalar (SRC ichida): lexcore.jsonl ru_layer.json uz_pairs.json ipa_us.txt
#                        wiki_uz.json wn_rel.json uz_ru.json mt_uz.jsonl mt_ru.jsonl
#                        extra.jsonl (build_extra.py) wn_lex.json (build_wnlex.py)
#                        corp_ex.jsonl (build_corp.py — Tatoeba/WikiMatrix misollari)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$(cd "$HERE/../.." && pwd)"
SRC="${SRC:?SRC=<manbalar papkasi> koʻrsating}"
OUT="${1:-$SRC/build}"
mkdir -p "$OUT/pack" "$OUT/forms" "$OUT/index" "$OUT/ex"

echo "== 1/5 lugʻat shardlari"
MINZ="${MINZ:-3.0}" MINZ_TERM="${MINZ_TERM:-1.5}" python3 -I "$HERE/build_pack.py" \
  "$SRC/lexcore.jsonl" "$SRC/ru_layer.json" "$SRC/uz_pairs.json" "$APP" "$OUT/pack" \
  "$SRC/ipa_us.txt" "$SRC/wiki_uz.json" "$SRC/wn_rel.json" "$HERE/uz_manual.json" \
  "$SRC/mt_uz.jsonl" "$SRC/mt_ru.jsonl" "$SRC/extra.jsonl" "$SRC/wn_lex.json" "$SRC/gm_uz.jsonl"

echo "== 2/5 soʻz shakllari"
python3 -I "$HERE/build_forms.py" "$SRC/lexcore.jsonl" "$OUT/pack" "$OUT/forms"

echo "== 3/5 teskari indeks"
python3 -I "$HERE/build_index.py" "$OUT/pack" "$SRC/uz_ru.json" "$OUT/index"

echo "== 4/5 krossxavola misollari va mavzular"
python3 -I "$HERE/build_ex.py" "$OUT/pack" "$OUT/forms" "$SRC/extra.jsonl" "$OUT/ex" "$SRC/corp_ex.jsonl" "$SRC/lexcore.jsonl"
python3 -I "$HERE/build_lt.py" "$OUT/pack" "$OUT/ex"

echo "== 5/5 assetlarga koʻchirish"
cd "$APP"
rm -f assets/lx_*.json assets/lf_*.json assets/lv_*.json assets/lr_*.json assets/lz.json assets/li_idx.json assets/lxe_*.json assets/lt_*.json
cp "$OUT/pack"/lx_*.json assets/
cp "$OUT/forms"/lf_*.json assets/
cp "$OUT/index"/*.json assets/
cp "$OUT/ex"/*.json assets/
python3 ext/build.py | tail -1
echo "TAYYOR: $(ls assets/lx_*.json assets/lf_*.json assets/l[vrz]*.json 2>/dev/null | wc -l) fayl, $(du -sh assets | cut -f1)"
