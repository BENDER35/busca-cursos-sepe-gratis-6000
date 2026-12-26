#!/usr/bin/env bash
# Prueba de extremo a extremo de todos los comandos y artefactos publicados.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
TMP="${TMPDIR:-/tmp}/opencode/buscacursos-smoke"
rm -rf "$TMP"; mkdir -p "$TMP"
cd "$RAIZ"

echo "== Python: pruebas unitarias =="
python3 -m unittest discover -s tests

echo "== Python: CLI completa (sobre copia aislada) =="
mkdir -p "$TMP/app"
cp -r buscacursos data docs "$TMP/app/"
rm -f "$TMP/app/data/buscacursos.db"
cd "$TMP/app"
PY="python3 -m buscacursos"
$PY inicializar
$PY verificar
$PY buscar -q "cocina" --fuente sepe | head -5
$PY buscar --descripcion "prácticas" | head -5
$PY curso CUR-SEPE-001 --pdf "$TMP/ficha.pdf" --docx "$TMP/ficha.docx" --csv "$TMP/ficha.csv" --json "$TMP/ficha.json"
pdftotext "$TMP/ficha.pdf" - | grep -q "Curso"
python3 -c "import zipfile; z=zipfile.ZipFile('$TMP/ficha.docx'); assert 'word/document.xml' in z.namelist(); assert len(z.read('word/document.xml'))>500"
head -2 "$TMP/ficha.csv"
$PY exportar --ids CUR-SEPE-001,CUR-GRA-002,CUR-PRI-001 -o "$TMP/seleccion.csv"
[ "$(wc -l < "$TMP/seleccion.csv")" -eq 4 ]
printf '%s' '{"nombre":"Ana","apellidos":"García","dni":"12345678Z","email":"ana@example.es","telefono":"612345678","consentimiento":true}' > "$TMP/datos.json"
$PY inscribir --curso CUR-SEPE-001 --datos "$TMP/datos.json" --exportar "$TMP/inscripcion.pdf"
$PY centros --ccaa "Andalucía" | head -5
$PY actualizar --adaptador json_feed --feed data/feed_ejemplo.json --dry-run
$PY actualizar --adaptador json_feed --feed data/feed_ejemplo.json | tail -6
$PY actualizar --adaptador json_feed --feed data/feed_ejemplo.json | tail -4
$PY verificar
for idioma in es en ast de and eu ca gl; do
  $PY familias --idioma "$idioma" | head -3
done

echo "== Python: GUI Tkinter (si está disponible) y API web =="
python3 -c "
try:
    import tkinter
    print('Tkinter disponible')
except ImportError:
    print('Aviso: Tkinter no disponible en este intérprete (use buscacursos web o interactivo)')
"
python3 -c "
import sys, json, urllib.request
sys.path.insert(0, '$RAIZ')
from buscacursos.store import Store
from buscacursos.web import crear_handler
from http.server import ThreadingHTTPServer
srv = ThreadingHTTPServer(('127.0.0.1', 0), crear_handler(Store('$TMP/app/data/buscacursos.db')))
import threading; threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:%d' % srv.server_port
assert len(json.load(urllib.request.urlopen(base + '/api/cursos?q=cocina'))['items']) > 0
assert json.load(urllib.request.urlopen(base + '/api/verificar'))['ok']
assert b'<html' in urllib.request.urlopen(base + '/').read().lower()
assert urllib.request.urlopen(base + '/export/curso/CUR-SEPE-001/pdf').read().startswith(b'%PDF')
srv.shutdown()
print('API web OK')
"

echo "== Java: JAR =="
java -Dbuscacursos.raiz="$RAIZ" -jar "$RAIZ/dist/buscacursos-java.jar" verificar
java -Dbuscacursos.raiz="$RAIZ" -jar "$RAIZ/dist/buscacursos-java.jar" buscar --q "cocina" | head -4

echo "== .NET: CLI Linux =="
BUSCACURSOS_RAIZ="$RAIZ" "$RAIZ/dist/buscacursos-cli-linux-x64" verificar

echo "== Empaquetados: DEB / RPM / ZIP / APK =="
dpkg-deb --info "$RAIZ/dist/buscacursos-sepe_1.1.0_all.deb" | grep -E "^(Package|Version|Architecture):"
rpm -qpi "$RAIZ/dist/buscacursos-sepe-1.1.0-1.noarch.rpm" | grep -E "^(Name|Version|Architecture):" || true
unzip -t "$RAIZ/dist/buscacursos-sepe-1.1.0-portable.zip" | tail -1
"$HOME/Android/Sdk/build-tools/35.0.0/apksigner" verify "$RAIZ/dist/buscacursos-sepe-android.apk"
"$HOME/Android/Sdk/build-tools/35.0.0/aapt" dump badging "$RAIZ/dist/buscacursos-sepe-android.apk" | grep application-label

echo "== ZIP portátil: ejecución =="
rm -rf "$TMP/portable"
mkdir -p "$TMP/portable"
unzip -q "$RAIZ/dist/buscacursos-sepe-1.1.0-portable.zip" -d "$TMP/portable"
"$TMP/portable/portable/bin/buscacursos" verificar

echo "== DEB: instalación en raíz temporal =="
dpkg-deb -x "$RAIZ/dist/buscacursos-sepe_1.1.0_all.deb" "$TMP/debroot"
PYTHONPATH="$TMP/debroot/usr/share/buscacursos" python3 -m buscacursos verificar

echo "TODAS LAS PRUEBAS DE HUMO HAN PASADO"
