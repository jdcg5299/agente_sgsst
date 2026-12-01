# SPEC — Agente SG-SST (retrofit sobre proyecto existente)

> **Estado:** v0.4 — APROBADA. Implementación de la etapa 1 completada el 2026-11-30 (fases 0–7 de `tasks/todo.md`). Pendientes: CE-13 (CI en `main` tras integrar las ramas) y CE-14 (prueba en un PC limpio, a cargo del dueño del proyecto). Google Drive quedó fuera de la etapa 1 (S-13).
> **Fecha:** 2026-11-30 · **Versión del paquete:** 0.2.0 · **Rama:** `main` (17 archivos sin commitear al redactar esto)
> **Relación con otros documentos:**
> - `docs/CONSTITUTION.md` sigue siendo la fuente de verdad **normativa** (principios I–XI, reglas de dominio, auditoría §5). Esta spec no repite esas reglas: las referencia.
> - Esta spec es la fuente de verdad del **qué se construye, cómo se verifica y en qué orden** (producto, módulos, comandos, criterios de éxito).
> - `README.md` y `MANUAL_CLIENTE.md` documentan lo que ya existe; si divergen de esta spec, manda la spec.

---

## 0. Fuente de verdad documental

**El documento base del sistema es el instrumento oficial `docs/Diagnostico Resolucion 0312 de 2019.xls`** (hoja "Diagnostico inicial", formato FT-SST-001, estándar E2.3.1).

- Ese instrumento reproduce la *Tabla de Valores y Calificación* del Art. 27 de la Res. 0312/2019 (lo que en la norma se llama "Anexo 1"). En esta spec ya **no** se usa el término "Anexo 1": se habla del **instrumento `.xls`**.
- Contiene los **60 numerales** con Ítem, Criterio, Modo de verificación, valor, peso y, en la **columna L**, el **tipo de entregable** de cada numeral: **Word (26)**, **Excel (27)** o **vacío (7)**.
- `src/agente_sgsst/domain/data/estandares_0312_capitulo_iii.json` es la copia estructurada de ese instrumento (ya verificada celda a celda por `test_fidelidad_instrumento.py`).
- `docs/catalogo_documental.md` y `docs/checklist_documental_resolucion_0312.md` pasan a ser **referencias secundarias**: cuando difieran del `.xls`, manda el `.xls`.

Jerarquía: **`.xls` oficial → JSON del dominio → catálogo de documentos → prompts → documentos generados.**

---

## 1. Objetivo

### Qué es
Una herramienta que construye el **Sistema de Gestión de Seguridad y Salud en el Trabajo (SG-SST)** de una empresa colombiana conforme al **Decreto 1072 de 2015** y la **Resolución 0312 de 2019**:

1. Captura los datos de la empresa (logo, RUT/Cámara de Comercio, riesgo ARL I–V, número de trabajadores, responsable SST).
2. Clasifica el capítulo aplicable (I: 7 estándares · II: 21 · III: 60).
3. Calcula el **diagnóstico inicial ponderado FT-SST-001** con un motor determinista y lo entrega en el `.xlsx` que replica el instrumento oficial.
4. Genera el **set documental**: **un entregable por cada uno de los 60 numerales del instrumento**, en Excel si su columna L dice Excel y en **Word en los demás casos (Word o vacía)**, filtrado por capítulo, con el diseño de referencia FT-SST-002.
5. Organiza la salida en carpetas **PHVA** y, opcionalmente, la sincroniza con **Google Drive**.

### Para quién y modelo de negocio
El producto se usará de **dos formas** con el mismo código, en este orden:

| Etapa | Modo | Quién | Cómo |
|---|---|---|---|
| **1 — Ahora (prototipo)** | **Instalación del cliente** | Empresa cliente (responsable SST / gerencia) | App en su PC (Docker, "Opción A"). Gestiona **una** empresa. |
| **2 — Cuando el producto quede en firme** | **Servicio del consultor** | Dueño del proyecto (vende el servicio) | Gestiona **varias empresas cliente**, cada una con datos y documentos aislados. Alcance (PC local o plataforma) se define en su propia spec. |

