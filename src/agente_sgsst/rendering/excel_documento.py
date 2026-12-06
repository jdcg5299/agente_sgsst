"""Generador genérico de documentos SG-SST en Excel (.xlsx).

Cada documento del catálogo cuya columna L del instrumento oficial
(`docs/Diagnostico Resolucion 0312 de 2019.xls`) es "Excel" se entrega en un libro
con cuatro hojas:

- ``Portada``: identificación institucional, datos de la empresa y propósito.
- ``<Propósito>``: hoja de trabajo cuya estructura (columnas) cambia según el
  tipo de entregable: cronograma, medicion, registro, matriz, informe o
  presupuesto.
- ``Contenido``: el texto generado por la IA (títulos, párrafos, listas y tablas),
  sin marcas de Markdown y con borde en cada celda de cada tabla.
- ``Control de cambios``: historial de versiones del documento.

Si el texto de la IA trae la tabla de la hoja de trabajo, sus filas se copian ahí.
Todo el libro va en Arial 12. Igual que en el diagnóstico, todo texto se neutraliza
para que Excel no lo interprete como fórmula.
"""

from __future__ import annotations


from openpyxl import Workbook
import math
import unicodedata

from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from agente_sgsst.rendering.excel_comun import FUENTE, TAMANO_LETRA, aplicar_fuente_libro
from agente_sgsst.rendering.excel_comun import MARCO as _MARCO
from agente_sgsst.rendering.excel_comun import fecha_de_hoy as _fecha_de_hoy
from agente_sgsst.rendering.excel_comun import texto_seguro as _texto_seguro
from agente_sgsst.rendering.texto_md import leer_bloques, texto_plano, todo_en_negrita

_NEGRITA = Font(name=FUENTE, size=TAMANO_LETRA, bold=True)
_NEGRITA_TITULO = _NEGRITA
_NEGRITA_BLOQUE = _NEGRITA
_CENTRO = Alignment(horizontal="center", vertical="center", wrap_text=True)
_IZQUIERDA = Alignment(horizontal="left", vertical="center", wrap_text=True)
_ARRIBA = Alignment(horizontal="left", vertical="top", wrap_text=True)
_GRIS = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

# Encabezados de la hoja de trabajo por propósito del entregable.
# Fuente única de columnas: la hoja de trabajo y la directriz [EXCEL] del prompt.
COLUMNAS_EXCEL = {
    "presupuesto": (
        "N°",
        "Rubro",
        "Descripción",
        "Justificación",
        "Valor unitario",
        "Cantidad",
        "Valor total",
        "Fuente",
        "Responsable",
        "Periodicidad",
        "Observaciones",
    ),
    "cronograma": (
        "N°",
        "Actividad",
        "Objetivo",
        "Meta",
        "Responsable",
        "Recursos",
        "Inicio",
        "Fin",
        "Periodicidad",
        "Ene",
        "Feb",
        "Mar",
        "Abr",
        "May",
        "Jun",
        "Jul",
        "Ago",
        "Sep",
        "Oct",
        "Nov",
        "Dic",
        "Estado",
        "Evidencia",
    ),
    "medicion": (
        "N°",
        "Indicador",
        "Definición",
        "Fórmula",
        "Unidad",
        "Meta",
        "Frecuencia",
        "Fuente",
        "Responsable",
        "Resultado",
        "% Cumplimiento",
        "Observaciones",
    ),
    "registro": (
        "N°",
        "Fecha",
        "Evento / Actividad",
        "Descripción",
        "Participantes",
        "Responsable",
        "Resultado",
        "Evidencia",
        "Observaciones",
    ),
    "matriz": (
        "N°",
        "Categoría",
        "Elemento / Requisito",
        "Descripción",
        "Aplicabilidad",
        "Evaluación",
        "Nivel / Prioridad",
        "Control / Acción",
        "Responsable",
        "Evidencia",
    ),
    "informe": (
        "Sección",
        "Contenido",
    ),
}

