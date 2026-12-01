"""Pruebas de humo de la web Streamlit (CE-11, CE-12 y alcance de la etapa 1)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[2] / "app.py")


@pytest.fixture
def base(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENTE_SGSST_DIR", str(tmp_path))
    (tmp_path / "data").mkdir()
    return tmp_path


def _contexto(base, empresa):
    datos = {"empresa": empresa, "responsable_sst": {}, "estado_sistema": {}}
    (base / "data" / "contexto_empresa.json").write_text(json.dumps(datos), encoding="utf-8")


def _abrir(seccion):
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.selectbox[0].select_index(seccion).run()
    return at


def test_menu_sin_google_drive(base):
    """Drive no está desarrollado (decisión 2026-11-30): no se ofrece en la web."""
    _contexto(base, {})
    at = AppTest.from_file(APP, default_timeout=60).run()
    opciones = at.sidebar.selectbox[0].options
    assert len(opciones) == 3
    assert not any("Drive" in o for o in opciones)


@pytest.mark.parametrize("seccion", [0, 1, 2])
def test_contexto_del_cli_con_riesgo_romano_abre_sin_error(base, seccion):
    empresa = {"razon_social": "Ficticia SAS", "clase_riesgo_arl": "III", "total_trabajadores": 20}
    _contexto(base, empresa)
    at = _abrir(seccion)
    assert not at.exception


def test_generacion_bloqueada_sin_datos_validos(base):
    _contexto(base, {"razon_social": "Ficticia SAS", "clase_riesgo_arl": "", "total_trabajadores": 0})
    at = _abrir(2)
    assert not at.exception
    assert any("Configure" in e.value for e in at.error)
