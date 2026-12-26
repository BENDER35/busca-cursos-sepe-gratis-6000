"""Interfaz de línea de comandos (CLI) y menú interactivo TUI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __app_name__, __version__
from .enrollment import CAMPOS_FORMULARIO, crear_inscripcion, validar_formulario
from .exporters import exportar_curso, exportar_inscripcion, exportar_listado, generar_csv, guardar
from .models import IDIOMA_NOMBRES, IDIOMAS, Centro, Curso
from .search import SearchQuery, buscar_centros, buscar_cursos, facetas
from .store import Store
from .updater import actualizar, construir_adaptadores


def _tabla_cursos(resultados: List[tuple]) -> str:
    if not resultados:
        return "No se encontraron cursos con los criterios indicados."
    lineas = [f"{'ID':<16} {'FUENTE':<9} {'HORAS':>5} {'PRECIO':>10}  TÍTULO / CENTRO (PROVINCIA)",
              "-" * 110]
    for curso, _puntos in resultados:
        precio = "Gratis" if curso.gratuito or curso.precio == 0 else f"{curso.precio:.0f} €"
        titulo = curso.titulo if len(curso.titulo) <= 62 else curso.titulo[:59] + "..."
        lineas.append(f"{curso.id:<16} {curso.fuente:<9} {curso.horas:>5} {precio:>10}  {titulo}")
        lineas.append(f"{'':<16} {'':<9} {'':>5} {'':>10}  ↳ {curso.centro_nombre[:60]} ({curso.provincia}) · {curso.modalidad}")
    lineas.append(f"\n{len(resultados)} curso(s) encontrado(s).")
    return "\n".join(lineas)


def _tabla_centros(centros: List[Centro]) -> str:
    if not centros:
        return "No se encontraron centros con los criterios indicados."
    lineas = [f"{'ID':<14} {'TIPO':<11} {'CCAA':<26} {'PROVINCIA':<20} NOMBRE", "-" * 120]
    for c in centros:
        lineas.append(f"{c.id:<14} {c.tipo:<11} {c.ccaa[:25]:<26} {c.provincia[:19]:<20} {c.nombre[:65]}")
    lineas.append(f"\n{len(centros)} centro(s) encontrado(s).")
    return "\n".join(lineas)


def _ficha(curso: Curso, centro: Optional[Centro] = None) -> str:
    precio = "Gratis" if curso.gratuito or curso.precio == 0 else f"{curso.precio:.2f} €"
    salida = [
        "=" * 90, curso.titulo, "=" * 90,
        f"ID: {curso.id}  |  Fuente: {curso.fuente.upper()}  |  Precio: {precio}",
        f"Familia: {curso.familia} ({curso.codigo_especialidad or '—'})",
        f"Centro: {curso.centro_nombre} [{curso.centro_id or '—'}]",
        f"Ubicación: {curso.provincia} ({curso.ccaa})  |  Modalidad: {curso.modalidad}  |  Horas: {curso.horas}",
        f"Certificación: {curso.certificado or '—'}",
        f"Plazas: {curso.plazas or '—'}  |  Inicio: {curso.fecha_inicio or 'Por determinar'}",
        f"Enlace: {curso.url or '—'}",
        "", "DESCRIPCIÓN:", curso.descripcion,
    ]
    if curso.requisitos:
        salida += ["", "REQUISITOS:", curso.requisitos]
    if curso.destinatarios:
        salida += ["", "DESTINATARIOS:", curso.destinatarios]
    if curso.palabras_clave:
        salida += ["", "PALABRAS CLAVE:", ", ".join(curso.palabras_clave)]
    if centro:
        salida += ["", "DATOS DEL CENTRO:", centro.nombre,
                   f"  {centro.municipio}, {centro.provincia} ({centro.ccaa}) · {centro.tipo}"]
        if centro.direccion or centro.telefono or centro.email or centro.web:
            salida.append(f"  {centro.direccion} | {centro.telefono} | {centro.email} | {centro.web}")
        if centro.notas:
            salida.append(f"  Notas: {centro.notas}")
    return "\n".join(salida)


def _pedir_formulario(curso: Curso, centro: Optional[Centro]) -> Dict[str, Any]:
    print(f"\nFORMULARIO DE PREINSCRIPCIÓN LOCAL · {curso.titulo}")
    print("(Sus datos se guardan solo en su equipo; no se envían a ningún organismo.)")
    datos: Dict[str, Any] = {"provincia": curso.provincia}
    for campo in CAMPOS_FORMULARIO:
        if campo["name"] == "consentimiento":
            valor = input(f"  {campo['label']} [s/n]: ").strip().lower()
            datos["consentimiento"] = valor in ("s", "si", "sí", "y", "yes")
            continue
        if campo["type"] == "select":
            print(f"  {campo['label']}: " + ", ".join(f"{i}={op}" for i, op in enumerate(campo['options'])))
            idx = input("  Elija número (Enter para omitir): ").strip()
            datos[campo["name"]] = campo["options"][int(idx)] if idx.isdigit() and int(idx) < len(campo["options"]) else ""
            continue
        etiqueta = campo["label"] + ("*" if campo["required"] else "")
        datos[campo["name"]] = input(f"  {etiqueta}: ").strip()
    return datos


def cmd_buscar(store: Store, args: argparse.Namespace) -> int:
    q = SearchQuery.desde_dict(vars(args))
    resultados = buscar_cursos(store.listar_cursos(), q)
    if args.formato == "json":
        print(json.dumps([c.to_dict() for c, _ in resultados], ensure_ascii=False, indent=2))
    elif args.formato == "csv":
        sys.stdout.buffer.write(generar_csv(c for c, _ in resultados))
    elif args.formato == "ids":
        for c, _ in resultados:
            print(c.id)
    else:
        print(_tabla_cursos(resultados))
        if args.facetas:
            f = facetas([c for c, _ in resultados])
            print("\nFACETAS:", json.dumps(f, ensure_ascii=False))
    return 0


def cmd_curso(store: Store, args: argparse.Namespace) -> int:
    curso = store.get_curso(args.id)
    if not curso:
        print(f"Error: no existe el curso '{args.id}'", file=sys.stderr)
        return 1
    centro = store.get_centro(curso.centro_id) if curso.centro_id else None
    if not (args.pdf or args.docx or args.csv or args.json):
        print(_ficha(curso, centro))
        return 0
    if args.pdf:
        print("PDF guardado:", exportar_curso(curso, "pdf", args.pdf, centro))
    if args.docx:
        print("DOCX guardado:", exportar_curso(curso, "docx", args.docx, centro))
    if args.csv:
        print("CSV guardado:", exportar_curso(curso, "csv", args.csv, centro))
    if args.json:
        ruta = guardar(json.dumps(curso.to_dict(), ensure_ascii=False, indent=2).encode("utf-8"), args.json)
        print("JSON guardado:", ruta)
    return 0


def cmd_exportar(store: Store, args: argparse.Namespace) -> int:
    ids = [x.strip() for x in (args.ids or "").split(",") if x.strip()]
    if args.todos:
        cursos = store.listar_cursos()
    else:
        cursos = []
        for cid in ids:
            c = store.get_curso(cid)
            if c is None:
                print(f"Aviso: curso '{cid}' no encontrado, se omite.", file=sys.stderr)
            else:
                cursos.append(c)
    if not cursos:
        print("No hay cursos para exportar.", file=sys.stderr)
        return 1
    if len(cursos) > 1 and args.formato.lower() not in ("csv", "json", "pdf", "docx"):
        print("Error: para varios cursos use csv (o json/pdf/docx).", file=sys.stderr)
        return 1
    if len(cursos) == 1 and args.formato.lower() in ("pdf", "docx"):
        centro = store.get_centro(cursos[0].centro_id) if cursos[0].centro_id else None
        print("Exportado:", exportar_curso(cursos[0], args.formato, args.salida, centro))
    else:
        print("Exportado:", exportar_listado(cursos, args.formato, args.salida))
    return 0


def cmd_inscribir(store: Store, args: argparse.Namespace) -> int:
    curso = store.get_curso(args.curso)
    if not curso:
        print(f"Error: no existe el curso '{args.curso}'", file=sys.stderr)
        return 1
    centro = store.get_centro(curso.centro_id) if curso.centro_id else None
    if args.datos:
        datos = json.loads(Path(args.datos).read_text(encoding="utf-8"))
    elif args.interactivo or sys.stdin.isatty():
        datos = _pedir_formulario(curso, centro)
    else:
        datos = json.load(sys.stdin)
    errores = validar_formulario(datos)
    if errores:
        print("Errores en el formulario:\n - " + "\n - ".join(errores), file=sys.stderr)
        return 2
    ins = crear_inscripcion(store, args.curso, datos, exportar=args.exportar or "")
    print(f"Preinscripción local guardada: {ins.id} para '{ins.curso_titulo}'")
    print("Recuerde: esta acción NO realiza la inscripción oficial. Presente la ficha en el centro o sede electrónica.")
    return 0


def cmd_centros(store: Store, args: argparse.Namespace) -> int:
    centros = buscar_centros(store.listar_centros(), q=args.q or "", ccaa=args.ccaa or "",
                             provincia=args.provincia or "", tipo=args.tipo or "")
    if args.formato == "json":
        print(json.dumps([c.to_dict() for c in centros], ensure_ascii=False, indent=2))
    elif args.formato == "csv":
        import csv, io
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(Centro.__dataclass_fields__), delimiter=";")
        w.writeheader()
        for c in centros:
            d = c.to_dict()
            d["modalidades"] = ", ".join(d["modalidades"])
            w.writerow(d)
        sys.stdout.buffer.write(b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8"))
    else:
        print(_tabla_centros(centros))
    return 0


def cmd_actualizar(store: Store, args: argparse.Namespace) -> int:
    nombres = args.adaptador or None
    # --publicos es atajo para todos los proveedores públicos (SEPE/FUNDAE/CCAA/semilla)
    if getattr(args, "publicos", False):
        nombres = ["publicos"]
    informe = actualizar(store, nombres=nombres, feed=args.feed, dry_run=args.dry_run)
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    return 0


def cmd_verificar(store: Store, args: argparse.Namespace) -> int:
    informe = store.verificar()
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    return 0 if informe["ok"] else 1


def cmd_familias(store: Store, args: argparse.Namespace) -> int:
    ruta = Path(__file__).resolve().parent.parent / "data" / "familias.json"
    if not ruta.exists():
        print("No se encuentra data/familias.json", file=sys.stderr)
        return 1
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    idioma = args.idioma or "es"
    if idioma not in IDIOMAS:
        print(f"Idioma inválido. Disponibles: {', '.join(IDIOMAS)}", file=sys.stderr)
        return 1
    print(f"# Familias profesionales del SEPE · {IDIOMA_NOMBRES[idioma]} ({idioma})\n")
    for f in datos["familias"]:
        print(f"{f['codigo']} · {f['nombre'][idioma]}")
        if args.detallado:
            print("   " + f["descripcion"][idioma])
            print("   Ejemplos: " + ", ".join(f["ejemplos_especialidades"]))
    return 0


def cmd_inicializar(store: Store, args: argparse.Namespace) -> int:
    res = store.inicializar(forzar_semilla=args.forzar)
    print("Base de datos inicializada:", json.dumps(res, ensure_ascii=False))
    return 0


def cmd_interactivo(store: Store, args: argparse.Namespace) -> int:
    """Menú TUI pensado para Termux y terminales sin entorno gráfico."""
    while True:
        conteo = store.contar()
        print("\n" + "=" * 70)
        print(f" {__app_name__} v{__version__} · CLI/TUI")
        print(f" Cursos: {conteo['cursos']} (SEPE {conteo['cursos_sepe']} · Gratuitos {conteo['cursos_gratuito']} · Privados {conteo['cursos_privado']}) | Centros: {conteo['centros']}")
        print("=" * 70)
        print(" 1) Buscar cursos")
        print(" 2) Ver ficha de un curso y exportar PDF/DOCX/CSV")
        print(" 3) Exportar varios cursos a CSV")
        print(" 4) Darse de alta (preinscripción local)")
        print(" 5) Buscar centros de formación")
        print(" 6) Actualizar cursos y centros")
        print(" 7) Verificar integridad de los datos")
        print(" 8) Abrir interfaz web local")
        print(" 0) Salir")
        op = input("\nElija una opción: ").strip()
        try:
            if op == "0":
                return 0
            elif op == "1":
                q = SearchQuery.desde_dict({
                    "q": input("Palabras clave (Enter para todas): ").strip(),
                    "fuente": input("Fuente [sepe/gratuito/privado] (Enter=todas): ").strip(),
                    "provincia": input("Provincia (Enter=todas): ").strip(),
                    "descripcion": input("Texto en descripción (Enter=ninguno): ").strip(),
                })
                print(_tabla_cursos(buscar_cursos(store.listar_cursos(), q)))
            elif op == "2":
                cid = input("ID del curso: ").strip()
                c = store.get_curso(cid)
                if c:
                    centro = store.get_centro(c.centro_id) if c.centro_id else None
                    print(_ficha(c, centro))
                    fmt = input("Guardar como [pdf/docx/csv/Enter=no]: ").strip().lower()
                    if fmt in ("pdf", "docx", "csv"):
                        ruta = input("Ruta de salida (Enter=auto): ").strip() or f"{cid}.{fmt}"
                        print("Guardado:", exportar_curso(c, fmt, ruta, centro))
                else:
                    print("Curso no encontrado.")
            elif op == "3":
                ids = input("IDs separados por comas: ").strip()
                ruta = input("Ruta CSV (Enter=listado.csv): ").strip() or "listado.csv"
                sub = argparse.Namespace(ids=ids, todos=False, formato="csv", salida=ruta)
                cmd_exportar(store, sub)
            elif op == "4":
                cid = input("ID del curso para darse de alta: ").strip()
                c = store.get_curso(cid)
                if not c:
                    print("Curso no encontrado.")
                    continue
                datos = _pedir_formulario(c, store.get_centro(c.centro_id) if c.centro_id else None)
                errores = validar_formulario(datos)
                if errores:
                    print("Errores: " + "; ".join(errores))
                    continue
                ins = crear_inscripcion(store, cid, datos, exportar="pdf" if input("¿Guardar ficha PDF? [s/n]: ").lower().startswith("s") else "")
                print("Preinscripción local:", ins.id)
            elif op == "5":
                texto = input("Buscar centro por texto (Enter=todos): ").strip()
                print(_tabla_centros(buscar_centros(store.listar_centros(), texto)))
            elif op == "6":
                print("Adaptadores: [1] semilla  [2] públicos (SEPE/FUNDAE/CCAA/semilla)  [3] todos")
                modo = input("Elija (Enter=2): ").strip() or "2"
                nombres = None
                if modo == "1":
                    nombres = ["semilla"]
                elif modo == "3":
                    nombres = ["todos"]
                else:
                    nombres = ["publicos"]
                feed = input("Feed JSON/CSV opcional (Enter=ninguno): ").strip() or None
                cmd_actualizar(store, argparse.Namespace(adaptador=nombres, feed=feed, dry_run=False, publicos=False))
            elif op == "7":
                cmd_verificar(store, argparse.Namespace())
            elif op == "8":
                from .web import servir
                servir(store, host="127.0.0.1", port=8080)
            else:
                print("Opción no válida.")
        except (KeyboardInterrupt, EOFError):
            return 0
        except Exception as exc:
            print(f"Error: {exc}")


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="buscacursos",
                                description=f"{__app_name__} v{__version__} — CLI y GUI")
    p.add_argument("--db", help="Ruta al fichero SQLite (por defecto data/buscacursos.db)")
    sub = p.add_subparsers(dest="comando")

    ini = sub.add_parser("inicializar", help="Crea la BD e importa los datos semilla")
    ini.add_argument("--forzar", action="store_true", help="Reimporta la semilla")
    ini.set_defaults(func=cmd_inicializar)

    b = sub.add_parser("buscar", help="Buscar cursos por palabras clave, descripción, familia, ubicación...")
    b.add_argument("--q", "-q", default="", help="Palabras clave en cualquier campo")
    b.add_argument("--titulo", default="")
    b.add_argument("--descripcion", default="", help="Texto que debe aparecer en la descripción/requisitos")
    b.add_argument("--familia", default="", help="Código o nombre de familia profesional")
    b.add_argument("--fuente", choices=["sepe", "gratuito", "privado"], default="")
    b.add_argument("--centro", default="", help="ID o nombre del centro")
    b.add_argument("--provincia", default="")
    b.add_argument("--ccaa", default="")
    b.add_argument("--modalidad", choices=["presencial", "teleformacion", "mixta"], default="")
    b.add_argument("--gratuito", choices=["true", "false"], default=None)
    b.add_argument("--precio-max", type=float, default=None)
    b.add_argument("--horas-min", type=int, default=None)
    b.add_argument("--horas-max", type=int, default=None)
    b.add_argument("--certificado", default="")
    b.add_argument("--palabras-clave", default="", help="Lista separada por comas (todas deben coincidir)")
    b.add_argument("--ordenar", choices=["relevancia", "titulo", "horas", "precio", "recientes"], default="relevancia")
    b.add_argument("--limite", type=int, default=0)
    b.add_argument("--offset", type=int, default=0)
    b.add_argument("--formato", choices=["tabla", "json", "csv", "ids"], default="tabla")
    b.add_argument("--facetas", action="store_true")
    b.set_defaults(func=cmd_buscar)

    c = sub.add_parser("curso", help="Muestra la ficha de un curso y permite exportarla")
    c.add_argument("id")
    c.add_argument("--pdf", help="Ruta del PDF a generar")
    c.add_argument("--docx", help="Ruta del DOCX a generar")
    c.add_argument("--csv", help="Ruta del CSV a generar")
    c.add_argument("--json", help="Ruta del JSON a generar")
    c.set_defaults(func=cmd_curso)

    e = sub.add_parser("exportar", help="Exporta uno o varios cursos (varios -> CSV por defecto)")
    e.add_argument("--ids", help="IDs separados por comas")
    e.add_argument("--todos", action="store_true")
    e.add_argument("--formato", default="csv", choices=["csv", "pdf", "docx", "json"])
    e.add_argument("--salida", "-o", default="listado_cursos.csv")
    e.set_defaults(func=cmd_exportar)

    i = sub.add_parser("inscribir", help="Formulario básico de preinscripción local")
    i.add_argument("--curso", required=True, help="ID del curso")
    i.add_argument("--datos", help="JSON con los datos del formulario (si no, se piden por consola)")
    i.add_argument("--interactivo", action="store_true")
    i.add_argument("--exportar", help="Guardar ficha de preinscripción en PDF o DOCX")
    i.set_defaults(func=cmd_inscribir)

    ce = sub.add_parser("centros", help="Consulta la base de datos de centros de formación")
    ce.add_argument("--q", default="")
    ce.add_argument("--ccaa", default="")
    ce.add_argument("--provincia", default="")
    ce.add_argument("--tipo", choices=["publico", "privado", "concertado"], default="")
    ce.add_argument("--formato", choices=["tabla", "json", "csv"], default="tabla")
    ce.set_defaults(func=cmd_centros)

    ac = sub.add_parser("actualizar", help="Actualiza centros y cursos desde los adaptadores")
    ac.add_argument("--adaptador", nargs="+",
                    choices=["semilla", "json_feed", "sepe_sede", "fundae", "ccaa", "publicos", "todos"],
                    help="Adaptadores a ejecutar. 'publicos' = semilla+sepe_sede+fundae+ccaa. 'todos' incluye json_feed.")
    ac.add_argument("--feed", help="Ruta o URL del feed JSON/CSV para json_feed")
    ac.add_argument("--publicos", action="store_true",
                    help="Atajo para actualizar desde todos los proveedores públicos disponibles")
    ac.add_argument("--dry-run", action="store_true", help="Simula sin modificar la BD")
    ac.set_defaults(func=cmd_actualizar)

    sub.add_parser("verificar", help="Verifica la integridad y consistencia de los datos actuales") \
        .set_defaults(func=cmd_verificar)

    f = sub.add_parser("familias", help="Lista las 26 familias profesionales en 8 idiomas")
    f.add_argument("--idioma", choices=list(IDIOMAS), default="es")
    f.add_argument("--detallado", action="store_true")
    f.set_defaults(func=cmd_familias)

    sub.add_parser("gui", help="Abre la interfaz gráfica de escritorio (Tkinter)") \
        .set_defaults(func=lambda s, a: _abrir_gui(s))

    w = sub.add_parser("web", help="Abre la interfaz gráfica web local")
    w.add_argument("--host", default="127.0.0.1")
    w.add_argument("--port", type=int, default=8080)
    w.add_argument("--no-navegador", action="store_true")
    w.set_defaults(func=lambda s, a: _abrir_web(s, a))

    sub.add_parser("interactivo", help="Menú TUI interactivo (ideal para Termux)") \
        .set_defaults(func=cmd_interactivo)
    return p


def _abrir_gui(store: Store) -> int:
    from .gui import lanzar
    lanzar(store)
    return 0


def _abrir_web(store: Store, args: argparse.Namespace) -> int:
    from .web import servir
    servir(store, host=args.host, port=args.port, abrir_navegador=not args.no_navegador)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    store = Store(Path(args.db) if args.db else None)
    if not getattr(args, "comando", None) or args.comando in ("gui", "web", "interactivo"):
        store.inicializar()
    try:
        if not getattr(args, "comando", None):
            parser.print_help()
            return 0
        return args.func(store, args)
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
