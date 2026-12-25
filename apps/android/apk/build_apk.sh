#!/usr/bin/env bash
# Compila el APK offline de BuscaCursos SEPE usando solo el Android SDK (sin Gradle).
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/../../.." && pwd)"
APK_DIR="$(cd "$(dirname "$0")" && pwd)"
ANDROID_SDK="${ANDROID_SDK:-$HOME/Android/Sdk}"
PLATFORM="${ANDROID_PLATFORM:-android-35}"
BUILD_TOOLS="${ANDROID_BUILD_TOOLS:-35.0.0}"
ANDROID_JAR="$ANDROID_SDK/platforms/$PLATFORM/android.jar"
BT="$ANDROID_SDK/build-tools/$BUILD_TOOLS"
OUT="${1:-$RAIZ/dist/buscacursos-sepe-android.apk}"

for herramienta in aapt2 d8 zipalign apksigner; do
  [ -x "$BT/$herramienta" ] || { echo "Falta $BT/$herramienta (configure ANDROID_SDK)"; exit 1; }
done
[ -f "$ANDROID_JAR" ] || { echo "Falta $ANDROID_JAR"; exit 1; }

TMP="${TMPDIR:-/tmp}/opencode/buscacursos-apk-build"
rm -rf "$TMP"; mkdir -p "$TMP/classes" "$TMP/dex" "$TMP/assets" "$(dirname "$OUT")"
cp -r "$APK_DIR/assets/." "$TMP/assets/"
for f in cursos.json centros.json familias.json feed_ejemplo.json; do
  cp "$RAIZ/data/$f" "$TMP/assets/"
done

echo "[1/6] Compilando recursos con aapt2..."
mkdir -p "$TMP/res/values" "$TMP/compiled"
cp "$APK_DIR"/res/values/*.xml "$TMP/res/values/"
"$BT/aapt2" compile --dir "$TMP/res" -o "$TMP/compiled"
"$BT/aapt2" link \
  --manifest "$APK_DIR/AndroidManifest.xml" \
  -I "$ANDROID_JAR" \
  -A "$TMP/assets" \
  "$TMP/compiled"/* \
  --min-sdk-version 24 --target-sdk-version 35 \
  --version-code 1 --version-name 1.0.0 \
  -o "$TMP/unsigned.apk"

echo "[2/6] Compilando Java..."
javac --release 17 -encoding UTF-8 -cp "$ANDROID_JAR" \
  -d "$TMP/classes" "$APK_DIR"/src/com/buscacursos/*.java

echo "[3/6] Convirtiendo a DEX..."
"$BT/d8" --release --min-api 24 --output "$TMP/dex" "$TMP/classes/com/buscacursos"/*.class

echo "[4/6] Añadiendo classes.dex al APK..."
(cd "$TMP/dex" && zip -q "$TMP/unsigned.apk" classes.dex)

echo "[5/6] Alineando con zipalign..."
"$BT/zipalign" -f -p 4 "$TMP/unsigned.apk" "$TMP/aligned.apk"

echo "[6/6] Firmando con certificado de depuración..."
KS="$TMP/debug.keystore"
if ! command -v keytool >/dev/null; then
  echo "Falta keytool (JDK); no se puede firmar el APK"; exit 1
fi
keytool -genkeypair -keystore "$KS" -alias buscacursos -keyalg RSA -keysize 2048 \
  -validity 10000 -dname "CN=BuscaCursos SEPE, OU=Formacion, O=Comunidad, C=ES" \
  -storepass android -keypass android >/dev/null 2>&1
"$BT/apksigner" sign --ks "$KS" --ks-key-alias buscacursos \
  --ks-pass pass:android --key-pass pass:android \
  --out "$OUT" "$TMP/aligned.apk"

"$BT/apksigner" verify --print-certs "$OUT" | head -6
rm -f "$OUT.idsig"
ls -lh "$OUT"
echo "APK listo: $OUT"
