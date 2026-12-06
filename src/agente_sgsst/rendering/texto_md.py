"""Lectura del Markdown que devuelve la IA, compartida por Word y Excel.

La IA escribe en Markdown: títulos (`#`), negritas (`**`), cursivas (`*`, `_`),
separadores (`---`), viñetas, listas numeradas y tablas. Antes el texto pasaba
casi literal a los documentos y quedaban `**` y `---` a la vista. Este módulo lo
convierte en bloques (título, párrafo, viñeta, numeral, tabla) con el texto
partido en tramos de formato, para que cada formato los dibuje a su manera.

También corrige la numeración: cuando una lista numerada no es correlativa
(la IA a veces escribe `1.` en todos los ítems), se renumera en orden.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from agente_sgsst.rendering.tablas import leer_bloque

_TITULO = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_SEPARADOR = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
_VINETA = re.compile(r"^(\s*)[-*+•●▪◦]\s+(.*)$")
_NUMERADO = re.compile(r"^(\s*)(\d{1,3})([.)])\s+(.*)$")
# Numeración por niveles escrita en el texto: `1.1.`, `6.2`, `2.3.1.`
_MULTINIVEL = re.compile(r"^(\s*)(\d{1,3}(?:\.\d{1,3})+)\.?\s+(.*)$")

# Marcas de formato en línea. El orden importa: primero la triple, luego la doble.
_EN_LINEA = re.compile(
    r"\*\*\*(?P<ambas>.+?)\*\*\*"
    r"|\*\*(?P<negrita>.+?)\*\*"
    r"|__(?P<negrita2>.+?)__"
    r"|(?<![\w*])\*(?P<cursiva>[^\s*](?:.*?[^\s*])?)\*(?![\w*])"
    r"|(?<![\w_])_(?P<cursiva2>[^\s_](?:.*?[^\s_])?)_(?![\w_])"
    r"|`(?P<codigo>[^`]+)`"
    r"|\[(?P<enlace>[^\]]+)\]\([^)]*\)"
)

_MAX_NIVEL = 3


@dataclass(frozen=True)
class Tramo:
    """Trozo de texto con un único formato."""

    texto: str
    negrita: bool = False
    cursiva: bool = False


@dataclass
class Bloque:
    """Unidad del documento.

    tipo: ``titulo`` | ``parrafo`` | ``vineta`` | ``numerado`` | ``multinivel`` | ``tabla``.
    ``marcador`` es lo que va antes del texto en las listas (``•``, ``3.``, ``1.2.``).
    """

    tipo: str
    texto: str = ""
    nivel: int = 0
    marcador: str = ""
    numero: int = 0
    separador: str = "."
    matriz: list[list[str]] = field(default_factory=list)

    @property
    def tramos(self) -> list[Tramo]:
        return tramos_en_linea(self.texto)


def tramos_en_linea(texto: str, negrita: bool = False, cursiva: bool = False) -> list[Tramo]:
    """Parte `texto` según sus marcas `**`, `*`, `_`, `` ` `` y enlaces, sin dejarlas a la vista."""
    tramos: list[Tramo] = []
    pos = 0
    for m in _EN_LINEA.finditer(texto):
        if m.start() > pos:
            tramos.append(Tramo(texto[pos : m.start()], negrita, cursiva))
        grupo = m.lastgroup
        contenido = m.group(grupo)
        if grupo == "ambas":
            tramos += tramos_en_linea(contenido, True, True)
        elif grupo in ("negrita", "negrita2"):
            tramos += tramos_en_linea(contenido, True, cursiva)
        elif grupo in ("cursiva", "cursiva2"):
            tramos += tramos_en_linea(contenido, negrita, True)
        else:  # código o enlace: solo el texto
            tramos.append(Tramo(contenido, negrita, cursiva))
        pos = m.end()
    if pos < len(texto):
        tramos.append(Tramo(texto[pos:], negrita, cursiva))
    # Una marca `**` sin pareja (la IA a veces abre una negrita y no la cierra) se descarta.
    tramos = [Tramo(t.texto.replace("**", ""), t.negrita, t.cursiva) for t in tramos]
    return [t for t in tramos if t.texto]


def texto_plano(texto: str) -> str:
    """El texto sin marcas de formato."""
    return "".join(t.texto for t in tramos_en_linea(texto))


def todo_en_negrita(texto: str) -> bool:
    tramos = [t for t in tramos_en_linea(texto) if t.texto.strip()]
    return bool(tramos) and all(t.negrita for t in tramos)


def _nivel(sangria: str) -> int:
    espacios = len(sangria.replace("\t", "    "))
    return min(espacios // 2, _MAX_NIVEL)


def leer_bloques(markdown: str) -> list[Bloque]:
    """Convierte el Markdown en bloques; omite líneas vacías y separadores `---`."""
    lineas = markdown.splitlines()
    bloques: list[Bloque] = []
    n = 0
    while n < len(lineas):
        cruda = lineas[n].rstrip()
        linea = cruda.strip()
        if not linea or _SEPARADOR.match(linea):
            n += 1
            continue

        matriz, siguiente = leer_bloque(lineas, n)
        if matriz is not None:
            if matriz:
                bloques.append(Bloque("tabla", matriz=_rellenar(matriz)))
            n = siguiente
            continue

        if m := _TITULO.match(linea):
            bloques.append(Bloque("titulo", m.group(2), nivel=len(m.group(1))))
        elif m := _MULTINIVEL.match(cruda):
            marcador = m.group(2) + "."
            bloques.append(Bloque("multinivel", m.group(3), nivel=marcador.count(".") - 1, marcador=marcador))
        elif m := _NUMERADO.match(cruda):
            bloques.append(
                Bloque(
                    "numerado",
                    m.group(4),
                    nivel=_nivel(m.group(1)),
                    numero=int(m.group(2)),
                    separador=m.group(3),
                )
            )
        elif m := _VINETA.match(cruda):
            bloques.append(Bloque("vineta", m.group(2), nivel=_nivel(m.group(1))))
        else:
            bloques.append(Bloque("parrafo", linea))
        n += 1

    _renumerar(bloques)
    for b in bloques:
        if b.tipo == "numerado":
            b.marcador = f"{b.numero}{b.separador}"
        elif b.tipo == "vineta":
            b.marcador = ("•", "◦", "▪", "▪")[b.nivel]
    return bloques


def _rellenar(matriz: list[list[str]]) -> list[list[str]]:
    """Todas las filas con el mismo número de columnas (para que cada celda lleve su borde)."""
    ncols = max(len(f) for f in matriz)
    return [f + [""] * (ncols - len(f)) for f in matriz]


def _renumerar(bloques: list[Bloque]) -> None:
    """Hace correlativa cada lista numerada que no lo sea.

    Una lista es una serie de ítems `N.` del mismo nivel; solo la interrumpen un
    título, un párrafo, una tabla o un ítem de nivel menor. Si la IA numeró bien
    (1, 2, 3 o una lista que sigue en 4, 5) no se toca.
    """
    abiertas: dict[int, list[Bloque]] = {}

    def cerrar(desde_nivel: int) -> None:
        for nivel in [k for k in abiertas if k >= desde_nivel]:
            serie = abiertas.pop(nivel)
            inicio = serie[0].numero
            if any(b.numero != inicio + i for i, b in enumerate(serie)):
                for i, b in enumerate(serie):
                    b.numero = inicio + i

    for b in bloques:
        if b.tipo == "numerado":
            cerrar(b.nivel + 1)
            abiertas.setdefault(b.nivel, []).append(b)
        elif b.tipo == "vineta":
            cerrar(b.nivel + 1)
            # Una viñeta del mismo nivel corta la serie numerada de ese nivel.
            if b.nivel in abiertas:
                cerrar(b.nivel)
        else:
            cerrar(0)
    cerrar(0)
