import os
from datetime import datetime
from agente_sgsst.rendering.maquetador import get_header_ft_sst_002
from agente_sgsst.generation.llm_client import LLMCallError, LLMClient
from agente_sgsst.rendering.docx_plantilla import generar_docx_desde_markdown
from agente_sgsst.rendering.excel_documento import generar_excel_documento
from agente_sgsst.generation.prompt_registry import construir_prompt
from agente_sgsst import rutas
from agente_sgsst.contexto import capitulo_de
from agente_sgsst.domain.clasificacion import get_applicable_items

llm = LLMClient()

# Fuente de verdad: docs/catalogo_documental.md (hallazgo 5.10).
# (id, estándar, nombre, fase PHVA, carpeta destino)
_CATALOGO_MAESTRO = (
    ("D-001", "1.1.1", "Acta de asignacion del responsable SST", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-002", "1.1.2", "Manual de funciones con responsabilidades SST", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-003", "1.1.3", "Presupuesto anual de SST", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    (
        "D-004",
        "1.1.4",
        "Certificado de afiliacion al Sistema de Seguridad Social",
        "PLANEAR",
        "01_PLANEAR/1.1_Recursos",
    ),
    ("D-005", "1.1.5", "Identificacion de trabajadores de alto riesgo", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-006", "1.1.6", "Acta de conformacion y reuniones COPASST", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-007", "1.1.7", "Registro capacitacion COPASST", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-008", "1.1.8", "Acta conformacion Comite Convivencia Laboral", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-009", "1.2.1", "Programa de capacitacion anual", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-010", "1.2.2", "Formato de induccion y reinduccion", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-011", "1.2.3", "Certificados curso 50 horas", "PLANEAR", "01_PLANEAR/1.1_Recursos"),
    ("D-012", "2.1.1", "Politica de SST", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-013", "2.2.1", "Fichas de objetivos de SST", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    (
        "D-014",
        "2.3.1",
        "Evaluacion Inicial SG-SST (FT-SST-001)",
        "PLANEAR",
        "01_PLANEAR/1.2_Gestion_Integral",
    ),
    ("D-015", "2.4.1", "Plan Anual de Trabajo", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-016", "2.5.1", "Procedimiento de archivo y retencion", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-017", "2.6.1", "Informe rendicion de cuentas", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-018", "2.7.1", "Matriz de requisitos legales", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-019", "2.8.1", "Procedimiento de comunicacion", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-020", "2.9.1", "Procedimiento de adquisiciones", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-021", "2.10.1", "Procedimiento de contratistas", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-022", "2.11.1", "Procedimiento gestion del cambio", "PLANEAR", "01_PLANEAR/1.2_Gestion_Integral"),
    ("D-023", "3.1.1", "Profesiogramas y examenes medicos", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-024", "3.1.2", "Procedimiento custodia historias clinicas", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-025", "3.1.3", "Informe diagnostico de salud", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-026", "3.1.4", "Programa medicina preventiva", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-027", "3.1.5", "Perfiles de cargo (detallados)", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-028", "3.1.6", "Actas seguimiento recomendaciones", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-029", "3.1.7", "Programa estilos de vida saludable", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-030", "3.1.8", "Plan saneamiento (Agua, residuos)", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-031", "3.1.9", "PGIR (Residuos)", "HACER", "02_HACER/2.1_Gestion_Salud"),
    ("D-032", "3.2.1", "Formato reporte ATEL", "HACER", "02_HACER/2.2_ATEL"),
    ("D-033", "3.2.2", "Informe investigacion ATEL", "HACER", "02_HACER/2.2_ATEL"),
    ("D-034", "3.2.3", "Matriz estadistica ATEL", "HACER", "02_HACER/2.2_ATEL"),
    ("D-035", "3.3.1 - 3.3.6", "Indicadores de frecuencia, severidad, etc.", "HACER", "02_HACER/2.2_ATEL"),
    ("D-036", "4.1.1", "Matriz IPARV (GTC 45)", "HACER", "02_HACER/2.3_Peligros_Riesgos"),
    ("D-037", "4.1.2", "Registro participacion en IPARV", "HACER", "02_HACER/2.3_Peligros_Riesgos"),
    ("D-038", "4.1.3", "Inventario sustancias quimicas", "HACER", "02_HACER/2.3_Peligros_Riesgos"),
    ("D-039", "4.1.4", "Informe mediciones ambientales", "HACER", "02_HACER/2.3_Peligros_Riesgos"),
    ("D-040", "4.2.1", "Plan de medidas de prevencion", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-041", "4.2.2", "Plan de inspecciones", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-042", "4.2.3", "Programa mantenimiento", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-043", "4.2.4", "Formato entrega EPP", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-044", "4.2.5", "Plan de Emergencias", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-045", "4.2.6", "Acta conformacion brigada", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-046", "4.2.7", "Informe simulacro", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-047", "4.2.8", "Permisos trabajo alto riesgo", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    ("D-048", "4.2.9", "Procedimientos trabajo seguro (PETS)", "HACER", "02_HACER/2.4_Operacion_Seguridad"),
    (
        "D-049",
        "4.2.10",
        "Plan estrategico seguridad vial (PESV)",
        "HACER",
        "02_HACER/2.4_Operacion_Seguridad",
    ),
    ("D-050", "5.1.1", "Fichas indicadores", "VERIFICAR", "03_VERIFICAR/3.1_Verificacion"),
    ("D-051", "5.1.2", "Plan programa auditoria", "VERIFICAR", "03_VERIFICAR/3.1_Verificacion"),
    ("D-052", "5.1.3", "Acta auditoria con COPASST", "VERIFICAR", "03_VERIFICAR/3.1_Verificacion"),
    ("D-053", "5.1.4", "Informe revision por la direccion", "VERIFICAR", "03_VERIFICAR/3.1_Verificacion"),
    ("D-054", "6.1.1", "Procedimiento acciones correctivas", "ACTUAR", "04_ACTUAR/4.1_Mejoramiento"),
    ("D-055", "6.1.2", "Registro seguimiento acciones", "ACTUAR", "04_ACTUAR/4.1_Mejoramiento"),
    ("D-056", "6.1.3", "Plan mejoramiento (hallazgos MinTrabajo)", "ACTUAR", "04_ACTUAR/4.1_Mejoramiento"),
    ("D-057", "6.1.4", "Informe mejoramiento continuo", "ACTUAR", "04_ACTUAR/4.1_Mejoramiento"),
    ("D-058", "N/A", "Informe de Gestion (Resumen)", "99_INFORMES", "99_INFORMES_EJECUTIVOS"),
    ("D-059", "N/A", "Informe Rendicion Cuentas Ejecutivo", "99_INFORMES", "99_INFORMES_EJECUTIVOS"),
    ("D-060", "N/A", "Diagnostico Inicial SG-SST (Completo)", "99_INFORMES", "99_INFORMES_EJECUTIVOS"),
)

# Tipo de salida por numeral según columna L del instrumento oficial
# `docs/Diagnostico Resolucion 0312 de 2019.xls` (hoja "Diagnostico inicial").
# Opción A: se aplica por numeral del catálogo; L vacía/N/A => Word.
_TIPO_DOCUMENTO = {
    "D-003": "Excel",
    "D-007": "Excel",
    "D-009": "Excel",
    "D-013": "Excel",
    "D-015": "Excel",
    "D-016": "Excel",
    "D-017": "Excel",
    "D-018": "Excel",
    "D-023": "Excel",
    "D-033": "Excel",
    "D-034": "Excel",
    "D-035": "Excel",
    "D-043": "Excel",
    "D-044": "Excel",
    "D-045": "Excel",
    "D-050": "Excel",
    "D-051": "Excel",
    "D-052": "Excel",
    "D-053": "Excel",
    "D-054": "Excel",
    "D-055": "Excel",
    "D-056": "Excel",
    "D-057": "Excel",
}

# Estructura genérica del Excel según propósito del entregable.
_ESTRUCTURA_EXCEL = {
    "D-003": "presupuesto",
    "D-007": "registro",
    "D-009": "cronograma",
    "D-013": "medicion",
    "D-015": "cronograma",
    "D-016": "registro",
    "D-017": "informe",
    "D-018": "matriz",
    "D-023": "medicion",
    "D-033": "informe",
    "D-034": "medicion",
    "D-035": "medicion",
    "D-043": "registro",
    "D-044": "cronograma",
    "D-045": "registro",
    "D-050": "medicion",
    "D-051": "cronograma",
    "D-052": "registro",
    "D-053": "informe",
    "D-054": "registro",
    "D-055": "registro",
    "D-056": "cronograma",
    "D-057": "informe",
}

# Documentos que se generan siempre, sin importar el capítulo (hallazgo 5.11):
# el Diagnóstico FT-SST-001 (D-014) y los informes ejecutivos (D-058 a D-060).
_DOCUMENTOS_SIEMPRE_INCLUIDOS = frozenset({"D-014", "D-058", "D-059", "D-060"})


def _codigo_formato(doc_id):
    """FT-SST-001 es el Diagnóstico (D-014); FT-SST-002 el Acta del Responsable
    (D-001, coincidente con el formato histórico de referencia). El resto toma su
    D-XXX. Corrige el hallazgo 5.10 (códigos no normalizados)."""
    if doc_id == "D-014":
        return "FT-SST-001"
    if doc_id == "D-001":
        return "FT-SST-002"
    return f"FT-SST-{doc_id.split('-')[1]}"


def cargar_catalogo():
    return {
        doc_id: {
            "estandar": estandar,
            "nombre": nombre,
            "fase": fase,
            "carpeta": carpeta,
            "codigo": _codigo_formato(doc_id),
            "tipo": _TIPO_DOCUMENTO.get(doc_id, "Word"),
            "estructura": _ESTRUCTURA_EXCEL.get(doc_id),
        }
        for doc_id, estandar, nombre, fase, carpeta in _CATALOGO_MAESTRO
    }


def obtener_documento(doc_id):
    catalogo = cargar_catalogo()
    return catalogo.get(doc_id)


def _numeral_documento(info):
    """Devuelve el numeral ("1.1.1") del estándar del documento, o None si es N/A.

    Normaliza estándares compuestos del catálogo ("3.3.1 - 3.3.6") al primer
    numeral ("3.3.1") para poder compararlos contra las listas aplicables de la
    Resolución 0312 (get_applicable_items).
    """
    estandar = info["estandar"].strip()
    if estandar.upper() == "N/A":
        return None
    return estandar.split()[0].split("-")[0].strip()


def documentos_aplicables_por_capitulo(capitulo):
    """Retorna los doc_ids del catálogo exigidos para el capítulo (hallazgo 5.11).

    Capítulo III exige los 60 estándares de la Resolución 0312 y el catálogo
    maestro mapea 1:1 cada documento a un estándar, por lo que aplica completo.
    Para Capítulo I y II se filtra de forma estricta contra la lista aplicable
    de estándares (7 y 21 respectivamente), más los documentos siempre
    incluidos (Diagnóstico FT-SST-001 e informes ejecutivos).
    """
    catalogo = cargar_catalogo()
    if capitulo == "Capítulo III":
        return list(catalogo.keys())

    aplicables = get_applicable_items(capitulo)
    resultado = []
    for doc_id, info in catalogo.items():
        if doc_id in _DOCUMENTOS_SIEMPRE_INCLUIDOS:
            resultado.append(doc_id)
            continue
        numeral = _numeral_documento(info)
        if numeral is not None and numeral in aplicables:
            resultado.append(doc_id)
    return resultado


def generar_documento_individual(contexto, doc_id):
    """
    Genera un documento individual con el LLM y lo exporta en Word (.docx) o Excel
    (.xlsx) según la columna L del instrumento oficial (Res. 0312). No genera .md.
    """
    doc_info = obtener_documento(doc_id)
    if not doc_info:
        print(f"Error: Documento {doc_id} no encontrado en catálogo.")
        return False

    empresa = contexto["empresa"]
    capitulo = capitulo_de(contexto)

    # El prompt NO se hardcodea aquí (hallazgo 5.5): se resuelve y versiona desde
    # docs/master_prompts.md vía el registro de prompts.
    estandar_ref = f"E{doc_info['estandar']}"
    prompt = construir_prompt(
        doc_id=doc_id,
        empresa=empresa,
        capitulo=capitulo,
        nombre_documento=doc_info["nombre"],
        estandar=estandar_ref,
        tipo=doc_info["tipo"],
        estructura=doc_info["estructura"],
    )

    print(f"Generando contenido con IA para: {doc_info['nombre']}...")
    # Si la IA falla, LLMCallError se propaga: no se escribe archivo ni se marca como generado (CE-8).
    contenido_ia = llm.generar_texto(prompt)

    header = get_header_ft_sst_002(
        doc_info["nombre"].upper(),
        doc_info["codigo"],
        f"E{doc_info['estandar']}",
        empresa["razon_social"],
        fecha=datetime.now().strftime("%d/%m/%Y"),
        logo_path=empresa.get("logo") or None,
    )

    # Estructura final del contenido (se renderiza en memoria; no se escribe .md)
    markdown_content = f"""# {doc_info["nombre"]}

{header.strip()}

{contenido_ia}

---
*Documento generado y certificado por Agente IA SG-SST (Decreto 1072 / Res. 0312)*
"""

    base_filename = str(ruta_documento(doc_info, ""))
    os.makedirs(os.path.dirname(base_filename), exist_ok=True)

    if doc_info["tipo"] == "Excel":
        salida = f"{base_filename}.xlsx"
        if not generar_excel_documento(markdown_content, doc_info, contexto, salida):
            return False
        print(f"Guardado Excel: {salida}")
    else:
        salida = f"{base_filename}.docx"
        if not generar_docx_desde_markdown(markdown_content, salida, doc_info, contexto):
            return False
        print(f"Guardado Word: {salida}")

    generados = contexto.setdefault("estado_sistema", {}).setdefault("documentos_generados", [])
    if doc_id not in generados:
        generados.append(doc_id)

    return True


def ruta_documento(doc_info, extension):
    """Ruta de salida de un documento del catálogo (sin extensión si `extension` es vacía)."""
    nombre = f"{doc_info['codigo']}_{doc_info['nombre'].replace(' ', '_')}"
    if extension:
        nombre = f"{nombre}.{extension}"
    return rutas.ruta_salida() / doc_info["carpeta"] / nombre


def generar_documentos_por_capitulo(contexto):
    capitulo = capitulo_de(contexto)
    doc_ids = list(documentos_aplicables_por_capitulo(capitulo))
    print(f"Generando {len(doc_ids)} documentos aplicables al {capitulo}...")
    generados = 0
    for doc_id in doc_ids:
        try:
            exito = generar_documento_individual(contexto, doc_id)
        except LLMCallError as e:
            # Hallazgo 5.22: se detiene en el primer fallo de la IA y lo informa;
            # los documentos ya generados quedan, el resto no se rellena con texto simulado.
            raise LLMCallError(f"Se generaron {generados} de {len(doc_ids)} documentos. {e}") from e
        if exito:
            generados += 1
    print(f"Total documentos generados e integrados: {generados}")
    return generados
