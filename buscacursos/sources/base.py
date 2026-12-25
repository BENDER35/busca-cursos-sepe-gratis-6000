"""Interfaz base para adaptadores de datos externos y locales."""

from __future__ import annotations

from typing import List, Optional

from ..models import Centro, Curso

USER_AGENT = "BuscaCursos-SEPE/1.0 (+https://github.com/BENDER35/busca-cursos-sepe-gratis-6000)"


class SourceAdapter:
    nombre: str = "base"
    descripcion: str = "Adaptador base"
    habilitado_por_defecto: bool = False

    def __init__(self) -> None:
        self.warnings: List[str] = []

    def fetch_cursos(self) -> List[Curso]:
        return []

    def fetch_centros(self) -> List[Centro]:
        return []

    def aviso(self, mensaje: str) -> None:
        self.warnings.append(f"[{self.nombre}] {mensaje}")

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self.nombre}>"
