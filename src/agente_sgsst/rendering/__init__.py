"""Subpaquete rendering: maquetación y exportación (Word, Excel y diagnóstico)."""

from agente_sgsst.rendering.diagnostico import generar_diagnostico_base
from agente_sgsst.rendering.maquetador import get_header_ft_sst_002

__all__ = [
    "generar_diagnostico_base",
    "get_header_ft_sst_002",
]
