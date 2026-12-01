from agente_sgsst.domain.clasificacion import normalizar_riesgo_arl

_LOGO_EXTENSIONES_VALIDAS = {".png", ".jpg", ".jpeg"}


def _capturar_riesgo_arl(actual=""):
    """Captura la clase de riesgo ARL aceptando formato romano (I-V) o numérico (1-5).

    Con un valor actual, Enter lo conserva.

    Corrige el hallazgo 5.13: el valor canónico almacenado es el numeral romano
    (formato oficial), no el entero — así los prompts al LLM y los documentos
    generados muestran "III" en vez de "3".
    """
    while True:
        sufijo = f" [{actual}]" if actual else ""
        entrada = input(f"Clase de Riesgo ARL (I-V o 1-5){sufijo}: ").strip() or str(actual)
        try:
            return normalizar_riesgo_arl(entrada).value
        except ValueError as e:
            print(f"Entrada no válida. {e}")


def _capturar_logo(actual=""):
    """Captura la ruta del logo institucional (hallazgo 5.9).

    Solicita la ruta de la imagen PNG/JPG. Enter conserva el logo actual (o ninguno).
    """
    import os

    while True:
        sufijo = f" [{actual}]" if actual else ""
        ruta = input(f"Ruta del logo institucional (PNG/JPG, Enter para conservar){sufijo}: ").strip()
        if not ruta:
            return actual
        if not os.path.exists(ruta):
            print("La ruta no existe. Verifique el archivo e intente de nuevo.")
            continue
        if os.path.splitext(ruta)[1].lower() not in _LOGO_EXTENSIONES_VALIDAS:
            print("Formato no soportado. Use PNG o JPG.")
            continue
        return ruta


def _capturar_datos_desde_rut(contexto):
    """Autocompleta datos de la empresa desde el RUT/Cámara de Comercio (Fase 1.2).

    Si el usuario entrega un PDF válido y pypdf logra leer texto, se rellenan los
    campos encontrados; los restantes siguen vacíos para pedirse manualmente.
    """
    ruta = input("Ruta del RUT / Cámara de Comercio en PDF (Enter para omitir): ").strip()
    if not ruta:
        return contexto

    from agente_sgsst.cli.rut import extraer_datos_rut

    try:
        datos = extraer_datos_rut(ruta)
        extraidos = {k: v for k, v in datos.items() if v}
        if extraidos:
            for campo, valor in extraidos.items():
                contexto["empresa"][campo] = valor
            print(f"Datos autocompletados desde el PDF: {', '.join(sorted(extraidos))}")
        else:
            print("No se logró extraer datos del PDF. Complete los datos manualmente.")
    except Exception as e:
        print(f"Error al leer el PDF ({str(e)}). Complete los datos manualmente.")
    return contexto


_CAMPOS_TEXTO = (
    ("razon_social", "Razón Social"),
    ("nit", "NIT"),
    ("direccion", "Dirección"),
    ("representante_legal", "Representante Legal"),
    ("actividad_economica", "Actividad Económica Principal"),
)


def _pedir(etiqueta: str, actual: str) -> str:
    """Pide un dato mostrando el valor actual; Enter lo conserva."""
    sufijo = f" [{actual}]" if actual else ""
    return input(f"{etiqueta}{sufijo}: ").strip() or actual


def solicitar_datos_usuario(contexto):
    """Solicita los datos de la empresa de forma interactiva."""
    print("\n--- Por favor, proporcione los datos de la empresa ---")

    empresa = contexto["empresa"]
    empresa["logo"] = _capturar_logo(empresa.get("logo") or "")
    contexto = _capturar_datos_desde_rut(contexto)

    # Enter conserva el valor actual; así la opción 4 del CLI también sirve para actualizar.
    for campo, etiqueta in _CAMPOS_TEXTO:
        empresa[campo] = _pedir(etiqueta, empresa.get(campo) or "")

    empresa["clase_riesgo_arl"] = _capturar_riesgo_arl(empresa.get("clase_riesgo_arl") or "")

    actual = empresa.get("total_trabajadores") or ""
    while True:
        entrada = _pedir("Número total de trabajadores", str(actual) if actual else "")
        try:
            total = int(entrada)
            if total > 0:
                empresa["total_trabajadores"] = total
                break
            print("El número de trabajadores debe ser mayor a 0 (entero positivo).")
        except ValueError:
            print("Entrada no válida. Por favor, ingrese un número entero.")

    return contexto
