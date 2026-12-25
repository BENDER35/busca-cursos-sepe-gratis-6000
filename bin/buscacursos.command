#!/bin/bash
# Lanzador para macOS (doble clic en Finder)
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH="$(pwd)${PYTHONPATH:+:$PYTHONPATH}"
python3 -m buscacursos interactivo
