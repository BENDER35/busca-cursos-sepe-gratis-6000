"""Almacenamiento SQLite del catálogo, centros y preinscripciones."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .models import (
    FUENTES_VALIDAS,
    MODALIDADES_VALIDAS,
    TIPOS_CENTRO,
    ahora_iso,
    Centro,
    Curso,
    Inscripcion,
)

import os
import shutil
import sys

RAIZ = Path(__file__).resolve().parent.parent
DATADIR = RAIZ / "data"  # datos semilla de solo lectura (empaquetados)


def _dir_datos_usuario() -> Path:
    """Directorio escribible por el usuario para la BD y exportaciones.

    Se usa para evitar fallos de permisos cuando la aplicación está instalada
    en /usr/share (paquete .deb/.rpm) o en otras rutas de solo lectura.
    Se puede forzar con la variable de entorno BUSCACURSOS_HOME.
    """
    env = os.environ.get("BUSCACURSOS_HOME")
    if env:
        return Path(env).expanduser()
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
        return base / "BuscaCursosSEPE"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "BuscaCursosSEPE"
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".local" / "share"
    return base / "buscacursos"


def _db_por_defecto() -> Path:
    """Ruta por defecto de la BD: usuario > paquete (solo si ya es escribible)."""
    explicita = os.environ.get("BUSCACURSOS_DB")
    if explicita:
        return Path(explicita).expanduser()
    user_dir = _dir_datos_usuario()
    user_db = user_dir / "buscacursos.db"
    if user_db.exists():
        return user_db
    # Si la BD empaquetada existe y es escribible (modo portable), usarla.
    pkg_db = DATADIR / "buscacursos.db"
    if pkg_db.exists() and os.access(pkg_db, os.W_OK) and os.access(DATADIR, os.W_OK):
        return pkg_db
    # Instalación de sistema o primera ejecución: usar directorio de usuario.
    return user_db


DB_POR_DEFECTO = _db_por_defecto()

SCHEMA = """
CREATE TABLE IF NOT EXISTS centros (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    ccaa TEXT NOT NULL,
    provincia TEXT NOT NULL,
    municipio TEXT DEFAULT '',
    direccion TEXT DEFAULT '',
    codigo_postal TEXT DEFAULT '',
    telefono TEXT DEFAULT '',
    email TEXT DEFAULT '',
    web TEXT DEFAULT '',
    tipo TEXT DEFAULT 'publico',
    modalidades TEXT DEFAULT '[]',
    fuente TEXT DEFAULT 'semilla',
    verificado INTEGER DEFAULT 0,
    notas TEXT DEFAULT '',
    actualizado TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS cursos (
    id TEXT PRIMARY KEY,
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    fuente TEXT NOT NULL,
    familia TEXT DEFAULT '',
    codigo_especialidad TEXT DEFAULT '',
    centro_id TEXT DEFAULT '',
    centro_nombre TEXT DEFAULT '',
    ccaa TEXT DEFAULT '',
    provincia TEXT DEFAULT '',
    modalidad TEXT DEFAULT 'presencial',
    horas INTEGER DEFAULT 0,
    precio REAL DEFAULT 0,
    gratuito INTEGER DEFAULT 1,
    certificado TEXT DEFAULT '',
    requisitos TEXT DEFAULT '',
    destinatarios TEXT DEFAULT '',
    fecha_inicio TEXT DEFAULT '',
    fecha_fin TEXT DEFAULT '',
    plazas INTEGER DEFAULT 0,
    url TEXT DEFAULT '',
    palabras_clave TEXT DEFAULT '[]',
    idioma TEXT DEFAULT 'es',
    actualizado TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS inscripciones (
    id TEXT PRIMARY KEY,
    curso_id TEXT NOT NULL,
    curso_titulo TEXT NOT NULL,
    centro_id TEXT DEFAULT '',
    centro_nombre TEXT DEFAULT '',
    nombre TEXT NOT NULL,
    apellidos TEXT NOT NULL,
    dni TEXT NOT NULL,
    email TEXT NOT NULL,
    telefono TEXT NOT NULL,
    fecha_nacimiento TEXT DEFAULT '',
    provincia TEXT DEFAULT '',
    situacion_laboral TEXT DEFAULT '',
    comentarios TEXT DEFAULT '',
    consentimiento INTEGER DEFAULT 0,
    fecha_creacion TEXT NOT NULL,
    estado TEXT DEFAULT 'preinscripcion-local'
);
CREATE TABLE IF NOT EXISTS actualizaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT NOT NULL,
    adaptador TEXT NOT NULL,
    entidad TEXT NOT NULL,
    accion TEXT NOT NULL,
    registro_id TEXT NOT NULL,
    detalle TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS metadata (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_cursos_fuente ON cursos(fuente);
CREATE INDEX IF NOT EXISTS idx_cursos_familia ON cursos(familia);
CREATE INDEX IF NOT EXISTS idx_cursos_centro ON cursos(centro_id);
CREATE INDEX IF NOT EXISTS idx_centros_ccaa ON centros(ccaa);
"""

# Corrección de importación de rutas de datos (definidas abajo para evitar dependencias circulares)
CENTROS_JSON = DATADIR / "centros.json"
CURSOS_JSON = DATADIR / "cursos.json"


class Store:
    """Fachada de acceso a la base de datos local."""

    def __init__(self, db_path: Optional[Path] = None):
        if db_path:
            self.db_path = Path(db_path)
        else:
            self.db_path = DB_POR_DEFECTO
            # Si la BD empaquetada es de solo lectura (p. ej. /usr/share con .deb),
            # copiarla al directorio del usuario para permitir actualizaciones.
            pkg_db = DATADIR / "buscacursos.db"
            if self.db_path != pkg_db and not self.db_path.exists() and pkg_db.exists():
                self.db_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(pkg_db, self.db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *_exc) -> None:
        self.close()

    # ---------- centros ----------

    def _fila_centro(self, row: sqlite3.Row) -> Centro:
        d = dict(row)
        d["modalidades"] = json.loads(d.get("modalidades") or "[]")
        d["verificado"] = bool(d.get("verificado"))
        return Centro.from_dict(d)

    def upsert_centro(self, centro: Centro) -> Tuple[str, bool]:
        """Inserta o actualiza un centro. Devuelve (accion, cambios)."""
        if not centro.actualizado:
            centro.actualizado = ahora_iso()
        actual = self.get_centro(centro.id)
        if actual is None:
            self.conn.execute(
                """INSERT INTO centros VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    centro.id, centro.nombre, centro.ccaa, centro.provincia,
                    centro.municipio, centro.direccion, centro.codigo_postal,
                    centro.telefono, centro.email, centro.web, centro.tipo,
                    json.dumps(centro.modalidades, ensure_ascii=False),
                    centro.fuente, int(centro.verificado), centro.notas, centro.actualizado,
                ),
            )
            return "nuevo", True
        if self._dict_centro(actual) == self._dict_centro(centro):
            return "sin_cambios", False
        self.conn.execute(
            """UPDATE centros SET nombre=?,ccaa=?,provincia=?,municipio=?,direccion=?,
               codigo_postal=?,telefono=?,email=?,web=?,tipo=?,modalidades=?,fuente=?,
               verificado=?,notas=?,actualizado=? WHERE id=?""",
            (
                centro.nombre, centro.ccaa, centro.provincia, centro.municipio,
                centro.direccion, centro.codigo_postal, centro.telefono, centro.email,
                centro.web, centro.tipo,
                json.dumps(centro.modalidades, ensure_ascii=False),
                centro.fuente, int(centro.verificado), centro.notas, centro.actualizado,
                centro.id,
            ),
        )
        return "actualizado", True

    @staticmethod
    def _dict_centro(c: Centro) -> Dict[str, Any]:
        d = c.to_dict()
        d.pop("actualizado", None)
        return d

    def get_centro(self, centro_id: str) -> Optional[Centro]:
        row = self.conn.execute("SELECT * FROM centros WHERE id=?", (centro_id,)).fetchone()
        return self._fila_centro(row) if row else None

    def listar_centros(self, **filtros: Any) -> List[Centro]:
        clausulas, params = [], []
        for campo in ("ccaa", "provincia", "tipo"):
            valor = filtros.get(campo)
            if valor:
                clausulas.append(f"{campo}=?")
                params.append(valor)
        if filtros.get("q"):
            clausulas.append("(nombre LIKE ? OR municipio LIKE ? OR provincia LIKE ? OR notas LIKE ?)")
            like = f"%{filtros['q']}%"
            params.extend([like] * 4)
        sql = "SELECT * FROM centros" + (" WHERE " + " AND ".join(clausulas) if clausulas else "")
        sql += " ORDER BY ccaa, provincia, nombre"
        return [self._fila_centro(r) for r in self.conn.execute(sql, params)]

    # ---------- cursos ----------

    def _fila_curso(self, row: sqlite3.Row) -> Curso:
        d = dict(row)
        d["palabras_clave"] = json.loads(d.get("palabras_clave") or "[]")
        d["gratuito"] = bool(d.get("gratuito"))
        return Curso.from_dict(d)

    def upsert_curso(self, curso: Curso) -> Tuple[str, bool]:
        """Inserta o actualiza un curso. Devuelve (accion, cambios)."""
        if not curso.actualizado:
            curso.actualizado = ahora_iso()
        actual = self.get_curso(curso.id)
        if actual is None:
            self.conn.execute(
                """INSERT INTO cursos VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    curso.id, curso.titulo, curso.descripcion, curso.fuente,
                    curso.familia, curso.codigo_especialidad, curso.centro_id,
                    curso.centro_nombre, curso.ccaa, curso.provincia, curso.modalidad,
                    curso.horas, curso.precio, int(curso.gratuito), curso.certificado,
                    curso.requisitos, curso.destinatarios, curso.fecha_inicio,
                    curso.fecha_fin, curso.plazas, curso.url,
                    json.dumps(curso.palabras_clave, ensure_ascii=False),
                    curso.idioma, curso.actualizado,
                ),
            )
            return "nuevo", True
        if self._dict_curso(actual) == self._dict_curso(curso):
            return "sin_cambios", False
        self.conn.execute(
            """UPDATE cursos SET titulo=?,descripcion=?,fuente=?,familia=?,codigo_especialidad=?,
               centro_id=?,centro_nombre=?,ccaa=?,provincia=?,modalidad=?,horas=?,precio=?,
               gratuito=?,certificado=?,requisitos=?,destinatarios=?,fecha_inicio=?,
               fecha_fin=?,plazas=?,url=?,palabras_clave=?,idioma=?,actualizado=? WHERE id=?""",
            (
                curso.titulo, curso.descripcion, curso.fuente, curso.familia,
                curso.codigo_especialidad, curso.centro_id, curso.centro_nombre,
                curso.ccaa, curso.provincia, curso.modalidad, curso.horas, curso.precio,
                int(curso.gratuito), curso.certificado, curso.requisitos,
                curso.destinatarios, curso.fecha_inicio, curso.fecha_fin, curso.plazas,
                curso.url, json.dumps(curso.palabras_clave, ensure_ascii=False),
                curso.idioma, curso.actualizado, curso.id,
            ),
        )
        return "actualizado", True

    @staticmethod
    def _dict_curso(c: Curso) -> Dict[str, Any]:
        d = c.to_dict()
        d.pop("actualizado", None)
        return d

    def get_curso(self, curso_id: str) -> Optional[Curso]:
        row = self.conn.execute("SELECT * FROM cursos WHERE id=?", (curso_id,)).fetchone()
        return self._fila_curso(row) if row else None

    def listar_cursos(self) -> List[Curso]:
        return [self._fila_curso(r) for r in self.conn.execute("SELECT * FROM cursos ORDER BY titulo")]

    def contar(self) -> Dict[str, int]:
        out = {}
        for tabla in ("cursos", "centros", "inscripciones", "actualizaciones"):
            out[tabla] = self.conn.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
        for fuente in FUENTES_VALIDAS:
            out[f"cursos_{fuente}"] = self.conn.execute(
                "SELECT COUNT(*) FROM cursos WHERE fuente=?", (fuente,)
            ).fetchone()[0]
        return out

    # ---------- inscripciones ----------

    def guardar_inscripcion(self, ins: Inscripcion) -> None:
        self.conn.execute(
            """INSERT OR REPLACE INTO inscripciones VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                ins.id, ins.curso_id, ins.curso_titulo, ins.centro_id, ins.centro_nombre,
                ins.nombre, ins.apellidos, ins.dni, ins.email, ins.telefono,
                ins.fecha_nacimiento, ins.provincia, ins.situacion_laboral,
                ins.comentarios, int(ins.consentimiento), ins.fecha_creacion, ins.estado,
            ),
        )
        self.conn.commit()

    def listar_inscripciones(self) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute("SELECT * FROM inscripciones ORDER BY fecha_creacion DESC")]

    # ---------- registro de actualizaciones ----------

    def registrar_cambio(self, adaptador: str, entidad: str, accion: str, registro_id: str, detalle: str = "") -> None:
        self.conn.execute(
            "INSERT INTO actualizaciones (fecha, adaptador, entidad, accion, registro_id, detalle) VALUES (?,?,?,?,?,?)",
            (ahora_iso(), adaptador, entidad, accion, registro_id, detalle),
        )

    def historial_actualizaciones(self, limite: int = 50) -> List[Dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM actualizaciones ORDER BY id DESC LIMIT ?", (limite,)
        )]

    def commit(self) -> None:
        self.conn.commit()

    def set_metadata(self, clave: str, valor: str) -> None:
        self.conn.execute("INSERT OR REPLACE INTO metadata VALUES (?,?)", (clave, valor))
        self.conn.commit()

    def get_metadata(self, clave: str, defecto: str = "") -> str:
        row = self.conn.execute("SELECT valor FROM metadata WHERE clave=?", (clave,)).fetchone()
        return row[0] if row else defecto

    # ---------- semilla y verificación ----------

    def cargar_semilla(self, cursos_json: Optional[Path] = None, centros_json: Optional[Path] = None) -> Dict[str, int]:
        """Importa los ficheros JSON de semilla al SQLite (idempotente)."""
        cj = Path(cursos_json) if cursos_json else CURSOS_JSON
        cej = Path(centros_json) if centros_json else CENTROS_JSON
        res = {"centros_nuevos": 0, "centros_actualizados": 0, "cursos_nuevos": 0, "cursos_actualizados": 0}
        if cej.exists():
            for d in json.loads(cej.read_text(encoding="utf-8")):
                accion, _ = self.upsert_centro(Centro.from_dict(d))
                res["centros_nuevos" if accion == "nuevo" else "centros_actualizados"] += 1
        if cj.exists():
            for d in json.loads(cj.read_text(encoding="utf-8")):
                accion, _ = self.upsert_curso(Curso.from_dict(d))
                res["cursos_nuevos" if accion == "nuevo" else "cursos_actualizados"] += 1
        self.commit()
        return res

    def inicializar(self, forzar_semilla: bool = False) -> Dict[str, int]:
        """Prepara la base de datos y carga la semilla si está vacía."""
        vacia = self.contar()["cursos"] == 0 and self.contar()["centros"] == 0
        if vacia or forzar_semilla:
            self.cargar_semilla()
        return self.contar()

    def verificar(self) -> Dict[str, Any]:
        """Comprueba integridad, campos obligatorios, duplicados y consistencia."""
        problemas: List[str] = []
        cursos = self.listar_cursos()
        centros = self.listar_centros()
        ids_centros = {c.id for c in centros}
        vistos_cursos: set = set()
        vistos_centros: set = set()
        for c in centros:
            if c.id in vistos_centros:
                problemas.append(f"Centro duplicado: {c.id}")
            vistos_centros.add(c.id)
            if not c.nombre.strip() or not c.ccaa.strip() or not c.provincia.strip():
                problemas.append(f"Centro {c.id}: faltan nombre/ccaa/provincia")
            if c.tipo not in TIPOS_CENTRO:
                problemas.append(f"Centro {c.id}: tipo inválido '{c.tipo}'")
            for m in c.modalidades:
                if m not in MODALIDADES_VALIDAS:
                    problemas.append(f"Centro {c.id}: modalidad inválida '{m}'")
        for c in cursos:
            if c.id in vistos_cursos:
                problemas.append(f"Curso duplicado: {c.id}")
            vistos_cursos.add(c.id)
            if not c.titulo.strip() or not c.descripcion.strip():
                problemas.append(f"Curso {c.id}: faltan título o descripción")
            if c.fuente not in FUENTES_VALIDAS:
                problemas.append(f"Curso {c.id}: fuente inválida '{c.fuente}'")
            if c.modalidad not in MODALIDADES_VALIDAS:
                problemas.append(f"Curso {c.id}: modalidad inválida '{c.modalidad}'")
            if c.centro_id and c.centro_id not in ids_centros:
                problemas.append(f"Curso {c.id}: centro_id '{c.centro_id}' no existe en centros")
            if c.horas < 0 or c.precio < 0:
                problemas.append(f"Curso {c.id}: horas o precio negativos")
            if c.fuente in ("sepe", "gratuito") and not c.gratuito:
                problemas.append(f"Curso {c.id}: fuente pública con gratuito=False")
        try:
            integridad = self.conn.execute("PRAGMA integrity_check").fetchone()[0]
        except sqlite3.Error as exc:
            integridad = f"ERROR: {exc}"
            problemas.append(str(exc))
        return {
            "ok": integridad == "ok" and not problemas,
            "integridad_sqlite": integridad,
            "db": str(self.db_path),
            "cursos": len(cursos),
            "centros": len(centros),
            "inscripciones": self.contar()["inscripciones"],
            "por_fuente": {f: self.contar()[f"cursos_{f}"] for f in FUENTES_VALIDAS},
            "problemas": problemas,
        }
