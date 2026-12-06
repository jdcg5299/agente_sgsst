"""Utilidades compartidas por los libros Excel (diagnóstico y entregables)."""

from __future__ import annotations

from datetime import datetime

from copy import copy

from openpyxl.styles import Border, Side

# Prefijos que Excel interpreta como fórmula: se neutralizan con una comilla (inyección CSV).
INICIO_FORMULA = ("=", "+", "-", "@")

_LINEA = Side(style="thin")
MARCO = Border(left=_LINEA, right=_LINEA, top=_LINEA, bottom=_LINEA)

# Todos los libros (diagnóstico y entregables) van en Arial 12.
FUENTE = "Arial"
TAMANO_LETRA = 12


def aplicar_fuente_libro(wb) -> None:
    """Arial 12 en todas las celdas usadas del libro; conserva negrita, cursiva y color."""
    for ws in wb.worksheets:
        for fila in ws.iter_rows():
            for celda in fila:
                if celda.value is None and not celda.has_style:
                    continue
                fuente = copy(celda.font)
                fuente.name = FUENTE
                fuente.size = TAMANO_LETRA
                celda.font = fuente


def texto_seguro(valor) -> str:
    texto = str(valor if valor is not None else "")
    if texto.startswith(INICIO_FORMULA):
        return f"'{texto}"
    return texto


def fecha_de_hoy() -> str:
    return datetime.now().strftime("%d/%m/%Y")
