"""Tests del renderizador Excel genérico para documentos del catálogo."""

from __future__ import annotations

from openpyxl import load_workbook

from agente_sgsst.rendering.excel_documento import generar_excel_documento

_DOC_INFO = {
    "estandar": "2.4.1",
    "nombre": "Plan Anual de Trabajo",
    "fase": "PLANEAR",
    "carpeta": "01_PLANEAR/1.2_Gestion_Integral",
    "codigo": "FT-SST-015",
    "tipo": "Excel",
    "estructura": "cronograma",
}

_CONTEXTO = {
    "empresa": {
        "razon_social": "EMPRESA PRUEBA SAS",
        "nit": "900.123.456-7",
        "representante_legal": "JUANA PEREZ",
        "actividad_economica": "Comercio al por menor",
        "clase_riesgo_arl": "III",
        "total_trabajadores": 45,
    },
    "responsable_sst": {"nombre": "CARLOS RUIZ", "cc": "123456"},
    "estado_sistema": {"capitulo_aplicable": "Capítulo III"},
}

_MARKDOWN = """# Plan Anual de Trabajo

## Objetivo
Programar las actividades del SG-SST.

## Actividades
| Actividad | Responsable | Inicio |
|---|---|---|
| Capacitación | CARLOS RUIZ | 01/02/2026 |

- Meta: 100% de ejecución
"""


def test_genera_libro_con_cuatro_hojas(tmp_path):
    ruta = tmp_path / "documento.xlsx"
    assert generar_excel_documento(_MARKDOWN, _DOC_INFO, _CONTEXTO, str(ruta)) is True

    wb = load_workbook(ruta)
    assert wb.sheetnames == ["Portada", "Cronograma de actividades", "Contenido", "Control de cambios"]


def test_portada_contiene_datos_institucionales(tmp_path):
    ruta = tmp_path / "documento.xlsx"
    generar_excel_documento(_MARKDOWN, _DOC_INFO, _CONTEXTO, str(ruta))

    hoja = load_workbook(ruta)["Portada"]
    valores = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value]
    assert any("Plan Anual de Trabajo" in v for v in valores)
    assert any("EMPRESA PRUEBA SAS" in v for v in valores)
    assert any("E2.4.1" in v for v in valores)


def test_hoja_de_trabajo_usa_columnas_de_la_estructura(tmp_path):
    ruta = tmp_path / "documento.xlsx"
    generar_excel_documento(_MARKDOWN, _DOC_INFO, _CONTEXTO, str(ruta))

    hoja = load_workbook(ruta)["Cronograma de actividades"]
    encabezados = [hoja.cell(row=1, column=c).value for c in range(1, 5)]
    assert encabezados == ["N°", "Actividad", "Objetivo", "Meta"]


def test_contenido_volca_la_tabla_markdown(tmp_path):
    ruta = tmp_path / "documento.xlsx"
    generar_excel_documento(_MARKDOWN, _DOC_INFO, _CONTEXTO, str(ruta))

    hoja = load_workbook(ruta)["Contenido"]
    valores = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value]
    assert any("Capacitación" in v for v in valores)
    assert any("CARLOS RUIZ" in v for v in valores)


def test_neutraliza_texto_que_parece_formula(tmp_path):
    info = dict(_DOC_INFO)
    contexto = {
        "empresa": {**_CONTEXTO["empresa"], "razon_social": "=HYPERLINK(1)"},
        "responsable_sst": _CONTEXTO["responsable_sst"],
        "estado_sistema": _CONTEXTO["estado_sistema"],
    }
    ruta = tmp_path / "documento.xlsx"
    generar_excel_documento(_MARKDOWN, info, contexto, str(ruta))

    hoja = load_workbook(ruta)["Portada"]
    valores = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value]
    assert "'=HYPERLINK(1)" in valores
