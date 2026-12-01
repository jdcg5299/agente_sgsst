"""Hallazgo 5.19 / CE-7: la plantilla de diseño FT-SST-002 no puede traer datos de terceros.

La plantilla es solo referencia de diseño (cabecera, márgenes, fuente). Sus campos
variables están en blanco y marcados como ``{{campo}}``; el generador los llena con
los datos diligenciados de la empresa o los deja en blanco.
"""

from __future__ import annotations

import re
import zipfile

from docx import Document

from agente_sgsst.rendering.docx_plantilla import MARCAS_PLANTILLA, ruta_plantilla

# Textos fijos (rótulos) permitidos en la cabecera y el pie, además de las marcas.
_ROTULOS = {
    "Sistema de Gestión de la Seguridad y Salud en el Trabajo",
    "FORMATO N°:",
    "Fecha:",
    "Versión:",
    "Página 1 de 1",
    "Elaboró:",
    "Revisó:",
    "Aprobó:",
}


def _celdas(tabla):
    vistas = []
    for fila in tabla.rows:
        for celda in fila.cells:
            if not any(celda._tc is v._tc for v in vistas):
                vistas.append(celda)
    return vistas


def _textos_cabecera_y_pie(doc):
    textos = []
    for seccion in doc.sections:
        for parte in (seccion.header, seccion.footer, seccion.even_page_header, seccion.first_page_header):
            for tabla in parte.tables:
                for celda in _celdas(tabla):
                    textos.append(celda.text)
            textos.extend(p.text for p in parte.paragraphs)
    return [t.strip() for t in textos if t.strip()]


def test_plantilla_no_contiene_imagenes():
    """Logos de clientes, marcas de agua y firmas escaneadas no pertenecen a la plantilla."""
    with zipfile.ZipFile(ruta_plantilla()) as z:
        medios = [n for n in z.namelist() if n.startswith("word/media/")]
    assert medios == []


def test_plantilla_sin_metadatos_de_autor():
    props = Document(ruta_plantilla()).core_properties
    assert props.author == ""
    assert props.last_modified_by == ""


def test_cabecera_y_pie_solo_tienen_rotulos_y_marcas():
    doc = Document(ruta_plantilla())
    for texto in _textos_cabecera_y_pie(doc):
        sin_marcas = re.sub(r"\{\{\w+\}\}", "", texto).strip()
        sin_rotulos = sin_marcas
        for rotulo in sorted(_ROTULOS, key=len, reverse=True):
            sin_rotulos = sin_rotulos.replace(rotulo, "")
        assert (
            sin_rotulos.replace("Código:", "")
            .replace("Fecha de modificación:", "")
            .replace("Estándar", "")
            .strip()
            == ""
        ), f"Texto no permitido en la plantilla: {texto!r}"


def test_plantilla_declara_todas_las_marcas():
    doc = Document(ruta_plantilla())
    encontradas = set(re.findall(r"\{\{(\w+)\}\}", "\n".join(_textos_cabecera_y_pie(doc))))
    assert encontradas == set(MARCAS_PLANTILLA)