Consecuencia de diseño para la etapa 1: se mantiene una sola empresa, pero las rutas de datos y de salida se resuelven en **un único punto del código** (no dispersas), para que la etapa 2 no obligue a reescribir los módulos.

### Cómo se ve el éxito
- El cliente instala con un doble clic, registra su empresa, diligencia el diagnóstico y obtiene un FT-SST-001 idéntico al instrumento oficial y un set documental en el que **cada documento corresponde al numeral correcto del `.xls`**, con los datos de **su** empresa.
- (Etapa 2) El consultor cambia de una empresa a otra sin mezclar datos ni documentos.
- Nunca se entrega contenido de relleno presentado como real: si la IA falla, el usuario ve el error.

---

## 2. Mapa de capacidades (Fase 0) — APROBADO

Ids estables. "Código actual" ancla cada módulo al código existente.

| Module id | Responsabilidad | Depende de | Código actual | Estado |
|---|---|---|---|---|
| `clasificacion` | Capítulo aplicable, riesgo ARL canónico, ítems aplicables por capítulo, nivel Art. 27 | — | `domain/clasificacion.py` | ✅ Estable, testeado |
| `diagnostico` | Motor de ponderación (60 ítems, NA automático Art. 27 pár. 2) + FT-SST-001 `.xlsx` oficial + vista previa `.md` | `clasificacion` | `domain/ponderacion.py`, `rendering/diagnostico.py`, `rendering/excel_diagnostico.py`, `domain/data/*.json` | ✅ Estable, testeado contra el `.xls` |
| `empresa` | Captura/validación/persistencia de la empresa; rutas de datos y salida centralizadas (etapa 2: varias empresas) | `clasificacion` | `cli/ingesta.py`, `cli/rut.py`, `app.py` §1, `data/contexto_empresa*.json` | ⚠️ Riesgo ARL inconsistente (H-5.20); monoempresa (H-5.28, etapa 2) |
| `catalogo` | Registro único de entregables **derivado del `.xls`**: 60 numerales, nombre, tipo (Excel según columna L; Word en el resto), código FT-SST, carpeta PHVA, filtrado por capítulo | `clasificacion` | `generador.py` (`_CATALOGO_MAESTRO`…), `docs/catalogo_documental.md` | ❌ Numeración divergente (H-5.18) |
| `generacion` | Registro de prompts (`master_prompts.md`) + cliente LLM multi-proveedor + modo simulado explícito | `catalogo` | `generation/prompt_registry.py`, `generation/llm_client.py`, `docs/master_prompts.md` | ⚠️ Fallback silencioso (H-5.22) |
| `documentos` | Render Word (diseño de referencia FT-SST-002) y Excel en la carpeta PHVA de la empresa | `catalogo`, `generacion`, `empresa` | `generador.py` (orquestación), `rendering/docx_plantilla.py`, `rendering/excel_documento.py`, `rendering/maquetador.py`, `rendering/converter.py` | ⚠️ Plantilla con datos reales (H-5.19) |
| `drive` | Sincronización con Google Drive | `documentos` | `integrations/gdrive_sync.py` (inactivo) | ⏸️ Fuera de la etapa 1 (S-13): no desarrollado ni validado; requiere su propia spec |
| `interfaz` | Web Streamlit (canal principal) y CLI (secundario) que orquestan los módulos | todos los anteriores | `app.py`, `main.py`, `cli/main.py` | ⚠️ CLI duplicado (H-5.24) |
| `distribucion` | Empaquetado e instalación: Docker, `.bat`, `.env.example`, manual, CI | `interfaz` | `Dockerfile`, `docker-compose.yml`, `instalar_agente_sgsst.bat`, `MANUAL_CLIENTE.md`, `.github/workflows/ci.yml` | ⚠️ CI en rojo (H-5.25) |

