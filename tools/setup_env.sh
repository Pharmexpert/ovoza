#!/bin/bash
# Ovoza: yangi bulut sessiyasida yig'ish muhitini tiklash.
# Natija: /home/claude/{sdk,vosk,jna,ort,jump3r,dl} va /home/claude/app -> <repo>/app (build_all.sh shu yo'llarni kutadi).
# Foydalanish:  bash tools/setup_env.sh            # SDK + kutubxonalar
#               OVOZA_SECRETS_PASS=... bash tools/setup_env.sh   # + imzo kalitlari (secrets.tar.gz.enc ochiladi)
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd); H=/home/claude
mkdir -p $H/dl
# 1) Android SDK: build-tools 36.0.0 + platform android-36
if [ ! -f $H/sdk/platforms/android-36/android.jar ]; then
  cd $H/dl; [ -f cmdtools.zip ] || curl -sSLo cmdtools.zip https://dl.google.com/android/repository/commandlinetools-linux-13114758_latest.zip
  rm -rf $H/sdk/cmdline-tools; mkdir -p $H/sdk/cmdline-tools; unzip -q cmdtools.zip -d $H/sdk/cmdline-tools; mv $H/sdk/cmdline-tools/cmdline-tools $H/sdk/cmdline-tools/latest
  yes | $H/sdk/cmdline-tools/latest/bin/sdkmanager --sdk_root=$H/sdk --licenses >/dev/null || true
  $H/sdk/cmdline-tools/latest/bin/sdkmanager --sdk_root=$H/sdk "build-tools;36.0.0" "platforms;android-36"
fi
# 2) Kutubxonalar (third_party/ dan): AAR -> papka (classes.jar + jni/*.so)
unpack() { local n=$1 f=$2; [ -f $H/$n/classes.jar ] && return 0; rm -rf $H/$n; mkdir -p $H/$n; (cd $H/$n && unzip -qo "$f"); }
unpack ort   $REPO/third_party/ort-1.30.0.aar
unpack vosk  $REPO/third_party/vosk-android-0.3.75.aar
unpack jna   $REPO/third_party/jna-5.18.1.aar
mkdir -p $H/jump3r; cp $REPO/third_party/jump3r-1.0.5.jar $H/jump3r/classes.jar
cp $REPO/third_party/bundletool.jar $H/dl/bundletool.jar
# 3) /home/claude/app -> repo/app
[ -e $H/app ] || ln -s $REPO/app $H/app
mkdir -p /mnt/user-data/outputs 2>/dev/null || true
# 4) Maxfiy fayllar (ixtiyoriy): imzo kaliti, server tokeni
if [ -n "${OVOZA_SECRETS_PASS:-}" ]; then
  T=$(mktemp -d); openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:OVOZA_SECRETS_PASS -in ${OVOZA_SECRETS_FILE:-$REPO/secrets-2026-11.tar.gz.enc} | tar -xz -C $T
  mkdir -p $REPO/app/keys; cp $T/sec/ovozxat.jks $T/sec/pass.txt $REPO/app/keys/; cp $T/sec/grant_ec.pem $T/sec/upload_certificate.pem $REPO/app/keys/ 2>/dev/null || true
  install -m 600 $T/sec/train.token $H/.ovoza_train_token
  [ -f $T/sec/runpod.key ] && install -m 600 $T/sec/runpod.key ~/.runpod_key
  [ -f $T/sec/play_sa.json ] && install -m 600 $T/sec/play_sa.json ~/.play_sa.json
  pip install -q --break-system-packages google-api-python-client google-auth requests 2>/dev/null || true
  rm -rf $T
  echo "kalitlar: app/keys/, server tokeni: ~/.ovoza_train_token"
fi
echo "TAYYOR: cd $H/app && python3 ext/build.py && ./build_all.sh <versiya> <kod>"

# 11.15: veb platforma — TTS/ASR uchun Python kutubxonalari (qa/tdec148 ham onnx talab qiladi)
pip install -q --break-system-packages onnx onnxruntime "sherpa-onnx==1.13.8" 2>/dev/null || \
  pip install -q onnx onnxruntime "sherpa-onnx==1.13.8" || echo "ogohlantirish: onnx/sherpa-onnx oʻrnatilmadi"
