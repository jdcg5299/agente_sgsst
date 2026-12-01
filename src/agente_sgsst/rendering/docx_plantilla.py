"""
Generación de documentos Word (.docx) basada en la plantilla oficial FT-SST-002.
Copia `docs/plantilla_ft_sst_002.docx` (que conserva el encabezado de sección fusionado,
el pie de página de firmas, márgenes de 3 cm, tamaño Letter y fuente Times New Roman),
llena las marcas ``{{campo}}`` de cabecera y pie con los datos diligenciados (o las deja en
blanco), inserta el logo de la empresa y renderiza el contenido Markdown en el cuerpo.
"""

import os
import re
from datetime import datetime
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.table import WD_TABLE_ALIGNMENT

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


def _parsear_tabla_md(filas):
    """Parsea filas Markdown | col | col | en matriz limpia."""
    tabla = []
    for f in filas:
        f_str = f.strip()
        if f_str.startswith("|"):
            f_str = f_str[1:]
        if f_str.endswith("|"):
            f_str = f_str[:-1]
        celdas = [c.strip() for c in f_str.split("|")]
        # Ignorar línea separadora |---|---|
        if celdas and all(c.startswith("-") and c.endswith("-") for c in celdas if c):
            continue
        tabla.append(celdas)
    return [t for t in tabla if t and any(t)]


def _parsear_tabla_html(filas):
    """Parsea una tabla HTML plana (<tr><td>) a matriz limpia [][str]."""
    import re

    tabla = []
    for f in filas:
        f_str = f.strip()
        if "<tr>" not in f_str:
            continue
        celdas = [
            re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", f_str, re.S)
        ]
        if celdas:
            tabla.append(celdas)
    return tabla


def _agregar_tabla_word(doc, matriz):
    """Inserta una matriz como tabla Word con borde y Times New Roman."""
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
        for j_c, val in enumerate(fila):
            if j_c < len(t_doc.rows[i_r].cells):
                cell = t_doc.rows[i_r].cells[j_c]
                cell.text = val
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.name = "Times New Roman"
                        r.font.size = Pt(11)
                        if i_r == 0:
                            r.bold = True


def generar_docx_desde_markdown(markdown_text, docx_path, doc_info, contexto):
    """
    Genera un archivo Word (.docx) a partir del texto Markdown generado por la IA,
    usando `docs/plantilla_ft_sst_002.docx` como base. No requiere escribir un .md
    intermedio en disco.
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

        # Rellenar encabezados y pies en todas las secciones
        for section in doc.sections:
            _llenar_encabezado_y_pie(section, doc_info, empresa, responsable_sst, fecha_str)

        lines = markdown_text.splitlines()

        # Parsear e insertar en el cuerpo del documento
        n = 0
        while n < len(lines):
            linea = lines[n].strip()

            if not linea:
                n += 1
                continue

            # Ignorar cabeceras Markdown que ya están en el encabezado formal Word
            if "SISTEMA DE GESTIÓN" in linea.upper() or "FT-SST-" in linea or "ESTÁNDAR RES" in linea:
                n += 1
                continue

            if linea.startswith("# "):
                h = doc.add_paragraph()
                run = h.add_run(linea[2:].strip())
                run.bold = True
                run.font.size = Pt(16)
                run.font.name = "Times New Roman"
            elif linea.startswith("## "):
                h = doc.add_paragraph()
                run = h.add_run(linea[3:].strip())
                run.bold = True
                run.font.size = Pt(13)
                run.font.name = "Times New Roman"
            elif linea.startswith("### "):
                h = doc.add_paragraph()
                run = h.add_run(linea[4:].strip())
                run.bold = True
                run.font.size = Pt(12)
                run.font.name = "Times New Roman"
            elif linea.startswith("- ") or linea.startswith("* "):
                p = doc.add_paragraph()
                run = p.add_run(f"• {linea[2:].strip()}")
                run.font.name = "Times New Roman"
                run.font.size = Pt(12)
            elif linea.startswith("<table>") or linea.startswith("<tr>") or linea.startswith("<table"):
                filas_html = []
                while n < len(lines) and not lines[n].strip().endswith("</table>"):
                    filas_html.append(lines[n])
                    n += 1
                if n < len(lines):
                    filas_html.append(lines[n])
                    n += 1
                matriz = _parsear_tabla_html(filas_html)
                _agregar_tabla_word(doc, matriz)
                continue
            elif linea.startswith("|") or linea.endswith("|"):
                # Agrupar filas de tabla
                filas = []
                while n < len(lines) and (lines[n].strip().startswith("|") or lines[n].strip().endswith("|")):
                    filas.append(lines[n])
                    n += 1
                matriz = _parsear_tabla_md(filas)
                # Omitir el bloque de encabezado institucional (ya está en el header formal Word)
                bloque = "\n".join(filas).upper()
                if "ESTÁNDAR RES" in bloque or "SISTEMA DE GESTIÓN" in bloque or "FT-SST-" in bloque:
                    continue
                if matriz:
                    _agregar_tabla_word(doc, matriz)
                continue
            else:
                p = doc.add_paragraph(linea)
                for r in p.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(12)

            n += 1

        doc.save(docx_path)
        print(f"Word generado con éxito (Plantilla FT-SST-002): {docx_path}")
        return True

    except Exception as e:
        print(f"Error generando docx con plantilla: {str(e)}")
        return False


def generar_docx_ft_sst_002(md_path, docx_path, doc_info, contexto):
    """
    Genera un archivo Word (.docx) a partir de un archivo `.md` existente,
    conservando la compatibilidad con el flujo histórico.
    """
    with open(md_path, "r", encoding="utf-8") as f:
        markdown_text = f.read()
    return generar_docx_desde_markdown(markdown_text, docx_path, doc_info, contexto)
