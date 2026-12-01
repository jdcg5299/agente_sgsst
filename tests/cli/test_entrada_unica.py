"""Hallazgo 5.24: un solo CLI. `agente_sgsst.main` delega en `agente_sgsst.cli.main`."""

from agente_sgsst import main as entrada
from agente_sgsst.cli import main as cli


def test_entry_point_delega_en_cli():
    assert entrada.main is cli.main
