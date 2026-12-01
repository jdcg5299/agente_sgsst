"""Hallazgo 5.22 / CE-8: si la IA falla no se genera el documento ni se marca como generado."""

from __future__ import annotations

from unittest import mock

import pytest

from agente_sgsst import generador
from agente_sgsst.generation.llm_client import LLMCallError


@pytest.fixture
def contexto(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENTE_SGSST_DIR", str(tmp_path))
    return {
        "empresa": {"razon_social": "Ficticia SAS", "total_trabajadores": 20, "clase_riesgo_arl": "II"},
        "responsable_sst": {},
        "estado_sistema": {"capitulo_aplicable": "", "documentos_generados": []},
    }


def _archivos(tmp_path):
    return [p for p in tmp_path.rglob("*") if p.is_file()]


def test_fallo_de_ia_no_escribe_archivo_ni_lo_marca(contexto, tmp_path):
    with mock.patch.object(generador.llm, "generar_texto", side_effect=LLMCallError("Groq falló (HTTP 500)")):
        with pytest.raises(LLMCallError, match="HTTP 500"):
            generador.generar_documento_individual(contexto, "D-012")
    assert _archivos(tmp_path) == []
    assert contexto["estado_sistema"]["documentos_generados"] == []


def test_fallo_en_lote_se_detiene_e_informa_cuantos_se_generaron(contexto, tmp_path):
    llamadas = {"n": 0}

    def _texto(prompt, *a, **k):
        llamadas["n"] += 1
        if llamadas["n"] > 2:
            raise LLMCallError("Groq falló (límite de tasa (429))")
        return "Contenido real."

    with mock.patch.object(generador.llm, "generar_texto", side_effect=_texto):
        with pytest.raises(LLMCallError, match=r"Se generaron 2 de \d+"):
            generador.generar_documentos_por_capitulo(contexto)
    assert len(contexto["estado_sistema"]["documentos_generados"]) == 2


def test_exito_escribe_archivo_y_lo_marca(contexto, tmp_path):
    with mock.patch.object(generador.llm, "generar_texto", return_value="Contenido real."):
        assert generador.generar_documento_individual(contexto, "D-012") is True
    assert len(_archivos(tmp_path)) == 1
    assert contexto["estado_sistema"]["documentos_generados"] == ["D-012"]
