"""Funciones de búsqueda y filtrado por palabras clave, descripción y metadatos."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .models import Centro, Curso, normalizar


@dataclass
class SearchQuery:
    q: str = ""                    # palabras clave en cualquier campo
    titulo: str = ""               # coincidencia en el título
    descripcion: str = ""          # coincidencia en la descripción / requisitos
    familia: str = ""              # código o nombre de familia
    fuente: str = ""               # sepe | gratuito | privado
    centro: str = ""               # id o nombre del centro
    provincia: str = ""
    ccaa: str = ""
    modalidad: str = ""
    gratuito: Optional[bool] = None
    precio_max: Optional[float] = None
    horas_min: Optional[int] = None
    horas_max: Optional[int] = None
    certificado: str = ""
    palabras_clave: List[str] = field(default_factory=list)
    ordenar: str = "relevancia"    # relevancia | titulo | horas | precio | recientes
    limite: int = 0                # 0 = sin límite
    offset: int = 0

    @classmethod
    def desde_dict(cls, d: Dict[str, Any]) -> "SearchQuery":
        valid = {f for f in cls.__dataclass_fields__}
        limpio = {k: v for k, v in d.items() if k in valid and v not in (None, "", [])}
        if "gratuito" in limpio and isinstance(limpio["gratuito"], str):
            limpio["gratuito"] = limpio["gratuito"].lower() in ("1", "true", "si", "sí", "yes")
        for k in ("precio_max",):
            if k in limpio:
                limpio[k] = float(limpio[k])
        for k in ("horas_min", "horas_max", "limite", "offset"):
            if k in limpio:
                limpio[k] = int(limpio[k])
        if isinstance(limpio.get("palabras_clave"), str):
            limpio["palabras_clave"] = [x.strip() for x in limpio["palabras_clave"].split(",") if x.strip()]
        return cls(**limpio)

    def to_dict(self) -> Dict[str, Any]:
        from dataclasses import asdict
        return asdict(self)


def _termios(texto: str) -> List[str]:
    return [t for t in re.split(r"[\s,;]+", normalizar(texto)) if t]


def _puntuacion(curso: Curso, q: SearchQuery) -> Optional[float]:
    """Devuelve la relevancia o None si el curso no cumple los filtros."""
    if q.fuente and normalizar(curso.fuente) != normalizar(q.fuente):
        return None
    if q.modalidad and normalizar(curso.modalidad) != normalizar(q.modalidad):
        return None
    if q.ccaa and normalizar(q.ccaa) not in normalizar(curso.ccaa):
        return None
    if q.provincia and normalizar(q.provincia) not in normalizar(curso.provincia):
        return None
    if q.familia and normalizar(q.familia) not in normalizar(curso.familia + " " + curso.codigo_especialidad):
        return None
    if q.centro and normalizar(q.centro) not in normalizar(curso.centro_id + " " + curso.centro_nombre):
        return None
    if q.certificado and normalizar(q.certificado) not in normalizar(curso.certificado):
        return None
    if q.gratuito is not None and (curso.gratuito or curso.precio == 0) != q.gratuito:
        return None
    if q.precio_max is not None and curso.precio > q.precio_max:
        return None
    if q.horas_min is not None and curso.horas < q.horas_min:
        return None
    if q.horas_max is not None and curso.horas > q.horas_max:
        return None

    titulo = normalizar(curso.titulo)
    descripcion = normalizar(" ".join([
        curso.descripcion, curso.requisitos, curso.destinatarios, curso.certificado
    ]))
    campo_libre = normalizar(curso.texto_busqueda())
    puntos = 0.0
    term_q = _termios(q.q)
    for termino in term_q:
        if termino in titulo:
            puntos += 5.0
        elif termino in descripcion:
            puntos += 3.0
        elif termino in campo_libre:
            puntos += 1.0
        else:
            return None
    if q.q and len(term_q) > 1 and normalizar(q.q) in campo_libre:
        puntos += 4.0
    if q.titulo:
        for termino in _termios(q.titulo):
            if termino not in titulo:
                return None
            puntos += 2.0
    if q.descripcion:
        for termino in _termios(q.descripcion):
            if termino not in descripcion:
                return None
            puntos += 1.5
    for kw in q.palabras_clave:
        if normalizar(kw) not in campo_libre:
            return None
        puntos += 2.0
    # Si no hay criterios textuales, todos los que pasan filtros sonRelevantes
    return puntos if puntos > 0 else 1.0


def buscar_cursos(cursos: Sequence[Curso], q: SearchQuery) -> List[Tuple[Curso, float]]:
    """Busca cursos aplicando filtros y devuelve (curso, relevancia) ordenados."""
    resultados: List[Tuple[Curso, float]] = []
    for curso in cursos:
        puntos = _puntuacion(curso, q)
        if puntos is not None:
            resultados.append((curso, puntos))
    if q.ordenar == "titulo":
        resultados.sort(key=lambda r: normalizar(r[0].titulo))
    elif q.ordenar == "horas":
        resultados.sort(key=lambda r: (-r[0].horas, normalizar(r[0].titulo)))
    elif q.ordenar == "precio":
        resultados.sort(key=lambda r: (r[0].precio, normalizar(r[0].titulo)))
    elif q.ordenar == "recientes":
        resultados.sort(key=lambda r: (r[0].actualizado, r[0].fecha_inicio), reverse=True)
    else:
        resultados.sort(key=lambda r: (-r[1], normalizar(r[0].titulo)))
    if q.offset:
        resultados = resultados[q.offset:]
    if q.limite:
        resultados = resultados[:q.limite]
    return resultados


def buscar_centros(centros: Sequence[Centro], q: str = "", ccaa: str = "",
                   provincia: str = "", tipo: str = "") -> List[Centro]:
    """Filtra centros de formación por texto libre y ubicación."""
    terminos = _termios(q)
    out = []
    for c in centros:
        if ccaa and normalizar(ccaa) not in normalizar(c.ccaa):
            continue
        if provincia and normalizar(provincia) not in normalizar(c.provincia):
            continue
        if tipo and normalizar(c.tipo) != normalizar(tipo):
            continue
        texto = c.texto_busqueda()
        if any(t not in texto for t in terminos):
            continue
        out.append(c)
    return out


def facetas(cursos: Sequence[Curso]) -> Dict[str, Dict[str, int]]:
    """Devuelve recuentos por fuente, familia, provincia y modalidad."""
    out: Dict[str, Dict[str, int]] = {k: {} for k in ("fuente", "familia", "provincia", "modalidad")}
    for c in cursos:
        for campo, valor in (("fuente", c.fuente), ("familia", c.familia),
                             ("provincia", c.provincia), ("modalidad", c.modalidad)):
            if valor:
                out[campo][valor] = out[campo].get(valor, 0) + 1
    for k in out:
        out[k] = dict(sorted(out[k].items(), key=lambda kv: (-kv[1], kv[0])))
    return out
