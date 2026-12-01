"""Revisión de código 2026-12-01: los prompts se encuentran aunque la app se inicie en otra carpeta."""

from __future__ import annotations

from agente_sgsst.generation import prompt_registry


def test_master_prompts_se_ubica_desde_cualquier_carpeta(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("AGENTE_SGSST_DIR", raising=False)
    ruta = prompt_registry._resolver_master_prompts()
    assert ruta.name == "master_prompts.md"
    assert ruta.exists()


def test_columnas_del_prompt_son_las_de_la_hoja_excel():
    """Las columnas que se piden a la IA salen de la misma definición que la hoja de trabajo."""
    from agente_sgsst.rendering.excel_documento import COLUMNAS_EXCEL

    for estructura, columnas in COLUMNAS_EXCEL.items():
        _, texto = prompt_registry._directriz_excel(estructura)
        assert texto == ", ".join(columnas)
