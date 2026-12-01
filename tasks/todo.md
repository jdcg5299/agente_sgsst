# Tareas — Agente SG-SST (etapa 1)

> **Fuente:** `SPEC.md` v0.3 y `tasks/plan.md` · **Estado:** APROBADO (2026-11-30)
> Puerta de calidad de **cada** tarea: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`

---

## Fase 0 — Línea base limpia (5.25)

- [x] **0.1** Pasar el trabajo sin commitear de `main` a la rama `chore/linea-base` y aplicar `ruff format`.
  - Aceptación: `main` sin cambios locales; la rama contiene los 17 archivos modificados más `SPEC.md` y `tasks/`; la puerta de calidad está en verde.
  - Verificación: `git status` en `main` limpio; puerta de calidad.
  - Archivos: los 4 que marca `ruff format --check` (incluye `generador.py`).
  - ⚠️ Requiere su autorización para hacer el commit.
- [x] **0.2** Borrar la salida de pruebas en `sistema_gestion/` (S-10).
  - Aceptación: `sistema_gestion/` vacía. Carpeta no versionada, así que no hay cambios en git.
  - Verificación: `ls sistema_gestion`.
- [x] **0.3** Agregar los hallazgos 5.18–5.29 a `docs/CONSTITUTION.md` §5, marcados como abiertos.
  - Aceptación: cada hallazgo con prioridad, módulo, evidencia y criterio de la spec.
  - Archivos: `docs/CONSTITUTION.md`.

## Fase 1 — Plantilla sin datos personales (5.19, CE-7)

- [x] **1.1** Test: la plantilla y los `.docx` generados no contienen textos de la plantilla original. Los campos variables de cabecera y pie son marcas `{{campo}}`.
  - Aceptación: el test falla con la plantilla actual. No contiene nombres reales: compara contra la lista de marcas permitidas.
  - Archivos: `tests/rendering/test_docx_plantilla.py`.
- [x] **1.2** Rehacer `docs/plantilla_ft_sst_002.docx` con campos en blanco marcados, mediante un script reproducible en `scripts/`. Se conservan cabecera, márgenes y fuentes.
  - Aceptación: test 1.1 en verde; márgenes y fuentes idénticos a la versión anterior (el script lo comprueba); usted revisa el `.docx` visualmente.
  - Archivos: `docs/plantilla_ft_sst_002.docx`, `scripts/limpiar_plantilla_ft_sst_002.py`.
- [x] **1.3** `rendering/docx_plantilla.py`: anclar a las marcas en vez de `"[nombre retirado]"`, `"[nombre retirado]"` y `"Código:"`. Un campo sin dato queda en blanco.
  - Aceptación: los tests de render existentes y los nuevos en verde; una empresa sin "elaboró" produce el campo vacío.
  - Archivos: `src/agente_sgsst/rendering/docx_plantilla.py`, sus tests.
- [x] **1.4** Sacar del índice de git `docs/FT- SST - 002 - Responsable…docx` y agregarlo a `.gitignore` (S-11).
  - Aceptación: `git ls-files docs` ya no lo lista; el archivo local se conserva.
  - Nota: el historial conserva copias; su limpieza se decide aparte (ver riesgos del plan).

## Fase 2 — Empresa coherente (5.20, 5.21, CE-9, CE-11, CE-12)

- [x] **2.1** Test y arreglo: contexto con riesgo `"III"` (CLI) y con `3` (web antigua) abren en la web sin error. Al guardar, el riesgo siempre queda en romano.
  - Archivos: `app.py`, `src/agente_sgsst/cli/ingesta.py`, `tests/`.
- [x] **2.2** Quitar el capítulo por defecto `"Capítulo I"` de `generador.py` y `app.py` §3. Sin datos válidos, la generación se bloquea con un mensaje.
  - Aceptación: test que llama a la generación sin capítulo y espera `ValueError`; la web muestra el mensaje.
  - Archivos: `src/agente_sgsst/generador.py`, `app.py`, `tests/generador/`.
- [x] **2.3** Crear `src/agente_sgsst/rutas.py` (rutas) y `src/agente_sgsst/contexto.py` (cargar/guardar, `capitulo_de`) y reemplazar las rutas escritas a mano en app, CLI, generador y diagnóstico.
  - Aceptación: `grep` no encuentra `"sistema_gestion"` ni `"contexto_empresa.json"` fuera de `rutas.py` (excepto en tests y docs).

## Fase 3 — Catálogo desde el `.xls` (5.18, 5.23, CE-4, CE-5, CE-6)

- [x] **3.1** 🛑 **Punto de control.** Generar `tasks/catalogo_propuesto.md` con los 60 numerales: numeral, ítem del `.xls`, nombre propuesto, tipo (Word/Excel), carpeta PHVA, código FT-SST y capítulos donde aplica.
  - Aceptación: **usted aprueba la tabla**. S-8 decidido: D-060 se fusiona con 2.3.1; D-058 y D-059 quedan como complementarios.
- [x] **3.2** Test de fidelidad: el catálogo tiene 60 entradas; el tipo coincide con la columna L del `.xls` (vacía equivale a Word).
  - Archivos: `tests/domain/test_catalogo_entregables.py`.
- [x] **3.3** Crear `domain/data/catalogo_entregables.json` y `domain/catalogo.py` (carga y filtrado por capítulo) a partir de la tabla aprobada.
  - Aceptación: test 3.2 en verde; Cap. I = 7 entregables y Cap. II = 21, con los numerales de `clasificacion.py` (CE-6).
- [x] **3.4** `generador.py`: reemplazar `_CATALOGO_MAESTRO`, `_TIPO_DOCUMENTO` y `_ESTRUCTURA_EXCEL` (claves `D-0xx`) por el catálogo de dominio con clave numeral. Ajustar app y CLI.
  - Aceptación: tests de `tests/generador/` reescritos a numerales y en verde.
- [x] **3.5** `docs/master_prompts.md` y `generation/prompt_registry.py`: bloques por numeral. `_PROPOSITOS` y `_COLUMNAS_EXCEL` pasan a numeral.
  - Aceptación: `tests/generation/` en verde; cada numeral resuelve un prompt (propio o genérico).
- [x] **3.6** Word del 2.3.1 con los resultados del motor de ponderación (CE-5, 5.23).
  - Aceptación: test que compara puntaje total, nivel y puntaje por estándar del `.docx` con `calcular_diagnostico`; el prompt no pide cifras a la IA.
- [x] **3.7** Informes complementarios según la decisión S-8. Si se conservan: fuera de los 60 numerales y construidos con datos reales.
- [x] **3.8** Verificación manual: generar los sets completos Cap. I, II y III en modo `simulado` y revisar nombres, numerales y encabezados.

## Fase 4 — Generación honesta (5.22, CE-8)

- [x] **4.1** `LLMClient.generar_texto` lanza `LLMCallError` cuando falla el proveedor. Devuelve texto simulado solo si el proveedor es `simulado`.
  - Archivos: `src/agente_sgsst/generation/llm_client.py`, `tests/generation/`.
- [x] **4.2** El generador no escribe archivo si la IA falla. La web y el CLI muestran el proveedor, la causa resumida y qué hacer, y no lo cuentan como generado.
  - Aceptación: test con LLM mockeado que falla → no hay archivo en la ruta de salida; verificación manual con una API key inválida.

## Fase 5 — CLI único (5.24)

- [x] **5.1** `main.py` delega en `cli/main.py`; se elimina la lógica duplicada. El script `agente-sgsst` sigue funcionando.
  - Verificación: `uv run agente-sgsst` abre el menú; tests en verde.

## Fase 6 — Drive en Docker (5.27, CE-15) — ⏸️ retirado de la etapa 1 (S-13)

- [x] **6.1** Verificar la sincronización desde el contenedor. *(Resultado: inviable dentro de Docker y con simulación falsa. Decisión del 2026-11-30: Drive no está desarrollado, se retira de web, CLI, Docker y manual; el módulo queda inactivo.)*
  - Si no funciona: detectar el modo Docker, deshabilitar el botón con una explicación y documentarlo en `MANUAL_CLIENTE.md`.

## Fase 7 — Documentación y cierre (5.26, 5.29)

- [x] **7.1** Corregir `_fuente` del JSON (nombre actual del `.xls`). Actualizar `README.md` (tests, exportaciones, árbol) y el árbol de la Constitución §4.
- [x] **7.2** Marcar como resueltos en la Constitución §5 los hallazgos cerrados, y los CE cumplidos en `SPEC.md`.
- [ ] **7.3** 🛑 Verificación de CE-14 en una máquina limpia con Docker Desktop (usted).
