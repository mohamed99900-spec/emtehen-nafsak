#!/bin/bash
# build_subject.sh <html> <package> <label> <outname>
# Builds a signed APK from the shared WebView shell with a given subject HTML.
set -e
HTML="$1"; PKG="$2"; LABEL="$3"; OUTNAME="$4"
SDK=/downloads/android-sdk
BT=$SDK/bt/android-14
JB=$SDK/jdk-11.0.33.1+1/bin
AJ=$SDK/pf/android-34/android.jar
SRC=/downloads/android/app
OUT=/downloads/android
SLUG=$(echo "$PKG" | tr '.' '_')
WK=/downloads/android/wk_$SLUG

rm -rf "$WK"; mkdir -p "$WK"
cp -r "$SRC/res" "$SRC/assets" "$WK"/
# launcher icon: one artwork for every subject, all densities, no crop
for d in mdpi hdpi xhdpi xxhdpi xxxhdpi; do
  cp "$OUT/icons/ic_$d.png" "$WK/res/mipmap-$d/ic_launcher.png"
done
mkdir -p "$WK/src"
# java sources: rewrite package + move under new path
PKGPATH=$(echo "$PKG" | tr '.' '/')
mkdir -p "$WK/src/$PKGPATH"
for f in $(find "$SRC/src" -name '*.java'); do
  sed "s/^package com\.mohamedfarag\.emtehennafsak;/package $PKG;/" "$f" > "$WK/src/$PKGPATH/$(basename "$f")"
done
# manifest
sed -e "s/package=\"com\.mohamedfarag\.emtehennafsak\"/package=\"$PKG\"/" \
    -e 's/android:versionCode="[0-9]*"/android:versionCode="1"/' \
    -e 's/android:versionName="[^"]*"/android:versionName="1.0"/' \
    "$SRC/AndroidManifest.xml" > "$WK/AndroidManifest.xml"
# label
printf '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="app_name">%s</string>\n</resources>\n' "$LABEL" > "$WK/res/values/strings.xml"
# app html
cp "$HTML" "$WK/assets/index.html"

cd "$WK"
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
rm -f "$OUT/$OUTNAME.apk" "$OUT/$OUTNAME.apk.idsig"
"$BT/apksigner" sign --ks "$OUT/keystore.jks" --ks-key-alias emtehen \
  --ks-pass env:KS_PASS --key-pass env:KS_PASS \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out "$OUT/$OUTNAME.apk" build/aligned.apk
echo "== done =="
ls -l "$OUT/$OUTNAME.apk"