**Orden de construcción / remediación:**
`clasificacion` → `diagnostico`, `empresa`, `catalogo` → `generacion` → `documentos` → `drive` → `interfaz` → `distribucion`

Los contratos entre módulos se documentan en `SPEC-<id>.md` del módulo proveedor, solo para los módulos que se vayan a tocar.

---

## 3. Stack tecnológico

| Pieza | Versión / detalle |
|---|---|
| Python | ≥ 3.11 (`.python-version`), imagen Docker `python:3.11-slim` |
| Gestor | `uv` (backend `uv_build`), lockfile `uv.lock` |
| Web | Streamlit ≥ 1.64 |
| Documentos | `python-docx` ≥ 1.2 (Word), `openpyxl` ≥ 3.1.5 (Excel), `pypdf` ≥ 5.2 (RUT) |
| LLM | Groq (`openai/gpt-oss-120b`, vía `requests`), OpenAI (`gpt-4o`), Gemini (`gemini-1.5-pro`), modo `simulado` |
| Drive | `google-api-python-client`, `google-auth-oauthlib` (scope `drive.file`) |
| Dev | `pytest` ≥ 9, `ruff` ≥ 0.9, `xlrd` (lectura del `.xls` oficial en tests) |

---

## 4. Comandos

```bash
uv sync                                   # instalar dependencias      (make install)
uv run pytest -q                          # suite completa             (make test)
uv run ruff check .                       # lint                       (make lint)
uv run ruff format --check .              # formato (lo exige el CI)   (make lint-format)
uv run ruff format .                      # aplicar formato
uv run streamlit run app.py               # web → http://localhost:8501 (make web)
uv run python -m agente_sgsst.main        # CLI interactivo            (make cli)
uv run python scripts/demo_diagnostico.py # diagnóstico demo, no toca datos reales (make demo)
uv build                                  # empaquetar                 (make build)
docker compose up -d --build              # contenedor web             (make docker-up)
```

**Puerta de calidad local = la del CI:** `ruff check` + `ruff format --check` + `pytest` en verde.

---

## 5. Estructura del proyecto

```
src/agente_sgsst/
├── domain/          → lógica pura y determinista (sin LLM, sin E/S salvo leer su JSON)
│   └── data/        → copia estructurada del instrumento .xls (60 ítems, fuente única en runtime)
├── generation/      → prompts (desde docs/master_prompts.md) y cliente LLM
├── rendering/       → maquetación y exportación (.xlsx, .docx, .md de vista previa)
├── integrations/    → servicios externos opcionales (Google Drive)
├── cli/             → interfaz de consola, ingesta y parser de RUT
├── generador.py     → orquestador: catálogo + generación + exportación
└── main.py          → entrada CLI (`agente-sgsst`)
app.py               → interfaz web Streamlit (canal principal)
tests/<capa>/        → espejo de las capas de src/
docs/                → instrumento .xls oficial, normativa, catálogo, prompts maestros, plantilla de diseño (solo lectura)
data/                → plantilla de contexto (versionada) + contexto de la empresa (NO versionado)
sistema_gestion/     → salida PHVA generada (NO versionada)
scripts/             → utilidades de validación (demo)
```

Regla de capas (Principio III): `domain/` no importa nada de `generation/`, `rendering/`, `integrations/` ni `cli/`.
Las rutas `data/contexto_empresa.json` y `sistema_gestion/` se resuelven en un solo módulo; la disposición multiempresa (etapa 2) se definirá en `SPEC-empresa.md`.

---

## 6. Estilo de código

Patrón vigente que se mantiene (extracto real de `domain/clasificacion.py`):

