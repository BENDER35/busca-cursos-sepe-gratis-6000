"""Modelos de datos del catálogo de cursos y centros de formación."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

FUENTES_VALIDAS = ("sepe", "gratuito", "privado")
MODALIDADES_VALIDAS = ("presencial", "teleformacion", "mixta")
TIPOS_CENTRO = ("publico", "privado", "concertado")
IDIOMAS = ("es", "en", "ast", "de", "and", "eu", "ca", "gl")
IDIOMA_NOMBRES = {
    "es": "Español",
    "en": "English",
    "ast": "Bable / Asturianu",
    "de": "Deutsch",
    "and": "Andaluz",
    "eu": "Euskera",
    "ca": "Català",
    "gl": "Galego",
}


def normalizar(texto: Optional[str]) -> str:
    """Normaliza mayúsculas, acentos y espacios para búsquedas tolerantes."""
    if not texto:
        return ""
    descompuesto = unicodedata.normalize("NFKD", str(texto))
    sin_acentos = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sin_acentos).strip().lower()


def ahora_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Centro:
    """Centro o entidad de formación de España."""

    id: str
    nombre: str
    ccaa: str
    provincia: str
    municipio: str = ""
    direccion: str = ""
    codigo_postal: str = ""
    telefono: str = ""
    email: str = ""
    web: str = ""
    tipo: str = "publico"  # publico | privado | concertado
    modalidades: List[str] = field(default_factory=list)
    fuente: str = "semilla"
    verificado: bool = False
    notas: str = ""
    actualizado: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Centro":
        campos = {f: d.get(f) for f in cls.__dataclass_fields__ if f in d}
        if isinstance(campos.get("modalidades"), str):
            campos["modalidades"] = [x.strip() for x in campos["modalidades"].split(",") if x.strip()]
        campos.setdefault("modalidades", [])
        return cls(**campos)

    def texto_busqueda(self) -> str:
        return normalizar(" ".join([
            self.id, self.nombre, self.ccaa, self.provincia, self.municipio,
            self.direccion, self.tipo, self.notas,
        ]))


@dataclass
class Curso:
    """Curso de formación para el empleo (SEPE, gratuito o privado)."""

    id: str
    titulo: str
    descripcion: str
    fuente: str = "sepe"  # sepe | gratuito | privado
    familia: str = ""
    codigo_especialidad: str = ""
    centro_id: str = ""
    centro_nombre: str = ""
    ccaa: str = ""
    provincia: str = ""
    modalidad: str = "presencial"
    horas: int = 0
    precio: float = 0.0
    gratuito: bool = True
    certificado: str = ""
    requisitos: str = ""
    destinatarios: str = ""
    fecha_inicio: str = ""
    fecha_fin: str = ""
    plazas: int = 0
    url: str = ""
    palabras_clave: List[str] = field(default_factory=list)
    idioma: str = "es"
    actualizado: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Curso":
        campos = {f: d.get(f) for f in cls.__dataclass_fields__ if f in d}
        if isinstance(campos.get("palabras_clave"), str):
            campos["palabras_clave"] = [x.strip() for x in campos["palabras_clave"].split(",") if x.strip()]
        campos.setdefault("palabras_clave", [])
        for numerico, tipo in (("horas", int), ("plazas", int), ("precio", float)):
            try:
                campos[numerico] = tipo(campos.get(numerico) or 0)
            except (TypeError, ValueError):
                campos[numerico] = tipo(0)
        campos["gratuito"] = bool(campos.get("gratuito", campos["precio"] == 0))
        return cls(**campos)

    def texto_busqueda(self) -> str:
        return normalizar(" ".join([
            self.id, self.titulo, self.descripcion, self.fuente, self.familia,
            self.codigo_especialidad, self.centro_nombre, self.ccaa, self.provincia,
            self.modalidad, self.certificado, self.requisitos, self.destinatarios,
            " ".join(self.palabras_clave),
        ]))

    def resumen(self) -> str:
        precio = "Gratis" if self.gratuito or self.precio == 0 else f"{self.precio:.2f} €"
        return (f"[{self.id}] {self.titulo} | {self.fuente.upper()} | "
                f"{self.familia} | {self.modalidad} | {self.horas} h | "
                f"{precio} | {self.centro_nombre} ({self.provincia})")


@dataclass
class Inscripcion:
    """Preinscripción local (no envía datos a la administración ni a terceros)."""

    id: str
    curso_id: str
    curso_titulo: str
    centro_id: str
    centro_nombre: str
    nombre: str
    apellidos: str
    dni: str
    email: str
    telefono: str
    fecha_nacimiento: str = ""
    provincia: str = ""
    situacion_laboral: str = ""
    comentarios: str = ""
    consentimiento: bool = False
    fecha_creacion: str = field(default_factory=ahora_iso)
    estado: str = "preinscripcion-local"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CambioActualizacion:
    entidad: str  # curso | centro
    accion: str   # nuevo | actualizado | sin_cambios
    id: str
    detalle: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
