"""
Generación de documentos Word (.docx) basada en la plantilla oficial FT-SST-002.
Copia `docs/plantilla_ft_sst_002.docx` (que conserva el encabezado de sección fusionado,
el pie de página de firmas, márgenes de 3 cm y tamaño Letter),
llena las marcas ``{{campo}}`` de cabecera y pie con los datos diligenciados (o las deja en
blanco), inserta el logo de la empresa y renderiza el contenido Markdown en el cuerpo.
Todo el documento va en Arial 12: la fuente de la plantilla se reemplaza al generar.
"""

import os
import re
from datetime import datetime
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from agente_sgsst.rendering.texto_md import leer_bloques, todo_en_negrita, tramos_en_linea

_PLANTILLA_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "..",
    "..",
    "docs",
    "plantilla_ft_sst_002.docx",
)


# Marcas de la plantilla (hallazgo 5.19). La plantilla no trae datos de ninguna persona ni
# empresa: cada campo variable es una marca que se llena al generar o queda en blanco.
MARCAS_PLANTILLA = (
    "codigo",
    "estandar",
    "nombre_documento",
    "fecha",
    "version",
    "elaboro",
    "reviso",
    "aprobo",
    "fecha_modificacion",
)

# Formato del cuerpo: Arial 12, espacio entre párrafos y sangría francesa en las listas.
FUENTE = "Arial"
TAMANO_LETRA = Pt(12)
INTERLINEADO = 1.15
ESPACIO_PARRAFO = 8  # puntos después de cada párrafo
ESPACIO_ITEM = 4  # puntos después de cada ítem de lista
ESPACIO_TITULO = 12  # puntos antes de cada título
SANGRIA_LISTA = Cm(0.63)
SANGRIA_MULTINIVEL = Cm(1.0)

# Todo documento recién generado es la primera versión del formato.
VERSION_INICIAL = "001"

_PATRON_MARCA = re.compile(r"\{\{(\w+)\}\}")


def ruta_plantilla() -> str:
    """Ruta absoluta de la plantilla de diseño FT-SST-002."""
    return os.path.abspath(_PLANTILLA_PATH)


def _valores_marcas(doc_info, empresa, responsable_sst, fecha_str) -> dict:
    """Valor de cada marca a partir de los datos diligenciados; sin dato, cadena vacía (CE-7)."""
    estandar = str(doc_info["estandar"]).strip()
    if estandar.upper() in ("", "N/A"):
        estandar = "N/A"  # informes complementarios: no corresponden a un numeral
    elif not estandar.upper().startswith("E"):
        estandar = f"E{estandar}"

    nombre_resp = (responsable_sst.get("nombre") or "").strip()
    cc_resp = (responsable_sst.get("cc") or "").strip()
    elaboro = nombre_resp
    if nombre_resp and cc_resp:
        elaboro = f"{nombre_resp}\nC.C. {cc_resp}"

    rep_legal = (empresa.get("representante_legal") or "").strip()
    firma_rep = f"{rep_legal}\nRepresentante Legal" if rep_legal else ""

    return {
        "codigo": doc_info["codigo"],
        "estandar": estandar,
        "nombre_documento": doc_info["nombre"].upper(),
        "fecha": fecha_str,
        "version": doc_info.get("version") or VERSION_INICIAL,
        "elaboro": elaboro,
        "reviso": firma_rep,
        "aprobo": firma_rep,
        "fecha_modificacion": "",
    }


def _reemplazar_marcas_en_tabla(tabla, valores: dict) -> None:
    """Reemplaza las marcas ``{{campo}}`` run por run, conservando el formato de cada run."""
    vistas = []
    for fila in tabla.rows:
        for celda in fila.cells:
            if any(celda._tc is v for v in vistas):
                continue
            vistas.append(celda._tc)
            for parrafo in celda.paragraphs:
                for run in parrafo.runs:
                    if "{{" not in run.text:
                        continue

                    def _valor(m):
                        campo = m.group(1)
                        if campo not in valores:
                            raise ValueError(
                                f"La plantilla FT-SST-002 tiene la marca desconocida {{{{{campo}}}}} "
                                f"(marcas válidas: {', '.join(MARCAS_PLANTILLA)})."
                            )
                        return valores[campo]

                    run.text = _PATRON_MARCA.sub(_valor, run.text)


