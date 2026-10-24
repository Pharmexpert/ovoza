#!/bin/bash
# Play uchun AAB: avval ./build_all.sh <ver> <code> (build/ papkasida R8 dex, manifest, lib/<abi> tayyor boʻladi), soʻng ./build_aab.sh <ver>
# 10.0: ikki ABI (arm64-v8a + armeabi-v7a) — Play ABI boʻyicha boʻlib (config split) tarqatadi; mapping.txt ham chiqish papkasida
set -e
VER=${1:?versionName}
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
( cd $M/mod && zip -q -r -X ../base.zip . )
cat > $M/config.json <<'J'
{"optimizations":{"splitsConfig":{"splitDimension":[{"value":"ABI","negate":false},{"value":"LANGUAGE","negate":true},{"value":"SCREEN_DENSITY","negate":true}]},"uncompressNativeLibraries":{"enabled":true}},"compression":{"uncompressedGlob":["assets/*.onnx"]}}
J
rm -f $OUT/Ovoza-$VER.aab
java -jar $BTOOL build-bundle --modules=$M/base.zip --config=$M/config.json --output=$OUT/Ovoza-$VER.aab 2>&1 | grep -v JAVA_TOOL || true
KSP=$(cat $ROOT/keys/pass.txt)
jarsigner -keystore $ROOT/keys/ovozxat.jks -storepass "$KSP" -keypass "$KSP" -sigalg SHA256withRSA -digestalg SHA-256 $OUT/Ovoza-$VER.aab ovozxat 2>&1 | grep -v JAVA_TOOL || true
jarsigner -verify $OUT/Ovoza-$VER.aab 2>&1 | grep -v JAVA_TOOL | head -2
# tekshiruv: AAB dan universal APK yasab, telefon nima olishini koʻrish
rm -f $M/u.apks; java -jar $BTOOL build-apks --bundle=$OUT/Ovoza-$VER.aab --output=$M/u.apks --mode=universal --ks=$ROOT/keys/ovozxat.jks --ks-pass=pass:$KSP --ks-key-alias=ovozxat --key-pass=pass:$KSP 2>&1 | grep -v JAVA_TOOL || true
( cd $M && unzip -o -q u.apks universal.apk && $BT/aapt2 dump badging universal.apk | grep -E "^package|native-code" && $BT/apksigner verify --print-certs universal.apk | grep SHA-256 && ls -la universal.apk )
cp $B/mapping.txt $OUT/Ovoza-$VER-mapping.txt
ls -la $OUT/Ovoza-$VER.aab $OUT/Ovoza-$VER-mapping.txt; echo "AAB OK $VER"
