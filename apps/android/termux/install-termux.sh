#!/data/data/com.termux/files/usr/bin/bash
# Instalador de BuscaCursos SEPE para Termux (Android)
set -e
RAIZ="$(cd "$(dirname "$0")/../../.." && pwd)"

echo "== BuscaCursos SEPE · instalación en Termux =="
pkg update -y
pkg install -y python curl

mkdir -p "$HOME/bin" "$HOME/buscacursos"
cp -r "$RAIZ/buscacursos" "$HOME/buscacursos/"
cp -r "$RAIZ/data" "$HOME/buscacursos/"
cp -r "$RAIZ/docs" "$HOME/buscacursos/" 2>/dev/null || true
cp "$RAIZ/README.md" "$HOME/buscacursos/" 2>/dev/null || true

cat > "$HOME/bin/buscacursos" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
export PYTHONPATH="$HOME/buscacursos"
export BUSCACURSOS_HOME="$HOME/.local/share/buscacursos"
mkdir -p "$BUSCACURSOS_HOME"
cd "$HOME/buscacursos"
if [ "$1" = "gui" ] || [ "$1" = "web" ]; then
  echo "Abriendo interfaz web local en http://127.0.0.1:8080/"
  (command -v termux-open-url >/dev/null 2>&1 && sleep 1 && termux-open-url http://127.0.0.1:8080/) &
  exec python -m buscacursos web --no-navegador --host 127.0.0.1 --port 8080
elif [ $# -eq 0 ]; then
  exec python -m buscacursos interactivo
else
  exec python -m buscacursos "$@"
fi
EOF
chmod +x "$HOME/bin/buscacursos"

echo
echo "Instalación completada."
echo "  buscacursos              → menú interactivo TUI"
echo "  buscacursos web          → interfaz gráfica en el navegador de Android"
echo "  buscacursos buscar -q cocina --fuente sepe"
echo "  buscacursos actualizar --adaptador json_feed --feed data/feed_ejemplo.json"
echo "  buscacursos verificar"
