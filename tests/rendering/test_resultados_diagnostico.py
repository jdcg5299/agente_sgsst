"""S-12 / CE-5: los puntajes de 2.3.1 e informes complementarios salen del motor, no de la IA."""

from __future__ import annotations

import pytest

from agente_sgsst.domain.clasificacion import get_applicable_items
from agente_sgsst.rendering.resultados_diagnostico import resumen_diagnostico


def _contexto(respuestas):
    return {"estado_sistema": {"diagnostico": {"respuestas": respuestas}}}


def test_sin_calificaciones_falla_con_mensaje():
    with pytest.raises(ValueError, match="Diagnóstico Inicial"):
        resumen_diagnostico({"estado_sistema": {}}, "Capítulo I")


def test_todo_cumple_da_100_y_nivel_aceptable():
    respuestas = {n: ["C", ""] for n in get_applicable_items("Capítulo I")}
    resumen = resumen_diagnostico(_contexto(respuestas), "Capítulo I")
    assert "100.00 %" in resumen.markdown
    assert resumen.nivel == "ACEPTABLE"
    assert resumen.brechas == []


def test_incumplimientos_se_listan_con_su_numeral():
    respuestas = {n: ["C", ""] for n in get_applicable_items("Capítulo I")}
    respuestas["1.1.1"] = ["NC", ""]
    resumen = resumen_diagnostico(_contexto(respuestas), "Capítulo I")
    assert any(b.startswith("1.1.1") for b in resumen.brechas)
    assert "1.1.1" in resumen.markdown
    assert "No cumple" in resumen.markdown


def test_el_puntaje_es_el_del_motor():
    from agente_sgsst.domain.ponderacion import calcular_diagnostico

    respuestas = {n: ["NC", ""] for n in get_applicable_items("Capítulo II")}
    esperado = calcular_diagnostico("Capítulo II", respuestas).porcentaje
    resumen = resumen_diagnostico(_contexto(respuestas), "Capítulo II")
    assert f"{esperado * 100:.2f} %" in resumen.markdown
