"""Exportación de fichas y listados a PDF, DOCX, CSV y JSON sin dependencias externas.

Los generadores de PDF y DOCX usan únicamente la biblioteca estándar de Python
para que funcionen en Windows, Linux, macOS y Termux sin instalar paquetes.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Union

from . import __app_name__, __version__
from .models import Centro, Curso, Inscripcion, ahora_iso

CAMPOS_CSV = [
    "id", "titulo", "fuente", "familia", "codigo_especialidad", "centro_id",
    "centro_nombre", "ccaa", "provincia", "modalidad", "horas", "precio",
    "gratuito", "certificado", "requisitos", "destinatarios", "fecha_inicio",
    "fecha_fin", "plazas", "url", "palabras_clave", "descripcion", "actualizado",
]


def curso_a_lineas(curso: Curso, centro: Optional[Centro] = None) -> List[tuple]:
    """Convierte una ficha de curso en bloques (estilo, texto) para PDF/DOCX."""
    precio = "Gratis" if curso.gratuito or curso.precio == 0 else f"{curso.precio:.2f} €"
    lineas: List[tuple] = [
        ("titulo", curso.titulo),
        ("subtitulo", f"Ficha del curso · {curso.id} · Fuente: {curso.fuente.upper()}"),
        ("titulo2", "Datos generales"),
        ("normal", f"Familia profesional: {curso.familia or 'No especificada'} ({curso.codigo_especialidad or '—'})"),
        ("normal", f"Centro: {curso.centro_nombre or 'No especificado'}"
                   + (f" [{curso.centro_id}]" if curso.centro_id else "")),
        ("normal", f"Ubicación: {curso.provincia or '—'}" + (f" ({curso.ccaa})" if curso.ccaa else "")),
        ("normal", f"Modalidad: {curso.modalidad} · Duración: {curso.horas} horas · Precio: {precio}"),
        ("normal", f"Certificación: {curso.certificado or 'No indicada'}"),
        ("normal", f"Plazas: {curso.plazas or 'No indicadas'} · Inicio: {curso.fecha_inicio or 'Por determinar'}"
                   + (f" · Fin: {curso.fecha_fin}" if curso.fecha_fin else "")),
        ("normal", f"Enlace oficial: {curso.url or 'No disponible'}"),
        ("titulo2", "Descripción"),
        ("normal", curso.descripcion or "Sin descripción disponible."),
    ]
    if curso.requisitos:
        lineas += [("titulo2", "Requisitos"), ("normal", curso.requisitos)]
    if curso.destinatarios:
        lineas += [("titulo2", "Destinatarios"), ("normal", curso.destinatarios)]
    if curso.palabras_clave:
        lineas += [("titulo2", "Palabras clave"), ("normal", ", ".join(curso.palabras_clave))]
    if centro:
        lineas += [
            ("titulo2", "Datos del centro de formación"),
            ("normal", f"{centro.nombre} · {centro.tipo} · {centro.municipio}, {centro.provincia} ({centro.ccaa})"),
        ]
        if centro.direccion:
            lineas.append(("normal", f"Dirección: {centro.direccion} ({centro.codigo_postal})"))
        if centro.telefono or centro.email:
            lineas.append(("normal", f"Contacto: {centro.telefono or '—'} · {centro.email or '—'}"))
        if centro.web:
            lineas.append(("normal", f"Web: {centro.web}"))
        if centro.notas:
            lineas.append(("normal", f"Notas: {centro.notas}"))
    lineas += [
        ("pie", f"Generado por {__app_name__} v{__version__} · {ahora_iso()}"),
        ("pie", "Compruebe siempre la oferta vigente y los requisitos en la fuente oficial antes de inscribirse."),
    ]
    return lineas


def inscripcion_a_lineas(ins: Inscripcion) -> List[tuple]:
    return [
        ("titulo", "Ficha de preinscripción local"),
        ("subtitulo", "Documento generado para uso personal; no constituye una inscripción oficial."),
        ("titulo2", "Curso seleccionado"),
        ("normal", f"{ins.curso_titulo} ({ins.curso_id})"),
        ("normal", f"Centro: {ins.centro_nombre or 'No especificado'}"),
        ("titulo2", "Datos del solicitante"),
        ("normal", f"Nombre y apellidos: {ins.nombre} {ins.apellidos}"),
        ("normal", f"DNI/NIE: {ins.dni} · Fecha de nacimiento: {ins.fecha_nacimiento or '—'}"),
        ("normal", f"Correo electrónico: {ins.email} · Teléfono: {ins.telefono}"),
        ("normal", f"Provincia: {ins.provincia or '—'} · Situación laboral: {ins.situacion_laboral or '—'}"),
        ("titulo2", "Observaciones"),
        ("normal", ins.comentarios or "Sin observaciones."),
        ("pie", f"Registro local: {ins.id} · Fecha: {ins.fecha_creacion} · Consentimiento: {'Sí' if ins.consentimiento else 'No'}"),
        ("pie", f"Generado por {__app_name__} v{__version__}"),
    ]


def _wrap(texto: str, ancho: int) -> List[str]:
    """Ajusta líneas por ancho aproximado de caracteres."""
    palabras = texto.replace("\r", " ").replace("\t", " ").split(" ")
    lineas: List[str] = []
    actual = ""
    for palabra in palabras:
        candidato = (actual + " " + palabra).strip()
        if len(candidato) > ancho and actual:
            lineas.append(actual)
            actual = palabra
        else:
            actual = candidato
    if actual:
        lineas.append(actual)
    return lineas or [""]


# ----------------------------- PDF (stdlib) -----------------------------

def _pdf_escape(texto: str) -> str:
    """Convierte a CP1252 (cubre español, alemán, catalán, gallego, euskera) y escapa PDF."""
    codificado = texto.encode("cp1252", errors="replace").decode("cp1252")
    return codificado.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generar_pdf(lineas: Sequence[tuple], titulo: str = "Ficha de curso") -> bytes:
    """Genera un PDF válido multipágina con tipografías estándar Helvetica."""
    ancho_pag, alto_pag = 595.28, 841.89  # A4 en puntos
    margen_x, margen_y = 50, 55
    ancho_util = ancho_pag - 2 * margen_x
    estilos = {
        "titulo": ("F2", 16, 24, 26),
        "subtitulo": ("F1", 10, 14, 20),
        "titulo2": ("F2", 12, 18, 12),
        "normal": ("F1", 10, 14, 5),
        "pie": ("F1", 8, 11, 6),
    }
    # Planificar páginas: cada página es una lista de instrucciones (y, fuente, size, texto)
    paginas: List[List[tuple]] = []
    pagina: List[tuple] = []
    y = alto_pag - margen_y
    for estilo, texto in lineas:
        fuente, size, interlinea, salto = estilos.get(estilo, estilos["normal"])
        ancho_chars = max(20, int(ancho_util / (size * 0.50)))
        for fragmento in _wrap(str(texto), ancho_chars):
            if y - interlinea < margen_y:
                paginas.append(pagina)
                pagina = []
                y = alto_pag - margen_y
            pagina.append((y, fuente, size, fragmento))
            y -= interlinea
        y -= salto
    if pagina or not paginas:
        paginas.append(pagina)

    objetos: List[bytes] = []
    def anadir(cuerpo: bytes) -> int:
        objetos.append(cuerpo)
        return len(objetos)

    id_catalogo = anadir(b"")
    id_paginas = anadir(b"")
    id_fuente1 = anadir(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    id_fuente2 = anadir(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    ids_pagina = []
    for instrucciones in paginas:
        flujo = ["BT"]
        for y_pos, fuente, size, texto in instrucciones:
            flujo.append(f"/{fuente} {size} Tf 1 0 0 1 {margen_x} {y_pos:.2f} Tm ({_pdf_escape(texto)}) Tj")
        flujo.append("ET")
        stream = "\n".join(flujo).encode("latin-1", errors="replace")
        id_contenido = anadir(
            f"<< /Length {len(stream)} >>\nstream\n".encode("ascii")
            + stream + b"\nendstream"
        )
        id_pagina = anadir(
            f"<< /Type /Page /Parent {id_paginas} 0 R /MediaBox [0 0 {ancho_pag} {alto_pag}] "
            f"/Resources << /Font << /F1 {id_fuente1} 0 R /F2 {id_fuente2} 0 R >> >> "
            f"/Contents {id_contenido} 0 R >>".encode("ascii")
        )
        ids_pagina.append(id_pagina)
    objetos[id_catalogo - 1] = f"<< /Type /Catalog /Pages {id_paginas} 0 R >>".encode("ascii")
    kids = " ".join(f"{i} 0 R" for i in ids_pagina)
    objetos[id_paginas - 1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(ids_pagina)} >>".encode("ascii")

    salida = io.BytesIO()
    salida.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for num, cuerpo in enumerate(objetos, 1):
        offsets.append(salida.tell())
        salida.write(f"{num} 0 obj\n".encode("ascii") + cuerpo + b"\nendobj\n")
    xref = salida.tell()
    salida.write(f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        salida.write(f"{off:010d} 00000 n \n".encode("ascii"))
    salida.write(
        f"trailer\n<< /Size {len(objetos) + 1} /Root {id_catalogo} 0 R >>\n"
        f"startxref\n{xref}\n%%EOF\n".encode("ascii")
    )
    return salida.getvalue()


# ----------------------------- DOCX (stdlib) -----------------------------

def _xml_escape(texto: str) -> str:
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;"))


def generar_docx(lineas: Sequence[tuple], titulo: str = "Ficha de curso") -> bytes:
    """Genera un documento .docx (OOXML) válido usando zipfile + XML."""
    parrafos = []
    for estilo, texto in lineas:
        if estilo == "titulo":
            ppr = '<w:pPr><w:pStyle w:val="Title"/></w:pPr>'
            rpr = '<w:rPr><w:b/><w:sz w:val="32"/></w:rPr>'
        elif estilo == "subtitulo":
            ppr = '<w:pPr><w:pStyle w:val="Subtitle"/></w:pPr>'
            rpr = '<w:rPr><w:i/><w:color w:val="555555"/></w:rPr>'
        elif estilo == "titulo2":
            ppr = '<w:pPr><w:pStyle w:val="Heading2"/><w:spacing w:before="160" w:after="60"/></w:pPr>'
            rpr = '<w:rPr><w:b/><w:sz w:val="24"/></w:rPr>'
        elif estilo == "pie":
            ppr = '<w:pPr><w:spacing w:before="80"/></w:pPr>'
            rpr = '<w:rPr><w:i/><w:sz w:val="16"/><w:color w:val="666666"/></w:rPr>'
        else:
            ppr = '<w:pPr><w:spacing w:after="60"/></w:pPr>'
            rpr = ''
        parrafos.append(
            f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{_xml_escape(texto)}</w:t></w:r></w:p>'
        )
    documento = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:body>' + "".join(parrafos) +
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1417" w:right="1417" w:bottom="1417" w:left="1417"/></w:sectPr>'
        '</w:body></w:document>'
    )
    contenidos = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '</Types>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '</Relationships>'
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '</Relationships>'
    )
    styles = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/></w:style>'
        '</w:styles>'
    )
    core = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:title>{_xml_escape(titulo)}</dc:title><dc:creator>{_xml_escape(__app_name__)}</dc:creator>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{datetime.now(timezone.utc).isoformat(timespec="seconds")}</dcterms:created>'
        '</cp:coreProperties>'
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", contenidos)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", documento)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/styles.xml", styles)
        z.writestr("docProps/core.xml", core)
    return buf.getvalue()


# ----------------------------- CSV / JSON -----------------------------

def generar_csv(cursos: Iterable[Curso]) -> bytes:
    """Listado en CSV UTF-8 con BOM y separador ';' (compatible con Excel ES)."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CAMPOS_CSV, delimiter=";", quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    for c in cursos:
        d = c.to_dict()
        d["palabras_clave"] = ", ".join(d["palabras_clave"])
        writer.writerow({k: d.get(k, "") for k in CAMPOS_CSV})
    return b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8")


