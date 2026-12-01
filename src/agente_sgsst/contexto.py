"""Persistencia del contexto de la empresa, compartida por la web y el CLI.

- Hallazgo 5.20 / CE-11: el riesgo ARL se guarda siempre en romano (I–V). Al leer se acepta
  también el entero 1–5 que guardaban versiones anteriores de la web.
- Hallazgo 5.21 / CE-12: el capítulo se calcula desde los datos; nunca hay uno por defecto.
"""

from __future__ import annotations

import copy
import json

from agente_sgsst import rutas
from agente_sgsst.domain.clasificacion import clasificar_empresa, normalizar_riesgo_arl

_CONTEXTO_VACIO = {
    "empresa": {
        "logo": "",
        "razon_social": "",
        "nit": "",
        "direccion": "",
        "representante_legal": "",
        "actividad_economica": "",
        "clase_riesgo_arl": "",
        "total_trabajadores": 0,
    },
    "responsable_sst": {"nombre": "", "cc": "", "formacion": "", "licencia": ""},
    "estado_sistema": {"capitulo_aplicable": "", "documentos_generados": []},
}


def _riesgo_canonico(valor):
    """Romano si el valor es válido; vacío si aún no se diligencia; ValueError si es inválido."""
    if valor in ("", None):
        return ""
    return normalizar_riesgo_arl(valor).value


def cargar_contexto() -> dict:
    """Lee el contexto; si no existe, lo crea desde la plantilla (o vacío)."""
    ruta = rutas.ruta_contexto()
    if not ruta.exists():
        plantilla = rutas.ruta_plantilla_contexto()
        if plantilla.exists():
            datos = json.loads(plantilla.read_text(encoding="utf-8"))
        else:
            datos = copy.deepcopy(_CONTEXTO_VACIO)
        guardar_contexto(datos)

    contexto = json.loads(ruta.read_text(encoding="utf-8"))
    empresa = contexto.setdefault("empresa", {})
    try:
        empresa["clase_riesgo_arl"] = _riesgo_canonico(empresa.get("clase_riesgo_arl"))
    except ValueError:
        # Un valor inválido no impide abrir la configuración para corregirlo;
        # `capitulo_de` y `guardar_contexto` lo rechazan con mensaje.
        pass
    estado = contexto.setdefault("estado_sistema", {})
    estado.setdefault("capitulo_aplicable", "")
    estado.setdefault("documentos_generados", [])
    return contexto


def guardar_contexto(contexto: dict) -> None:
    """Guarda el contexto con el riesgo ARL en romano. Lanza ValueError si el riesgo es inválido."""
    empresa = contexto.setdefault("empresa", {})
    empresa["clase_riesgo_arl"] = _riesgo_canonico(empresa.get("clase_riesgo_arl"))
    ruta = rutas.ruta_contexto()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(contexto, indent=2, ensure_ascii=False), encoding="utf-8")


def capitulo_de(contexto: dict) -> str:
    """Capítulo de la Res. 0312 según trabajadores y riesgo ARL. Sin datos válidos: ValueError."""
    empresa = contexto.get("empresa", {})
    try:
        return clasificar_empresa(empresa.get("total_trabajadores"), empresa.get("clase_riesgo_arl"))
    except (ValueError, TypeError) as e:
        raise ValueError(
            "Configure el número de trabajadores y la clase de riesgo ARL de la empresa "
            f"(sección 1) antes de continuar. Detalle: {e}"
        ) from e
