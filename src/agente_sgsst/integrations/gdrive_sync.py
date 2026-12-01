"""
Sincronizador con Google Drive (OAuth 2.0) — INACTIVO en la etapa 1.

Decisión del dueño del proyecto (2026-11-30): Drive no está desarrollado ni validado, por
lo que no se expone en la web, el CLI, Docker ni la documentación del cliente. El módulo se
conserva (con sus tests) como base para cuando se especifique; ver hallazgo 5.27.

Replica la estructura jerárquica PHVA (Planear, Hacer, Verificar, Actuar)
y evita re-subir archivos ya existentes.
"""

import os
import pickle
import json
from agente_sgsst import rutas
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive.file"]


class DriveNoDisponibleError(RuntimeError):
    """Drive no se puede usar; el mensaje dice por qué y qué hacer (hallazgo 5.27)."""


def _hay_dockerenv() -> bool:
    return os.path.exists("/.dockerenv")


def en_docker() -> bool:
    """La app corre en el contenedor de la instalación del cliente (Dockerfile define la variable)."""
    return os.environ.get("AGENTE_SGSST_DOCKER") == "1" or _hay_dockerenv()


_MENSAJE_DOCKER = (
    "La autorización de Google Drive abre el navegador y espera la respuesta de Google en este "
    "equipo, y eso no es posible dentro del contenedor Docker. Google Drive no está disponible en "
    "la instalación Docker mientras no exista un token.pickle válido (ver Manual del Cliente)."
)


def _tiene_contenido(ruta) -> bool:
    """Archivo existente y no vacío. El instalador crea archivos vacíos para que Docker no
    los monte como carpetas; un archivo vacío equivale a no tenerlo."""
    return os.path.isfile(ruta) and os.path.getsize(ruta) > 0


def motivo_no_disponible() -> str | None:
    """Por qué Drive no se puede usar en este equipo, o None si se puede intentar."""
    if _tiene_contenido(rutas.ruta_token_drive()):
        return None
    if not _tiene_contenido(rutas.ruta_credenciales_drive()):
        return (
            "Falta credentials.json (cliente OAuth de Google Cloud). Súbalo en esta sección "
            "antes de sincronizar."
        )
    if en_docker():
        return _MENSAJE_DOCKER
    return None


def _escapar(nombre: str) -> str:
    """Escapa comillas para las consultas `q` de la API de Drive."""
    return nombre.replace("\\", "\\\\").replace("'", "\\'")


