"""Lectura de tablas Markdown y HTML del texto generado, compartida por Word y Excel."""

from __future__ import annotations

import re

_SEPARADOR = re.compile(r"^:?-+:?$")
_FILA_HTML = re.compile(r"<tr\b", re.IGNORECASE)
_CELDA_HTML = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.IGNORECASE | re.DOTALL)
_ETIQUETA = re.compile(r"<[^>]+>")
# `<br>` dentro de una celda es un salto de línea, no texto.
_SALTO = re.compile(r"<br\s*/?>", re.IGNORECASE)


def _celda(texto: str) -> str:
    return _SALTO.sub("\n", texto).strip()


def es_fila_md(linea: str) -> bool:
    linea = linea.strip()
    return linea.startswith("|") or linea.endswith("|")


def es_inicio_html(linea: str) -> bool:
    linea = linea.strip().lower()
    return linea.startswith("<table") or linea.startswith("<tr")


def parsear_tabla_md(filas: list[str]) -> list[list[str]]:
    """Filas `| a | b |` a matriz; omite la fila separadora (`|---|:---:|`) y las vacías."""
    tabla = []
    for fila in filas:
        texto = fila.strip()
        if texto.startswith("|"):
            texto = texto[1:]
        if texto.endswith("|"):
            texto = texto[:-1]
        celdas = [_celda(c) for c in texto.split("|")]
        if any(celdas) and all(_SEPARADOR.match(c) for c in celdas if c):
            continue
        if any(celdas):
            tabla.append(celdas)
    return tabla


def parsear_tabla_html(filas: list[str]) -> list[list[str]]:
    """Filas `<tr>` (con o sin atributos) a matriz de texto plano."""
    tabla = []
    for fila in filas:
        if not _FILA_HTML.search(fila):
            continue
        celdas = [_ETIQUETA.sub("", _celda(c)).strip() for c in _CELDA_HTML.findall(fila)]
        if celdas:
            tabla.append(celdas)
    return tabla


def leer_bloque(lineas: list[str], n: int) -> tuple[list[list[str]] | None, int]:
    """Si en `n` empieza una tabla, la devuelve con el índice siguiente; si no, (None, n)."""
    if es_inicio_html(lineas[n]):
        filas = []
        while n < len(lineas) and not lineas[n].strip().lower().endswith("</table>"):
            filas.append(lineas[n])
            n += 1
        if n < len(lineas):
            filas.append(lineas[n])
            n += 1
        return parsear_tabla_html(filas), n
    if es_fila_md(lineas[n]):
        filas = []
        while n < len(lineas) and es_fila_md(lineas[n]):
            filas.append(lineas[n])
            n += 1
        return parsear_tabla_md(filas), n
    return None, n
