#!/bin/bash
# Ovoza build (10.0): ./build_all.sh <versionName> [versionCode]
#   VARIANT=test  — alohida sinov ilovasi (uz.ovoza.test, «Ovoza Test»), WebView debugging yoqiq
#   ABIS="arm64-v8a"  — faqat 64-bit (test APK kichik boʻlsin uchun); odatiy: arm64-v8a + armeabi-v7a
#   LITE=1        — modelsiz kichik APK
#   PRODUCT=reader — ilovalar oilasidan bittasi (products/<id>.json: paket, nom, rang, boʻlimlar, keraksiz assets)
# Jarayon: AAR/JAR kutubxonalar (libs/*) nom boʻyicha dedupe (eng yuqori versiya) → aapt2 → javac → R8 (proguard/ovoza.pro,
# mapping.txt) → .so (ikki ABI, siqilmagan, extractNativeLibs=false) → zipalign -P 16 → apksigner.
set -e
VER=${1:?versionName}
CODE=${2:-$(( $(echo "$VER" | awk -F. '{print $1*10+$2}') + 6 ))}
cd "$(dirname "$0")"
ROOT=$(pwd)
SDK=/home/claude/sdk
BT=$SDK/build-tools/36.0.0
AJ=$SDK/platforms/android-36/android.jar
LIBS=/home/claude/ort/classes.jar:/home/claude/jump3r/classes.jar
OUT=/mnt/user-data/outputs
ABIS=${ABIS:-"arm64-v8a armeabi-v7a"}
B=build; rm -rf $B; mkdir -p $B/res $B/gen $B/cls $B/apk/lib

sed -e "s/android:versionCode=\"[0-9]*\"/android:versionCode=\"$CODE\"/" \
    -e "s/android:versionName=\"[^\"]*\"/android:versionName=\"$VER\"/" AndroidManifest.xml > $B/AndroidManifest.xml
# VARIANT=test: alohida ilova sifatida (uz.ovoza.test, «Ovoza Test») — eski imzoli Ovozxat bilan yonma-yon oʻrnatiladi
SRC=src; NAME=Ovoza-$VER
if [ "$VARIANT" = "test" ]; then
  sed -i -e 's/package="uz.ovoza"/package="uz.ovoza.test"/' -e 's/android:authorities="uz.ovoza.audio"/android:authorities="uz.ovoza.test.audio"/' \
         -e 's/android:label="Ovoza"/android:label="Ovoza Test"/g' -e 's/"uz.ovoza.REMIND"/"uz.ovoza.test.REMIND"/' $B/AndroidManifest.xml
  rm -rf $B/src && cp -r src $B/src && SRC=$B/src
  sed -i 's/"uz.ovoza.audio"/"uz.ovoza.test.audio"/' $B/src/uz/ovozxat/AudioProvider.java
  sed -i 's/"uz.ovoza.REMIND"/"uz.ovoza.test.REMIND"/g' $B/src/uz/ovozxat/Reminder.java
  NAME=Ovoza-Test-$VER
fi

# PRODUCT=<id>: Ovoza oilasidagi alohida ilova (uz.ovoza.<id>) — products/<id>.json
PRODUCT=${PRODUCT:-ovoza}; RES=res
if [ "$PRODUCT" != "ovoza" ]; then
  PJ=products/$PRODUCT.json; test -f $PJ
  pj(){ python3 -c "import json,sys;print(json.load(open('$PJ'))[sys.argv[1]])" "$1"; }
  PKG=$(pj package); LBL=$(pj label); BRAND=$(pj brand)
  # avval "uz.ovoza.<amal>" satrlari (authority, intent amallari), soʻng paketning oʻzi — ikki ilova yonma-yon oʻrnatilganda toʻqnashmasin
  sed -i -e "s/\"uz\.ovoza\./\"$PKG./g" -e "s/package=\"uz\.ovoza\"/package=\"$PKG\"/" -e "s/android:label=\"Ovoza\"/android:label=\"$LBL\"/g" $B/AndroidManifest.xml
  # 11.12: kalendar ruxsatlari faqat "calendar": true boʻlgan ilovada (Ovoza Diary)
  if grep -q '"calendar": *true' $PJ; then sed -i 's#<uses-permission android:name="android.permission.VIBRATE"/>#&\n    <uses-permission android:name="android.permission.READ_CALENDAR"/>\n    <uses-permission android:name="android.permission.WRITE_CALENDAR"/>#' $B/AndroidManifest.xml; fi
  if [ "$SRC" = "src" ]; then rm -rf $B/src && cp -r src $B/src && SRC=$B/src; fi
  grep -rl '"uz\.ovoza\.' $SRC | xargs -r sed -i "s/\"uz\.ovoza\./\"$PKG./g"
  rm -rf $B/resp && cp -r res $B/resp && RES=$B/resp
  sed -i "s/<color name=\"brand\">[^<]*</<color name=\"brand\">$BRAND</" $RES/values/colors.xml
  NAME=$(echo "$LBL" | tr ' ' '-')-$VER; [ "$VARIANT" = "test" ] && NAME=$(echo "$LBL" | tr ' ' '-')-Test-$VER
  echo "Mahsulot: $PRODUCT · $PKG · «$LBL» · $BRAND"
