#!/usr/bin/env bash
# Construye todos los artefactos de BuscaCursos SEPE en dist/
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"
DIST="$RAIZ/dist"
STAGE="${TMPDIR:-/tmp}/opencode/buscacursos-stage"
VERSION="1.1.0"
mkdir -p "$DIST"
rm -rf "$STAGE"; mkdir -p "$STAGE"

echo "== 1/8 Pruebas del núcleo Python =="
python3 -m unittest discover -s tests >/dev/null
echo "   OK"

echo "== 2/8 Compilando edición Java (Swing + CLI) =="
(cd apps/java && mvn -q package)
cp apps/java/target/buscacursos-java.jar "$DIST/buscacursos-java.jar"

echo "== 3/8 Publicando edición .NET (CLI multi-RID + GUI WinForms) =="
for rid in linux-x64 win-x64 osx-x64 osx-arm64; do
  dotnet publish apps/dotnet/BuscaCursos.Cli/BuscaCursos.Cli.csproj -c Release -r "$rid" \
    -o "$STAGE/dotnet-$rid" >/dev/null
done
dotnet publish apps/dotnet/BuscaCursos.WinForms/BuscaCursos.WinForms.csproj -c Release -r win-x64 \
  -o "$STAGE/dotnet-win-gui" >/dev/null
cp "$STAGE/dotnet-linux-x64/buscacursos-cli" "$DIST/buscacursos-cli-linux-x64"
cp "$STAGE/dotnet-win-x64/buscacursos-cli.exe" "$DIST/buscacursos-cli-win-x64.exe"
cp "$STAGE/dotnet-osx-x64/buscacursos-cli" "$DIST/buscacursos-cli-osx-x64"
cp "$STAGE/dotnet-osx-arm64/buscacursos-cli" "$DIST/buscacursos-cli-osx-arm64"
cp "$STAGE/dotnet-win-gui/buscacursos-gui.exe" "$DIST/buscacursos-gui-win-x64.exe"

echo "== 4/8 Compilando APK Android =="
bash apps/android/apk/build_apk.sh "$DIST/buscacursos-sepe-android.apk" >/dev/null
cp apps/android/termux/install-termux.sh "$DIST/buscacursos-termux-install.sh"

echo "== 5/8 Generando paquetes .deb y .rpm =="
bash scripts/build_deb.sh "$DIST/buscacursos-sepe_${VERSION}_all.deb" >/dev/null
if command -v rpmbuild >/dev/null 2>&1; then
  bash scripts/build_rpm.sh >/dev/null
  echo "   RPM OK"
else
  echo "   rpmbuild no disponible, se omite RPM"
fi

echo "== 6/8 Preparando paquete portátil =="
PORT="$STAGE/portable"
mkdir -p "$PORT"
cp -r buscacursos data docs bin tests "$PORT/" 2>/dev/null || true
cp README.md GUIA_DIDACTICA.md LICENSE buscacursos.desktop "$PORT/" 2>/dev/null || true
cp "$DIST/buscacursos-java.jar" "$PORT/"
chmod +x "$PORT/bin/buscacursos" "$PORT/bin/buscacursos.command"

echo "== 7/8 Creando ZIP y TAR.GZ =="
rm -rf "$STAGE"/dotnet-*
rm -f "$DIST/buscacursos-sepe-${VERSION}-portable.zip" "$DIST/buscacursos-sepe-${VERSION}-portable.tar.gz"
(cd "$STAGE" && zip -qr "$DIST/buscacursos-sepe-${VERSION}-portable.zip" portable)
(cd "$STAGE" && tar -czf "$DIST/buscacursos-sepe-${VERSION}-portable.tar.gz" portable)

echo "== 8/8 Resumen de dist/ =="
ls -lh "$DIST"
echo "Todos los artefactos se han generado correctamente."
