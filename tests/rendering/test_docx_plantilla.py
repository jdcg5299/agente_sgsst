import os
import tempfile
import zipfile
from docx import Document
from agente_sgsst.rendering.docx_plantilla import (
    generar_docx_desde_markdown,
)


def test_generar_docx_ft_sst_002():
    with tempfile.TemporaryDirectory() as tmpdir:
        md_path = os.path.join(tmpdir, "test.md")
        docx_path = os.path.join(tmpdir, "test.docx")

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(
                "# Título de Prueba\n\nEste es un párrafo de prueba.\n\n"
                "| Col 1 | Col 2 |\n|---|---|\n| Val 1 | Val 2 |\n"
            )

        doc_info = {
            "codigo": "FT-SST-001",
            "estandar": "1.1.1",
            "nombre": "Prueba Doc",
        }
        contexto = {
            "empresa": {
                "razon_social": "Empresa Test SAS",
                "nit": "900123456-1",
                "representante_legal": "Juan Perez",
            },
            "responsable_sst": {
                "nombre": "Maria Gomez",
                "cc": "12345678",
            },
        }

        success = generar_docx_desde_markdown(
            open(md_path, encoding="utf-8").read(), docx_path, doc_info, contexto
        )
        assert success is True
        assert os.path.exists(docx_path)
        assert os.path.getsize(docx_path) > 0


def test_parsear_tabla_html():
    from agente_sgsst.rendering.tablas import parsear_tabla_html as _parsear_tabla_html

    filas = [
        "<table>",
        "  <tr><th>N°</th><th>Numeral</th></tr>",
        "  <tr><td>1</td><td>1.1.1</td></tr>",
        "</table>",
    ]
    matriz = _parsear_tabla_html(filas)
    assert matriz == [
        ["N\u00b0", "Numeral"],
        ["1", "1.1.1"],
    ]


def test_generar_docx_con_tabla_html():
    with tempfile.TemporaryDirectory() as tmpdir:
        md_path = os.path.join(tmpdir, "test_html.md")
        docx_path = os.path.join(tmpdir, "test_html.docx")

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(
                "<table>\n<tr><th>Numeral</th><th>Valor</th></tr>\n<tr><td>2.3.1</td><td>0.10</td></tr>\n</table>\n"
            )

        doc_info = {"codigo": "FT-SST-001", "estandar": "E2.3.1", "nombre": "Diagnostico"}
        contexto = {
            "empresa": {
                "razon_social": "Empresa Test SAS",
                "nit": "900123456-1",
                "representante_legal": "Juan Perez",
            },
            "responsable_sst": {"nombre": "Maria Gomez", "cc": "12345678"},
        }

        success = generar_docx_desde_markdown(
            open(md_path, encoding="utf-8").read(), docx_path, doc_info, contexto
        )
        assert success is True

        doc = Document(docx_path)
        assert len(doc.tables) == 1
        assert doc.tables[0].rows[0].cells[0].text == "Numeral"
        assert doc.tables[0].rows[1].cells[1].text == "0.10"


def _generar(tmpdir, contexto, doc_info=None):
    docx_path = os.path.join(tmpdir, "salida.docx")
    info = doc_info or {"codigo": "FT-SST-013", "estandar": "2.1.1", "nombre": "Política de SST"}
    assert generar_docx_desde_markdown("Texto de prueba.", docx_path, info, contexto) is True
    return Document(docx_path)


def _texto_partes(doc):
    s = doc.sections[0]
    partes = []
    for parte in (s.header, s.footer):
        for tabla in parte.tables:
            for fila in tabla.rows:
                partes.extend(c.text for c in fila.cells)
    return "\n".join(partes)


def test_generado_llena_marcas_con_datos_de_la_empresa():
    contexto = {
        "empresa": {"razon_social": "Empresa Test SAS", "representante_legal": "Juan Perez"},
        "responsable_sst": {"nombre": "Maria Gomez", "cc": "12345678"},
    }
    with tempfile.TemporaryDirectory() as tmpdir:
        texto = _texto_partes(_generar(tmpdir, contexto))
    assert "{{" not in texto
    assert "FT-SST-013" in texto
    assert "Estándar E2.1.1" in texto
    assert "POLÍTICA DE SST" in texto
    assert "Maria Gomez" in texto
    assert "Juan Perez" in texto


def test_generado_deja_en_blanco_los_campos_sin_dato():
    """CE-7: sin dato, el campo queda vacío para diligenciarlo a mano (no un texto inventado)."""
    contexto = {"empresa": {"razon_social": "Empresa Test SAS"}, "responsable_sst": {}}
    with tempfile.TemporaryDirectory() as tmpdir:
        doc = _generar(tmpdir, contexto)
    pie = doc.sections[0].footer.tables[0]
    assert pie.rows[1].cells[0].text.strip() == ""
    assert pie.rows[1].cells[1].text.strip() == ""
    assert pie.rows[1].cells[2].text.strip() == ""
    assert "{{" not in _texto_partes(doc)


def test_generado_sin_logo_no_trae_imagenes():
    contexto = {"empresa": {"razon_social": "Empresa Test SAS"}, "responsable_sst": {}}
    with tempfile.TemporaryDirectory() as tmpdir:
        _generar(tmpdir, contexto)
        with zipfile.ZipFile(os.path.join(tmpdir, "salida.docx")) as z:
            assert [n for n in z.namelist() if n.startswith("word/media/")] == []
