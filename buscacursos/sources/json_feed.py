"""Adaptador genérico de feeds JSON/CSV locales o remotos.

Permite a administradores o centros publicar su propio catálogo y añadirlo
al actualizador sin tocar el código:
  python -m buscacursos actualizar --adaptador json_feed
con BUSCACURSOS_FEED_URL apuntando a un JSON/CSV (o --feed ruta/archivo.json).
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.request import Request, urlopen

from ..models import Centro, Curso
from .base import SourceAdapter, USER_AGENT


class JsonFeedAdapter(SourceAdapter):
    nombre = "json_feed"
    descripcion = "Feed JSON/CSV configurable (URL o archivo local) de cursos y centros"
    habilitado_por_defecto = False

    def __init__(self, ubicacion: Optional[str] = None, timeout: int = 20):
        super().__init__()
        self.ubicacion = ubicacion or os.environ.get("BUSCACURSOS_FEED_URL", "")
        self.timeout = timeout

    def _cargar(self) -> Any:
        if not self.ubicacion:
            return None
        if self.ubicacion.startswith(("http://", "https://")):
            req = Request(self.ubicacion, headers={"User-Agent": USER_AGENT, "Accept": "application/json, text/csv"})
            with urlopen(req, timeout=self.timeout) as resp:
                texto = resp.read().decode("utf-8-sig")
        else:
            texto = Path(self.ubicacion).read_text(encoding="utf-8-sig")
        if self.ubicacion.lower().endswith((".csv", ".tsv")):
            delim = "\t" if self.ubicacion.lower().endswith(".tsv") else ";"
            reader = csv.DictReader(texto.splitlines(), delimiter=delim)
            return list(reader)
        return json.loads(texto)

    def fetch_cursos(self) -> List[Curso]:
        try:
            datos = self._cargar()
        except Exception as exc:
            self.aviso(f"No se pudo cargar el feed '{self.ubicacion or '(sin configurar)'}': {exc}")
            return []
        if datos is None:
            self.aviso("Feed no configurado (defina BUSCACURSOS_FEED_URL o use --feed)")
            return []
        registros = datos.get("cursos", []) if isinstance(datos, dict) else datos
        if isinstance(datos, dict) and "centros" in datos:
            registros = datos["cursos"]
        cursos = []
        for d in registros:
            if isinstance(d, dict) and (d.get("id") or d.get("titulo")):
                item = dict(d)
                item.setdefault("id", "FEED-" + str(abs(hash(str(item))) % 10**8))
                item.setdefault("fuente", "privado")
                cursos.append(Curso.from_dict(item))
        return cursos

    def fetch_centros(self) -> List[Centro]:
        try:
            datos = self._cargar()
        except Exception:
            return []
        if not isinstance(datos, dict):
            return []
        centros = []
        for d in datos.get("centros", []):
            if isinstance(d, dict) and (d.get("id") or d.get("nombre")):
                item = dict(d)
                item.setdefault("id", "CEN-FEED-" + str(abs(hash(str(item))) % 10**8))
                item["fuente"] = "json_feed"
                centros.append(Centro.from_dict(item))
        return centros
