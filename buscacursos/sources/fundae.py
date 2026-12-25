"""Adaptador best-effort del portal público de FUNDAE (Experiencia Fundae).

El portal de FUNDAE es una aplicación SPA; cuando publica datos estructurados
(JSON-LD) o un bloque de detalles en el HTML estático, este adaptador extrae
los cursos de la oferta indicada. Si no hay datos parseables, informa del
hecho sin inventar contenido. Para importar la oferta completa de una CCAA o
centro use `json_feed` con un fichero JSON/CSV exportado.
"""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from typing import List
from urllib.request import Request, urlopen

from ..models import Curso, ahora_iso
from .base import SourceAdapter, USER_AGENT

FUNDAE_BASE = "https://experienciafundae.es/ficha-curso/oferta/2/"
CODIGOS_POR_DEFECTO = ("ADGD037PO", "ADGG020PO", "IFCT45", "SSCE03")


class _JsonLd(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.bloques: List[str] = []
        self._activo = False
        self._buf: List[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self._activo = True
            self._buf = []

    def handle_data(self, data):
        if self._activo:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._activo:
            self.bloques.append("".join(self._buf))
            self._activo = False


class FundaeAdapter(SourceAdapter):
    nombre = "fundae"
    descripcion = "Consulta best-effort a fichas públicas de Experiencia Fundae"
    habilitado_por_defecto = False

    def __init__(self, codigos: List[str] | None = None, timeout: int = 20):
        super().__init__()
        self.codigos = list(codigos or CODIGOS_POR_DEFECTO)
        self.timeout = timeout

    def fetch_cursos(self) -> List[Curso]:
        cursos: List[Curso] = []
        for codigo in self.codigos:
            url = FUNDAE_BASE + codigo
            try:
                req = Request(url, headers={"User-Agent": USER_AGENT})
                with urlopen(req, timeout=self.timeout) as resp:
                    html = resp.read().decode("utf-8", errors="replace")
            except Exception as exc:
                self.aviso(f"No se pudo consultar {codigo}: {exc}")
                continue
            parser = _JsonLd()
            parser.feed(html)
            encontrado = False
            for bloque in parser.bloques:
                try:
                    datos = json.loads(bloque)
                except ValueError:
                    continue
                items = datos if isinstance(datos, list) else [datos]
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    titulo = item.get("name") or item.get("title")
                    if not titulo:
                        continue
                    cursos.append(Curso(
                        id=f"FUNDAE-{codigo}",
                        titulo=str(titulo),
                        descripcion=str(item.get("description") or titulo),
                        fuente="gratuito",
                        codigo_especialidad=codigo,
                        modalidad="teleformacion" if "teleform" in html.lower() else "presencial",
                        gratuito=True,
                        precio=0.0,
                        certificado="Formación bonificada / oferta pública FUNDAE",
                        url=url,
                        actualizado=ahora_iso(),
                    ))
                    encontrado = True
            if not encontrado:
                self.aviso(f"{codigo}: la ficha es dinámica (SPA) y no expone metadatos estáticos; "
                           "no se añadieron datos inventados.")
        return cursos
