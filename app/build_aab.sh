#!/bin/bash
# Play uchun AAB: avval ./build_all.sh <ver> <code> (build/ papkasida R8 dex, manifest, lib/<abi> tayyor boʻladi), soʻng ./build_aab.sh <ver>
# 10.0: ikki ABI (arm64-v8a + armeabi-v7a) — Play ABI boʻyicha boʻlib (config split) tarqatadi; mapping.txt ham chiqish papkasida
set -e
VER=${1:?versionName}
# AAB_NAME=Ovoza-Reader — oila ilovalari uchun fayl nomi. Berilmasa PRODUCT dan olinadi
# (PRODUCT=reader → Ovoza-Reader), chunki aks holda oila ilovalari bir-birining faylini bosib ketadi.
if [ -n "${AAB_NAME:-}" ]; then NAME=$AAB_NAME
elif [ -n "${PRODUCT:-}" ] && [ "$PRODUCT" != "ovoza" ]; then
  NAME="Ovoza-$(printf '%s' "$PRODUCT" | sed 's/^./\U&/')"
else NAME=Ovoza; fi
cd "$(dirname "$0")"; ROOT=$(pwd)
SDK=/home/claude/sdk; BT=$SDK/build-tools/36.0.0; AJ=$SDK/platforms/android-36/android.jar
BTOOL=/home/claude/dl/bundletool.jar; OUT=/mnt/user-data/outputs; B=build; M=$B/aab
test -f $B/apk/classes.dex
rm -rf $M; mkdir -p $M/mod/manifest $M/mod/dex $M/mod/root
PLRES=$(for z in $B/play/*.res.zip; do printf -- " -R %s" "$z"; done)
$BT/aapt2 link --proto-format -o $M/proto.zip -I $AJ --manifest $B/AndroidManifest.xml $PLRES -R $B/res.zip --auto-add-overlay
( cd $M/mod && unzip -q ../proto.zip && mv AndroidManifest.xml manifest/ )
cp $B/apk/classes*.dex $M/mod/dex/
cp -r $B/apk/assets $M/mod/assets; mkdir -p $M/mod/lib; cp -r $B/apk/lib/* $M/mod/lib/
rmdir $M/mod/root 2>/dev/null || true
# 11.8: Play Asset Delivery — products/<id>.json «pad»: {"<paket>": {"delivery": "on-demand|fast-follow|install-time", "assets": [glob…]}}
# masalan katta lugʻat «lexpack» (on-demand: birinchi kerak boʻlganda, ext90) va ovoz «voicepack» (fast-follow: oʻrnatilgach darhol).
# Ilova ularni N.asset() / UzTts.openModel() orqali paketdan oʻqiydi (Pad.java). PAD=0 — hammasi asosiy modulda.
MODS=$M/base.zip
PJ=products/${PRODUCT:-ovoza}.json
PKG=$(grep -o 'package="[^"]*"' $B/AndroidManifest.xml | head -1 | cut -d'"' -f2)
if [ "${PAD:-1}" = "1" ] && [ -f $PJ ]; then
  python3 -c "import json;[print(k,v['delivery'],' '.join(v['assets'])) for k,v in json.load(open('$PJ')).get('pad',{}).items()]" > $M/pads.txt
  while read PN DLV GL; do
    mkdir -p $M/$PN/manifest $M/$PN/assets
    for g in $GL; do for f in $M/mod/assets/$g; do [ -f "$f" ] && mv "$f" $M/$PN/assets/; done; done
    [ -n "$(ls -A $M/$PN/assets)" ] || continue
    cat > $M/$PN.xml <<X
<manifest xmlns:android="http://schemas.android.com/apk/res/android" xmlns:dist="http://schemas.android.com/apk/distribution" package="$PKG" split="$PN">
  <dist:module dist:type="asset-pack"><dist:fusing dist:include="true"/><dist:delivery><dist:$DLV/></dist:delivery></dist:module>
</manifest>
X
    $BT/aapt2 link --proto-format -o $M/$PN.proto.zip -I $AJ --manifest $M/$PN.xml
    ( cd $M/$PN && unzip -q ../$PN.proto.zip AndroidManifest.xml -d manifest && zip -q -r -X ../$PN.zip . )
    MODS="$MODS,$M/$PN.zip"
    echo "$PN: $(ls $M/$PN/assets | wc -l) fayl, $(du -sh $M/$PN/assets | cut -f1) → $DLV"
  done < $M/pads.txt
fi
( cd $M/mod && zip -q -r -X ../base.zip . )
cat > $M/config.json <<'J'
{"optimizations":{"splitsConfig":{"splitDimension":[{"value":"ABI","negate":false},{"value":"LANGUAGE","negate":true},{"value":"SCREEN_DENSITY","negate":true}]},"uncompressNativeLibraries":{"enabled":true}},"compression":{"uncompressedGlob":["assets/*.onnx"]}}
J
rm -f $OUT/$NAME-$VER.aab
# 11.19: debug-belgilar AAB ichiga (Play oʻzi oladi) va alohida zip ga
SYMS=""
if [ -d $B/sym ]; then
  for f in $B/sym/*/*.so; do [ -f "$f" ] || continue
    SYMS="$SYMS --metadata-file=com.android.tools.build.debugsymbols/$(basename $(dirname $f))/$(basename $f).dbg:$f"
  done
  rm -f $OUT/$NAME-$VER-native-debug-symbols.zip; ( cd $B/sym && zip -q -r -9 $OUT/$NAME-$VER-native-debug-symbols.zip . )
fi
java -jar $BTOOL build-bundle --modules=$MODS --config=$M/config.json $SYMS --output=$OUT/$NAME-$VER.aab 2>&1 | grep -v JAVA_TOOL || true
KSP=$(cat $ROOT/keys/pass.txt)
jarsigner -keystore $ROOT/keys/ovozxat.jks -storepass "$KSP" -keypass "$KSP" -sigalg SHA256withRSA -digestalg SHA-256 $OUT/$NAME-$VER.aab ovozxat 2>&1 | grep -v JAVA_TOOL || true
jarsigner -verify $OUT/$NAME-$VER.aab 2>&1 | grep -v JAVA_TOOL | head -2
# tekshiruv: AAB dan universal APK yasab, telefon nima olishini koʻrish
rm -f $M/u.apks; java -jar $BTOOL build-apks --bundle=$OUT/$NAME-$VER.aab --output=$M/u.apks --mode=universal --ks=$ROOT/keys/ovozxat.jks --ks-pass=pass:$KSP --ks-key-alias=ovozxat --key-pass=pass:$KSP 2>&1 | grep -v JAVA_TOOL || true
( cd $M && unzip -o -q u.apks universal.apk && $BT/aapt2 dump badging universal.apk | grep -E "^package|native-code" && $BT/apksigner verify --print-certs universal.apk | grep SHA-256 && ls -la universal.apk )
cp $B/mapping.txt $OUT/$NAME-$VER-mapping.txt
ls -la $OUT/$NAME-$VER.aab $OUT/$NAME-$VER-mapping.txt; echo "AAB OK $VER"