fi

# ---------- Kutubxonalar: libs/{play,ocr,cred,webkit}/*.aar|*.jar ----------
# Bir xil artefakt turli papkalarda turli versiyada boʻlishi mumkin (masalan, play-services-basement 18.9.0 va 18.4.0,
# core 1.2.0 va 1.15.0). Nom boʻyicha guruhlab, eng yuqori versiyasi olinadi; «-jvm» qoʻshimchali nom (annotation-jvm,
# collection-jvm) oddiy nom bilan bir xil artefakt hisoblanadi (ikkalasi ham bir xil klasslarni beradi).
PL=$B/play; mkdir -p $PL; PLRES=""; PKGS=""; PLJARS=""; PGS=""
ls libs/*/*.aar libs/*/*.jar 2>/dev/null | while read f; do
  b=$(basename "$f"); n=$(echo "$b" | sed -E 's/-[0-9].*$//; s/-jvm$//'); v=$(echo "$b" | sed -E 's/^.*-([0-9][^/]*)\.(aar|jar)$/\1/')
  echo "$n|$v|$f"
done | sort -t'|' -k1,1 -k2,2V > $B/libs_all.txt
# har nom uchun oxirgi (eng yuqori versiya) qator
awk -F'|' '{last[$1]=$0} END{for(k in last)print last[k]}' $B/libs_all.txt | sort > $B/libs_sel.txt
echo "Kutubxonalar: $(wc -l < $B/libs_all.txt) artefakt → $(wc -l < $B/libs_sel.txt) tanlandi (dedupe)"
while IFS='|' read n v f; do
  case "$f" in
    *.aar)
      d=$PL/$n; mkdir -p $d; (cd $d && unzip -q -o $ROOT/$f)
      pk=$(grep -o 'package="[^"]*"' $d/AndroidManifest.xml | head -1 | cut -d'"' -f2)
      [ -s $d/R.txt ] && PKGS="$PKGS:$pk"
      if [ -d $d/res ] && [ -n "$(ls -A $d/res)" ]; then $BT/aapt2 compile --dir $d/res -o $PL/$n.res.zip; PLRES="$PLRES -R $PL/$n.res.zip"; fi
      [ -f $d/classes.jar ] && PLJARS="$PLJARS:$d/classes.jar"
      [ -f $d/proguard.txt ] && PGS="$PGS --pg-conf $d/proguard.txt"
      for abi in $ABIS; do if [ -d $d/jni/$abi ]; then mkdir -p $B/apk/lib/$abi; cp $d/jni/$abi/*.so $B/apk/lib/$abi/; fi; done ;;
    *.jar)
      if unzip -l "$f" | grep -q "\.class$"; then
        PLJARS="$PLJARS:$ROOT/$f"
        # JAR ichidagi META-INF/proguard/*.pro qoidalari (kotlin-stdlib va h.k.)
        if unzip -l "$f" | grep -q "META-INF/proguard/"; then mkdir -p $PL/pg_$n; (cd $PL/pg_$n && unzip -q -o $ROOT/$f 'META-INF/proguard/*'); for p in $PL/pg_$n/META-INF/proguard/*.pro; do PGS="$PGS --pg-conf $p"; done; fi
      fi ;;
  esac
done < $B/libs_sel.txt
PLJARS=${PLJARS#:}; PKGS=${PKGS#:}
$BT/aapt2 compile --dir $RES -o $B/res.zip
$BT/aapt2 link -o $B/base.apk -I $AJ --manifest $B/AndroidManifest.xml $PLRES -R $B/res.zip --java $B/gen --custom-package uz.ovozxat --extra-packages $PKGS --auto-add-overlay

find $SRC $B/gen -name "*.java" > $B/srcs.txt
javac -source 17 -target 17 -nowarn -Xlint:none -encoding UTF-8 -d $B/cls -cp "$AJ:$LIBS:$PLJARS" @$B/srcs.txt 2>&1 | grep -v "JAVA_TOOL_OPTIONS\|^Note:" || true
test -f $B/cls/uz/ovozxat/MainActivity.class

# ---------- R8 (shrink + obfuscate; test va release bir xil) ----------
# proguard/ovoza.pro — JS koʻprigi, JNI/JNA kutubxonalari, Billing, Credentials saqlanadi; mapping.txt Play Console uchun
PGV=""; [ "$VARIANT" = "test" ] && PGV="--pg-conf proguard/test.pro"
(cd $B/cls && jar cf ../app.jar .) 2>&1 | grep -v JAVA_TOOL || true
java -cp $BT/lib/d8.jar com.android.tools.r8.R8 --release --min-api 26 --lib $AJ \
  --pg-conf proguard/ovoza.pro $PGV $PGS --pg-map-output $B/mapping.txt \
  --output $B/apk $B/app.jar $(echo $LIBS:$PLJARS | tr ':' ' ') > $B/r8.log 2>&1 || true
grep -i "^Error\|^Warning: Missing\|Compilation failed\|Exception" $B/r8.log | head -20 || true
test -f $B/apk/classes.dex || { echo "R8 XATO — build/r8.log"; tail -30 $B/r8.log; exit 1; }
echo "R8 OK: $(ls $B/apk/*.dex | wc -l) dex, mapping $(wc -l < $B/mapping.txt) qator"
cp $B/mapping.txt $OUT/$NAME-mapping.txt

cp -r assets $B/apk/assets
# QA vaqtinchalik fayllari (assets/_t101_*.html va h.k.) hech qachon paketga tushmasligi kerak —
# 11.17.0 (167) relizida ular 6 MB boʻlib Play'ga chiqib ketgan edi
rm -f $B/apk/assets/_*
# mahsulot: oʻz interfeysi (OVZ_PRODUCT) bilan index.html qayta yigʻiladi; keraksiz katta fayllar olib tashlanadi
if [ "$PRODUCT" != "ovoza" ]; then
  # OVZ_VER: ichki «Brauzer versiyasi» yozuvi build bilan bir xil boʻlsin (11.18)
  OVZ_VER=$VER PRODUCT=$PRODUCT OUT_HTML=$B/apk/assets/index.html python3 ext/build.py
  for g in $(python3 -c "import json;print(' '.join(json.load(open('$PJ')).get('dropAssets',[])))"); do rm -f $B/apk/assets/$g; done
fi
# LITE=1: modelsiz kichik APK (<30 MB) — oʻzbekcha oflayn ovoz fayllari ilovada «fayldan oʻrnatish» orqali qoʻshiladi
if [ "$LITE" = "1" ]; then find $B/apk/assets -maxdepth 1 -name "*.onnx" ! -name "silero_vad.onnx" -delete; NAME=$NAME-lite; fi
for abi in $ABIS; do mkdir -p $B/apk/lib/$abi; cp /home/claude/ort/jni/$abi/*.so $B/apk/lib/$abi/; cp /home/claude/tiny/$abi/libtinyasr_jni.so $B/apk/lib/$abi/; done
# 11.19: nativ kutubxonalardan debug-belgilar olib tashlanadi (arm64 da ≈4,5 MB tejaladi —
# .so siqilmagan holda saqlangani uchun bu toʻgʻridan-toʻgʻri oʻrnatish hajmi). Asl nusxalar
# $B/sym da qoladi: build_aab.sh ularni AAB ga (BUNDLE-METADATA) va alohida zip ga qoʻyadi,
# shunda Play sboy hisobotlarini ochib bera oladi.
STRIP=$(ls /home/claude/sdk/ndk/*/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip 2>/dev/null | tail -1)
rm -rf $B/sym
if [ -n "$STRIP" ]; then
  for abi in $ABIS; do mkdir -p $B/sym/$abi
    for so in $B/apk/lib/$abi/*.so; do
      if "$STRIP" --strip-unneeded -o $so.tmp $so 2>/dev/null && [ $(( $(stat -c%s $so) - $(stat -c%s $so.tmp) )) -gt 4096 ]; then   # allaqachon tozalangan kutubxona (ORT) oʻtkazib yuboriladi
        cp $so $B/sym/$abi/; mv $so.tmp $so
      else rm -f $so.tmp; fi
    done
  done
fi
cp $B/base.apk $B/unsigned.apk
# .onnx va .so siqilmaydi (extractNativeLibs=false — .so toʻgʻridan-toʻgʻri APK dan yuklanadi, 16 KB tekislash)
( cd $B/apk && zip -q -r -X -n .onnx:.so ../unsigned.apk classes.dex assets lib )
$BT/zipalign -f -P 16 4 $B/unsigned.apk $B/aligned.apk
KS=$ROOT/keys/ovozxat.jks; KSP=$(cat $ROOT/keys/pass.txt)
$BT/apksigner sign --ks $KS --ks-pass pass:$KSP --key-pass pass:$KSP --ks-key-alias ovozxat --out $OUT/$NAME.apk $B/aligned.apk 2>&1 | grep -v JAVA_TOOL || true
$BT/apksigner verify $OUT/$NAME.apk 2>&1 | grep -v JAVA_TOOL || true
$BT/zipalign -c -P 16 4 $OUT/$NAME.apk && echo "ALIGN OK"
$BT/aapt2 dump badging $OUT/$NAME.apk | grep -E "^package|native-code"
ls -la $OUT/$NAME.apk
echo "BUILD OK $VER ($CODE) ABIS=[$ABIS]"
