"""Único punto donde se resuelven las rutas de datos y de salida (CE-9, hallazgo 5.28).

Etapa 1 (instalación del cliente): una sola empresa; las rutas son relativas al directorio
de trabajo, o a `AGENTE_SGSST_DIR` si está definida (tests, Docker). La etapa 2 (varias
empresas) solo debería cambiar este módulo.
"""

from __future__ import annotations

import os
from pathlib import Path

CARPETAS_PHVA = (
    "01_PLANEAR/1.1_Recursos",
    "01_PLANEAR/1.2_Gestion_Integral",
    "02_HACER/2.1_Gestion_Salud",
    "02_HACER/2.2_ATEL",
    "02_HACER/2.3_Peligros_Riesgos",
    "02_HACER/2.4_Operacion_Seguridad",
    "02_HACER/2.5_Emergencias",
    "03_VERIFICAR/3.1_Verificacion",
    "04_ACTUAR/4.1_Mejoramiento",
    "99_INFORMES_EJECUTIVOS",
)


def _base() -> Path:
    return Path(os.environ.get("AGENTE_SGSST_DIR", "."))


def ruta_datos() -> Path:
    return _base() / "data"


def ruta_contexto() -> Path:
    return ruta_datos() / "contexto_empresa.json"


def ruta_plantilla_contexto() -> Path:
    return ruta_datos() / "contexto_empresa_template.json"


def ruta_salida() -> Path:
    return _base() / "sistema_gestion"


def ruta_informes() -> Path:
    return ruta_salida() / "99_INFORMES_EJECUTIVOS"


def asegurar_estructura_phva() -> None:
    """Crea las carpetas PHVA de la salida si no existen."""
    for carpeta in CARPETAS_PHVA:
        (ruta_salida() / carpeta).mkdir(parents=True, exist_ok=True)


def ruta_diagnostico_md() -> Path:
    """Vista previa del diagnóstico FT-SST-001; el .xlsx oficial va al lado con la misma base."""
    return ruta_informes() / "Diagnostico_Inicial_Resolucion_0312.md"


def ruta_credenciales_drive() -> Path:
    """Cliente OAuth de Google Cloud (lo monta docker-compose en /app)."""
    return _base() / "credentials.json"


def ruta_token_drive() -> Path:
    return _base() / "token.pickle"


def ruta_cache_drive() -> Path:
    """Caché de archivos ya subidos; en data/ para que sobreviva a reconstruir el contenedor."""
    return ruta_datos() / ".gdrive_cache.json"
