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
            generador.generar_documento_individual(contexto, "2.1.1")
    assert _archivos(tmp_path) == []
    assert contexto["estado_sistema"]["documentos_generados"] == []


def test_fallo_en_lote_se_detiene_e_informa_cuantos_se_generaron(contexto, tmp_path):
    _calificar(contexto)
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
        assert generador.generar_documento_individual(contexto, "2.1.1").exists()
    assert len(_archivos(tmp_path)) == 1
    assert contexto["estado_sistema"]["documentos_generados"] == ["2.1.1"]


def _calificar(contexto, criterio="C"):
    from agente_sgsst.domain.clasificacion import get_applicable_items

    numerales = get_applicable_items("Capítulo II")
    contexto["estado_sistema"]["diagnostico"] = {"respuestas": {n: [criterio, ""] for n in numerales}}


def test_informe_2_3_1_anexa_resultados_del_motor(contexto, tmp_path):
    """S-12 / CE-5: el puntaje del documento es el calculado, no el que escriba la IA."""
    from docx import Document

    _calificar(contexto, "C")
    with mock.patch.object(generador.llm, "generar_texto", return_value="Análisis cualitativo.") as ia:
        assert generador.generar_documento_individual(contexto, "2.3.1").exists()
    prompt = ia.call_args[0][0]
    assert "ACEPTABLE" in prompt
    assert "no escribas cifras" in prompt.lower()

    (archivo,) = _archivos(tmp_path)
    assert archivo.name.startswith("FT-SST-001_")
    texto = " | ".join(c.text for t in Document(str(archivo)).tables for f in t.rows for c in f.cells)
    assert "100.00 %" in texto


def test_informe_2_3_1_sin_calificaciones_no_se_genera(contexto, tmp_path):
    with mock.patch.object(generador.llm, "generar_texto", return_value="x") as ia:
        with pytest.raises(ValueError, match="Diagnóstico Inicial"):
            generador.generar_documento_individual(contexto, "2.3.1")
    ia.assert_not_called()
    assert _archivos(tmp_path) == []


def test_documento_inexistente_falla_con_mensaje(contexto):
    with pytest.raises(ValueError, match="no existe en el catálogo"):
        generador.generar_documento_individual(contexto, "D-012")


def test_lote_sin_diagnostico_no_llama_a_la_ia(contexto, tmp_path):
    with mock.patch.object(generador.llm, "generar_texto", return_value="x") as ia:
        with pytest.raises(ValueError, match="Diagnóstico Inicial"):
            generador.generar_documentos_por_capitulo(contexto)
    ia.assert_not_called()


def test_nombres_de_archivo_cortos_y_ascii():
    """Rutas largas superaban el límite de 260 caracteres de Windows y el archivo no se guardaba."""
    for clave, info in generador.cargar_catalogo().items():
        nombre = generador.ruta_documento(info, "docx").name
        assert len(nombre) <= 70, nombre
        assert nombre.isascii(), nombre
        assert " " not in nombre and "," not in nombre, nombre
        assert nombre.startswith(info["codigo"] + "_"), nombre
        assert not nombre.lower().endswith(("_al.docx", "_de.docx", "_y.docx", "_del.docx")), nombre


def test_fallo_al_guardar_no_se_reporta_como_generado(contexto, tmp_path):
    with (
        mock.patch.object(generador.llm, "generar_texto", return_value="Contenido real."),
        mock.patch.object(generador, "generar_docx_desde_markdown", return_value=False),
    ):
        with pytest.raises(generador.DocumentoNoGeneradoError, match="2.1.1"):
            generador.generar_documento_individual(contexto, "2.1.1")
    assert contexto["estado_sistema"]["documentos_generados"] == []


def test_fallo_al_guardar_en_lote_se_informa(contexto, tmp_path):
    _calificar(contexto)
    with (
        mock.patch.object(generador.llm, "generar_texto", return_value="Contenido real."),
        mock.patch.object(generador, "generar_docx_desde_markdown", return_value=False),
    ):
        with pytest.raises(generador.DocumentoNoGeneradoError, match=r"Se generaron \d+ de \d+"):
            generador.generar_documentos_por_capitulo(contexto)
