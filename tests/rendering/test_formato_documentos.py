"""Formato de los entregables: Markdown interpretado, Arial 12, listas y bordes."""

from __future__ import annotations

from docx import Document
from docx.shared import Pt
from openpyxl import load_workbook

from agente_sgsst.rendering.docx_plantilla import generar_docx_desde_markdown
from agente_sgsst.rendering.excel_documento import generar_excel_documento
from agente_sgsst.rendering.texto_md import Tramo, leer_bloques, tramos_en_linea

_CONTEXTO = {
    "empresa": {"razon_social": "EMPRESA PRUEBA SAS", "nit": "900", "representante_legal": "RL"},
    "responsable_sst": {"nombre": "RESP", "cc": "1"},
    "estado_sistema": {"capitulo_aplicable": "Capítulo II"},
}

_MARKDOWN = """# Acta de prueba

**Empresa:** EMPRESA PRUEBA SAS

---

1. **ANTECEDENTES**

1.1. La empresa está en el *Capítulo II*.

## Funciones

1. Primera
1. Segunda
   - detalle
1. Tercera

- viñeta suelta

| N° | Rubro | Valor total |
|---|---|---|
| 1 | Capacitación | 100 |
| **Total** | **100** |
"""


# --- Markdown ---------------------------------------------------------------


def test_tramos_quitan_las_marcas_y_conservan_el_formato():
    assert tramos_en_linea("La **empresa** está en el *Capítulo II*.") == [
        Tramo("La "),
        Tramo("empresa", negrita=True),
        Tramo(" está en el "),
        Tramo("Capítulo II", cursiva=True),
        Tramo("."),
    ]


def test_guion_bajo_dentro_de_palabra_no_es_cursiva():
    assert tramos_en_linea("archivo_de_prueba") == [Tramo("archivo_de_prueba")]


def test_negrita_sin_pareja_no_queda_a_la_vista():
    texto = "".join(t.texto for t in tramos_en_linea("Elaboración de los **Planos** de **evacuación"))
    assert texto == "Elaboración de los Planos de evacuación"


def test_separadores_no_llegan_al_documento():
    assert all("---" not in b.texto for b in leer_bloques(_MARKDOWN))


def test_lista_con_numeros_repetidos_se_renumera():
    numerados = [b.marcador for b in leer_bloques(_MARKDOWN) if b.tipo == "numerado" and b.nivel == 0]
    # `1. ANTECEDENTES` va solo; la lista 1., 1., 1. queda 1., 2., 3.
    assert numerados == ["1.", "1.", "2.", "3."]


def test_lista_bien_numerada_no_se_toca():
    bloques = leer_bloques("3. tres\n4. cuatro\n5. cinco")
    assert [b.marcador for b in bloques] == ["3.", "4.", "5."]


def test_numeracion_por_niveles_y_vinetas_anidadas():
    bloques = leer_bloques(_MARKDOWN)
    multinivel = next(b for b in bloques if b.tipo == "multinivel")
    assert (multinivel.marcador, multinivel.nivel) == ("1.1.", 1)
    detalle = next(b for b in bloques if b.texto == "detalle")
    assert (detalle.tipo, detalle.nivel, detalle.marcador) == ("vineta", 1, "◦")


def test_br_en_celda_es_salto_de_linea():
    markdown = "| A | B |\n|---|---|\n| Jean<br>C.C. 1 | x<br/>y |"
    tabla = next(b for b in leer_bloques(markdown) if b.tipo == "tabla")
    assert tabla.matriz[1] == ["Jean\nC.C. 1", "x\ny"]


def test_filas_incompletas_de_tabla_se_rellenan():
    tabla = next(b for b in leer_bloques(_MARKDOWN) if b.tipo == "tabla")
    assert all(len(f) == 3 for f in tabla.matriz)


# --- Word -------------------------------------------------------------------


def _docx(tmp_path):
    ruta = tmp_path / "doc.docx"
    doc_info = {"codigo": "FT-SST-002", "estandar": "1.1.1", "nombre": "Acta"}
    assert generar_docx_desde_markdown(_MARKDOWN, str(ruta), doc_info, _CONTEXTO) is True
    return Document(ruta)


def test_word_sin_marcas_de_markdown(tmp_path):
    texto = "\n".join(p.text for p in _docx(tmp_path).paragraphs)
    assert "**" not in texto
    assert "---" not in texto
    assert "Empresa:" in texto


def test_word_todo_en_arial_12(tmp_path):
    doc = _docx(tmp_path)
    runs = [r for p in doc.paragraphs for r in p.runs if r.text.strip()]
    runs += [r for t in doc.tables for c in t._cells for p in c.paragraphs for r in p.runs]
    assert runs
    assert {r.font.name for r in runs} == {"Arial"}
    assert {r.font.size for r in runs} == {Pt(12)}
    assert doc.styles["Normal"].font.name == "Arial"


def test_word_parrafos_con_espacio_y_listas_con_sangria(tmp_path):
    doc = _docx(tmp_path)
    parrafo = next(p for p in doc.paragraphs if p.text.startswith("Empresa:"))
    assert parrafo.paragraph_format.space_after > Pt(0)
    item = next(p for p in doc.paragraphs if p.text.endswith("Segunda"))
    assert item.text.startswith("2.\t")
    assert item.paragraph_format.left_indent > 0
    assert item.paragraph_format.first_line_indent < 0


def test_word_negrita_aplicada(tmp_path):
    doc = _docx(tmp_path)
    parrafo = next(p for p in doc.paragraphs if p.text.startswith("Empresa:"))
    assert parrafo.runs[0].bold is True


# --- Excel ------------------------------------------------------------------

_DOC_EXCEL = {
    "estandar": "1.1.3",
    "nombre": "Presupuesto",
    "fase": "PLANEAR",
    "codigo": "FT-SST-004",
    "tipo": "Excel",
    "estructura": "presupuesto",
}


def _libro(tmp_path):
    ruta = tmp_path / "doc.xlsx"
    assert generar_excel_documento(_MARKDOWN, _DOC_EXCEL, _CONTEXTO, str(ruta)) is True
    return load_workbook(ruta)


def test_excel_todo_en_arial_12(tmp_path):
    wb = _libro(tmp_path)
    fuentes = {
        (c.font.name, c.font.sz) for ws in wb for f in ws.iter_rows() for c in f if c.value is not None
    }
    assert fuentes == {("Arial", 12)}


def test_excel_tabla_con_borde_en_cada_celda(tmp_path):
    ws = _libro(tmp_path)["Contenido"]
    fila_total = next(c.row for f in ws.iter_rows() for c in f if c.value == "Total")
    for col in (1, 2, 3):  # la fila del total trae 2 celdas; la tercera también lleva borde
        borde = ws.cell(row=fila_total, column=col).border
        assert all(lado.style == "thin" for lado in (borde.left, borde.right, borde.top, borde.bottom))


def test_excel_contenido_sin_marcas(tmp_path):
    ws = _libro(tmp_path)["Contenido"]
    valores = [str(c.value) for f in ws.iter_rows() for c in f if c.value is not None]
    assert not any("**" in v or v.strip("'") == "---" for v in valores)


def test_excel_hoja_de_trabajo_recibe_la_tabla_de_la_ia(tmp_path):
    ws = _libro(tmp_path)["Presupuesto"]
    encabezado = [c.value for c in ws[1]]
    fila = {encabezado[i]: c.value for i, c in enumerate(ws[2])}
    assert fila["Rubro"] == "Capacitación"
    assert fila["Valor total"] == "100"
    assert ws.max_row == 3  # dos filas de datos (incluido el total) bajo el encabezado
