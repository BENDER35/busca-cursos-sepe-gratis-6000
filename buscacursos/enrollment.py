"""Formulario básico de «darse de alta en el curso» (preinscripción local).

IMPORTANTE: no existe una API pública única de inscripción para todos los cursos
del SEPE, CCAA y centros privados. Este módulo valida y guarda una ficha de
preinscripción en la base de datos local y permite imprimirla/guardarla en PDF
o DOCX para presentarla en el centro o en la sede electrónica oficial.
"""

from __future__ import annotations

import re
import uuid
from typing import Any, Dict, List, Optional

from .exporters import exportar_inscripcion
from .models import Inscripcion, ahora_iso
from .store import Store

CAMPOS_FORMULARIO: List[Dict[str, Any]] = [
    {"name": "nombre", "label": "Nombre", "type": "text", "required": True},
    {"name": "apellidos", "label": "Apellidos", "type": "text", "required": True},
    {"name": "dni", "label": "DNI / NIE", "type": "text", "required": True, "help": "Con letra, ej. 12345678Z"},
    {"name": "email", "label": "Correo electrónico", "type": "email", "required": True},
    {"name": "telefono", "label": "Teléfono", "type": "tel", "required": True},
    {"name": "fecha_nacimiento", "label": "Fecha de nacimiento", "type": "date", "required": False},
    {"name": "provincia", "label": "Provincia", "type": "text", "required": False},
    {"name": "situacion_laboral", "label": "Situación laboral", "type": "select",
     "options": ["", "Empleado/a", "Desempleado/a", "Estudiante", "Autónomo/a", "Otra"], "required": False},
    {"name": "comentarios", "label": "Comentarios / observaciones", "type": "textarea", "required": False},
    {"name": "consentimiento", "label": "Acepto el tratamiento de mis datos para gestionar esta preinscripción local (RGPD)",
     "type": "checkbox", "required": True},
]

_LETRA_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"


def validar_dni_nie(valor: str) -> bool:
    """Valida DNI/NIE español incluyendo la letra de control."""
    v = re.sub(r"[\s\-]", "", valor or "").upper()
    if not re.fullmatch(r"[0-9XYZ]?[0-9]{7}[A-Z]", v):
        return False
    if v[0] in "XYZ":
        prefijo = {"X": "0", "Y": "1", "Z": "2"}[v[0]]
        numero = int(prefijo + v[1:8])
        letra = v[8]
    else:
        numero = int(v[:8])
        letra = v[8]
    return _LETRA_DNI[numero % 23] == letra


def validar_formulario(datos: Dict[str, Any]) -> List[str]:
    """Devuelve lista de errores; vacía si el formulario es válido."""
    errores: List[str] = []
    for campo in CAMPOS_FORMULARIO:
        if campo["required"]:
            valor = datos.get(campo["name"])
            if campo["type"] == "checkbox":
                if not bool(valor):
                    errores.append(f"Debe aceptar: {campo['label']}")
            elif not str(valor or "").strip():
                errores.append(f"Falta {campo['label'].lower()}")
    dni = str(datos.get("dni", "")).strip()
    if dni and not validar_dni_nie(dni):
        errores.append("DNI/NIE inválido (compruebe el número y la letra)")
    email = str(datos.get("email", "")).strip()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", email):
        errores.append("Correo electrónico inválido")
    tel = re.sub(r"[\s\-\+]", "", str(datos.get("telefono", "")))
    if tel and (not re.fullmatch(r"[0-9]{9,15}", tel)):
        errores.append("Teléfono inválido (9 a 15 dígitos)")
    fecha = str(datos.get("fecha_nacimiento", "")).strip()
    if fecha and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        errores.append("Fecha de nacimiento debe estar en formato AAAA-MM-DD")
    return errores


def crear_inscripcion(store: Store, curso_id: str, datos: Dict[str, Any],
                      exportar: str = "") -> Inscripcion:
    """Valida, guarda la preinscripción y opcionalmente genera PDF/DOCX."""
    curso = store.get_curso(curso_id)
    if curso is None:
        raise ValueError(f"No existe el curso '{curso_id}'")
    errores = validar_formulario(datos)
    if errores:
        raise ValueError("; ".join(errores))
    centro = store.get_centro(curso.centro_id) if curso.centro_id else None
    ins = Inscripcion(
        id="INS-" + uuid.uuid4().hex[:10].upper(),
        curso_id=curso.id,
        curso_titulo=curso.titulo,
        centro_id=curso.centro_id,
        centro_nombre=curso.centro_nombre or (centro.nombre if centro else ""),
        nombre=str(datos.get("nombre", "")).strip(),
        apellidos=str(datos.get("apellidos", "")).strip(),
        dni=str(datos.get("dni", "")).strip().upper(),
        email=str(datos.get("email", "")).strip(),
        telefono=str(datos.get("telefono", "")).strip(),
        fecha_nacimiento=str(datos.get("fecha_nacimiento", "")).strip(),
        provincia=str(datos.get("provincia", "")).strip(),
        situacion_laboral=str(datos.get("situacion_laboral", "")).strip(),
        comentarios=str(datos.get("comentarios", "")).strip(),
        consentimiento=bool(datos.get("consentimiento")),
        fecha_creacion=ahora_iso(),
    )
    store.guardar_inscripcion(ins)
    if exportar:
        ruta = exportar
        if ruta.lower() in ("pdf", "docx"):
            ruta = str(exportar) if "." in str(exportar) else f"{ins.id}.{ruta.lower()}"
        exportar_inscripcion(ins, ruta.rsplit(".", 1)[-1], ruta)
    return ins
