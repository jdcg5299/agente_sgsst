"""Punto de entrada del Agente SG-SST (CLI interactiva).

La lógica vive en `agente_sgsst.cli.main` (hallazgo 5.24: antes había dos copias).
Este módulo solo se conserva porque es el entry point del script `agente-sgsst`
(`pyproject.toml`) y de `python -m agente_sgsst.main`.
"""

from agente_sgsst.cli.main import main

__all__ = ["main"]

if __name__ == "__main__":
    main()
