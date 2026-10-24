#!/bin/bash
# UzNorm (Java, ilova) ↔ uznorm.py (kompyuter) bir xilligi: har bir test qatori uchun boʻlaklar va pauzalar solishtiriladi.
set -e; D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
javac -encoding UTF-8 -d $T $D/../../src/uz/ovozxat/UzNorm.java $D/NC.java
for LX in "" "$D/lex.txt"; do
  java -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -cp $T uz.ovozxat.NC $D/cases.txt $LX > $T/j.txt
  python3 - "$D/cases.txt" "$LX" > $T/p.txt <<'P'
import sys, json; sys.path.insert(0, '/home/claude/ttstrain/pc'); import uznorm
if sys.argv[2]: uznorm.set_user(open(sys.argv[2], encoding='utf-8').read())
for l in open(sys.argv[1], encoding='utf-8').read().split('\n'):
    if l.strip(): print(json.dumps([[c.replace('"', ''), p] for c, p in uznorm.clauses(l)], ensure_ascii=False, separators=(',', ':')))
P
  n=$(wc -l < $T/j.txt); d=$(diff <(python3 -c "import sys,json;[print(json.dumps(json.loads(l),ensure_ascii=False)) for l in open('$T/j.txt')]") <(python3 -c "import sys,json;[print(json.dumps(json.loads(l),ensure_ascii=False)) for l in open('$T/p.txt')]") | grep -c '^<' || true)
  echo "lugʻat=${LX:+ha}${LX:-yoʻq}: $n qator, farq: $d"; [ "$d" = 0 ] || diff <(cat $T/j.txt) <(cat $T/p.txt) | head -6
done
grep -q "йевропа фармакопеяси\|европа фармакопеяси" <(java -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -cp $T uz.ovozxat.NC $D/cases.txt $D/lex.txt) && echo "lugʻat qoʻllandi ✓"
