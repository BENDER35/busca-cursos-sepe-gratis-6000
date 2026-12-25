"""Adaptador de los ficheros semilla incluidos en el repositorio."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from ..models import Centro, Curso
from ..store import CENTROS_JSON, CURSOS_JSON
from .base import SourceAdapter


class LocalSeedAdapter(SourceAdapter):
    nombre = "semilla"
    descripcion = "Catálogo base incluido (cursos SEPE/gratuitos/privados y centros de España)"
    habilitado_por_defecto = True

    def __init__(self, cursos_json: Optional[Path] = None, centros_json: Optional[Path] = None):
        super().__init__()
        self.cursos_json = Path(cursos_json) if cursos_json else CURSOS_JSON
        self.centros_json = Path(centros_json) if centros_json else CENTROS_JSON

    @staticmethod
    def _leer(path: Path) -> list:
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def fetch_cursos(self) -> List[Curso]:
        try:
            return [Curso.from_dict(d) for d in self._leer(self.cursos_json)]
        except (OSError, ValueError) as exc:
            self.aviso(f"No se pudo leer {self.cursos_json}: {exc}")
            return []

    def fetch_centros(self) -> List[Centro]:
        try:
            return [Centro.from_dict(d) for d in self._leer(self.centros_json)]
        except (OSError, ValueError) as exc:
            self.aviso(f"No se pudo leer {self.centros_json}: {exc}")
            return []
