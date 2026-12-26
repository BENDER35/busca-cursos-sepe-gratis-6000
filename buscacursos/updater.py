"""Actualizador de centros de formación y nuevos cursos."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from .models import ahora_iso
from .store import Store
from .sources import ADAPTADORES, JsonFeedAdapter, SourceAdapter


# Grupos de adaptadores para facilitar la actualización por categorías.
GRUPOS = {
    "publicos": ["semilla", "sepe_sede", "fundae", "ccaa"],
    "todos": ["semilla", "sepe_sede", "fundae", "ccaa", "json_feed"],
}


def construir_adaptadores(nombres: Optional[Iterable[str]] = None,
                          feed: Optional[str] = None) -> List[SourceAdapter]:
    """Instancia los adaptadores solicitados.

    - None: usa los habilitados por defecto.
    - "publicos": todos los proveedores públicos (SEPE/FUNDAE/CCAA/semilla).
    - "todos": todos los adaptadores conocidos.
    - lista de nombres: adaptadores concretos.
    """
    if nombres is None:
        nombres = [k for k, cls in ADAPTADORES.items() if cls.habilitado_por_defecto]
    else:
        nombres = list(nombres)
        # Expandir grupos
        expandido: List[str] = []
        for n in nombres:
            if n in GRUPOS:
                expandido.extend(GRUPOS[n])
            else:
                expandido.append(n)
        # Eliminar duplicados preservando orden
        visto = set()
        nombres = []
        for n in expandido:
            if n not in visto:
                visto.add(n)
                nombres.append(n)
    out: List[SourceAdapter] = []
    for nombre in nombres:
        cls = ADAPTADORES.get(nombre)
        if cls is None:
            raise ValueError(f"Adaptador desconocido: {nombre} (disponibles: {', '.join(ADAPTADORES)} | grupos: {', '.join(GRUPOS)})")
        out.append(JsonFeedAdapter(feed) if nombre == "json_feed" else cls())
    return out


def actualizar(store: Store, adaptadores: Optional[List[SourceAdapter]] = None,
               nombres: Optional[Iterable[str]] = None, feed: Optional[str] = None,
               dry_run: bool = False) -> Dict[str, Any]:
    """Ejecuta los adaptadores, añade/actualiza registros y devuelve un informe."""
    ads = adaptadores if adaptadores is not None else construir_adaptadores(nombres, feed)
    informe: Dict[str, Any] = {
        "fecha": ahora_iso(),
        "dry_run": dry_run,
        "adaptadores": [a.nombre for a in ads],
        "cursos": {"nuevo": 0, "actualizado": 0, "sin_cambios": 0},
        "centros": {"nuevo": 0, "actualizado": 0, "sin_cambios": 0},
        "cambios": [],
        "avisos": [],
    }
    for ad in ads:
        try:
            nuevos_centros = ad.fetch_centros()
            nuevos_cursos = ad.fetch_cursos()
        except Exception as exc:
            informe["avisos"].append(f"[{ad.nombre}] Error inesperado: {exc}")
            continue
        for centro in nuevos_centros:
            if dry_run:
                actual = store.get_centro(centro.id)
                accion = "sin_cambios" if actual and store._dict_centro(actual) == store._dict_centro(centro) \
                    else ("nuevo" if actual is None else "actualizado")
            else:
                accion, _ = store.upsert_centro(centro)
            informe["centros"][accion] += 1
            if accion != "sin_cambios":
                sufijo = " (simulado)" if dry_run else ""
                informe["cambios"].append(f"centro/{accion}: {centro.nombre} ({centro.id}){sufijo}")
                if not dry_run:
                    store.registrar_cambio(ad.nombre, "centro", accion, centro.id, centro.nombre)
        for curso in nuevos_cursos:
            if dry_run:
                actual = store.get_curso(curso.id)
                accion = "sin_cambios" if actual and store._dict_curso(actual) == store._dict_curso(curso) \
                    else ("nuevo" if actual is None else "actualizado")
            else:
                accion, _ = store.upsert_curso(curso)
            informe["cursos"][accion] += 1
            if accion != "sin_cambios":
                sufijo = " (simulado)" if dry_run else ""
                informe["cambios"].append(f"curso/{accion}: {curso.titulo} ({curso.id}){sufijo}")
                if not dry_run:
                    store.registrar_cambio(ad.nombre, "curso", accion, curso.id, curso.titulo)
        informe["avisos"].extend(ad.warnings)
    if not dry_run:
        store.commit()
        store.set_metadata("ultima_actualizacion", informe["fecha"])
    return informe