_TITULOS_PROPOSITO = {
    "presupuesto": "Presupuesto",
    "cronograma": "Cronograma de actividades",
    "medicion": "Medición de indicadores",
    "registro": "Registro",
    "matriz": "Matriz",
    "informe": "Informe",
}

_ANCHO_DEFECTO = 18


def _estilo_encabezado(ws, fila: int, ncols: int) -> None:
    for col in range(1, ncols + 1):
        celda = ws.cell(row=fila, column=col)
        celda.font = _NEGRITA
        celda.fill = _GRIS
        celda.alignment = _CENTRO
        celda.border = _MARCO


def _estilo_fila(ws, fila: int, ncols: int) -> None:
    for col in range(1, ncols + 1):
        ws.cell(row=fila, column=col).border = _MARCO


def _ajustar_anchos(ws, ncols: int) -> None:
    for col in range(1, ncols + 1):
        ws.column_dimensions[get_column_letter(col)].width = _ANCHO_DEFECTO


def _hoja_portada(wb, doc_info, contexto) -> None:
    ws = wb.active
    ws.title = "Portada"
    empresa = contexto.get("empresa", {})
    responsable = contexto.get("responsable_sst", {})
    capitulo = contexto.get("estado_sistema", {}).get("capitulo_aplicable", "")

    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 70

    ws.merge_cells("A1:B1")
    ws["A1"] = "SISTEMA DE GESTIÓN DE LA SEGURIDAD Y SALUD EN EL TRABAJO"
    ws["A1"].font = _NEGRITA_TITULO
    ws["A1"].alignment = _CENTRO

    filas = [
        ("Documento", doc_info["nombre"]),
        ("Código de formato", doc_info["codigo"]),
        ("Estándar Res. 0312", f"E{doc_info['estandar']}"),
        ("Fase PHVA", doc_info["fase"]),
        ("Tipo de entregable", doc_info.get("tipo", "Excel")),
        ("Propósito", _TITULOS_PROPOSITO.get(doc_info.get("estructura") or "", "Documento")),
        ("Versión", "1"),
        ("Fecha de generación", _fecha_de_hoy()),
        ("", ""),
        ("Razón social", empresa.get("razon_social", "")),
        ("NIT", empresa.get("nit", "")),
        ("Representante legal", empresa.get("representante_legal", "")),
        ("Actividad económica", empresa.get("actividad_economica", "")),
        ("Clase de riesgo ARL", empresa.get("clase_riesgo_arl", "")),
        ("Total trabajadores", empresa.get("total_trabajadores", "")),
        ("Capítulo aplicable", capitulo),
        ("Responsable SG-SST", responsable.get("nombre", "")),
        ("C.C. responsable", responsable.get("cc", "")),
        ("", ""),
        ("Elaboró", responsable.get("nombre", "")),
        ("Revisó", "Representante legal / COPASST"),
        ("Aprobó", empresa.get("representante_legal", "")),
    ]

    fila = 3
    for etiqueta, valor in filas:
        ws.cell(row=fila, column=1, value=_texto_seguro(etiqueta)).font = _NEGRITA
        ws.cell(row=fila, column=1).alignment = _IZQUIERDA
        ws.cell(row=fila, column=2, value=_texto_seguro(valor)).alignment = _IZQUIERDA
        ws.cell(row=fila, column=1).border = _MARCO
        ws.cell(row=fila, column=2).border = _MARCO
        fila += 1


def _normalizar(nombre: str) -> str:
    """`Valor unitario (COP)` y `valor unitario` cuentan como la misma columna."""
    texto = texto_plano(nombre).split("(")[0].strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c)).replace("no.", "n°")


