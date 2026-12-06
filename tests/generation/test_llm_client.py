"""Tests del manejo de errores del cliente LLM (sin errores crudos en documentos)."""

from __future__ import annotations

from unittest import mock

import pytest

from agente_sgsst.generation.llm_client import LLMCallError, LLMClient


def _cliente_groq():
    llm = LLMClient()
    llm.groq_key = "clave-de-prueba"
    llm.provider = "groq"
    return llm


def _respuesta_429():
    r = mock.MagicMock()
    r.status_code = 429
    r.headers = {"retry-after": "1"}
    r.text = '{"error":{"message":"Rate limit ... Please try again in 0.5s"}}'
    return r


def _respuesta_ok(contenido="OK REAL"):
    r = mock.MagicMock()
    r.status_code = 200
    r.json.return_value = {"choices": [{"message": {"content": contenido}}]}
    return r


def test_429_reintenta_y_devuelve_contenido_real():
    llm = _cliente_groq()
    llamadas = {"n": 0}

    def _post(*args, **kwargs):
        llamadas["n"] += 1
        return _respuesta_ok() if llamadas["n"] >= 3 else _respuesta_429()

    with (
        mock.patch("agente_sgsst.generation.llm_client.requests.post", side_effect=_post),
        mock.patch("agente_sgsst.generation.llm_client.time.sleep"),
    ):
        salida = llm.generar_texto("pregunta")

    assert salida == "OK REAL"
    assert llamadas["n"] == 3


def test_429_persistente_lanza_error_sin_texto_simulado():
    """Hallazgo 5.22 / CE-8: si la IA falla no se devuelve contenido de relleno."""
    llm = _cliente_groq()
    with (
        mock.patch(
            "agente_sgsst.generation.llm_client.requests.post",
            side_effect=lambda *a, **k: _respuesta_429(),
        ),
        mock.patch("agente_sgsst.generation.llm_client.time.sleep"),
        pytest.raises(LLMCallError, match="Groq") as error,
    ):
        llm.generar_texto("pregunta")

    assert "429" in str(error.value)
    assert "Rate limit" not in str(error.value)


def test_429_reintenta_seis_veces_y_no_espera_tras_el_ultimo():
    llm = _cliente_groq()
    with (
        mock.patch(
            "agente_sgsst.generation.llm_client.requests.post",
            side_effect=lambda *a, **k: _respuesta_429(),
        ) as post,
        mock.patch("agente_sgsst.generation.llm_client.time.sleep") as espera,
        pytest.raises(LLMCallError),
    ):
        llm.generar_texto("pregunta")

    assert post.call_count == 6
    assert espera.call_count == 5


def test_error_http_lanza_error_sin_exponer_el_json_crudo():
    llm = _cliente_groq()
    r = mock.MagicMock()
    r.status_code = 500
    r.json.return_value = {"error": {"message": "detalle interno secreto"}}
    with (
        mock.patch("agente_sgsst.generation.llm_client.requests.post", side_effect=lambda *a, **k: r),
        mock.patch("agente_sgsst.generation.llm_client.time.sleep"),
        pytest.raises(LLMCallError) as error,
    ):
        llm.generar_texto("pregunta")

    assert "detalle interno secreto" not in str(error.value)
    assert "HTTP 500" in str(error.value)


@pytest.mark.parametrize("proveedor", ["groq", "openai", "gemini"])
def test_proveedor_configurado_sin_clave_lanza_error(proveedor):
    """Antes caía en silencio a modo simulado; ahora pide configurar la clave."""
    llm = LLMClient()
    llm.groq_key = llm.openai_key = llm.gemini_key = ""
    llm.provider = proveedor
    with pytest.raises(LLMCallError, match="API_KEY"):
        llm.generar_texto("pregunta")


def test_proveedor_desconocido_lanza_error():
    llm = LLMClient()
    llm.provider = "otro"
    with pytest.raises(LLMCallError, match="LLM_PROVIDER"):
        llm.generar_texto("pregunta")


def test_sin_claves_genera_directamente_en_simulado():
    llm = LLMClient()
    llm.groq_key = ""
    llm.openai_key = ""
    llm.gemini_key = ""
    llm.provider = "simulado"

    salida = llm.generar_texto("pregunta")

    assert "Modo Simulación" in salida


def test_gemini_por_http_devuelve_el_texto():
    llm = LLMClient()
    llm.provider, llm.gemini_key = "gemini", "clave-de-prueba"
    r = mock.MagicMock(status_code=200)
    r.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Texto Gemini"}]}}]}
    with mock.patch("agente_sgsst.generation.llm_client.requests.post", return_value=r) as post:
        assert llm.generar_texto("pregunta") == "Texto Gemini"
    assert post.call_args.kwargs["headers"]["x-goog-api-key"] == "clave-de-prueba"


def test_gemini_con_error_http_lanza_error():
    llm = LLMClient()
    llm.provider, llm.gemini_key = "gemini", "clave-de-prueba"
    r = mock.MagicMock(status_code=403)
    with mock.patch("agente_sgsst.generation.llm_client.requests.post", return_value=r):
        with pytest.raises(LLMCallError, match="HTTP 403"):
            llm.generar_texto("pregunta")
