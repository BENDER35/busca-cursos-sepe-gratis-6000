"""Pruebas automatizadas del núcleo, exportadores, inscripción, actualizador y API web."""

from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from buscacursos.cli import main as cli_main
from buscacursos.enrollment import crear_inscripcion, validar_dni_nie, validar_formulario
from buscacursos.exporters import exportar_curso, exportar_inscripcion, exportar_listado, generar_pdf
from buscacursos.models import Centro, Curso
from buscacursos.search import SearchQuery, buscar_centros, buscar_cursos, facetas
from buscacursos.store import Store
from buscacursos.updater import actualizar, construir_adaptadores

RAIZ = Path(__file__).resolve().parent.parent
DATOS_VALIDOS = {
    "nombre": "Ana", "apellidos": "García López", "dni": "12345678Z",
    "email": "ana@example.es", "telefono": "612345678",
    "fecha_nacimiento": "1992-04-12", "provincia": "Madrid",
    "situacion_laboral": "Desempleado/a", "comentarios": "Prueba",
    "consentimiento": True,
}


class TestBaseDatos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "test.db")
        self.store.inicializar()

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def test_semilla_y_verificacion(self):
        info = self.store.verificar()
        self.assertTrue(info["ok"], info["problemas"])
        self.assertGreaterEqual(info["cursos"], 30)
        self.assertGreaterEqual(info["centros"], 40)
        for fuente in ("sepe", "gratuito", "privado"):
            self.assertGreater(info["por_fuente"][fuente], 0)
        # Todas las CCAA españolas presentes
        ccaa = {c.ccaa for c in self.store.listar_centros()}
        for esperada in ("Andalucía", "Cataluña", "Galicia", "País Vasco", "Ceuta", "Melilla", "Principado de Asturias"):
            self.assertIn(esperada, ccaa)

    def test_busquedas(self):
        cursos = self.store.listar_cursos()
        self.assertEqual([c.id for c, _ in buscar_cursos(cursos, SearchQuery(q="python"))], ["CUR-GRA-002"])
        res = buscar_cursos(cursos, SearchQuery(q="CURSO", descripcion="certificado", fuente="sepe"))
        self.assertGreater(len(res), 0)
        self.assertTrue(all(c.fuente == "sepe" and "certificado" in c.texto_busqueda() for c, _ in res))
        # Tolerancia a acentos y mayúsculas
        self.assertGreater(len(buscar_cursos(cursos, SearchQuery(q="ADMINISTRACION"))), 0)
        self.assertEqual(len(buscar_cursos(cursos, SearchQuery(gratuito=False))), 12)
        self.assertEqual(len(buscar_cursos(cursos, SearchQuery(precio_max=300))),
                         len([c for c in cursos if c.precio <= 300]))
        self.assertGreater(len(buscar_centros(self.store.listar_centros(), q="Lanbide")), 0)
        f = facetas(cursos)
        self.assertIn("IFC", f["familia"])

    def test_upsert_idempotente(self):
        c = Curso(id="TEST-1", titulo="Curso de prueba", descripcion="Descripción", fuente="sepe")
        self.assertEqual(self.store.upsert_curso(c)[0], "nuevo")
        self.assertEqual(self.store.upsert_curso(c)[0], "sin_cambios")
        c.titulo = "Curso de prueba actualizado"
        self.assertEqual(self.store.upsert_curso(c)[0], "actualizado")
        self.assertEqual(self.store.get_curso("TEST-1").titulo, "Curso de prueba actualizado")

    def test_exportaciones(self):
        tmp = Path(self.tmp.name)
        curso = self.store.get_curso("CUR-SEPE-001")
        centro = self.store.get_centro(curso.centro_id)
        p = exportar_curso(curso, "pdf", tmp / "ficha.pdf", centro)
        self.assertTrue(p.read_bytes().startswith(b"%PDF-1.4"))
        d = exportar_curso(curso, "docx", tmp / "ficha.docx", centro)
        with zipfile.ZipFile(d) as z:
            self.assertIn("word/document.xml", z.namelist())
            self.assertIn("Administración".encode("utf-8"), z.read("word/document.xml"))
        csv1 = exportar_curso(curso, "csv", tmp / "ficha.csv")
        self.assertTrue(csv1.read_bytes().startswith(b"\xef\xbb\xbf"))
        csv2 = exportar_listado(self.store.listar_cursos()[:5], "csv", tmp / "listado.csv")
        self.assertEqual(len(csv2.read_text(encoding="utf-8-sig").splitlines()), 6)
        pdf_lista = exportar_listado(self.store.listar_cursos()[:40], "pdf", tmp / "lista.pdf")
        self.assertIn(b"/Type /Pages", pdf_lista.read_bytes())

    def test_inscripcion(self):
        self.assertTrue(validar_dni_nie("12345678Z"))
        self.assertFalse(validar_dni_nie("12345678A"))
        self.assertTrue(validar_dni_nie("X1234567L"))
        self.assertEqual(len(validar_formulario({})), 6)  # 5 campos obligatorios + consentimiento
        ins = crear_inscripcion(self.store, "CUR-SEPE-001", DATOS_VALIDOS,
                                exportar=str(Path(self.tmp.name) / "pre.pdf"))
        self.assertEqual(ins.curso_id, "CUR-SEPE-001")
        self.assertEqual(self.store.contar()["inscripciones"], 1)
        p = exportar_inscripcion(ins, "docx", Path(self.tmp.name) / "pre.docx")
        self.assertTrue(zipfile.is_zipfile(p))
        with self.assertRaises(ValueError):
            crear_inscripcion(self.store, "NO-EXISTE", DATOS_VALIDOS)

    def test_actualizador(self):
        ad = construir_adaptadores(["json_feed"], str(RAIZ / "data" / "feed_ejemplo.json"))
        sim = actualizar(self.store, adaptadores=ad, dry_run=True)
        self.assertEqual(sim["cursos"]["nuevo"], 3)
        self.assertEqual(sim["centros"]["nuevo"], 3)
        self.assertEqual(self.store.contar()["cursos"], 34)  # sin cambios
        real = actualizar(self.store, adaptadores=ad)
        self.assertEqual(real["cursos"]["nuevo"], 3)
        self.assertEqual(self.store.contar()["cursos"], 37)
        self.assertEqual(self.store.contar()["centros"], 49)
        otra_vez = actualizar(self.store, adaptadores=ad)
        self.assertEqual(otra_vez["cursos"]["sin_cambios"], 3)
        self.assertTrue(self.store.verificar()["ok"])
        self.assertGreaterEqual(len(self.store.historial_actualizaciones()), 6)

    def test_familias_multilingues(self):
        datos = json.loads((RAIZ / "data" / "familias.json").read_text(encoding="utf-8"))
        self.assertEqual(len(datos["familias"]), 26)
        idiomas = {"es", "en", "ast", "de", "and", "eu", "ca", "gl"}
        for f in datos["familias"]:
            self.assertEqual(set(f["nombre"]), idiomas)
            self.assertEqual(set(f["descripcion"]), idiomas)
            for idi, texto in f["descripcion"].items():
                self.assertGreater(len(texto), 50, (f["codigo"], idi))
                self.assertNotIn("{d}", texto)

    def test_cli(self):
        self.assertEqual(cli_main(["--db", str(Path(self.tmp.name) / "cli.db"), "inicializar"]), 0)
        self.assertEqual(cli_main(["--db", str(Path(self.tmp.name) / "cli.db"), "verificar"]), 0)
        self.assertEqual(cli_main(["--db", str(Path(self.tmp.name) / "cli.db"), "buscar",
                                   "--q", "cocina", "--formato", "ids"]), 0)
        self.assertEqual(cli_main(["--db", str(Path(self.tmp.name) / "cli.db"), "familias",
                                   "--idioma", "eu"]), 0)


class TestWebAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import threading
        from http.server import ThreadingHTTPServer
        from buscacursos.web import crear_handler
        cls.tmp = tempfile.TemporaryDirectory()
        cls.store = Store(Path(cls.tmp.name) / "web.db")
        cls.store.inicializar()
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), crear_handler(cls.store))
        cls.puerto = cls.httpd.server_address[1]
        cls.hilo = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.store.close()
        cls.tmp.cleanup()

    def url(self, path):
        return f"http://127.0.0.1:{self.puerto}{path}"

    def test_endpoints(self):
        import urllib.request
        with urllib.request.urlopen(self.url("/")) as r:
            self.assertIn(b"BuscaCursos", r.read())
        with urllib.request.urlopen(self.url("/api/cursos?q=python")) as r:
            d = json.loads(r.read())
            self.assertEqual(d["total"], 1)
        with urllib.request.urlopen(self.url("/api/curso/CUR-SEPE-001")) as r:
            self.assertEqual(json.loads(r.read())["curso"]["fuente"], "sepe")
        with urllib.request.urlopen(self.url("/api/centros?ccaa=Galicia")) as r:
            self.assertGreater(json.loads(r.read())["total"], 0)
        with urllib.request.urlopen(self.url("/api/familias?idioma=ast")) as r:
            self.assertEqual(len(json.loads(r.read())["familias"]), 26)
        with urllib.request.urlopen(self.url("/api/verificar")) as r:
            self.assertTrue(json.loads(r.read())["ok"])
        with urllib.request.urlopen(self.url("/export/curso/CUR-SEPE-001.pdf")) as r:
            self.assertTrue(r.read().startswith(b"%PDF"))
        with urllib.request.urlopen(self.url("/export/curso/CUR-SEPE-001.docx")) as r:
            self.assertTrue(zipfile.is_zipfile(__import__("io").BytesIO(r.read())))
        body = json.dumps({"curso_id": "CUR-SEPE-001", **DATOS_VALIDOS}).encode("utf-8")
        req = urllib.request.Request(self.url("/api/inscripcion"), data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            self.assertTrue(json.loads(r.read())["ok"])
        req = urllib.request.Request(self.url("/api/actualizar"),
                                     data=json.dumps({"adaptadores": ["semilla"]}).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            self.assertIn("cursos", json.loads(r.read()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
