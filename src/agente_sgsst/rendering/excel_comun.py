"""Utilidades compartidas por los libros Excel (diagnóstico y entregables)."""

from __future__ import annotations

from datetime import datetime

from openpyxl.styles import Border, Side

# Prefijos que Excel interpreta como fórmula: se neutralizan con una comilla (inyección CSV).
INICIO_FORMULA = ("=", "+", "-", "@")

_LINEA = Side(style="thin")
MARCO = Border(left=_LINEA, right=_LINEA, top=_LINEA, bottom=_LINEA)


def texto_seguro(valor) -> str:
    texto = str(valor if valor is not None else "")
    if texto.startswith(INICIO_FORMULA):
        return f"'{texto}"
    return texto


def fecha_de_hoy() -> str:
    return datetime.now().strftime("%d/%m/%Y")