class GoogleDriveSync:
    """
    Sincronizador de la estructura SG-SST con Google Drive usando OAuth 2.0.
    Replicación jerárquica y caché de archivos subidos.

    Hallazgo 5.27: nunca simula. Si Drive no está disponible lanza DriveNoDisponibleError
    con la causa; dentro de Docker no intenta la autorización con navegador.
    """

    def __init__(self, credentials_path=None, token_path=None):
        self.credentials_path = str(credentials_path or rutas.ruta_credenciales_drive())
        self.token_path = str(token_path or rutas.ruta_token_drive())
        self.service = self._autenticar()
        self.cache = self._cargar_cache()

    def _autenticar(self):
        creds = None
        # isfile (no exists): un bind-mount de docker crea una carpeta vacía si el
        # archivo no existe; isfile evita intentar leer un directorio como token.
        if _tiene_contenido(self.token_path):
            try:
                with open(self.token_path, "rb") as token:
                    creds = pickle.load(token)
            except Exception as e:
                print(f"Aviso: token.pickle no es válido ({e}); se pedirá una nueva autorización.")
                creds = None

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception:
                    creds = None
            if not creds:
                creds = self._autorizar()
            try:
                with open(self.token_path, "wb") as token:
                    pickle.dump(creds, token)
            except OSError as e:
                print(f"Aviso: no se pudo guardar el token de Google Drive ({e}); se pedirá de nuevo.")

        try:
            return build("drive", "v3", credentials=creds)
        except Exception as e:
            raise DriveNoDisponibleError(f"No se pudo conectar con la API de Google Drive: {e}") from e

    def _autorizar(self):
        if not _tiene_contenido(self.credentials_path):
            raise DriveNoDisponibleError(
                "Falta credentials.json (cliente OAuth de Google Cloud). Súbalo en la sección "
                "Google Drive antes de sincronizar."
            )
        if en_docker():
            raise DriveNoDisponibleError(_MENSAJE_DOCKER)
        try:
            flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
            # Límite de espera: sin él, una autorización abandonada deja la app colgada.
            return flow.run_local_server(port=0, timeout_seconds=300)
        except Exception as e:
            raise DriveNoDisponibleError(
                f"La autorización con Google Drive no se completó ({e}). Intente de nuevo y acepte "
                "los permisos en la ventana del navegador."
            ) from e

    def _cargar_cache(self):
        ruta = rutas.ruta_cache_drive()
        if ruta.exists():
            try:
                with open(ruta, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _guardar_cache(self):
        try:
            rutas.ruta_cache_drive().parent.mkdir(parents=True, exist_ok=True)
            with open(rutas.ruta_cache_drive(), "w", encoding="utf-8") as f:
                json.dump(self.cache, f, indent=2)
        except Exception:
            pass

    def obtener_o_crear_carpeta(self, nombre, parent_id=None):
        # Buscar si ya existe la carpeta en el parent
        query = (
            f"name='{_escapar(nombre)}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        )
        if parent_id:
            query += f" and '{parent_id}' in parents"
        else:
            query += " and 'root' in parents"

        results = self.service.files().list(q=query, spaces="drive", fields="files(id, name)").execute()
        files = results.get("files", [])
        if files:
            return files[0]["id"]

        # Si no existe, crearla
        file_metadata = {"name": nombre, "mimeType": "application/vnd.google-apps.folder"}
        if parent_id:
            file_metadata["parents"] = [parent_id]

        file = self.service.files().create(body=file_metadata, fields="id").execute()
        return file.get("id")

    def subir_archivo(self, ruta_local, parent_id=None):
        nombre_archivo = os.path.basename(ruta_local)
        mtime_local = os.path.getmtime(ruta_local)

        # Verificar caché para omitir subida si no ha cambiado
        cache_key = f"{parent_id}_{nombre_archivo}"
        if cache_key in self.cache and self.cache[cache_key].get("mtime") == mtime_local:
            print(f"Omitido (sin cambios): {nombre_archivo}")
            return self.cache[cache_key].get("file_id")

        # Verificar si ya existe en Drive
        query = f"name='{_escapar(nombre_archivo)}' and trashed=false"
        if parent_id:
            query += f" and '{parent_id}' in parents"
        results = self.service.files().list(q=query, spaces="drive", fields="files(id, name)").execute()
        files = results.get("files", [])

        media = MediaFileUpload(ruta_local, resumable=True)
        if files:
            file_id = files[0]["id"]
            # Actualizar archivo existente
            file = self.service.files().update(fileId=file_id, media_body=media).execute()
            print(f"Actualizado en Google Drive: {nombre_archivo} (ID: {file.get('id')})")
        else:
            # Crear archivo nuevo
            file_metadata = {"name": nombre_archivo}
            if parent_id:
                file_metadata["parents"] = [parent_id]
            file = self.service.files().create(body=file_metadata, media_body=media, fields="id").execute()
            print(f"Subido a Google Drive: {nombre_archivo} (ID: {file.get('id')})")

        file_id = file.get("id")
        self.cache[cache_key] = {"file_id": file_id, "mtime": mtime_local}
        self._guardar_cache()
        return file_id

    def sincronizar_directorio(self, raiz_local=None, drive_root_name="Sistema_Gestion_SGSST"):
        """
        Sincroniza recursivamente la carpeta local con Google Drive manteniendo la estructura PHVA.
        Omitiendo archivos ya subidos y sin cambios.
        """
        if raiz_local is None:
            raiz_local = str(rutas.ruta_salida())
        print(f"Iniciando sincronización jerárquica de '{raiz_local}' con Google Drive...")
        root_id = self.obtener_o_crear_carpeta(drive_root_name)

        # Mapeo de rutas relativas a IDs de carpetas en Drive
        folder_id_map = {"": root_id}
        subidos = 0

        for dirpath, dirnames, filenames in os.walk(raiz_local):
            rel_path = os.path.relpath(dirpath, raiz_local)
            if rel_path == ".":
                current_parent_id = root_id
            else:
                # Construir o buscar carpetas padres jerárquicamente
                partes = rel_path.split(os.sep)
                parent_key = ""
                curr_id = root_id
                for parte in partes:
                    parent_key = os.path.join(parent_key, parte) if parent_key else parte
                    if parent_key not in folder_id_map:
                        folder_id_map[parent_key] = self.obtener_o_crear_carpeta(parte, parent_id=curr_id)
                    curr_id = folder_id_map[parent_key]
                current_parent_id = curr_id

            for filename in filenames:
                ruta_completa = os.path.join(dirpath, filename)
                if os.path.isfile(ruta_completa):
                    self.subir_archivo(ruta_completa, parent_id=current_parent_id)
                    subidos += 1

        print("Sincronización jerárquica con Google Drive completada con éxito.")
        return subidos