def _tabla_de_trabajo(bloques, columnas) -> list[list[str]] | None:
    """La tabla del texto de la IA que corresponde a la hoja de trabajo, ya en su orden de columnas.

    Se elige la tabla que comparte más columnas con la hoja, siempre que comparta al menos
    dos (o todas, si la hoja tiene menos) y que la mayoría de sus propias columnas estén en la
    hoja: así no se copia una tabla de responsables o de control de cambios.
    """
    objetivo = [_normalizar(c) for c in columnas]
    minimo = min(2, len(objetivo))
    mejor, comunes_mejor = None, 0
    for bloque in bloques:
        if bloque.tipo != "tabla" or len(bloque.matriz) < 2:
            continue
        encabezado = [_normalizar(c) for c in bloque.matriz[0]]
        comunes = sum(1 for c in objetivo if c in encabezado)
        if comunes >= minimo and comunes / len(encabezado) >= 0.6 and comunes > comunes_mejor:
            mejor, comunes_mejor = bloque, comunes
    if mejor is None:
        return None
    encabezado = [_normalizar(c) for c in mejor.matriz[0]]
    posiciones = [encabezado.index(c) if c in encabezado else None for c in objetivo]
    return [[fila[i] if i is not None else "" for i in posiciones] for fila in mejor.matriz[1:]]


def _hoja_trabajo(wb, doc_info, bloques) -> None:
    estructura = doc_info.get("estructura") or "registro"
    columnas = COLUMNAS_EXCEL.get(estructura, COLUMNAS_EXCEL["registro"])
    titulo = _TITULOS_PROPOSITO.get(estructura, "Registro")

    ws = wb.create_sheet(titulo)
    ws.freeze_panes = "A2"
    for col, nombre in enumerate(columnas, start=1):
        ws.cell(row=1, column=col, value=nombre)
    _estilo_encabezado(ws, 1, len(columnas))

    # Las filas que la IA escribió en su tabla; si no trajo ninguna, una fila vacía con
    # borde para indicar dónde se diligencia.
    filas = _tabla_de_trabajo(bloques, columnas) or [[""] * len(columnas)]
    for i, fila in enumerate(filas, start=2):
        for col, valor in enumerate(fila, start=1):
            _escribir_celda(ws, i, col, valor)
        _estilo_fila(ws, i, len(columnas))

    anchos = _anchos_columnas([list(columnas)] + filas, len(columnas))
    for col, ancho in enumerate(anchos, start=1):
        ws.column_dimensions[get_column_letter(col)].width = ancho
    for i in range(1, len(filas) + 2):
        _ajustar_alto(ws, i, anchos)


def _escribir_celda(ws, fila: int, col: int, valor: str, negrita: bool = False):
    celda = ws.cell(row=fila, column=col, value=_texto_seguro(texto_plano(valor)))
    celda.alignment = _ARRIBA
    if negrita or todo_en_negrita(valor):
        celda.font = _NEGRITA
    return celda


def _anchos_columnas(filas: list[list[str]], ncols: int) -> list[float]:
    """Ancho de cada columna según su texto más largo, entre 10 y 45 caracteres."""
    anchos = []
    for j in range(ncols):
        largo = max((len(texto_plano(f[j])) for f in filas if j < len(f)), default=0)
        anchos.append(float(min(max(largo + 2, 10), 45)))
    return anchos


def _ajustar_alto(ws, fila: int, anchos: list[float], combinada: float | None = None) -> None:
    """Alto de la fila para que se lea todo el texto ajustado (Excel no lo calcula al abrir)."""
    lineas = 1
    for col in range(1, len(anchos) + 1):
        valor = ws.cell(row=fila, column=col).value
        if not valor:
            continue
        ancho = combinada if combinada else anchos[col - 1]
        # Arial 12 ocupa algo más que el carácter de referencia del ancho de columna.
        por_linea = max(ancho / 1.2, 1)
        total = sum(max(math.ceil(len(t) / por_linea), 1) for t in str(valor).split("\n"))
        lineas = max(lineas, total)
    ws.row_dimensions[fila].height = 16 * lineas + 2


