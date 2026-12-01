"""Generador genérico de documentos SG-SST en Excel (.xlsx).

Cada documento del catálogo cuya columna L del instrumento oficial
(`docs/Diagnostico Resolucion 0312 de 2019.xls`) es "Excel" se entrega en un libro
con cuatro hojas:

- ``Portada``: identificación institucional, datos de la empresa y propósito.
- ``<Propósito>``: hoja de trabajo cuya estructura (columnas) cambia según el
  tipo de entregable: cronograma, medicion, registro, matriz, informe o
  presupuesto.
- ``Contenido``: volcado genérico del texto generado por la IA (encabezados,
  párrafos, listas y tablas) para no perder información.
- ``Control de cambios``: historial de versiones del documento.

Igual que en el diagnóstico, todo texto se neutraliza para que Excel no lo
interprete como fórmula.
"""

from __future__ import annotations

import re
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

_INICIO_FORMULA = ("=", "+", "-", "@")

_NEGRITA = Font(bold=True)
_NEGRITA_TITULO = Font(bold=True, size=14)
_NEGRITA_BLOQUE = Font(bold=True, size=11)
_CENTRO = Alignment(horizontal="center", vertical="center", wrap_text=True)
_IZQUIERDA = Alignment(horizontal="left", vertical="center", wrap_text=True)
_ARRIBA = Alignment(horizontal="left", vertical="top", wrap_text=True)
_GRIS = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
_MARCO = Border(*[Side(style="thin")])

# Encabezados de la hoja de trabajo por propósito del entregable.
_COLUMNAS = {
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


def _texto_seguro(valor) -> str:
    """Neutraliza texto que Excel leería como fórmula."""
    texto = str(valor if valor is not None else "")
    if texto.startswith(_INICIO_FORMULA):
        return f"'{texto}"
    return texto


def _fecha_de_hoy() -> str:
    return datetime.now().strftime("%d/%m/%Y")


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


def _parsear_tabla_md(filas: list[str]) -> list[list[str]]:
    tabla = []
    for f in filas:
        f_str = f.strip()
        if f_str.startswith("|"):
            f_str = f_str[1:]
        if f_str.endswith("|"):
            f_str = f_str[:-1]
        celdas = [c.strip() for c in f_str.split("|")]
        if celdas and all(c.startswith("-") and c.endswith("-") for c in celdas if c):
            continue
        tabla.append(celdas)
    return [t for t in tabla if t and any(t)]


def _parsear_tabla_html(filas: list[str]) -> list[list[str]]:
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


def _es_titulo(linea: str) -> bool:
    return linea.startswith("#")


def _titulo_limpio(linea: str) -> str:
    return linea.lstrip("#").strip()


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


def _hoja_trabajo(wb, doc_info) -> None:
    estructura = doc_info.get("estructura") or "registro"
    columnas = _COLUMNAS.get(estructura, _COLUMNAS["registro"])
    titulo = _TITULOS_PROPOSITO.get(estructura, "Registro")

    ws = wb.create_sheet(titulo)
    ws.freeze_panes = "A2"
    _ajustar_anchos(ws, len(columnas))
    for col, nombre in enumerate(columnas, start=1):
        ws.cell(row=1, column=col, value=nombre)
    _estilo_encabezado(ws, 1, len(columnas))

    # Una fila vacía con borde para indicar dónde se diligencia.
    for col in range(1, len(columnas) + 1):
        ws.cell(row=2, column=col, value="")
    _estilo_fila(ws, 2, len(columnas))


def _hoja_contenido(wb, markdown_text: str) -> None:
    ws = wb.create_sheet("Contenido")
    ws.column_dimensions["A"].width = 90
    ws.column_dimensions["B"].width = 90
    ws.column_dimensions["C"].width = 60

    fila = 1
    lines = markdown_text.splitlines()
    n = 0
    while n < len(lines):
        linea = lines[n].strip()
        if not linea:
            n += 1
            continue

        if linea.startswith("<table>") or linea.startswith("<tr>") or linea.startswith("<table"):
            filas_html = []
            while n < len(lines) and not lines[n].strip().endswith("</table>"):
                filas_html.append(lines[n])
                n += 1
            if n < len(lines):
                filas_html.append(lines[n])
                n += 1
            matriz = _parsear_tabla_html(filas_html)
            fila = _volcar_matriz(ws, fila, matriz)
            continue

        if linea.startswith("|") or linea.endswith("|"):
            filas = []
            while n < len(lines) and (lines[n].strip().startswith("|") or lines[n].strip().endswith("|")):
                filas.append(lines[n])
                n += 1
            matriz = _parsear_tabla_md(filas)
            fila = _volcar_matriz(ws, fila, matriz)
            continue

        if _es_titulo(linea):
            celda = ws.cell(row=fila, column=1, value=_texto_seguro(_titulo_limpio(linea)))
            celda.font = _NEGRITA_BLOQUE
            celda.alignment = _IZQUIERDA
        elif linea.startswith("- ") or linea.startswith("* "):
            celda = ws.cell(row=fila, column=1, value=_texto_seguro(f"• {linea[2:].strip()}"))
            celda.alignment = _IZQUIERDA
        else:
            celda = ws.cell(row=fila, column=1, value=_texto_seguro(linea))
            celda.alignment = _ARRIBA

        n += 1
        fila += 1


def _volcar_matriz(ws, fila: int, matriz: list[list[str]]) -> int:
    for i, fila_datos in enumerate(matriz):
        for j, valor in enumerate(fila_datos, start=1):
            celda = ws.cell(row=fila, column=j, value=_texto_seguro(valor))
            celda.alignment = _ARRIBA
            celda.border = _MARCO
            if i == 0:
                celda.font = _NEGRITA
                celda.fill = _GRIS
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
        _hoja_portada(wb, doc_info, contexto)
        _hoja_trabajo(wb, doc_info)
        _hoja_contenido(wb, markdown_text)
        _hoja_control_cambios(wb, doc_info, contexto)
        wb.save(ruta_xlsx)
        return True
    except Exception as e:
        print(f"Error generando Excel: {e}")
        return False
