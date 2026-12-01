"""Catálogo de entregables del SG-SST derivado del instrumento oficial (hallazgo 5.18).

Fuente: `domain/data/catalogo_entregables.json`, construido desde la tabla aprobada en
`tasks/catalogo_propuesto.md`, que a su vez sale del `.xls` oficial de la Res. 0312
(ítem y columna L). `tests/domain/test_catalogo_entregables.py` lo contrasta contra el `.xls`.

- La clave de cada entregable es el **numeral** del instrumento (p. ej. "4.2.5"), de modo
  que el nombre del documento ya no puede quedar desfasado del numeral.
- Los informes complementarios (S-8) usan claves `INF-xx` y no tienen numeral.
- La aplicabilidad por capítulo sale de `clasificacion.get_applicable_items`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from agente_sgsst.domain.clasificacion import get_applicable_items

_ARCHIVO = Path(__file__).parent / "data" / "catalogo_entregables.json"

# El informe de evaluación inicial (2.3.1) y los informes complementarios se generan para
# todos los capítulos (decisiones S-8 y punto 1 de la tabla aprobada).
NUMERAL_EVALUACION_INICIAL = "2.3.1"
COMPLEMENTARIOS = frozenset({"INF-01", "INF-02"})
SIEMPRE_INCLUIDOS = frozenset({NUMERAL_EVALUACION_INICIAL}) | COMPLEMENTARIOS

# Entregables cuyos puntajes salen del motor de ponderación (S-12), nunca de la IA.
CON_RESULTADOS_DEL_DIAGNOSTICO = SIEMPRE_INCLUIDOS

_TIPOS = {"word": "Word", "excel": "Excel"}
_FASES = {"01_PLANEAR": "PLANEAR", "02_HACER": "HACER", "03_VERIFICAR": "VERIFICAR", "04_ACTUAR": "ACTUAR"}


@dataclass(frozen=True)
class Entregable:
    clave: str
    numeral: str | None
    nombre: str
    tipo: str  # "Word" | "Excel"
    codigo: str
    carpeta: str
    estructura: str | None

    @property
    def fase(self) -> str:
        return _FASES.get(self.carpeta.split("/")[0], "INFORMES")

    @property
    def usa_resultados_del_diagnostico(self) -> bool:
        return self.clave in CON_RESULTADOS_DEL_DIAGNOSTICO


def _entregable(clave: str, numeral: str | None, datos: dict) -> Entregable:
    tipo = _TIPOS.get(datos["tipo"])
    if tipo is None:
        raise ValueError(f"Tipo inválido para {clave}: {datos['tipo']!r} (use 'word' o 'excel').")
    return Entregable(
        clave=clave,
        numeral=numeral,
        nombre=datos["nombre"],
        tipo=tipo,
        codigo=datos["codigo"],
        carpeta=datos["carpeta"],
        estructura=datos.get("estructura"),
    )


@lru_cache(maxsize=1)
def _cargar() -> tuple[Entregable, ...]:
    datos = json.loads(_ARCHIVO.read_text(encoding="utf-8"))
    entregables = [_entregable(d["numeral"], d["numeral"], d) for d in datos["entregables"]]
    entregables += [_entregable(d["id"], None, d) for d in datos["complementarios"]]
    claves = [e.clave for e in entregables]
    if len(claves) != len(set(claves)):
        raise ValueError(f"{_ARCHIVO.name}: hay claves repetidas.")
    return tuple(entregables)


def cargar_catalogo_entregables() -> dict[str, Entregable]:
    """Catálogo completo en el orden del instrumento: 60 numerales y luego los complementarios."""
    return {e.clave: e for e in _cargar()}


def entregables_por_capitulo(capitulo: str) -> list[str]:
    """Claves de los entregables exigidos para el capítulo (CE-6). Capítulo inválido: ValueError."""
    aplicables = get_applicable_items(capitulo)
    return [
        e.clave
        for e in _cargar()
        if e.clave in SIEMPRE_INCLUIDOS or (e.numeral is not None and e.numeral in aplicables)
    ]