def _llenar_encabezado_y_pie(section, doc_info, empresa, responsable_sst, fecha_str):
    """Llena las marcas de la cabecera y el pie FT-SST-002 e inserta el logo de la empresa."""
    valores = _valores_marcas(doc_info, empresa, responsable_sst, fecha_str)
    for parte in (section.header, section.footer):
        for tabla in parte.tables:
            _reemplazar_marcas_en_tabla(tabla, valores)

    # Logo de la empresa en la celda R=0 C=0 de la cabecera (vacía en la plantilla).
    logo_path = empresa.get("logo")
    if logo_path and os.path.exists(logo_path) and section.header.tables:
        try:
            cell_logo = section.header.tables[0].rows[0].cells[0]
            cell_logo.text = ""
            cell_logo.paragraphs[0].add_run().add_picture(logo_path, width=Cm(2.5))
        except Exception as e:
            print(f"Aviso: No se pudo insertar logo en encabezado: {e}")


def _fijar_fuente(run, negrita=None, cursiva=None, tamano=TAMANO_LETRA) -> None:
    """Arial (también para caracteres asiáticos y complejos) y tamaño fijo."""
    run.font.name = FUENTE
    if tamano is not None:
        run.font.size = tamano
    if negrita is not None:
        run.bold = negrita
    if cursiva is not None:
        run.italic = cursiva
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atributo), FUENTE)


def _fuente_de_estilos(doc) -> None:
    """Arial 12 como fuente base del documento y de todos sus estilos."""
    for estilo in doc.styles:
        if estilo.type not in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER, WD_STYLE_TYPE.TABLE):
            continue
        estilo.font.name = FUENTE
        rpr = estilo.element.get_or_add_rPr()
        rfonts = rpr.get_or_add_rFonts()
        for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(atributo), FUENTE)
    doc.styles["Normal"].font.size = TAMANO_LETRA


def _fuente_de_encabezado_y_pie(section) -> None:
    """Arial en cabecera y pie; se conserva el tamaño de la plantilla para no desbordar las celdas."""
    for parte in (section.header, section.footer):
        parrafos = list(parte.paragraphs)
        for tabla in parte.tables:
            for fila in tabla.rows:
                for celda in fila.cells:
                    parrafos += celda.paragraphs
        for parrafo in parrafos:
            for run in parrafo.runs:
                _fijar_fuente(run, tamano=None)


def _escribir_tramos(parrafo, texto, negrita=False) -> None:
    for tramo in tramos_en_linea(texto):
        run = parrafo.add_run(tramo.texto)
        _fijar_fuente(run, negrita=negrita or tramo.negrita, cursiva=tramo.cursiva)


def _espaciado(parrafo, antes=0, despues=ESPACIO_PARRAFO) -> None:
    formato = parrafo.paragraph_format
    formato.space_before = Pt(antes)
    formato.space_after = Pt(despues)
    formato.line_spacing = INTERLINEADO


def _sombrear(celda, color="D9E1F2") -> None:
    tc_pr = celda._tc.get_or_add_tcPr()
    sombra = OxmlElement("w:shd")
    sombra.set(qn("w:val"), "clear")
    sombra.set(qn("w:color"), "auto")
    sombra.set(qn("w:fill"), color)
    tc_pr.append(sombra)


def _agregar_tabla_word(doc, matriz):
    """Inserta una matriz como tabla Word con bordes en cada celda, en Arial 12."""
    if not matriz:
        return
    ncols = max(len(r) for r in matriz)
    t_doc = doc.add_table(rows=len(matriz), cols=ncols)
    t_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
    try:
        t_doc.style = "Table Grid"
    except Exception:
        pass
    for i_r, fila in enumerate(matriz):
        for j_c in range(ncols):
            val = fila[j_c] if j_c < len(fila) else ""
            cell = t_doc.rows[i_r].cells[j_c]
            parrafo = cell.paragraphs[0]
            _espaciado(parrafo, 2, 2)
            parrafo.paragraph_format.line_spacing = 1.0
            _escribir_tramos(parrafo, val, negrita=(i_r == 0))
            if i_r == 0:
                _sombrear(cell)


