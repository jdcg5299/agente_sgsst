"""Resultados del diagnóstico para el informe 2.3.1 y los informes complementarios (S-12, CE-5).

Los puntajes salen del motor de ponderación a partir de las calificaciones C/NC/NA
diligenciadas en la app; la IA nunca los redacta. Este módulo arma la sección de
resultados (Markdown) que se anexa tal cual al documento, y entrega a la IA solo datos
cualitativos (nivel y lista de brechas) para su texto de contexto.
"""

from __future__ import annotations

from dataclasses import dataclass

from agente_sgsst.domain.clasificacion import clasificar_nivel
from agente_sgsst.domain.ponderacion import CriterioCalificacion, calcular_diagnostico

_ETIQUETAS = {
    CriterioCalificacion.CUMPLE: "Cumple",
    CriterioCalificacion.NO_CUMPLE: "No cumple",
    CriterioCalificacion.NO_APLICA: "No aplica",
}


@dataclass(frozen=True)
class ResumenDiagnostico:
    markdown: str
    nivel: str
    brechas: list[str]


def _pct(valor: float) -> str:
    return f"{valor * 100:.2f} %"


def resumen_diagnostico(contexto: dict, capitulo: str) -> ResumenDiagnostico:
    """Calcula el diagnóstico con las calificaciones guardadas y lo devuelve en Markdown.

    Sin calificaciones guardadas lanza ValueError: no hay puntajes que informar.
    """
    respuestas = contexto.get("estado_sistema", {}).get("diagnostico", {}).get("respuestas")
    if not respuestas:
        raise ValueError(
            "Diligencie y guarde las calificaciones en la sección 2 (Diagnóstico Inicial) antes de "
            "generar este informe: sus puntajes salen de esas calificaciones."
        )
    resultado = calcular_diagnostico(capitulo, respuestas)
    nivel = clasificar_nivel(resultado.porcentaje)

    lineas = [
        "## Resultados del diagnóstico (calculados por el sistema)",
        "",
        f"Capítulo aplicable: {capitulo}. Puntaje total: {_pct(resultado.porcentaje)}. Nivel: {nivel}.",
        "",
        "| Estándar | Valor máximo | Valor obtenido | Cumplimiento |",
        "|---|---|---|---|",
    ]
    for estandar in resultado.por_estandar:
        lineas.append(
            f"| {estandar.estandar_nombre} | {_pct(estandar.valor_maximo)} | "
            f"{_pct(estandar.valor_obtenido)} | {_pct(estandar.porcentaje)} |"
        )
    lineas.append(f"| TOTAL | 100.00 % | {_pct(resultado.total_obtenido)} | {_pct(resultado.porcentaje)} |")

    brechas = [
        f"{item.numeral} {item.descripcion}"
        for item in resultado.items
        if item.criterio == CriterioCalificacion.NO_CUMPLE
    ]
    if brechas:
        lineas += [
            "",
            "## Ítems que no cumplen",
            "",
            "| Numeral | Ítem | Calificación |",
            "|---|---|---|",
        ]
        for item in resultado.items:
            if item.criterio == CriterioCalificacion.NO_CUMPLE:
                lineas.append(f"| {item.numeral} | {item.descripcion} | {_ETIQUETAS[item.criterio]} |")

    return ResumenDiagnostico(markdown="\n".join(lineas), nivel=nivel, brechas=brechas)
