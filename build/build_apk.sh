#!/bin/bash
set -e
SDK=/downloads/android-sdk
BT=$SDK/bt/android-14
JB=$SDK/jdk-11.0.33.1+1/bin
AJ=$SDK/pf/android-34/android.jar
APP=/downloads/android/app
OUT=/downloads/android

cd "$APP"
rm -rf build
mkdir -p build/gen build/classes build/dex

echo "== aapt2 compile =="
"$BT/aapt2" compile --dir res -o build/res.zip

echo "== aapt2 link =="
"$BT/aapt2" link -o build/base.apk -I "$AJ" --manifest AndroidManifest.xml \
  -R build/res.zip -A assets --java build/gen --auto-add-overlay

echo "== javac =="
"$JB/javac" -source 8 -target 8 -nowarn -encoding UTF-8 -bootclasspath "$AJ" -d build/classes \
  $(find src build/gen -name '*.java')

echo "== jar =="
(cd build/classes && "$JB/jar" cf ../classes.jar .)

echo "== d8 =="
"$BT/d8" --lib "$AJ" --min-api 21 --output build/dex build/classes.jar

echo "== pack dex =="
cp build/base.apk build/unaligned.apk
(cd build && zip -q -j unaligned.apk dex/classes.dex)

echo "== zipalign =="
"$BT/zipalign" -f -p 4 build/unaligned.apk build/aligned.apk

echo "== sign =="
rm -f "$OUT/emtehen-nafsak.apk" "$OUT/emtehen-nafsak.apk.idsig"
"$BT/apksigner" sign --ks "$OUT/keystore.jks" --ks-key-alias emtehen \
  --ks-pass env:KS_PASS --key-pass env:KS_PASS \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out "$OUT/emtehen-nafsak.apk" build/aligned.apk

echo "== done =="
ls -l "$OUT/emtehen-nafsak.apk"
