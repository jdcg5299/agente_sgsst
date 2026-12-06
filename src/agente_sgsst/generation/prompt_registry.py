"""
Registro de prompts — hallazgo 5.5 de CONSTITUTION.md (Sección 5).

Antes: `generador.py` tenía el prompt del LLM hardcodeado inline en la función
`generar_documento_individual()`, sin forma de auditar ni versionar qué prompt
generó qué documento (violación del Principio VI/II: "todo prompt en producción
debe existir primero en `master_prompts.md`").

Ahora: este módulo es la ÚNICA forma de obtener un prompt en producción. Carga
`docs/master_prompts.md` una sola vez, resuelve el prompt específico del
documento (por su clave del catálogo: el numeral, ej. "1.1.1", o "INF-01") o cae al prompt GENERICO si el
documento aún no tiene prompt propio. Los placeholders se reemplazan con los
datos reales de la empresa (Principio III: el orquestador inyecta contexto, no
la capa de generación).

Regla estricta: si `master_prompts.md` falta, no se genera ningun documento —
fallar ruidosamente es preferible a inventar un prompt (Principio XI).
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

# src/agente_sgsst/generation/prompt_registry.py -> raíz del proyecto (parents[3]).
_PROYECTO_RAIZ = Path(__file__).resolve().parents[3]


def _resolver_master_prompts() -> Path:
    """Localiza `docs/master_prompts.md` de forma robusta a la ubicación del paquete.

    Se busca, en orden: (1) `docs/` en el directorio de trabajo y (2) `docs/` en la raíz
    del proyecto (instalación editable y Docker), para que la app arranque desde
    cualquier carpeta. Se resuelve al crear el registro, no al importar el módulo.
    """
    candidatos = [
        Path.cwd() / "docs" / "master_prompts.md",
        _PROYECTO_RAIZ / "docs" / "master_prompts.md",
    ]
    for ruta in candidatos:
        if ruta.exists():
            return ruta
    raise FileNotFoundError(
        "No se localizó docs/master_prompts.md. Todo prompt de producción debe vivir "
        "en master_prompts.md (Principio VI/II de CONSTITUTION.md); sin el archivo "
        "maestro el agente NO está autorizado a generar documentos."
    )


_PROMPT_GENERICO_KEY = "GENERICO"

# Placeholders soportados (formato [PLACEHOLDER] y {PLACEHOLDER}).
PLACEHOLDERS = (
    "RAZON_SOCIAL",
    "NIT",
    "CAPITULO",
    "RIESGO",
    "TRABAJADORES",
    "REPRESENTANTE_LEGAL",
    "ACTIVIDAD_ECONOMICA",
    "NOMBRE_DOCUMENTO",
    "ESTANDAR",
    "PROPOSITO",
    "COLUMNAS",
    "NIVEL",
    "BRECHAS",
    "DIRECCION",
    "RESPONSABLE_SST",
    "CC_RESPONSABLE",
    "FECHA",
)

# Dato que falta en el bloque [DATOS]: la IA deja una línea para diligenciar en vez de inventarlo.
SIN_DATO = "no registrado"
_DATOS_VERIFICADOS = (
    "RAZON_SOCIAL",
    "NIT",
    "RIESGO",
    "TRABAJADORES",
    "REPRESENTANTE_LEGAL",
    "ACTIVIDAD_ECONOMICA",
    "DIRECCION",
    "RESPONSABLE_SST",
    "CC_RESPONSABLE",
)


def _parsear_master_prompts(ruta: Path) -> dict[str, dict[str, str]]:
    """Parsea `master_prompts.md` en bloques `## [ID] Título`.

    Devuelve: { "1.1.1": {"nombre": ..., "estandar": ..., "prompt": ...}, ...,
    "GENERICO": {"prompt": ...} }.
    """
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró {ruta}. Todo prompt de producción debe vivir en "
            "master_prompts.md (Principio VI/II de CONSTITUTION.md); sin el archivo "
            "maestro el agente NO está autorizado a generar documentos."
        )

    texto = ruta.read_text(encoding="utf-8")
    bloques = re.split(r"^##\s+\[([A-Z0-9.-]+)\]\s*(.*)$", texto, flags=re.MULTILINE)
    # bloques: [pre, id1, titulo1, cuerpo1, id2, titulo2, cuerpo2, ...]
    registros: dict[str, dict[str, str]] = {}
    for i in range(1, len(bloques) - 2, 3):
        doc_id = bloques[i].strip()
        titulo = bloques[i + 1].strip()
        cuerpo = bloques[i + 2].strip()

        estandar_match = re.search(r"\*\*Estándar Res\.\s*0312:\*\*\s*(\S+)", cuerpo)
        prompt_match = re.search(r"\*\*Prompt:\*\*\s*(.*)$", cuerpo, flags=re.DOTALL)

        estandar = estandar_match.group(1) if estandar_match else ""
        prompt = ""
        if prompt_match:
            prompt = re.sub(r"^\s*>\s?", "", prompt_match.group(1), flags=re.MULTILINE)
        prompt = prompt.strip()

        registros[doc_id] = {"nombre": titulo, "estandar": estandar, "prompt": prompt}

    return registros


class PromptRegistry:
    """Repositorio de prompts con carga única de master_prompts.md."""

    def __init__(self, ruta_master: Path | None = None):
        self._ruta = ruta_master or _resolver_master_prompts()
        self._registros = _parsear_master_prompts(self._ruta)
        if _PROMPT_GENERICO_KEY not in self._registros:
            raise ValueError(
                f"{self._ruta} no define el bloque [{_PROMPT_GENERICO_KEY}]. "
                "El prompt por defecto es obligatorio para los documentos del catálogo "
                "que aún no tienen un prompt propio."
            )

    def ids_disponibles(self) -> list[str]:
        return [k for k in self._registros if k != _PROMPT_GENERICO_KEY]

    def existe_prompt_especifico(self, doc_id: str) -> bool:
        return doc_id in self._registros and bool(self._registros[doc_id]["prompt"])

    def obtener_prompt_plantilla(self, doc_id: str) -> str:
        """Devuelve la plantilla específica del doc o la GENERICA si no existe."""
        if self.existe_prompt_especifico(doc_id):
            return self._registros[doc_id]["prompt"]
        return self._registros[_PROMPT_GENERICO_KEY]["prompt"]

    def obtener_bloque(self, clave: str) -> str:
        """Devuelve el prompt de un bloque auxiliar (p. ej. "EXCEL") o cadena vacía."""
        registro = self._registros.get(clave)
        return registro["prompt"] if registro else ""

    @staticmethod
    def renderizar(prompt_plantilla: str, datos: dict[str, Any]) -> str:
        """Reemplaza los placeholders [X] o {X} por los valores del contexto."""
        prompt = prompt_plantilla
        for clave in PLACEHOLDERS:
            valor = str(datos.get(clave, "")) if datos.get(clave) is not None else ""
            prompt = prompt.replace(f"[{clave}]", valor).replace(f"{{{clave}}}", valor)
        return prompt


_registry: PromptRegistry | None = None


def get_registry() -> PromptRegistry:
    """Singleton del registro (carga única de master_prompts.md)."""
    global _registry
    if _registry is None:
        _registry = PromptRegistry()
    return _registry


def construir_prompt(
    doc_id: str,
    empresa: dict,
    capitulo: str,
    nombre_documento: str,
    estandar: str,
    tipo: str = "Word",
    estructura: str | None = None,
    extra: dict[str, Any] | None = None,
    responsable: dict | None = None,
) -> str:
    """Orquesta la resolución del prompt y su renderizado para un documento.

    `empresa` debe contener: razon_social, nit, representante_legal,
    actividad_economica, clase_riesgo_arl, total_trabajadores (y, si existe, direccion).
    `responsable` es el responsable del SG-SST (`nombre`, `cc`).

    Para entregables Excel se anexa la directriz del bloque [EXCEL] de
    `master_prompts.md`, con el propósito y las columnas de la estructura.
    A todo prompt se anexa el bloque [DATOS]: los datos verificados de la empresa
    y las reglas para que la IA no invente personas, documentos ni lugares.
    """
    registry = get_registry()
    plantilla = registry.obtener_prompt_plantilla(doc_id)

    proposito, columnas = _directriz_excel(estructura)
    datos = {
        "RAZON_SOCIAL": empresa.get("razon_social", ""),
        "NIT": empresa.get("nit", ""),
        "CAPITULO": capitulo,
        "RIESGO": empresa.get("clase_riesgo_arl", ""),
        "TRABAJADORES": empresa.get("total_trabajadores", ""),
        "REPRESENTANTE_LEGAL": empresa.get("representante_legal", ""),
        "ACTIVIDAD_ECONOMICA": empresa.get("actividad_economica", ""),
        "NOMBRE_DOCUMENTO": nombre_documento,
        "ESTANDAR": estandar,
        "PROPOSITO": proposito,
        "COLUMNAS": columnas,
        "DIRECCION": empresa.get("direccion", ""),
        "RESPONSABLE_SST": (responsable or {}).get("nombre", ""),
        "CC_RESPONSABLE": (responsable or {}).get("cc", ""),
        "FECHA": date.today().strftime("%d/%m/%Y"),
        **(extra or {}),
    }
    datos = _con_vacios_marcados(datos)
    prompt = registry.renderizar(plantilla, datos)

    if str(tipo).strip().lower() == "excel":
        directriz = registry.renderizar(registry.obtener_bloque("EXCEL"), datos)
        prompt = f"{prompt}\n\n{directriz}"
    bloque_datos = registry.obtener_bloque("DATOS")
    if bloque_datos:
        prompt = f"{prompt}\n\n{registry.renderizar(bloque_datos, datos)}"
    return prompt


def _con_vacios_marcados(datos: dict[str, Any]) -> dict[str, Any]:
    """Cada dato verificado que falte se muestra como "no registrado" (nunca vacío)."""
    return {
        clave: SIN_DATO if clave in _DATOS_VERIFICADOS and not str(valor or "").strip() else valor
        for clave, valor in datos.items()
    }


_PROPOSITOS = {
    "presupuesto": "Presupuesto (rubros, valores y fuentes de financiación)",
    "cronograma": "Cronograma de actividades (fechas, responsables y seguimiento)",
    "medicion": "Medición de indicadores (fórmulas, metas y resultados)",
    "registro": "Registro (eventos, participantes y evidencias)",
    "matriz": "Matriz (elementos, evaluación y controles)",
    "informe": "Informe (objetivo, alcance, resultados y conclusiones)",
}


def _directriz_excel(estructura: str | None) -> tuple[str, str]:
    from agente_sgsst.rendering.excel_documento import COLUMNAS_EXCEL

    clave = (estructura or "registro").strip().lower()
    columnas = COLUMNAS_EXCEL.get(clave, COLUMNAS_EXCEL["registro"])
    return _PROPOSITOS.get(clave, "Documento de registro"), ", ".join(columnas)
