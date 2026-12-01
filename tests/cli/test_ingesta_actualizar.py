"""Revisión de código 2026-12-01: la opción 4 del CLI debe poder actualizar los datos existentes."""

from __future__ import annotations

from unittest import mock

from agente_sgsst.cli.ingesta import solicitar_datos_usuario


def _contexto():
    return {
        "empresa": {
            "logo": "data/logo.png",
            "razon_social": "Ficticia SAS",
            "nit": "900",
            "direccion": "Calle 1",
            "representante_legal": "Representante Anterior",
            "actividad_economica": "Comercio",
            "clase_riesgo_arl": "II",
            "total_trabajadores": 20,
        }
    }


def test_enter_conserva_todos_los_datos_y_el_logo():
    with mock.patch("builtins.input", return_value=""):
        ctx = solicitar_datos_usuario(_contexto())
    assert ctx["empresa"] == _contexto()["empresa"]


def test_permite_cambiar_un_dato_existente():
    respuestas = {"Representante Legal": "Representante Nuevo"}

    def _input(texto):
        return next((v for k, v in respuestas.items() if texto.startswith(k)), "")

    with mock.patch("builtins.input", side_effect=_input):
        ctx = solicitar_datos_usuario(_contexto())
    assert ctx["empresa"]["representante_legal"] == "Representante Nuevo"
    assert ctx["empresa"]["razon_social"] == "Ficticia SAS"