```python
def clasificar_empresa(total_trabajadores: int, clase_riesgo_arl) -> str:
    """Determina el capítulo aplicable de la Resolución 0312 de 2019."""
    if not isinstance(total_trabajadores, int) or total_trabajadores <= 0:
        raise ValueError(
            f"total_trabajadores debe ser un entero positivo, recibido: {total_trabajadores!r}. ..."
        )
    riesgo = _normalizar_riesgo(clase_riesgo_arl)
    if riesgo.es_riesgo_alto:
        return "Capítulo III"
    ...
```

Convenciones:
- **Idioma del dominio en español** (funciones, variables, mensajes, docstrings).
- `ruff` con `line-length = 110`, reglas `E`, `F`; `from __future__ import annotations` y type hints en módulos nuevos.
- **Fallar explícito** (`ValueError` con mensaje que cita la regla/hallazgo) en vez de valores por defecto silenciosos (Principio XI).
- Docstrings que expliquen el **porqué normativo** y, si corrige un hallazgo, su número.
- Datos normativos en JSON/estructuras de datos, nunca parseados de Markdown en runtime.
- Todo texto de usuario que llega a Excel pasa por `_texto_seguro`; a Markdown/HTML, por escape.

---

## 7. Estrategia de pruebas

| Nivel | Qué cubre | Dónde | Expectativa |
|---|---|---|---|
| Unitario de dominio | Clasificación, ponderación, integridad de la tabla | `tests/domain/` | **TDD obligatorio** |
| Fidelidad al instrumento | `.xlsx` generado vs `.xls` oficial celda a celda; catálogo vs columna L del `.xls` | `tests/domain/test_fidelidad_instrumento.py`, `tests/generador/` | Contrato con la norma: no puede romperse |
| Render | `.docx`/`.xlsx`/`.md` generados; ningún dato de terceros en la salida | `tests/rendering/` | Cada salida entregable tiene al menos un test |
| Generación | Prompts, placeholders, reintentos 429; error explícito si la IA falla | `tests/generation/` | LLM siempre mockeado; ningún test llama red |
| Orquestación | Catálogo, filtrado por capítulo, rutas (etapa 2: aislamiento entre empresas) | `tests/generador/` | — |
| Manual | Flujo web completo en modo `simulado` + verificación Cap. III (§9.3 Constitución) | — | Antes de cerrar un hallazgo P0 |

Línea base medida el 2026-11-29: **173 tests en verde**, `ruff check` limpio, `ruff format --check` **falla en 4 archivos**.

---

## 8. Límites

**Siempre:**
- Correr `ruff check`, `ruff format --check` y `pytest` antes de cada commit.
- Escribir el test que reproduce el bug antes del fix (Constitución §9).
- Trazar cada cambio a un hallazgo numerado, a un criterio de esta spec o a una regla de la Constitución.
- Tomar el `.xls` oficial como referencia ante cualquier duda de numeral, nombre o tipo de entregable.
- Trabajar en rama de feature, nunca directo a `main`.

**Preguntar primero:**
- Cambiar el JSON de 60 ítems, los conjuntos aplicables por capítulo o el catálogo.
- Modificar `docs/` (instrumento `.xls`, plantilla de diseño, `master_prompts.md`, normativa) o sacar archivos del control de versiones.
- Agregar/quitar dependencias, cambiar Docker, CI o el flujo de instalación del cliente.
- Cambiar el esquema de datos de empresa (rompe instalaciones existentes; requiere migración).
- Cambiar de proveedor/modelo LLM por defecto.

**Nunca:**
- Versionar `.env`, `credentials.json`, `token.pickle`, datos de empresas, `sistema_gestion/` ni documentos con datos personales reales.
- Inventar normatividad (porcentajes, plazos, numerales) no respaldada por el `.xls` oficial o la norma.
- Entregar contenido simulado/de relleno como documento real.
- Mezclar datos o documentos de dos empresas distintas.
- Borrar o silenciar tests que fallan, ni bajar umbrales, sin aprobación.
- Embeber prompts en el código.

---

## 9. Criterios de éxito (verificables)

