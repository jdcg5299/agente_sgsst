import os
from pathlib import Path
import re
import unicodedata
from functools import cache
from agente_sgsst.generation.llm_client import LLMCallError, LLMClient
from agente_sgsst.rendering.docx_plantilla import generar_docx_desde_markdown
from agente_sgsst.rendering.excel_documento import generar_excel_documento
from agente_sgsst.generation.prompt_registry import construir_prompt
from agente_sgsst import rutas
from agente_sgsst.errores import DocumentoNoGeneradoError, mensaje_no_guardado
from agente_sgsst.contexto import capitulo_de
from agente_sgsst.domain.catalogo import cargar_catalogo_entregables, entregables_por_capitulo
from agente_sgsst.rendering.resultados_diagnostico import resumen_diagnostico

llm = LLMClient()

# Límite del nombre (sin código ni extensión) para no rebasar MAX_PATH en Windows.
_LARGO_MAXIMO_NOMBRE = 50
_CONECTORES = {"a", "al", "con", "de", "del", "el", "en", "la", "las", "los", "o", "para", "por", "y"}


# Marca de los documentos generados sin IA (modo demostración, S-3): nunca pasan por reales.
AVISO_DEMOSTRACION = (
    "**DEMOSTRACIÓN — documento no válido.** Este contenido es de ejemplo, generado sin IA "
    "porque no hay una clave configurada en el archivo .env. No lo use como documento del SG-SST."
)
PIE_DOCUMENTO = "*Documento elaborado con asistencia de IA por el Agente SG-SST (Decreto 1072 / Res. 0312).*"

__all__ = ["DocumentoNoGeneradoError", "generar_documento_individual", "generar_documentos_por_capitulo"]


# Catálogo: domain/catalogo.py, derivado del instrumento oficial .xls (hallazgo 5.18).
# La clave de cada documento es el numeral de la Res. 0312 ("4.2.5") o "INF-01"/"INF-02".


def _info(entregable):
    return {
        "estandar": entregable.numeral or "N/A",
        "nombre": entregable.nombre,
        "fase": entregable.fase,
        "carpeta": entregable.carpeta,
        "codigo": entregable.codigo,
        "tipo": entregable.tipo,
        "estructura": entregable.estructura,
        "usa_resultados": entregable.usa_resultados_del_diagnostico,
    }


@cache
def cargar_catalogo():
    """Catálogo {clave: info} en el orden del instrumento (60 numerales + complementarios).

    Se construye una sola vez por proceso; los llamadores no deben modificarlo.
    """
    return {clave: _info(e) for clave, e in cargar_catalogo_entregables().items()}


def obtener_documento(doc_id):
    return cargar_catalogo().get(doc_id)


def documentos_aplicables_por_capitulo(capitulo):
    """Claves de los documentos exigidos para el capítulo (CE-6)."""
    return entregables_por_capitulo(capitulo)


