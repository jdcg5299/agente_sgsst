"""Revisión de código 2026-12-01: contenido completo, demostración marcada y archivos bloqueados."""

from __future__ import annotations

from unittest import mock

import pytest
from docx import Document

from agente_sgsst import generador
from agente_sgsst.domain.clasificacion import get_applicable_items
from agente_sgsst.errores import DocumentoNoGeneradoError
from agente_sgsst.generation.llm_client import LLMClient
from agente_sgsst.rendering.diagnostico import generar_diagnostico_base
from agente_sgsst.rendering.docx_plantilla import generar_docx_desde_markdown


@pytest.fixture
def contexto(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENTE_SGSST_DIR", str(tmp_path))
    respuestas = {n: ["C", ""] for n in get_applicable_items("Capítulo II")}
    respuestas["1.1.1"] = ["NC", ""]
    return {
        "empresa": {"razon_social": "Ficticia SAS", "total_trabajadores": 20, "clase_riesgo_arl": "II"},
        "responsable_sst": {},
        "estado_sistema": {"documentos_generados": [], "diagnostico": {"respuestas": respuestas}},
    }


def _texto_docx(ruta):
    doc = Document(str(ruta))
    partes = [p.text for p in doc.paragraphs]
    partes += [c.text for t in doc.tables for f in t.rows for c in f.cells]
    return "\n".join(partes)


def test_word_conserva_parrafos_y_tablas_que_mencionan_el_sistema_de_gestion(tmp_path):
    """Antes se descartaba toda línea con "Sistema de Gestión", "FT-SST-" o "Estándar Res."."""
    texto = (
        "El Sistema de Gestión de SST de la empresa se implementa por fases.\n\n"
        "| Numeral | Ítem |\n|---|---|\n| 1.1.1 | Responsable del Sistema de Gestión de SST |\n"
    )
    ruta = tmp_path / "d.docx"
    info = {"codigo": "FT-SST-013", "estandar": "2.1.1", "nombre": "Política"}
    assert generar_docx_desde_markdown(texto, str(ruta), info, {"empresa": {}, "responsable_sst": {}})
    contenido = _texto_docx(ruta)
    assert "se implementa por fases" in contenido
    assert "Responsable del Sistema de Gestión de SST" in contenido


def test_informe_2_3_1_conserva_la_tabla_de_brechas(contexto, tmp_path):
    with mock.patch.object(generador.llm, "generar_texto", return_value="El Sistema de Gestión avanza."):
        generador.generar_documento_individual(contexto, "2.3.1")
    (ruta,) = list(tmp_path.rglob("FT-SST-001_*.docx"))
    contenido = _texto_docx(ruta)
    assert "El Sistema de Gestión avanza." in contenido
    assert "Ítems que no cumplen" in contenido
    assert "1.1.1" in contenido


def test_documento_de_demostracion_queda_marcado(contexto, tmp_path, monkeypatch):
    demo = LLMClient()
    demo.provider = "simulado"
    monkeypatch.setattr(generador, "llm", demo)
    generador.generar_documento_individual(contexto, "2.1.1")
    (ruta,) = list(tmp_path.rglob("FT-SST-013_*.docx"))
    contenido = _texto_docx(ruta)
    assert "DEMOSTRACIÓN" in contenido
    assert "no válido" in contenido
    assert "certificado" not in contenido.lower()


def test_documento_real_no_dice_certificado(contexto, tmp_path, monkeypatch):
    # Proveedor real explícito: la prueba no depende de que haya una clave en el .env local.
    real = LLMClient()
    real.provider = "groq"
    monkeypatch.setattr(generador, "llm", real)
    with mock.patch.object(real, "generar_texto", return_value="Contenido real."):
        generador.generar_documento_individual(contexto, "2.1.1")
    (ruta,) = list(tmp_path.rglob("FT-SST-013_*.docx"))
    contenido = _texto_docx(ruta)
    assert "certificado" not in contenido.lower()
    assert "DEMOSTRACIÓN" not in contenido


def test_generar_documento_devuelve_la_ruta(contexto, tmp_path):
    with mock.patch.object(generador.llm, "generar_texto", return_value="Contenido real."):
        ruta = generador.generar_documento_individual(contexto, "2.1.1")
    assert ruta.exists()
    assert ruta.suffix == ".docx"


def test_diagnostico_con_excel_abierto_da_mensaje_claro(contexto):
    with mock.patch("openpyxl.Workbook.save", side_effect=PermissionError("denegado")):
        with pytest.raises(DocumentoNoGeneradoError, match="abierto"):
            generar_diagnostico_base(contexto)


@pytest.mark.parametrize(
    "claves, esperado",
    [
        ({"GROQ_API_KEY": "g"}, "groq"),
        ({"OPENAI_API_KEY": "o"}, "openai"),
        ({"GEMINI_API_KEY": "m"}, "gemini"),
        ({}, "simulado"),
    ],
)
def test_proveedor_detectado_por_la_clave_presente(monkeypatch, claves, esperado):
    for variable in ("LLM_PROVIDER", "GROQ_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.setenv(variable, "")
    monkeypatch.delenv("LLM_PROVIDER")
    for variable, valor in claves.items():
        monkeypatch.setenv(variable, valor)
    assert LLMClient().provider == esperado
