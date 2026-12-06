"""
Tests del registro de prompts (hallazgo 5.5 de CONSTITUTION.md).

Antes el prompt estaba hardcodeado inline en `generador.py` (violando el
Principio VI/II: "todo prompt en producción debe existir primero en
master_prompts.md"). Estos tests verifican que la resolución de prompts pasa
única y exclusivamente por el registro, con fallback al prompt GENERICO y
sin prompts inventados.
"""

from __future__ import annotations

import pytest

from agente_sgsst.generation.prompt_registry import (
    PromptRegistry,
    construir_prompt,
    get_registry,
)

_EMPRESA_EJEMPLO = {
    "razon_social": "EMPRESA PRUEBA SAS",
    "nit": "900.123.456-7",
    "representante_legal": "JUANA PEREZ",
    "actividad_economica": "Comercio al por menor",
    "clase_riesgo_arl": "III",
    "total_trabajadores": 45,
}


class TestRegistroReal:
    def test_registro_singleton_carga_master_prompts(self):
        registry = get_registry()
        assert "1.1.1" in registry.ids_disponibles()
        assert "GENERICO" in registry._registros  # interna, pero clave de contrato

    def test_prompt_especifico_1_1_1_no_es_el_generico(self):
        registry = get_registry()
        especifico = registry.obtener_prompt_plantilla("1.1.1")
        generico = registry.obtener_prompt_plantilla("NO_EXISTE")
        assert especifico != generico
        assert "Acta de Asignación" in especifico or "Acta de Asignacion" in especifico

    def test_fallback_al_generico_para_doc_sin_prompt_propio(self):
        registry = get_registry()
        plantilla = registry.obtener_prompt_plantilla("9.9.9")
        assert "[NOMBRE_DOCUMENTO]" in plantilla  # sigue siendo plantilla sin renderizar


class TestRenderizado:
    def test_placeholders_especificos_reemplazados(self):
        prompt = construir_prompt(
            doc_id="1.1.1",
            empresa=_EMPRESA_EJEMPLO,
            capitulo="Capítulo II",
            nombre_documento="Acta de Asignacion del Responsable SST",
            estandar="E1.1.1",
        )
        assert "EMPRESA PRUEBA SAS" in prompt
        assert "900.123.456-7" in prompt
        assert "Capítulo II" in prompt
        assert "JUANA PEREZ" in prompt
        assert "[RAZON_SOCIAL]" not in prompt  # ningún placeholder sin resolver

    def test_placeholder_actividad_y_riesgo_en_iparv(self):
        prompt = construir_prompt(
            doc_id="4.1.1",
            empresa=_EMPRESA_EJEMPLO,
            capitulo="Capítulo II",
            nombre_documento="Matriz IPARV (GTC 45)",
            estandar="E4.1.1",
        )
        assert "Comercio al por menor" in prompt
        assert "III" in prompt

    def test_entregable_excel_anexa_directriz_con_columnas(self):
        prompt = construir_prompt(
            doc_id="2.4.1",
            empresa=_EMPRESA_EJEMPLO,
            capitulo="Capítulo III",
            nombre_documento="Plan Anual de Trabajo",
            estandar="E2.4.1",
            tipo="Excel",
            estructura="cronograma",
        )
        assert "Cronograma de actividades" in prompt
        assert "Actividad" in prompt
        assert "[COLUMNAS]" not in prompt
        assert "[PROPOSITO]" not in prompt

    def test_entregable_word_no_anexa_directriz_excel(self):
        prompt = construir_prompt(
            doc_id="1.1.1",
            empresa=_EMPRESA_EJEMPLO,
            capitulo="Capítulo II",
            nombre_documento="Acta de Asignacion del Responsable SST",
            estandar="E1.1.1",
            tipo="Word",
        )
        assert "Propósito del libro" not in prompt


class TestPromptsPorNumeral:
    """Hallazgo 5.18: los bloques de master_prompts.md se identifican por numeral del .xls."""

    def test_ids_son_numerales_o_complementarios(self):
        import re

        for clave in get_registry().ids_disponibles():
            assert re.fullmatch(r"\d+\.\d+\.\d+|INF-\d{2}|EXCEL|DATOS", clave), clave

    @pytest.mark.parametrize("clave", ["2.3.1", "INF-01", "INF-02"])
    def test_informes_con_resultados_prohiben_cifras_a_la_ia(self, clave):
        """S-12: los puntajes los anexa el sistema; la IA no escribe cifras."""
        prompt = construir_prompt(
            doc_id=clave,
            empresa=_EMPRESA_EJEMPLO,
            capitulo="Capítulo II",
            nombre_documento="Informe",
            estandar="E2.3.1",
            extra={"NIVEL": "MODERADO", "BRECHAS": "1.1.1 Responsable"},
        )
        assert "MODERADO" in prompt
        assert "1.1.1 Responsable" in prompt
        assert "no escribas cifras" in prompt.lower()
        assert "[NIVEL]" not in prompt and "[BRECHAS]" not in prompt


class TestFailLoudSinMasterPrompts:
    def test_master_prompts_ausente_lanza_error(self, tmp_path):
        with pytest.raises(FileNotFoundError, match="master_prompts"):
            PromptRegistry(ruta_master=tmp_path / "inexistente.md")

    def test_master_sin_generico_lanza_error(self, tmp_path):
        mal = tmp_path / "master_prompts.md"
        mal.write_text(
            "## [D-001] Acta\n- **Estándar Res. 0312:** E1.1.1\n- **Prompt:**\n> hola\n",
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="GENERICO"):
            PromptRegistry(ruta_master=mal)


class TestDatosVerificados:
    """La IA recibe los datos reales y la orden de no inventar personas ni lugares."""

    def _prompt(self, doc_id="1.1.1", tipo="Word", empresa=None, responsable=None):
        return construir_prompt(
            doc_id=doc_id,
            empresa=empresa or {**_EMPRESA_EJEMPLO, "direccion": "CALLE 1 # 2-3"},
            capitulo="Capítulo II",
            nombre_documento="Documento",
            estandar="E1.1.1",
            tipo=tipo,
            estructura="presupuesto",
            responsable=responsable if responsable is not None else {"nombre": "ANA RUIZ", "cc": "777"},
        )

    @pytest.mark.parametrize(("doc_id", "tipo"), [("1.1.1", "Word"), ("9.9.9", "Word"), ("1.1.3", "Excel")])
    def test_todo_prompt_lleva_datos_y_reglas(self, doc_id, tipo):
        prompt = self._prompt(doc_id, tipo)
        assert "DATOS VERIFICADOS" in prompt
        assert "No inventes nombres de personas" in prompt
        assert "CALLE 1 # 2-3" in prompt
        assert "ANA RUIZ" in prompt and "777" in prompt
        assert "[RESPONSABLE_SST]" not in prompt and "[DIRECCION]" not in prompt

    def test_acta_1_1_1_designa_al_responsable_real(self):
        assert "Designa como Responsable del SG-SST a ANA RUIZ" in self._prompt()

    def test_dato_faltante_queda_como_no_registrado(self):
        prompt = self._prompt(empresa=_EMPRESA_EJEMPLO, responsable={})
        assert "Dirección: no registrado" in prompt
        assert "Responsable del SG-SST: no registrado" in prompt

    def test_excel_no_pide_filas_de_ejemplo(self):
        prompt = self._prompt("1.1.3", "Excel")
        assert "ejemplo realistas" not in prompt
        assert "nunca nombres de personas" in prompt
