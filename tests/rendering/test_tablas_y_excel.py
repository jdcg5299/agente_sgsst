"""Revisión de código 2026-12-01: tablas Markdown/HTML y bordes de Excel."""

from __future__ import annotations

from openpyxl import load_workbook

from agente_sgsst.rendering.excel_comun import MARCO
from agente_sgsst.rendering.excel_documento import generar_excel_documento
from agente_sgsst.rendering.tablas import parsear_tabla_html, parsear_tabla_md


def test_fila_de_alineacion_no_es_un_dato():
    filas = ["| Numeral | Ítem |", "| :---: | :--- |", "| 1.1.1 | Responsable |"]
    assert parsear_tabla_md(filas) == [["Numeral", "Ítem"], ["1.1.1", "Responsable"]]


def test_separador_simple_tambien_se_omite():
    assert parsear_tabla_md(["|a|b|", "|---|---:|", "|1|2|"]) == [["a", "b"], ["1", "2"]]


def test_fila_html_con_atributos_se_conserva():
    filas = ["<table>", '<tr style="color:red"><td>1.1.1</td><td>C</td></tr>', "</table>"]
    assert parsear_tabla_html(filas) == [["1.1.1", "C"]]


def test_marco_tiene_los_cuatro_bordes():
    for lado in (MARCO.left, MARCO.right, MARCO.top, MARCO.bottom):
        assert lado.style == "thin"


def test_excel_de_entregable_sin_fila_de_alineacion_y_con_bordes(tmp_path):
    ruta = tmp_path / "doc.xlsx"
    texto = "# Plan\n\n| Actividad | Responsable |\n| :--- | :---: |\n| Inspección | SST |\n"
    info = {
        "codigo": "FT-SST-015",
        "estandar": "2.4.1",
        "nombre": "Plan",
        "estructura": "cronograma",
        "fase": "PLANEAR",
    }
    assert generar_excel_documento(texto, info, {"empresa": {}}, str(ruta)) is True

    ws = load_workbook(ruta)["Contenido"]
    valores = [c.value for fila in ws.iter_rows() for c in fila if c.value]
    assert not any(str(v).startswith(":-") for v in valores)
    celda = next(c for fila in ws.iter_rows() for c in fila if c.value == "Inspección")
    assert celda.border.right.style == "thin"