def _agregar_lista(doc, bloque) -> None:
    """Ítem con sangría francesa: el marcador a la izquierda y el texto alineado."""
    ancho = SANGRIA_MULTINIVEL if bloque.tipo == "multinivel" else SANGRIA_LISTA
    izquierda = SANGRIA_LISTA * bloque.nivel + ancho
    if bloque.tipo == "multinivel":
        izquierda = SANGRIA_LISTA * max(bloque.nivel - 1, 0) + ancho
    p = doc.add_paragraph()
    formato = p.paragraph_format
    formato.left_indent = izquierda
    formato.first_line_indent = -ancho
    formato.tab_stops.add_tab_stop(izquierda)
    formato.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _espaciado(p, 0, ESPACIO_ITEM)
    negrita = todo_en_negrita(bloque.texto)
    _fijar_fuente(p.add_run(f"{bloque.marcador}\t"), negrita=negrita)
    _escribir_tramos(p, bloque.texto)


def _agregar_bloques(doc, markdown_text) -> None:
    anterior = None
    for bloque in leer_bloques(markdown_text):
        if bloque.tipo == "tabla":
            _agregar_tabla_word(doc, bloque.matriz)
        elif bloque.tipo == "titulo":
            p = doc.add_paragraph()
            _espaciado(p, ESPACIO_TITULO, ESPACIO_ITEM)
            p.paragraph_format.keep_with_next = True
            if bloque.nivel == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _escribir_tramos(p, bloque.texto, negrita=True)
        elif bloque.tipo in ("vineta", "numerado", "multinivel"):
            _agregar_lista(doc, bloque)
            if anterior in ("tabla", "parrafo"):
                doc.paragraphs[-1].paragraph_format.space_before = Pt(ESPACIO_ITEM)
        else:
            p = doc.add_paragraph()
            _espaciado(p, ESPACIO_ITEM if anterior in ("tabla", "lista") else 0, ESPACIO_PARRAFO)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _escribir_tramos(p, bloque.texto)
        anterior = "lista" if bloque.tipo in ("vineta", "numerado", "multinivel") else bloque.tipo


def generar_docx_desde_markdown(markdown_text, docx_path, doc_info, contexto):
    """
    Genera un archivo Word (.docx) a partir del texto Markdown generado por la IA,
    usando `docs/plantilla_ft_sst_002.docx` como base. No requiere escribir un .md
    intermedio en disco. Todo el documento va en Arial 12, con espacio entre párrafos.
    """
    plantilla_real = ruta_plantilla()
    if not os.path.exists(plantilla_real):
        print(f"Error crítico: No se encontró la plantilla FT-SST-002 en {plantilla_real}")
        return False

    try:
        doc = Document(plantilla_real)
        empresa = contexto.get("empresa", {})
        responsable_sst = contexto.get("responsable_sst", {})
        fecha_str = datetime.now().strftime("%d/%m/%Y")

        _fuente_de_estilos(doc)
        # Rellenar encabezados y pies en todas las secciones
        for section in doc.sections:
            _llenar_encabezado_y_pie(section, doc_info, empresa, responsable_sst, fecha_str)
            _fuente_de_encabezado_y_pie(section)

        # La cabecera FT-SST-002 viene de la plantilla; el texto no trae una copia en
        # Markdown, así que no se descarta ninguna línea por su contenido.
        _agregar_bloques(doc, markdown_text)

        doc.save(docx_path)
        print(f"Word generado con éxito (Plantilla FT-SST-002): {docx_path}")
        return True

    except Exception as e:
        print(f"Error generando docx con plantilla: {str(e)}")
        return False
