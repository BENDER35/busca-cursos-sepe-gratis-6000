"""Adaptador agregado de proveedores públicos autonómicos (CCAA).

Estrategia "best-effort" y segura:
- Consulta un registro configurable de endpoints públicos (JSON/CSV) por CCAA.
- Cada endpoint debe exponer cursos/centros en el mismo formato que `json_feed`.
- Por defecto carga `data/feeds_ccaa.json` (incluido en el proyecto) y además
  acepta feeds extra por variable de entorno BUSCACURSOS_CCAA_FEEDS (lista
  separada por comas de rutas/URLs).

Esto permite cubrir todas las comunidades autónomas como proveedores públicos
sin inventar datos: si un endpoint no es accesible o no es parseable, se
registra un aviso y se continúa con el resto. Los administradores/CCAA pueden
añadir o actualizar sus endpoints en `data/feeds_ccaa.json`.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.request import Request, urlopen

from ..models import Centro, Curso, ahora_iso
from ..store import DATADIR
from .base import SourceAdapter, USER_AGENT

REGISTRO_POR_DEFECTO = DATADIR / "feeds_ccaa.json"


class CcaaAdapter(SourceAdapter):
    nombre = "ccaa"
    descripcion = "Proveedores públicos autonómicos (feeds configurables por CCAA)"
    habilitado_por_defecto = False

    def __init__(self, registro: Optional[str] = None, timeout: int = 20):
        super().__init__()
        self.registro = registro
        self.timeout = timeout

    def _cargar_registro(self) -> List[Dict[str, Any]]:
        fuentes: List[Dict[str, Any]] = []
        rutas: List[str] = []
        # Registro incluido
        reg = self.registro or str(REGISTRO_POR_DEFECTO)
        rutas.append(reg)
        # Extras por entorno
        extra = os.environ.get("BUSCACURSOS_CCAA_FEEDS", "").strip()
        if extra:
            rutas.extend([x.strip() for x in extra.split(",") if x.strip()])
        for ubicacion in rutas:
            try:
                datos = self._leer(ubicacion)
            except Exception as exc:
                self.aviso(f"No se pudo leer registro CCAA '{ubicacion}': {exc}")
                continue
            if isinstance(datos, dict):
                items = datos.get("feeds", []) or datos.get("fuentes", []) or []
            elif isinstance(datos, list):
                items = datos
            else:
                items = []
            for item in items:
                if isinstance(item, dict) and item.get("url"):
                    fuentes.append(item)
        # deduplicar por url
        visto = set()
        out = []
        for f in fuentes:
            u = f.get("url")
            if u in visto:
                continue
            visto.add(u)
            out.append(f)
        return out

    def _leer(self, ubicacion: str) -> Any:
        if ubicacion.startswith(("http://", "https://")):
            req = Request(ubicacion, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urlopen(req, timeout=self.timeout) as resp:
                texto = resp.read().decode("utf-8-sig")
        else:
            texto = Path(ubicacion).read_text(encoding="utf-8-sig")
        return json.loads(texto)

    def _leer_feed(self, url: str) -> Any:
        if url.startswith(("http://", "https://")):
            req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json, text/csv"})
            with urlopen(req, timeout=self.timeout) as resp:
                texto = resp.read().decode("utf-8-sig")
        else:
            p = Path(url)
            if not p.is_absolute():
                p = DATADIR / p
            texto = p.read_text(encoding="utf-8-sig")
        return json.loads(texto)

    def fetch_cursos(self) -> List[Curso]:
        cursos: List[Curso] = []
        for fuente in self._cargar_registro():
            if fuente.get("enabled") is False:
                continue
            url = fuente.get("url", "")
            ccaa = fuente.get("ccaa", "")
            nombre = fuente.get("nombre", ccaa or url)
            try:
                datos = self._leer_feed(url)
            except FileNotFoundError:
                # Feed local no configurado todavía: aviso informativo, no error duro.
                self.aviso(f"{nombre}: feed local no configurado ({url}). Añada un JSON/CSV público en esa ruta o configure una URL.")
                continue
            except Exception as exc:
                self.aviso(f"{nombre}: no disponible ({exc})")
                continue
            registros = datos.get("cursos", []) if isinstance(datos, dict) else datos
            if not isinstance(registros, list):
                self.aviso(f"{nombre}: formato no reconocido (se esperaba lista o {{'cursos':[]}})")
                continue
            antes = len(cursos)
            for d in registros:
                if not isinstance(d, dict) or not (d.get("id") or d.get("titulo")):
                    continue
                item = dict(d)
                item.setdefault("id", "CCAA-" + str(abs(hash(nombre + str(item))) % 10**10))
                item.setdefault("fuente", "gratuito")
                item.setdefault("gratuito", True)
                if ccaa and not item.get("ccaa"):
                    item["ccaa"] = ccaa
                item.setdefault("actualizado", ahora_iso())
                cursos.append(Curso.from_dict(item))
            if len(cursos) == antes:
                self.aviso(f"{nombre}: sin cursos parseables")
        return cursos

    def fetch_centros(self) -> List[Centro]:
        centros: List[Centro] = []
        for fuente in self._cargar_registro():
            url = fuente.get("url", "")
            ccaa = fuente.get("ccaa", "")
            nombre = fuente.get("nombre", ccaa or url)
            try:
                datos = self._leer_feed(url)
            except Exception:
                continue
            if not isinstance(datos, dict):
                continue
            for d in datos.get("centros", []):
                if not isinstance(d, dict) or not (d.get("id") or d.get("nombre")):
                    continue
                item = dict(d)
                item.setdefault("id", "CCAA-CEN-" + str(abs(hash(nombre + str(item))) % 10**10))
                item.setdefault("fuente", "ccaa")
                if ccaa and not item.get("ccaa"):
                    item["ccaa"] = ccaa
                item.setdefault("actualizado", ahora_iso())
                centros.append(Centro.from_dict(item))
        return centros
