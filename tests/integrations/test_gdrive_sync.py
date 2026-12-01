"""Hallazgo 5.27 / CE-15: Drive nunca simula una sincronización ni se cuelga dentro de Docker.

Antes: sin `credentials.json` o con OAuth fallido operaba en "modo simulado" y la web
decía "¡Sincronización completada!" sin subir nada; dentro de Docker, `run_local_server`
esperaba sin límite una redirección a un puerto que el contenedor no publica.
"""

from __future__ import annotations

import pickle
from unittest import mock

import pytest

from agente_sgsst import rutas
from agente_sgsst.integrations import gdrive_sync
from agente_sgsst.integrations.gdrive_sync import DriveNoDisponibleError, GoogleDriveSync


@pytest.fixture
def base(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENTE_SGSST_DIR", str(tmp_path))
    monkeypatch.delenv("AGENTE_SGSST_DOCKER", raising=False)
    monkeypatch.setattr(gdrive_sync, "_hay_dockerenv", lambda: False)
    return tmp_path


def _credenciales(base):
    rutas.ruta_credenciales_drive().write_text("{}", encoding="utf-8")


def test_sin_credentials_json_falla_con_instrucciones(base):
    with pytest.raises(DriveNoDisponibleError, match="credentials.json"):
        GoogleDriveSync()


def test_en_docker_sin_token_no_intenta_autorizar(base, monkeypatch):
    _credenciales(base)
    monkeypatch.setenv("AGENTE_SGSST_DOCKER", "1")
    with mock.patch.object(gdrive_sync.InstalledAppFlow, "from_client_secrets_file") as flujo:
        with pytest.raises(DriveNoDisponibleError, match="Docker"):
            GoogleDriveSync()
    flujo.assert_not_called()


def test_fallo_de_oauth_se_informa(base):
    _credenciales(base)
    error = ValueError("x")
    with mock.patch.object(gdrive_sync.InstalledAppFlow, "from_client_secrets_file", side_effect=error):
        with pytest.raises(DriveNoDisponibleError, match="autorización"):
            GoogleDriveSync()


def test_token_valido_funciona_tambien_en_docker(base, monkeypatch):
    monkeypatch.setenv("AGENTE_SGSST_DOCKER", "1")
    creds = mock.MagicMock(valid=True)
    with (
        mock.patch.object(gdrive_sync.pickle, "load", return_value=creds),
        mock.patch.object(gdrive_sync, "build", return_value="servicio") as build,
    ):
        rutas.ruta_token_drive().write_bytes(pickle.dumps("x"))
        sync = GoogleDriveSync()
    assert sync.service == "servicio"
    build.assert_called_once()


def test_rutas_de_drive_dentro_de_la_base(base):
    assert rutas.ruta_credenciales_drive() == base / "credentials.json"
    assert rutas.ruta_token_drive() == base / "token.pickle"
    assert rutas.ruta_cache_drive().parent == base / "data"


def test_estado_drive_para_la_interfaz(base, monkeypatch):
    assert "credentials.json" in gdrive_sync.motivo_no_disponible()
    _credenciales(base)
    assert gdrive_sync.motivo_no_disponible() is None
    monkeypatch.setenv("AGENTE_SGSST_DOCKER", "1")
    assert "Docker" in gdrive_sync.motivo_no_disponible()


def test_escapa_comillas_en_consultas():
    assert gdrive_sync._escapar("Acta d'ejemplo") == "Acta d\\'ejemplo"


def test_archivos_vacios_del_instalador_cuentan_como_ausentes(base):
    """El instalador crea credentials.json y token.pickle vacíos para el bind-mount de Docker."""
    rutas.ruta_credenciales_drive().write_bytes(b"")
    rutas.ruta_token_drive().write_bytes(b"")
    assert "credentials.json" in gdrive_sync.motivo_no_disponible()
    with pytest.raises(DriveNoDisponibleError, match="credentials.json"):
        GoogleDriveSync()


def test_token_danado_no_rompe_la_app(base):
    rutas.ruta_token_drive().write_bytes(b"no es un pickle")
    with pytest.raises(DriveNoDisponibleError, match="credentials.json"):
        GoogleDriveSync()
