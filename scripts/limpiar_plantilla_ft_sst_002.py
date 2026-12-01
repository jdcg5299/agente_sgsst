"""Deja `docs/plantilla_ft_sst_002.docx` como referencia de diseño sin datos de terceros (hallazgo 5.19).

Uso:  uv run python scripts/limpiar_plantilla_ft_sst_002.py

- Quita imágenes (logo de cliente en la cabecera, marca de agua en las cabeceras par/primera,
  firma escaneada huérfana) y los metadatos de autor.
- Reemplaza los valores de cabecera y pie por marcas ``{{campo}}`` que el generador llena.
- Conserva intactos márgenes, tamaño de página, tablas, fuentes y estilos; al final lo verifica.

Es idempotente: correrlo sobre una plantilla ya limpia no cambia nada.
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml.ns import qn

PLANTILLA = Path(__file__).resolve().parent.parent / "docs" / "plantilla_ft_sst_002.docx"


def _quitar_imagenes(parte) -> None:
    """Elimina dibujos/VML de una parte (cabecera, pie, cuerpo) y sus relaciones de imagen."""
    elemento = parte._element
    for tag in ("w:drawing", "w:pict"):
        for nodo in list(elemento.iter(qn(tag))):
            nodo.getparent().remove(nodo)
    for rid, rel in list(parte.part.rels.items()):
        if rel.reltype == RT.IMAGE:
            del parte.part.rels[rid]


def _poner_texto(celda, texto: str) -> None:
    """Escribe `texto` en el primer run de la celda y vacía los demás (conserva el formato)."""
    runs = [r for p in celda.paragraphs for r in p.runs]
    if not runs:
        celda.paragraphs[0].add_run(texto)
        return
    runs[0].text = texto
    for r in runs[1:]:
        r.text = ""


def _metricas(doc) -> list:
    """Márgenes, página y formato de los rótulos, para comprobar que el diseño no cambió."""
    s = doc.sections[0]
    datos = [
        s.page_width,
        s.page_height,
        s.left_margin,
        s.right_margin,
        s.top_margin,
        s.bottom_margin,
        s.header_distance,
        s.footer_distance,
    ]
    for tabla in (s.header.tables[0], s.footer.tables[0]):
        datos.append([c.width for c in tabla.columns])
        datos.append(
            [
                (r.font.name, r.font.size, r.bold)
                for c in tabla.rows[0].cells
                for p in c.paragraphs
                for r in p.runs
            ][:6]
        )
    return datos


def limpiar(ruta: Path = PLANTILLA) -> None:
    doc = Document(str(ruta))
    antes = _metricas(doc)
    seccion = doc.sections[0]

    _quitar_imagenes(seccion.header)
    _quitar_imagenes(seccion.even_page_header)
    _quitar_imagenes(seccion.first_page_header)
    for rid, rel in list(doc.part.rels.items()):  # firma escaneada referenciada solo desde el cuerpo
        if rel.reltype == RT.IMAGE:
            del doc.part.rels[rid]

    cab = seccion.header.tables[0]
    _poner_texto(cab.rows[1].cells[3], "{{codigo}}")
    _poner_texto(cab.rows[2].cells[1], "Estándar {{estandar}}")
    _poner_texto(cab.rows[3].cells[0], "{{nombre_documento}}")
    _poner_texto(cab.rows[3].cells[3], "{{fecha}}")
    _poner_texto(cab.rows[4].cells[3], "{{version}}")

    pie = seccion.footer.tables[0]
    codigo = pie.rows[0].cells[3].paragraphs[0].runs
    codigo[0].text = "Código:"
    _vaciar(codigo[1:])
    if len(codigo) > 1:
        codigo[1].text = " {{codigo}}"
    else:
        pie.rows[0].cells[3].paragraphs[0].add_run(" {{codigo}}")
    _poner_texto(pie.rows[1].cells[0], "{{elaboro}}")
    _poner_texto(pie.rows[1].cells[1], "{{reviso}}")
    _poner_texto(pie.rows[1].cells[2], "{{aprobo}}")
    fecha_mod = pie.rows[2].cells[3].paragraphs
    fecha_mod[0].runs[0].text = "Fecha de modificación: "
    _vaciar(fecha_mod[0].runs[1:])
    _poner_texto_parrafo(fecha_mod[1] if len(fecha_mod) > 1 else fecha_mod[0], "{{fecha_modificacion}}")

    props = doc.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = ""
    props.comments = ""

    doc.save(str(ruta))
    despues = _metricas(Document(str(ruta)))
    if antes != despues:
        sys.exit(f"ERROR: el diseño cambió.\nantes:   {antes}\ndespués: {despues}")
    print(f"Plantilla limpia: {ruta}")


def _vaciar(runs) -> None:
    for r in runs:
        r.text = ""


def _poner_texto_parrafo(parrafo, texto: str) -> None:
    if parrafo.runs:
        parrafo.runs[0].text = texto
        _vaciar(parrafo.runs[1:])
    else:
        parrafo.add_run(texto)


if __name__ == "__main__":
    limpiar()
