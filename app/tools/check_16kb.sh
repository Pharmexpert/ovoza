#!/bin/bash
# 16 KB xotira sahifasi tekshiruvi (Google Play talabi, Android 15+):
#  1) AAB/APK ichidagi har .so ning LOAD segmentlari 2**14 (0x4000) bilan tekislanganmi (arm64-v8a, x86_64 majburiy);
#  2) bundletool bilan chiqarilgan barcha split APK'lar `zipalign -c -P 16 -v 4` dan o'tadimi.
# Ishlatish: tools/check_16kb.sh <fayl.aab|fayl.apk>
set -e
F=${1:?aab yoki apk}; BT=/home/claude/sdk/build-tools/36.0.0; BTOOL=/home/claude/dl/bundletool.jar
W=$(mktemp -d); trap 'rm -rf $W' EXIT; bad=0
unzip -q -o "$F" '*.so' -d $W/so 2>/dev/null || true
for s in $(find $W/so -name '*.so' | sort); do
  abi=$(basename $(dirname $s)); a=$(readelf -lW $s | awk '/LOAD/{print $NF}' | sort -u | tr '\n' ' ')
  ok=OK; for x in $a; do [ $((x)) -ge 16384 ] || ok=NO; done
  case $abi in arm64-v8a|x86_64) [ $ok = OK ] || bad=1;; *) [ $ok = OK ] || ok="NO (32-bit, talab qilinmaydi)";; esac
  printf '%-12s %-28s %-18s %s\n' "$abi" "$(basename $s)" "$a" "$ok"
done
if [[ "$F" == *.aab ]]; then
  KSP=$(cat keys/pass.txt)
  java -jar $BTOOL build-apks --bundle="$F" --output=$W/s.apks --ks=keys/ovozxat.jks --ks-pass=pass:$KSP --ks-key-alias=ovozxat --key-pass=pass:$KSP 2>&1 | grep -v JAVA_TOOL || true
  mkdir -p $W/apks && unzip -q $W/s.apks -d $W/apks
  n=0; for a in $(find $W/apks -name '*.apk' | sort); do n=$((n+1)); if $BT/zipalign -c -P 16 -v 4 $a > $W/z.log 2>&1; then :; else echo "ZIPALIGN XATO: ${a#$W/apks/}"; tail -3 $W/z.log; bad=1; fi; done
  echo "split APK: $n ta tekshirildi (zipalign -c -P 16 -v 4)"
else
  $BT/zipalign -c -P 16 -v 4 "$F" > $W/z.log 2>&1 && echo "zipalign -P 16: OK" || { echo "zipalign XATO"; bad=1; }
fi
[ $bad = 0 ] && echo "NATIJA: 16 KB MOS" || { echo "NATIJA: MOS EMAS"; exit 1; }
