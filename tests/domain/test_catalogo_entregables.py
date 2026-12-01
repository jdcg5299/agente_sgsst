"""Hallazgo 5.18 / CE-4, CE-6: el catálogo de entregables sigue el instrumento oficial `.xls`.

Un entregable por numeral (60). Tipo Excel si la columna L del `.xls` dice Excel; Word si
dice Word o está vacía. Cap. I y II reciben los entregables de sus numerales aplicables
(Art. 3 y 9) más el informe 2.3.1 y los informes complementarios.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import xlrd

from agente_sgsst.domain.catalogo import (
    SIEMPRE_INCLUIDOS,
    cargar_catalogo_entregables,
    entregables_por_capitulo,
)
from agente_sgsst.domain.clasificacion import get_applicable_items
from agente_sgsst.domain.ponderacion import cargar_estandares_capitulo_iii

INSTRUMENTO = Path(__file__).resolve().parents[2] / "docs" / "Diagnostico Resolucion 0312 de 2019.xls"
_COL_NUMERAL, _COL_TIPO = 1, 11  # columnas B y L de la hoja "Diagnostico inicial"


@pytest.fixture(scope="module")
def columna_l():
    hoja = xlrd.open_workbook(str(INSTRUMENTO)).sheet_by_name("Diagnostico inicial")
    tipos = {}
    for fila in range(hoja.nrows):
        numeral = str(hoja.cell_value(fila, _COL_NUMERAL)).strip()
        if re.fullmatch(r"\d+\.\d+\.\d+", numeral):
            tipos[numeral] = str(hoja.cell_value(fila, _COL_TIPO)).strip().lower()
    assert len(tipos) == 60
    return tipos


@pytest.fixture(scope="module")
def catalogo():
    return cargar_catalogo_entregables()


def _numerales(catalogo):
    return {e.numeral for e in catalogo.values() if e.numeral}


def test_un_entregable_por_cada_numeral_del_instrumento(catalogo, columna_l):
    assert _numerales(catalogo) == set(columna_l)
    assert _numerales(catalogo) == set(cargar_estandares_capitulo_iii())


@pytest.mark.parametrize("numeral", sorted(cargar_estandares_capitulo_iii()))
def test_tipo_coincide_con_la_columna_l(catalogo, columna_l, numeral):
    esperado = "Excel" if columna_l[numeral] == "excel" else "Word"
    assert catalogo[numeral].tipo == esperado


def test_conteo_por_tipo(catalogo):
    tipos = [e.tipo for e in catalogo.values() if e.numeral]
    assert tipos.count("Excel") == 27
    assert tipos.count("Word") == 33


def test_codigos_unicos_y_reservados(catalogo):
    codigos = [e.codigo for e in catalogo.values()]
    assert len(codigos) == len(set(codigos))
    assert catalogo["2.3.1"].codigo == "FT-SST-001"
    assert catalogo["1.1.1"].codigo == "FT-SST-002"


def test_excel_declara_estructura_y_word_no(catalogo):
    estructuras = {"presupuesto", "cronograma", "medicion", "registro", "matriz", "informe"}
    for clave, e in catalogo.items():
        if e.tipo == "Excel":
            assert e.estructura in estructuras, clave
        else:
            assert e.estructura is None, clave


def test_carpetas_phva(catalogo):
    assert catalogo["5.1.1"].carpeta == "02_HACER/2.5_Emergencias"
    assert catalogo["7.1.4"].carpeta == "04_ACTUAR/4.1_Mejoramiento"
    assert catalogo["INF-01"].carpeta == "99_INFORMES_EJECUTIVOS"
    assert catalogo["4.2.5"].fase == "HACER"


def test_entregables_corregidos_del_hallazgo_5_18(catalogo):
    """Los casos que estaban desfasados: el nombre ahora corresponde al numeral."""
    assert "emergencias" in catalogo["5.1.1"].nombre.lower()
    assert "mantenimiento" in catalogo["4.2.5"].nombre.lower()
    assert "EPP" in catalogo["4.2.6"].nombre


def test_complementarios_fuera_de_los_60(catalogo):
    assert {k for k, e in catalogo.items() if e.numeral is None} == {"INF-01", "INF-02"}


@pytest.mark.parametrize("capitulo, cantidad", [("Capítulo I", 7), ("Capítulo II", 21)])
def test_capitulos_i_y_ii_reciben_sus_numerales_mas_los_siempre_incluidos(capitulo, cantidad):
    claves = set(entregables_por_capitulo(capitulo))
    numerales = get_applicable_items(capitulo)
    assert len(numerales) == cantidad
    assert claves == set(numerales) | SIEMPRE_INCLUIDOS


def test_capitulo_iii_recibe_todo(catalogo):
    assert set(entregables_por_capitulo("Capítulo III")) == set(catalogo)


def test_capitulo_desconocido_falla():
    with pytest.raises(ValueError):
        entregables_por_capitulo("Capítulo IV")