**Clasificación y diagnóstico**
- [x] CE-1 Para cualquier (trabajadores ≥ 1, riesgo I–V) el capítulo coincide con la Constitución §3; entradas inválidas lanzan `ValueError`. — *Evidencia:* `tests/domain/test_clasificacion.py`.
- [x] CE-2 El FT-SST-001 `.xlsx` pasa `test_fidelidad_instrumento.py` contra el `.xls` oficial. — *Evidencia:* `tests/domain/test_fidelidad_instrumento.py`.
- [x] CE-3 Una empresa Cap. III con 60 × "C" obtiene 100% y 0 filas amarillas. — *Evidencia:* `tests/domain/test_ponderacion.py`, `tests/rendering/test_excel_diagnostico.py`.

**Catálogo y documentos**
- [x] CE-4 El catálogo tiene **exactamente 60 entradas, una por numeral del `.xls`**, con su ítem como base del nombre; tipo **Excel** si la columna L dice Excel (27) y **Word** en los demás (33 = 26 Word + 7 vacías). Un test lo contrasta contra el `.xls`. — *Evidencia:* `tests/domain/test_catalogo_entregables.py`.
- [x] CE-5 Los 7 numerales con columna L vacía generan un **Word**. El de 2.3.1 incorpora los resultados del FT-SST-001 calculado por el motor a partir de las calificaciones diligenciadas en la app (puntajes y nivel **no** los redacta la IA). — *Evidencia:* `tests/generador/test_generacion_honesta.py`, `tests/rendering/test_resultados_diagnostico.py`.
- [x] CE-6 Cap. I y Cap. II generan exactamente los entregables de sus numerales aplicables (Art. 3 / Art. 9). — *Evidencia:* `tests/domain/test_catalogo_entregables.py`, `tests/generador/test_generador.py`.
- [x] CE-7 La plantilla de diseño `docs/plantilla_ft_sst_002.docx` no contiene datos de ninguna persona ni empresa: sus campos variables están **en blanco y marcados**. Al generar, cada campo se llena con el dato diligenciado de la empresa; si no hay dato, el campo queda **en blanco** para diligenciarlo a mano (p. ej. firma). Ningún `.docx` contiene nombres o fechas ajenos a la empresa configurada. — *Evidencia:* `tests/rendering/test_plantilla_sin_datos_personales.py`, `tests/rendering/test_docx_plantilla.py`.
- [x] CE-8 Si el LLM falla, **no se genera el documento**, no se marca como generado y la interfaz muestra el mensaje de error (proveedor, causa resumida y qué hacer). — *Evidencia:* `tests/generation/test_llm_client.py`, `tests/generador/test_generacion_honesta.py`.

**Empresa e interfaz**
- [x] CE-9 Las rutas de datos y de salida se obtienen de un único punto del código (preparación para la etapa 2). — *Evidencia:* `src/agente_sgsst/rutas.py`, `tests/empresa/test_contexto.py`.
- [ ] CE-10 *(Etapa 2, fuera del alcance actual)* Varias empresas con datos y documentos aislados, y migración del contexto actual.
- [x] CE-11 Un contexto creado por el CLI abre sin error en la web y viceversa (riesgo ARL canónico en romano). — *Evidencia:* `tests/empresa/test_contexto.py`, `tests/interfaz/test_app_web.py`.
- [x] CE-12 Ningún flujo usa un capítulo por defecto: sin datos válidos, la generación se bloquea con un mensaje explicativo. — *Evidencia:* `tests/empresa/test_contexto.py`, `tests/generador/test_generador.py`, `tests/interfaz/test_app_web.py`.

**Distribución**
- [ ] CE-13 CI en verde en `main`. *(La puerta de calidad local está en verde en las ramas; falta integrarlas en `main`.)*
- [ ] CE-14 En una máquina limpia con Docker Desktop, `instalar_agente_sgsst.bat` deja la web operativa y el flujo completo funciona en modo simulado.
- [ ] ~~CE-15~~ *(Fuera de la etapa 1, S-13.)* Google Drive no se ofrece en la web, el CLI, Docker ni el manual.

