"""Errores de la aplicación que la web y el CLI muestran al usuario (Principio XI)."""


class DocumentoNoGeneradoError(RuntimeError):
    """Un documento o el diagnóstico no se pudo guardar; nunca se informa como generado."""


def mensaje_no_guardado(descripcion: str, ruta, causa: Exception | None = None) -> str:
    detalle = f" ({causa})" if causa else ""
    return (
        f"No se pudo guardar {descripcion} en {ruta}{detalle}. Revise que la carpeta exista y que "
        "el archivo no esté abierto en Word o Excel."
    )
