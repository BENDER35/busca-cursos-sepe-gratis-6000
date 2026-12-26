#!/usr/bin/env bash
# Genera el paquete Debian/Ubuntu (.deb) de BuscaCursos SEPE.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="1.1.0"
OUT="${1:-$RAIZ/dist/buscacursos-sepe_${VERSION}_all.deb}"
TMP="${TMPDIR:-/tmp}/opencode/buscacursos-deb"
rm -rf "$TMP"
mkdir -p "$TMP/DEBIAN" "$TMP/usr/bin" "$TMP/usr/share/buscacursos" \
         "$TMP/usr/share/applications" "$TMP/usr/share/doc/buscacursos"
mkdir -p "$(dirname "$OUT")"

cat > "$TMP/DEBIAN/control" <<EOF
Package: buscacursos-sepe
Version: $VERSION
Section: education
Priority: optional
Architecture: all
Depends: python3 (>= 3.9)
Maintainer: BuscaCursos SEPE <buscacursos@example.org>
Description: Buscador de cursos del SEPE, gratuitos y privados
 Aplicación multiplataforma para buscar cursos de formación para el empleo
 del SEPE, oferta gratuita y formación privada en España, consultar el
 catálogo de centros, exportar fichas a PDF/DOCX/CSV (selección múltiple),
 realizar una preinscripción local y actualizar los datos desde feeds.
 Incluye interfaz gráfica (Tkinter), interfaz web local, CLI/TUI y
 documentación de las 26 familias profesionales en 8 idiomas.
EOF

cp -r "$RAIZ/buscacursos" "$TMP/usr/share/buscacursos/"
cp -r "$RAIZ/data" "$TMP/usr/share/buscacursos/"
cp -r "$RAIZ/docs" "$TMP/usr/share/buscacursos/" 2>/dev/null || true
[ -f "$RAIZ/README.md" ] && cp "$RAIZ/README.md" "$TMP/usr/share/buscacursos/"
[ -f "$RAIZ/GUIA_DIDACTICA.md" ] && cp "$RAIZ/GUIA_DIDACTICA.md" "$TMP/usr/share/buscacursos/"
cp "$RAIZ/buscacursos.desktop" "$TMP/usr/share/applications/buscacursos.desktop"

cat > "$TMP/usr/bin/buscacursos" <<'EOF'
#!/usr/bin/env sh
export PYTHONPATH="/usr/share/buscacursos${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m buscacursos "$@"
EOF
chmod 755 "$TMP/usr/bin/buscacursos"
[ -f "$RAIZ/README.md" ] && cp "$RAIZ/README.md" "$TMP/usr/share/doc/buscacursos/README.md" || true
[ -f "$RAIZ/GUIA_DIDACTICA.md" ] && cp "$RAIZ/GUIA_DIDACTICA.md" "$TMP/usr/share/doc/buscacursos/GUIA_DIDACTICA.md" || true

dpkg-deb --root-owner-group --build "$TMP" "$OUT"
dpkg-deb --info "$OUT" | head -20
echo "DEB generado: $OUT"