---

## 10. Hallazgos (propuestos para `CONSTITUTION.md` §5)

**Verificado** = reproducido con código · **Por verificar** = deducido de la lectura.

| # | Prio | Módulo | Hallazgo | Evidencia |
|---|:---:|---|---|---|
| 5.18 | **P0** | `catalogo` | El catálogo (`generador.py` y `docs/catalogo_documental.md`) **no sigue el `.xls` oficial** desde el numeral 3.1.1: los nombres de los documentos vienen del checklist y quedaron corridos respecto a los numerales. Ej.: D-044 "Plan de Emergencias" está en 4.2.5, que en el `.xls` es *Mantenimiento periódico*; el Plan de emergencias es el 5.1.1, donde el catálogo pone "Fichas indicadores". D-046–D-049, D-052 y D-053 usan numerales que **no existen** en el `.xls` (4.2.7–4.2.10, 5.1.3, 5.1.4); 3.3.2–3.3.6 y 7.1.1–7.1.4 no tienen documento. El tipo Word/Excel sí se tomó por numeral de la columna L, así que hoy el *tipo* corresponde al numeral pero el *contenido* a otro tema. | **Verificado** contra el `.xls` y el JSON. Efecto: Cap. II recibe entregables equivocados y los encabezados llevan un "Estándar E…" que no corresponde. |
| 5.19 | **P0** | `documentos` | `docs/plantilla_ft_sst_002.docx` es la **referencia de diseño** (cabecera, márgenes, fuente, tipo de letra), pero conserva datos de un documento real: nombres de dos personas en el pie, fecha "Enero 03/2024" y título del acta. El código usa esos nombres como anclas (`"[nombre retirado]"`, `"[nombre retirado]"`). El acta original con datos personales (`docs/FT- SST - 002 - Responsable…docx`) sigue versionada. **Corrección acordada:** plantilla con **campos en blanco marcados**, que el generador llena con los datos diligenciados; anclar el código a esas marcas; sacar el acta de git. | **Verificado** leyendo la plantilla con `python-docx`. |
| 5.20 | P1 | `empresa` | La web guarda el riesgo ARL como entero 1–5 y el CLI como romano `"III"`; `app.py` hace `int(riesgo_actual)` → un contexto creado por el CLI rompe la configuración web. | **Verificado:** `int("III")` lanza `ValueError`; el contexto actual guarda `int`. Contradice 5.13. |
| 5.21 | P1 | `interfaz` / `documentos` | Capítulo por defecto silencioso `"Capítulo I"` en `generador.py` y `app.py` §3. | Lectura de código. Viola el Principio XI. |
| 5.22 | P1 | `generacion` | Si el LLM falla, se genera con texto simulado y se informa "generado con éxito". **Corrección acordada:** emitir el mensaje de error y no generar el documento. El modo `simulado` explícito (sin API key) se mantiene para demos. | Lectura de `llm_client.py` + `generador.py`. |
| 5.23 | P1 | `catalogo` | D-014 (2.3.1) y D-060 piden a la IA redactar el diagnóstico, que ya calcula el motor determinista: la IA puede inventar puntajes. D-058–D-060 ("informes ejecutivos") no corresponden a ningún numeral del `.xls`. **Corrección:** el Word del 2.3.1 toma los resultados del motor (CE-5); D-058–D-060 según S-8. | Lectura de código y del `.xls`. |
| 5.24 | P2 | `interfaz` | `main.py` y `cli/main.py` son copias de la misma lógica. | `diff`: solo cambia el docstring. |
| 5.25 | P2 | `distribucion` | CI fallaría: `ruff format --check` marca 4 archivos. 17 archivos sin commitear en `main`. | **Verificado.** |
| 5.26 | P2 | docs | README desalineado (exporta `.md`, 163 tests, `.xls` "- 2026", árbol sin `excel_documento.py`); árbol de la Constitución §4 con rutas viejas. | Lectura cruzada. |
| 5.27 | — | `drive` | OAuth con `run_local_server` no puede completarse dentro del contenedor, y sin credenciales se simulaba una sincronización exitosa. | ⏸️ Fuera de la etapa 1 (S-13): Drive retirado de la interfaz; el módulo queda inactivo y sin simulación. |
| 5.28 | P2 | `empresa` | Persistencia en un único `data/contexto_empresa.json` y una única `sistema_gestion/`: **monoempresa**. Bloquea el modo "servicio del consultor" (etapa 2). En la etapa 1 solo se centralizan las rutas (CE-9). | Lectura de código. |
| 5.29 | P2 | `diagnostico` | El campo `_fuente` del JSON cita el nombre viejo del instrumento ("…de 2019 - 2026.xls"). | Lectura del JSON. |

