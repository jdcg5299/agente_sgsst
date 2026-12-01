"""Hallazgos 5.20, 5.21 y 5.28 (etapa 1): contexto de empresa coherente entre web y CLI.

- CE-11: el riesgo ARL se guarda siempre en romano; se lee igual si viene como entero o romano.
- CE-12: no hay capítulo por defecto; sin datos válidos se lanza ValueError con mensaje.
- CE-9:  las rutas de datos y salida salen de un único módulo (`rutas`).
"""

from __future__ import annotations

import json

import pytest

from agente_sgsst import rutas
from agente_sgsst.contexto import capitulo_de, cargar_contexto, guardar_contexto


@pytest.fixture
def base(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENTE_SGSST_DIR", str(tmp_path))
    return tmp_path


def _escribir(base, empresa):
    ruta = rutas.ruta_contexto()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps({"empresa": empresa, "estado_sistema": {}}), encoding="utf-8")
    return ruta


def test_rutas_relativas_a_la_base(base):
    assert rutas.ruta_contexto() == base / "data" / "contexto_empresa.json"
    assert rutas.ruta_salida() == base / "sistema_gestion"
    assert rutas.ruta_informes() == base / "sistema_gestion" / "99_INFORMES_EJECUTIVOS"


@pytest.mark.parametrize("riesgo_guardado", ["III", 3, "3"])
def test_cargar_acepta_riesgo_entero_o_romano(base, riesgo_guardado):
    """Un contexto creado por el CLI ("III") o por la web antigua (3) abre igual (CE-11)."""
    _escribir(base, {"clase_riesgo_arl": riesgo_guardado, "total_trabajadores": 20})
    assert cargar_contexto()["empresa"]["clase_riesgo_arl"] == "III"


def test_guardar_escribe_riesgo_en_romano(base):
    guardar_contexto({"empresa": {"clase_riesgo_arl": 4, "total_trabajadores": 5}})
    guardado = json.loads(rutas.ruta_contexto().read_text(encoding="utf-8"))
    assert guardado["empresa"]["clase_riesgo_arl"] == "IV"


def test_guardar_rechaza_riesgo_invalido(base):
    with pytest.raises(ValueError):
        guardar_contexto({"empresa": {"clase_riesgo_arl": "VI", "total_trabajadores": 5}})


def test_guardar_permite_riesgo_aun_sin_diligenciar(base):
    """La plantilla nueva trae riesgo vacío: se puede guardar mientras se diligencia."""
    guardar_contexto({"empresa": {"clase_riesgo_arl": "", "total_trabajadores": 0}})
    assert rutas.ruta_contexto().exists()


def test_cargar_crea_contexto_vacio_si_no_existe(base):
    ctx = cargar_contexto()
    assert ctx["empresa"]["razon_social"] == ""
    assert ctx["estado_sistema"]["documentos_generados"] == []
    assert rutas.ruta_contexto().exists()


def test_capitulo_de_calcula_desde_los_datos():
    assert capitulo_de({"empresa": {"total_trabajadores": 8, "clase_riesgo_arl": "II"}}) == "Capítulo I"
    assert capitulo_de({"empresa": {"total_trabajadores": 8, "clase_riesgo_arl": "V"}}) == "Capítulo III"


@pytest.mark.parametrize(
    "empresa",
    [
        {},
        {"total_trabajadores": 0, "clase_riesgo_arl": "II"},
        {"total_trabajadores": 10, "clase_riesgo_arl": ""},
    ],
)
def test_capitulo_de_sin_datos_validos_falla_explicito(empresa):
    """CE-12: nunca 'Capítulo I' por defecto."""
    with pytest.raises(ValueError, match="Configure"):
        capitulo_de({"empresa": empresa, "estado_sistema": {"capitulo_aplicable": "Capítulo I"}})


def test_carpetas_phva_cubren_el_catalogo():
    from agente_sgsst.domain.catalogo import cargar_catalogo_entregables

    carpetas = {e.carpeta for e in cargar_catalogo_entregables().values()}
    assert carpetas <= set(rutas.CARPETAS_PHVA)