def generar_json(objetos: Any) -> bytes:
    return json.dumps(objetos, ensure_ascii=False, indent=2).encode("utf-8")


def guardar(datos: bytes, ruta: Union[str, Path]) -> Path:
    p = Path(ruta)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(datos)
    return p


def exportar_curso(curso: Curso, formato: str, ruta: Union[str, Path],
                   centro: Optional[Centro] = None) -> Path:
    lineas = curso_a_lineas(curso, centro)
    fmt = formato.lower().lstrip(".")
    if fmt == "pdf":
        datos = generar_pdf(lineas, curso.titulo)
    elif fmt in ("docx", "doc"):
        datos = generar_docx(lineas, curso.titulo)
    elif fmt == "csv":
        datos = generar_csv([curso])
    elif fmt == "json":
        datos = generar_json(curso.to_dict())
    else:
        raise ValueError(f"Formato no soportado: {formato}")
    return guardar(datos, ruta)


def exportar_listado(cursos: Sequence[Curso], formato: str, ruta: Union[str, Path]) -> Path:
    fmt = formato.lower().lstrip(".")
    if fmt == "csv":
        datos = generar_csv(cursos)
    elif fmt == "json":
        datos = generar_json([c.to_dict() for c in cursos])
    elif fmt == "pdf":
        lineas: List[tuple] = [("titulo", "Listado de cursos"),
                               ("subtitulo", f"{len(cursos)} cursos seleccionados · {ahora_iso()}")]
        for c in cursos:
            lineas += [("titulo2", c.titulo), ("normal", c.resumen())]
        datos = generar_pdf(lineas, "Listado de cursos")
    elif fmt in ("docx", "doc"):
        lineas = [("titulo", "Listado de cursos"),
                  ("subtitulo", f"{len(cursos)} cursos seleccionados · {ahora_iso()}")]
        for c in cursos:
            lineas += [("titulo2", c.titulo), ("normal", c.resumen())]
        datos = generar_docx(lineas, "Listado de cursos")
    else:
        raise ValueError(f"Formato no soportado: {formato}")
    return guardar(datos, ruta)


def exportar_inscripcion(ins: Inscripcion, formato: str, ruta: Union[str, Path]) -> Path:
    fmt = formato.lower().lstrip(".")
    lineas = inscripcion_a_lineas(ins)
    if fmt == "pdf":
        datos = generar_pdf(lineas, "Preinscripción")
    elif fmt in ("docx", "doc"):
        datos = generar_docx(lineas, "Preinscripción")
    else:
        raise ValueError(f"Formato no soportado para inscripción: {formato}")
    return guardar(datos, ruta)