---

## 11. Supuestos

Confirmados por el dueño del proyecto:
- S-1 El canal principal es la **web Streamlit**; el CLI es secundario.
- S-2 El documento base es el **`.xls` del diagnóstico 0312**.
- S-3 Si la IA falla, **se muestra el error** (no hay documento de relleno).
- S-4 Prioridad actual: **corregir hallazgos y mejorar la app**.
- S-5 FT-SST-002 es **referencia de diseño** (cabecera, márgenes, fuente); sus campos variables quedan **en blanco y marcados** y se llenan con los datos diligenciados.
- S-6 Se prototipa primero la **instalación del cliente (una empresa)**; el **servicio del consultor (varias empresas)** se especifica y construye cuando el producto quede en firme.
- S-7 Los 60 numerales generan entregable. Los **7 con columna L vacía** (1.1.4, 1.2.3, 2.3.1, 3.1.2, 3.1.4, 3.1.5, 3.2.1) se generan en **Word**.
- S-9 El nombre de cada entregable se toma del Ítem del `.xls`, ajustado con el nombre documental actual cuando el tema coincide. La tabla de 60 entregables se presenta para revisión **antes** de implementarla (punto de control del plan).
- S-10 Los 27 archivos de `sistema_gestion/` son de pruebas anteriores y **se borran**.
- S-11 El acta original con datos personales (`docs/FT- SST - 002 - Responsable…docx`) **se saca del control de versiones** (confirmado).

- S-8 D-060 se **fusiona** con el Word del 2.3.1. D-058 (Informe de gestión) y D-059 (Rendición de cuentas ejecutivo) se **conservan como informes complementarios**, fuera de los 60 numerales, sin contar en el diagnóstico y construidos con datos reales.
- S-13 **Google Drive no forma parte de la etapa 1**: no está desarrollado ni validado, así que no se muestra en la web, el CLI, Docker ni la documentación del cliente (decisión del 2026-11-30). Se especificará aparte si se retoma.
- S-12 Los puntajes de todo documento (2.3.1 e informes complementarios) son los que calcula el motor a partir de las **calificaciones C/NC/NA diligenciadas en la app**; nunca los redacta la IA.

---

## 12. Preguntas abiertas

Resueltas: P-1 → S-6 · P-2 → §0 y S-9 · P-3 → S-3 · P-4 → S-7/S-8 · P-5 → S-4 · P-6 → S-5.

No quedan preguntas abiertas.

---

## 13. Próximos pasos

1. Integrar en `main` la cadena de ramas de la etapa 1 y confirmar el CI (CE-13).
2. Prueba del dueño del proyecto en un PC limpio con Docker Desktop (CE-14).
3. Pedir al soporte de GitHub la purga de los commits huérfanos con datos personales (hallazgo 5.19).
4. Etapa 2 (servicio del consultor, varias empresas) y Google Drive: cada uno con su propia spec.
