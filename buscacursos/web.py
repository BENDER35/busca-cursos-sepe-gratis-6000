"""Interfaz gráfica web local (sin dependencias externas; útil también en Android/Termux)."""

from __future__ import annotations

import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import parse_qs, unquote, urlparse

from .enrollment import crear_inscripcion

from .search import SearchQuery, buscar_centros, buscar_cursos, facetas
from .store import Store
from .updater import actualizar

UI_PATH = Path(__file__).resolve().parent / "web_ui.html"


def crear_handler(store: Store):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            pass

        def _enviar(self, datos: bytes, tipo: str = "application/json; charset=utf-8",
                    codigo: int = 200, descarga: str = "") -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(datos)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            if descarga:
                self.send_header("Content-Disposition", f'attachment; filename="{descarga}"')
            self.end_headers()
            self.wfile.write(datos)

        def _json(self, obj: Any, codigo: int = 200) -> None:
            self._enviar(json.dumps(obj, ensure_ascii=False).encode("utf-8"), codigo=codigo)

        def _cuerpo(self) -> Dict[str, Any]:
            largo = int(self.headers.get("Content-Length", "0") or 0)
            if not largo:
                return {}
            return json.loads(self.rfile.read(largo).decode("utf-8"))

        def do_OPTIONS(self):
            self._enviar(b"", codigo=204)

        def do_GET(self):
            u = urlparse(self.path)
            ruta, params = u.path, parse_qs(u.query)
            try:
                if ruta in ("/", "/index.html"):
                    self._enviar(UI_PATH.read_bytes(), "text/html; charset=utf-8")
                elif ruta == "/api/cursos":
                    q = SearchQuery.desde_dict({k: v[0] for k, v in params.items()})
                    res = [c.to_dict() for c, _ in buscar_cursos(store.listar_cursos(), q)]
                    self._json({"cursos": res, "total": len(res), "facetas": facetas(store.listar_cursos())})
                elif ruta.startswith("/api/curso/"):
                    cid = unquote(ruta[len("/api/curso/"):])
                    c = store.get_curso(cid)
                    if not c:
                        self._json({"error": "Curso no encontrado"}, 404)
                        return
                    centro = store.get_centro(c.centro_id) if c.centro_id else None
                    self._json({"curso": c.to_dict(), "centro": centro.to_dict() if centro else None})
                elif ruta == "/api/centros":
                    centros = buscar_centros(store.listar_centros(), q=params.get("q", [""])[0],
                                             ccaa=params.get("ccaa", [""])[0],
                                             provincia=params.get("provincia", [""])[0],
                                             tipo=params.get("tipo", [""])[0])
                    self._json({"centros": [c.to_dict() for c in centros], "total": len(centros)})
                elif ruta == "/api/formulario":
                    from .enrollment import CAMPOS_FORMULARIO
                    self._json({"campos": CAMPOS_FORMULARIO})
                elif ruta == "/api/verificar":
                    self._json(store.verificar())
                elif ruta == "/api/familias":
                    p = Path(__file__).resolve().parent.parent / "data" / "familias.json"
                    datos = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"familias": []}
                    idioma = params.get("idioma", ["es"])[0]
                    self._json({"idiomas": datos.get("idiomas", []), "idioma": idioma,
                                "familias": [{"codigo": f["codigo"], "nombre": f["nombre"].get(idioma, ""),
                                              "descripcion": f["descripcion"].get(idioma, ""),
                                              "ejemplos": f["ejemplos_especialidades"]}
                                             for f in datos.get("familias", [])]})
                elif ruta.startswith("/export/curso/"):
                    parte = ruta[len("/export/curso/"):]
                    cid, _, fmt = parte.rpartition(".")
                    c = store.get_curso(unquote(cid))
                    if not c:
                        self._json({"error": "Curso no encontrado"}, 404)
                        return
                    centro = store.get_centro(c.centro_id) if c.centro_id else None
                    from . import exporters
                    Generar = {
                        "pdf": exporters.generar_pdf(exporters.curso_a_lineas(c, centro), c.titulo),
                        "docx": exporters.generar_docx(exporters.curso_a_lineas(c, centro), c.titulo),
                        "csv": exporters.generar_csv([c]),
                        "json": exporters.generar_json(c.to_dict()),
                    }
                    if fmt.lower() not in Generar:
                        self._json({"error": "Formato no soportado"}, 400)
                        return
                    mime = {"pdf": "application/pdf", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            "csv": "text/csv; charset=utf-8", "json": "application/json"}[fmt.lower()]
                    self._enviar(Generar[fmt.lower()], mime, descarga=f"{c.id}.{fmt.lower()}")
                elif ruta == "/export/listado":
                    ids = [x for x in params.get("ids", [""])[0].split(",") if x]
                    cursos = [c for cid in ids if (c := store.get_curso(cid))]
                    fmt = params.get("fmt", ["csv"])[0].lower()
                    from . import exporters
                    if fmt == "csv":
                        data, mime = exporters.generar_csv(cursos), "text/csv; charset=utf-8"
                    elif fmt == "json":
                        data, mime = exporters.generar_json([c.to_dict() for c in cursos]), "application/json"
                    elif fmt in ("pdf", "docx"):
                        lineas = [("titulo", "Listado de cursos"),
                                  ("subtitulo", f"{len(cursos)} cursos seleccionados")]
                        for c in cursos:
                            lineas += [("titulo2", c.titulo), ("normal", c.resumen())]
                        data = exporters.generar_pdf(lineas) if fmt == "pdf" else exporters.generar_docx(lineas)
                        mime = "application/pdf" if fmt == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    else:
                        self._json({"error": "Formato no soportado"}, 400)
                        return
                    self._enviar(data, mime, descarga=f"listado_cursos.{fmt}")
                else:
                    self._json({"error": "Ruta no encontrada"}, 404)
            except Exception as exc:
                self._json({"error": str(exc)}, 500)

        def do_POST(self):
            u = urlparse(self.path)
            try:
                if u.path == "/api/inscripcion":
                    datos = self._cuerpo()
                    curso_id = datos.pop("curso_id", "")
                    exportar = datos.pop("exportar", "")
                    ins = crear_inscripcion(store, curso_id, datos, exportar=exportar if exportar in ("pdf", "docx") else "")
                    self._json({"ok": True, "inscripcion": ins.to_dict()})
                elif u.path == "/api/actualizar":
                    datos = self._cuerpo()
                    nombres = datos.get("adaptadores") or None
                    if datos.get("publicos"):
                        nombres = ["publicos"]
                    informe = actualizar(store, nombres=nombres,
                                         feed=datos.get("feed") or None,
                                         dry_run=bool(datos.get("dry_run", False)))
                    self._json(informe)
                else:
                    self._json({"error": "Ruta no encontrada"}, 404)
            except Exception as exc:
                self._json({"error": str(exc)}, 400)

    return Handler


def servir(store: Store, host: str = "127.0.0.1", port: int = 8080,
           abrir_navegador: bool = True) -> None:
    servidor = ThreadingHTTPServer((host, port), crear_handler(store))
    url = f"http://{host}:{port}/"
    print(f"Interfaz web disponible en {url}  (Ctrl+C para salir)")
    if abrir_navegador:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()