def generar_documento_individual(contexto, doc_id):
    """
    Genera un documento con el LLM y lo exporta en Word (.docx) o Excel (.xlsx) según la
    columna L del instrumento oficial. Devuelve la ruta del archivo; si algo falla lanza
    ValueError, LLMCallError o DocumentoNoGeneradoError (nunca devuelve un fallo silencioso).
    """
    doc_info = obtener_documento(doc_id)
    if not doc_info:
        raise ValueError(f"El documento {doc_id!r} no existe en el catálogo (use el numeral, p. ej. 1.1.1).")

    empresa = contexto["empresa"]
    capitulo = capitulo_de(contexto)

    # El prompt NO se hardcodea aquí (hallazgo 5.5): se resuelve y versiona desde
    # docs/master_prompts.md vía el registro de prompts.
    estandar_ref = f"E{doc_info['estandar']}" if doc_info["estandar"] != "N/A" else "N/A"

    # S-12 / CE-5: los puntajes salen del motor con las calificaciones de la app; la IA solo
    # recibe el nivel y las brechas para su texto, y la tabla calculada se anexa tal cual.
    resultados_md = ""
    extra = None
    if doc_info["usa_resultados"]:
        resumen = resumen_diagnostico(contexto, capitulo)
        resultados_md = resumen.markdown
        extra = {"NIVEL": resumen.nivel, "BRECHAS": "; ".join(resumen.brechas) or "ninguno"}

    prompt = construir_prompt(
        doc_id=doc_id,
        empresa=empresa,
        capitulo=capitulo,
        nombre_documento=doc_info["nombre"],
        estandar=estandar_ref,
        tipo=doc_info["tipo"],
        estructura=doc_info["estructura"],
        extra=extra,
        responsable=contexto.get("responsable_sst"),
    )

    print(f"Generando contenido con IA para: {doc_info['nombre']}...")
    # Si la IA falla, LLMCallError se propaga: no se escribe archivo ni se marca como generado (CE-8).
    contenido_ia = llm.generar_texto(prompt)

    # La cabecera FT-SST-002 la ponen la plantilla de Word y la portada del Excel; el texto
    # solo lleva el contenido (antes una copia en Markdown obligaba a filtrar líneas).
    partes = [f"# {doc_info['nombre']}"]
    if llm.provider == "simulado":
        partes.append(AVISO_DEMOSTRACION)
    partes += [contenido_ia, resultados_md, "---", PIE_DOCUMENTO]
    markdown_content = "\n\n".join(p for p in partes if p)

    base_filename = str(ruta_documento(doc_info, ""))
    os.makedirs(os.path.dirname(base_filename), exist_ok=True)

    if doc_info["tipo"] == "Excel":
        salida = f"{base_filename}.xlsx"
        if not generar_excel_documento(markdown_content, doc_info, contexto, salida):
            raise DocumentoNoGeneradoError(mensaje_no_guardado(f"el documento {doc_id}", salida))
        print(f"Guardado Excel: {salida}")
    else:
        salida = f"{base_filename}.docx"
        if not generar_docx_desde_markdown(markdown_content, salida, doc_info, contexto):
            raise DocumentoNoGeneradoError(mensaje_no_guardado(f"el documento {doc_id}", salida))
        print(f"Guardado Word: {salida}")

    generados = contexto.setdefault("estado_sistema", {}).setdefault("documentos_generados", [])
    if doc_id not in generados:
        generados.append(doc_id)

    return Path(salida)


def _nombre_corto(texto, maximo=_LARGO_MAXIMO_NOMBRE):
    """ASCII sin tildes ni signos, palabras unidas por "_", recortado en un límite de palabra."""
    ascii_ = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    palabras = re.findall(r"[A-Za-z0-9]+", ascii_)
    nombre = ""
    for palabra in palabras:
        candidato = f"{nombre}_{palabra}" if nombre else palabra
        if len(candidato) > maximo:
            break
        nombre = candidato
    # Un recorte no debe terminar en un conector suelto ("..._afiliacion_al").
    partes = nombre.split("_")
    while len(partes) > 1 and partes[-1].lower() in _CONECTORES:
        partes.pop()
    return "_".join(partes)


def ruta_documento(doc_info, extension):
    """Ruta de salida de un documento del catálogo (sin extensión si `extension` es vacía).

    El nombre es corto y ASCII: con los nombres completos la ruta superaba el límite de
    260 caracteres de Windows y el archivo no se guardaba.
    """
    nombre = f"{doc_info['codigo']}_{_nombre_corto(doc_info['nombre'])}"
    if extension:
        nombre = f"{nombre}.{extension}"
    return rutas.ruta_salida() / doc_info["carpeta"] / nombre


def generar_documentos_por_capitulo(contexto):
    capitulo = capitulo_de(contexto)
    doc_ids = list(documentos_aplicables_por_capitulo(capitulo))
    if any(obtener_documento(d)["usa_resultados"] for d in doc_ids):
        # El informe 2.3.1 siempre va en el lote y sus puntajes salen del diagnóstico:
        # se valida antes de gastar llamadas a la IA en los demás documentos.
        resumen_diagnostico(contexto, capitulo)
    print(f"Generando {len(doc_ids)} documentos aplicables al {capitulo}...")
    generados = 0
    for doc_id in doc_ids:
        try:
            generar_documento_individual(contexto, doc_id)
        except (LLMCallError, DocumentoNoGeneradoError) as e:
            # Hallazgo 5.22: se detiene en el primer fallo de la IA y lo informa;
            # los documentos ya generados quedan, el resto no se rellena con texto simulado.
            raise type(e)(f"Se generaron {generados} de {len(doc_ids)} documentos. {e}") from e
        generados += 1
    print(f"Total documentos generados e integrados: {generados}")
    return generados
