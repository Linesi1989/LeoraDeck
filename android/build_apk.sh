#!/usr/bin/env bash
set -euo pipefail

PROJ="/home/leonardo/LeoraDeck-Android"
DEV="/home/leonardo/.local/share/android-dev"
export JAVA_HOME="$DEV/jdk17"
export PATH="$JAVA_HOME/bin:$PATH"
JDK="$DEV/jdk17/bin"
BT="$DEV/sdk/build-tools/34.0.0"
PLATFORM="$DEV/sdk/platforms/android-34/android.jar"
BUILD="$PROJ/build"
KS="$PROJ/leoradeck-release.jks"

rm -rf "$BUILD"
mkdir -p "$BUILD/res_compiled" "$BUILD/gen" "$BUILD/classes" "$BUILD/dex"

# 1. Compile resources & link base APK
"$BT/aapt2" compile --dir "$PROJ/res" -o "$BUILD/res_compiled/"
"$BT/aapt2" link \
  -o "$BUILD/unaligned.apk" \
  -I "$PLATFORM" \
  --manifest "$PROJ/AndroidManifest.xml" \
  --java "$BUILD/gen" \
  "$BUILD/res_compiled/"*.flat

# 2. Compile Java -> bytecode -> DEX (API 21+ compatible)
"$JDK/javac" --release 8 -cp "$PLATFORM" -d "$BUILD/classes" \
  "$PROJ/src/org/leoraos/leoradeck/"*.java \
  "$BUILD/gen/org/leoraos/leoradeck/R.java"

"$BT/d8" --min-api 21 --lib "$PLATFORM" --output "$BUILD/dex" \
  "$BUILD/classes/org/leoraos/leoradeck/"*.class

# 3. Package classes.dex into APK & page-align (Android 11-15)
(cd "$BUILD/dex" && zip -q "$BUILD/unaligned.apk" classes.dex)
"$BT/zipalign" -p -f 4 "$BUILD/unaligned.apk" "$BUILD/aligned.apk"

# 4. Sign with persistent local release keystore (v1 + v2 + v3 for Android 5..15)
mkdir -p "$(dirname "$KS")"
if [ ! -f "$KS" ]; then
  "$JDK/keytool" -genkeypair -v -keystore "$KS" -storepass leoradeck2026 -keypass leoradeck2026 \
    -alias leoradeck -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=LeoraOS, OU=LeoraDeck, O=LeoraOS, L=Valencia, C=ES" >/dev/null 2>&1
fi

OUT_APK="$PROJ/LeoraDeck-Android.apk"
"$BT/apksigner" sign \
  --ks "$KS" \
  --ks-pass pass:leoradeck2026 \
  --key-pass pass:leoradeck2026 \
  --ks-key-alias leoradeck \
  --out "$OUT_APK" \
  "$BUILD/aligned.apk"

"$BT/apksigner" verify --verbose "$OUT_APK"

mkdir -p "$HOME/leoos-build/apks" "$HOME/LeoraOS-Web/site/downloads"
cp -f "$OUT_APK" "$HOME/leoos-build/apks/LeoraDeck-Android.apk"
cp -f "$OUT_APK" "$HOME/LeoraOS-Web/site/downloads/LeoraDeck-Android.apk"
ls -lh "$OUT_APK"
echo "LEORADECK_APK_BUILT_AND_SIGNED_OK"
