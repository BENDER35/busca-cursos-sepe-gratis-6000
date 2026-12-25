"""Adaptador de consulta a la sede electrónica del SEPE (mejor esfuerzo).

Fuentes oficiales:
  * Catálogo de Especialidades Formativas:
    https://sede.sepe.gob.es/FOET_CATALOGO_EEFF_SEDE/flows/main
  * Buscador del Registro Estatal de Entidades de Formación (REEF):
    https://sede.sepe.gob.es/FOET_BuscadorDeCentros_SEDE/flows/buscadorReef

Estas sedes usan JavaServer Faces (JSF) con ViewState y pueden requerir
verificación de navegador o cambiar su marcado. El adaptador realiza la
petición con sesión y cabeceras habituales; si el portal no devuelve filas
parseables, registra un aviso y no inventa datos. Para incorporar datos
oficiales descargados manualmente use el adaptador `json_feed` o cargue los
CSV/XLS exportados desde la propia sede.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import List, Optional
from urllib.parse import urljoin
from urllib.request import HTTPCookieProcessor, Request, build_opener

from ..models import Centro, Curso, ahora_iso
from .base import SourceAdapter, USER_AGENT

CATALOGO_URL = "https://sede.sepe.gob.es/FOET_CATALOGO_EEFF_SEDE/flows/main"
REEF_URL = "https://sede.sepe.gob.es/FOET_BuscadorDeCentros_SEDE/flows/buscadorReef"
CODIGO_ESP = re.compile(r"\b([A-Z]{3}\d{4}[A-Z]?)\b")


class _Tablas(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tablas: List[List[List[str]]] = []
        self._tabla: Optional[List[List[str]]] = None
        self._fila: Optional[List[str]] = None
        self._celda: Optional[List[str]] = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._tabla = []
        elif tag == "tr" and self._tabla is not None:
            self._fila = []
        elif tag in ("td", "th") and self._fila is not None:
            self._celda = []

    def handle_data(self, data):
        if self._celda is not None:
            self._celda.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._celda is not None and self._fila is not None:
            self._fila.append(" ".join("".join(self._celda).split()))
            self._celda = None
        elif tag == "tr" and self._fila is not None and self._tabla is not None:
            if any(c for c in self._fila):
                self._tabla.append(self._fila)
            self._fila = None
        elif tag == "table" and self._tabla is not None:
            self.tablas.append(self._tabla)
            self._tabla = None


class SepoSedeAdapter(SourceAdapter):
    nombre = "sepe_sede"
    descripcion = "Consulta best-effort al Catálogo de Especialidades Formativas y REEF del SEPE"
    habilitado_por_defecto = False

    def __init__(self, timeout: int = 25):
        super().__init__()
        self.timeout = timeout
        self.opener = build_opener(HTTPCookieProcessor())
        self.opener.addheaders = [
            ("User-Agent", USER_AGENT),
            ("Accept-Language", "es-ES,es;q=0.9"),
        ]

    def _get(self, url: str) -> str:
        with self.opener.open(Request(url), timeout=self.timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")

    @staticmethod
    def _tablas(html: str) -> List[List[List[str]]]:
        parser = _Tablas()
        parser.feed(html)
        return parser.tablas

    def fetch_cursos(self) -> List[Curso]:
        try:
            html = self._get(CATALOGO_URL)
        except Exception as exc:
            self.aviso(f"Catálogo SEPE no accesible: {exc}")
            return []
        cursos: List[Curso] = []
        for tabla in self._tablas(html):
            for fila in tabla:
                texto = " | ".join(fila)
                m = CODIGO_ESP.search(texto)
                if not m or len(fila) < 2:
                    continue
                codigo = m.group(1)
                titulo = max((c for c in fila if len(c) > 12 and not CODIGO_ESP.fullmatch(c)), default="")
                if not titulo:
                    continue
                cursos.append(Curso(
                    id=f"SEPE-{codigo}",
                    titulo=titulo,
                    descripcion=texto,
                    fuente="sepe",
                    codigo_especialidad=codigo,
                    modalidad="teleformacion" if "teleformaci" in texto.lower() else "presencial",
                    gratuito=True,
                    precio=0.0,
                    certificado="Especialidad formativa del Catálogo del SEPE",
                    url=CATALOGO_URL,
                    actualizado=ahora_iso(),
                ))
        if not cursos:
            self.aviso("La sede del Catálogo no devolvió filas analizables (JSF/AJAX o sin resultados). "
                       "Use --feed para importar exportaciones oficiales.")
        # Evitar duplicados por código
        vistos = {}
        for c in cursos:
            vistos.setdefault(c.id, c)
        return list(vistos.values())

    def fetch_centros(self) -> List[Centro]:
        try:
            html = self._get(REEF_URL)
        except Exception as exc:
            self.aviso(f"REEF no accesible: {exc}")
            return []
        centros: List[Centro] = []
        for tabla in self._tablas(html):
            for fila in tabla:
                if len(fila) < 3:
                    continue
                nombre = next((c for c in fila if len(c) > 5 and not c.isdigit()), "")
                if not nombre or "denominación" in nombre.lower() or "nombre" == nombre.lower():
                    continue
                ccaa = next((c for c in fila if any(x in c.upper() for x in
                            ("ANDALUC", "ARAG", "ASTUR", "BALEAR", "CANARI", "CANTABR", "CASTILLA",
                             "CATALU", "EXTREMAD", "GALIC", "MADRID", "MURCIA", "NAVARRA",
                             "PAÍS VASCO", "EUSKADI", "LA RIOJA", "VALENCI", "CEUTA", "MELILLA"))), "")
                provincia = fila[-1] if len(fila[-1]) > 2 and not fila[-1].isdigit() else ""
                if not ccaa or not provincia:
                    continue  # no insertar registros incompletos que romperían la verificación
                centros.append(Centro(
                    id="REEF-" + str(abs(hash(nombre.lower())) % 10**10),
                    nombre=nombre,
                    ccaa=ccaa,
                    provincia=provincia,
                    fuente="sepe_sede",
                    verificado=False,
                    notas="Fila del Registro Estatal de Entidades de Formación; confirmar acreditación en REEF",
                    actualizado=ahora_iso(),
                ))
        if not centros:
            self.aviso("REEF no devolvió filas completas analizables automáticamente.")
        return centros