def _hoja_contenido(wb, bloques) -> None:
    """El texto de la IA tal como se lee: títulos, párrafos y listas a todo el ancho y
    cada tabla con borde en todas sus celdas."""
    ws = wb.create_sheet("Contenido")
    tablas = [b.matriz for b in bloques if b.tipo == "tabla"]
    ncols = max((len(m[0]) for m in tablas), default=1)
    anchos = [10.0] * ncols
    for matriz in tablas:
        for j, ancho in enumerate(_anchos_columnas(matriz, len(matriz[0]))):
            anchos[j] = max(anchos[j], ancho)
    if sum(anchos) < 100:  # el texto corrido necesita al menos ~100 caracteres de ancho
        anchos[0] += 100 - sum(anchos)
    for j, ancho in enumerate(anchos, start=1):
        ws.column_dimensions[get_column_letter(j)].width = ancho

    fila = 1
    anterior = None
    for bloque in bloques:
        if bloque.tipo == "tabla":
            if anterior is not None:
                fila += 1  # una fila libre antes de cada tabla
            fila = _volcar_matriz(ws, fila, bloque.matriz, anchos)
            fila += 1  # y otra después
            anterior = "tabla"
            continue

        if bloque.tipo == "titulo" and anterior not in (None, "tabla"):
            fila += 1
        texto = bloque.texto
        if bloque.marcador:
            texto = f"{'    ' * bloque.nivel}{bloque.marcador} {texto}"
        celda = _escribir_celda(ws, fila, 1, texto, negrita=bloque.tipo == "titulo")
        celda.alignment = _IZQUIERDA if bloque.tipo == "titulo" else _ARRIBA
        if ncols > 1:
            ws.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=ncols)
        _ajustar_alto(ws, fila, anchos, combinada=sum(anchos))
        fila += 1
        anterior = bloque.tipo


def _volcar_matriz(ws, fila: int, matriz: list[list[str]], anchos: list[float] | None = None) -> int:
    """Escribe la tabla con borde en cada celda (también en las vacías) y encabezado sombreado."""
    ncols = max(len(f) for f in matriz)
    for i, fila_datos in enumerate(matriz):
        for j in range(1, ncols + 1):
            valor = fila_datos[j - 1] if j - 1 < len(fila_datos) else ""
            celda = _escribir_celda(ws, fila, j, valor, negrita=(i == 0))
            celda.border = _MARCO
            if i == 0:
                celda.fill = _GRIS
                celda.alignment = _CENTRO
        if anchos:
            _ajustar_alto(ws, fila, anchos[:ncols])
        fila += 1
    return fila


def _hoja_control_cambios(wb, doc_info, contexto) -> None:
    ws = wb.create_sheet("Control de cambios")
    columnas = ("Versión", "Fecha", "Descripción", "Elaboró", "Revisó", "Aprobó")
    _ajustar_anchos(ws, len(columnas))
    for col, nombre in enumerate(columnas, start=1):
        ws.cell(row=1, column=col, value=nombre)
    _estilo_encabezado(ws, 1, len(columnas))

    empresa = contexto.get("empresa", {})
    responsable = contexto.get("responsable_sst", {})
    valores = (
        "1",
        _fecha_de_hoy(),
        f"Creación del documento {doc_info['codigo']} - {doc_info['nombre']}",
        responsable.get("nombre", ""),
        "Representante legal / COPASST",
        empresa.get("representante_legal", ""),
    )
    for col, valor in enumerate(valores, start=1):
        ws.cell(row=2, column=col, value=_texto_seguro(valor)).alignment = _ARRIBA
    _estilo_fila(ws, 2, len(columnas))


def generar_excel_documento(markdown_text, doc_info, contexto, ruta_xlsx) -> bool:
    """Escribe el documento en Excel según su propósito. Devuelve True si tuvo éxito."""
    try:
        wb = Workbook()
        bloques = leer_bloques(markdown_text)
        _hoja_portada(wb, doc_info, contexto)
        _hoja_trabajo(wb, doc_info, bloques)
        _hoja_contenido(wb, bloques)
        _hoja_control_cambios(wb, doc_info, contexto)
        aplicar_fuente_libro(wb)
        wb.save(ruta_xlsx)
        return True
    except Exception as e:
        print(f"Error generando Excel: {e}")
        return False
