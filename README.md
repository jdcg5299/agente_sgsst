# Agente SG-SST

Asistente inteligente para la construcción del **Sistema de Gestión de Seguridad y Salud en el Trabajo (SG-SST)** en Colombia.

Clasifica el capítulo aplicable de la Resolución 0312 de 2019, calcula el diagnóstico inicial ponderado (FT-SST-001) y lo entrega en Excel (.xlsx) replicando el instrumento oficial de la norma, genera un entregable por cada numeral del instrumento oficial (Word o Excel según su columna L) con asistencia de un LLM y el diseño de referencia FT-SST-002, y lo organiza en la estructura de carpetas PHVA.

> **Normativa aplicada:** Decreto 1072 de 2015 · Resolución 0312 de 2019
> **Fuente única de verdad:** [`docs/CONSTITUTION.md`](docs/CONSTITUTION.md) — principios, reglas de dominio, arquitectura y auditoría del código.
> **Especificación vigente:** [`SPEC.md`](SPEC.md) (qué se construye y cómo se verifica) · plan y tareas en [`tasks/`](tasks/).

---

## Tabla de contenidos

1. [Características](#características)
2. [Cumplimiento normativo](#cumplimiento-normativo)
3. [Arquitectura del proyecto](#arquitectura-del-proyecto)
4. [Requisitos previos](#requisitos-previos)
5. [Instalación y configuración](#instalación-y-configuración)
6. [Configuración de proveedores LLM](#configuración-de-proveedores-llm)
7. [Uso](#uso)
8. [Estructura de salida (PHVA)](#estructura-de-salida-phva)
9. [Catálogo de documentos](#catálogo-de-documentos)
10. [Pruebas](#pruebas)
11. [Docker](#docker)
12. [Seguridad y secretos](#seguridad-y-secretos)
13. [Proyectos pendientes](#proyectos-pendientes)
14. [Licencia](#licencia)

---

## Características

- **Clasificación automática del capítulo** aplicable según el total de trabajadores y la clase de riesgo ARL (Cap. I / II / III de la Res. 0312/2019).
- **Diagnóstico inicial ponderado (FT-SST-001)** con motor determinista en `domain/ponderacion.py`:
  - Los 60 ítems de Capítulo III suman 100%.
  - Regla "No aplica": otorga el puntaje completo del ítem, siempre con justificación.
  - Sin valores por defecto silenciosos: entradas incompletas o inválidas lanzan excepción (Principio XI).
- **Diagnóstico oficial en Excel**: el `.xlsx` replica el instrumento `docs/Diagnostico Resolucion 0312 de 2019.xls` — 11 columnas (Ciclo, Numeral, Ítem, Criterio, Modo de verificación, Valor del ítem, Peso porcentual, Puntaje Posible ×3, Calificación), jerarquía estándar → bloque → ítems y cierre con "PORCENTAJE TOTAL DEL ESTANDAR" por bloque, "SUMA TOTAL", "SUMA TOTAL DE LOS ESTANDRES MINIMOS" y nivel del Art. 27. `tests/domain/test_fidelidad_instrumento.py` lo contrasta celda a celda contra el `.xls`, así que el texto y los pesos no pueden divergir del instrumento firmado. El `.md` queda solo como vista previa web; el diagnóstico **no** se entrega en `.docx`.
- **Catálogo derivado del instrumento oficial**: 60 entregables, uno por numeral del `.xls` (clave = numeral, p. ej. `4.2.5`), en **Excel** si la columna L dice Excel y en **Word** en los demás casos, más 2 informes complementarios (INF-01 gestión, INF-02 rendición de cuentas). `tests/domain/test_catalogo_entregables.py` lo contrasta contra el `.xls`.
- **Generación híbrida de documentos**: plantillas + LLM, con el prompt resuelto únicamente desde `docs/master_prompts.md` (sin prompts embebidos en el código).
- **Puntajes siempre del motor**: el informe de evaluación inicial (2.3.1) y los informes complementarios anexan la tabla de resultados calculada con las calificaciones C/NC/NA diligenciadas en la app; la IA no escribe cifras.
- **Errores visibles**: si la IA falla o un archivo no se puede guardar, no se genera el documento, no se marca como generado y la interfaz muestra el motivo. El modo `simulado` solo se usa si se configura explícitamente o no hay clave.
- **Word con el diseño de referencia FT-SST-002**: los `.docx` parten de `docs/plantilla_ft_sst_002.docx` (cabecera, pie `Elaboró/Revisó/Aprobó`, márgenes y fuentes). La plantilla no contiene datos de ninguna persona ni empresa: sus campos son marcas `{{campo}}` que se llenan con los datos diligenciados o quedan en blanco.
- **Estructura de carpetas PHVA** (Planear–Hacer–Verificar–Actuar) como contrato de salida.
- **Multi-proveedor LLM**: Groq, OpenAI y Gemini (este último por su API HTTP, modelo configurable con `GEMINI_MODEL`). Sin ninguna clave, modo **demostración**: cada documento lleva el aviso "DEMOSTRACIÓN — documento no válido".

## Cumplimiento normativo

| Norma | Rol en el proyecto |
|---|---|
| **Decreto 1072 de 2015** (Cap. 6, Título 4, Parte 2 del Libro 2) | Base del SG-SST, obligaciones del empleador, requisitos documentales y PHVA. |
| **Resolución 0312 de 2019** | Estándares mínimos por tamaño/riesgo de empresa y tabla de ponderación del diagnóstico (60 ítems para Cap. III). |
| **GTC 45** | Metodología para la matriz de identificación de peligros (IPARV). |

## Arquitectura del proyecto

El código vive bajo el paquete estándar `src/agente_sgsst/`, separado en capas según `docs/CONSTITUTION.md` §4:

```
Agente_SGSST/
├── SPEC.md                            # Especificación vigente (criterios de éxito CE-1..CE-15)
├── tasks/                             # Plan, tareas y catálogo aprobado
├── app.py                             # Front-end web (Streamlit), canal principal
├── data/
│   ├── contexto_empresa_template.json # Plantilla de contexto (versionada)
│   └── contexto_empresa.json          # Contexto real del runtime (NO versionado)
├── docs/
│   ├── CONSTITUTION.md                # Principios, reglas, auditoría (hallazgos 5.1–5.29)
│   ├── Diagnostico Resolucion 0312 de 2019.xls  # Instrumento oficial: fuente documental
│   ├── master_prompts.md              # Prompts por numeral (bloques ## [1.1.1], [INF-01]…)
│   ├── plantilla_ft_sst_002.docx      # Diseño de referencia con marcas {{campo}}
│   └── ...                            # Normativa y explicación del negocio
├── scripts/
│   ├── demo_diagnostico.py            # Diagnóstico demo (no toca datos reales)
│   └── limpiar_plantilla_ft_sst_002.py  # Deja la plantilla sin datos de terceros
├── sistema_gestion/                   # Salida generada (NO versionada)
├── src/agente_sgsst/
│   ├── main.py                        # Entry point del CLI (delega en cli/main.py)
│   ├── rutas.py                       # Único punto de rutas de datos y salida
│   ├── contexto.py                    # Cargar/guardar empresa; riesgo ARL en romano; capítulo
│   ├── generador.py                   # Orquestador: catálogo + generación + exportación
│   ├── errores.py                     # Errores que la web y el CLI muestran al usuario
│   ├── domain/                        # Lógica pura, sin LLM
│   │   ├── clasificacion.py           #   Capítulo aplicable + ítems por capítulo
│   │   ├── ponderacion.py             #   Motor de ponderación (60 ítems)
│   │   ├── catalogo.py                #   Catálogo de entregables por numeral
│   │   └── data/                      #   estandares_0312_capitulo_iii.json, catalogo_entregables.json
│   ├── generation/
│   │   ├── prompt_registry.py         #   Resolución de prompts (por numeral o GENERICO)
│   │   └── llm_client.py              #   Groq/OpenAI/Gemini; error explícito si falla
│   ├── rendering/
│   │   ├── docx_plantilla.py          #   Word con la plantilla FT-SST-002
│   │   ├── excel_documento.py         #   Entregables Excel
│   │   ├── excel_diagnostico.py       #   Diagnóstico FT-SST-001 .xlsx (instrumento oficial)
│   │   ├── diagnostico.py             #   Diagnóstico (.xlsx oficial + .md vista previa)
│   │   ├── resultados_diagnostico.py  #   Tabla de resultados para 2.3.1 e informes
│   │   ├── tablas.py                  #   Lector de tablas Markdown/HTML (Word y Excel)
│   │   ├── excel_comun.py             #   Utilidades de Excel (bordes, texto seguro, fecha)
│   │   └── maquetador.py              #   Encabezado FT-SST-002 de la vista previa del diagnóstico
│   └── cli/
│       ├── main.py                    #   Menú interactivo
│       ├── ingesta.py                 #   Captura de datos de la empresa
│       └── rut.py                     #   Parser RUT/Cámara de Comercio (pypdf)
└── tests/                             # pytest, espejo de las capas (ver Pruebas)
```

## Requisitos previos

- **Python ≥ 3.11**
- **uv** (gestor de proyectos). En Windows: `winget install astral-sh.uv` · macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- **Pandoc**: ya no se requiere. La conversión Markdown → .docx es nativa con `python-docx` para obtener una salida determinista en cualquier entorno.

## Instalación y configuración

```bash
# 1. Clonar el repositorio
git clone https://github.com/jdcg5299/agente_sgsst.git
cd Agente_SGSST

# 2. Crear el entorno virtual e instalar dependencias
uv sync

# 3. Configurar secretos (nunca se versionan)
cp data/contexto_empresa_template.json data/contexto_empresa.json
# Crear .env (ver sección siguiente)
```

El contexto de empresa también se captura de forma interactiva la primera vez que se ejecuta la aplicación.

## Configuración de proveedores LLM

Crea un archivo `.env` en la raíz del proyecto:

```bash
LLM_PROVIDER=groq                 # groq | openai | gemini | simulado
GROQ_API_KEY=tu_clave_groq
OPENAI_API_KEY=tu_clave_openai
GEMINI_API_KEY=tu_clave_gemini
```

| Variable | Obligatoria | Descripción |
|---|---|---|
| `LLM_PROVIDER` | No | Proveedor a usar. Si se omite, se detecta por la clave disponible (Groq → OpenAI → Gemini → simulado). `simulado` genera texto de ejemplo sin llamadas externas. |
| `GROQ_API_KEY` | Una de las tres | Clave de Groq (modelo `openai/gpt-oss-120b`). |
| `OPENAI_API_KEY` | Una de las tres | Clave de OpenAI (modelo `gpt-4o`). |
| `GEMINI_API_KEY` | Una de las tres | Clave de Google Gemini (API HTTP; modelo por defecto `gemini-2.5-flash`, configurable con `GEMINI_MODEL`). |

**Sin ninguna clave** (y sin `LLM_PROVIDER`) el agente opera en **modo simulado**: genera contenido de ejemplo para validar el flujo sin consumir API; cada documento lleva el aviso "DEMOSTRACIÓN — documento no válido".

**Si se configura un proveedor y falla** (clave ausente o inválida, límite de uso, sin conexión) el documento **no se genera** y se muestra el error; nunca se rellena con texto simulado.

## Uso

### A. Interfaz web (Streamlit) — recomendada para la mayoría de usuarios

```bash
uv run streamlit run app.py
```

La app web cubre todo el flujo en 3 secciones: configuración de empresa (logo, datos legales, riesgo ARL I–V, trabajadores), diagnóstico FT-SST-001 con puntaje ponderado (obligatorio antes de generar) y generación de documentos (integral o individual, por numeral).

### B. Línea de comandos (CLI)

```bash
# Con el paquete instalado (recomendado)
uv run agente-sgsst

# Alternativa directa
uv run python -m agente_sgsst.main
```

El flujo automático ejecuta: ingesta de datos (si no existen) → diagnóstico inicial (paso 1) → menú principal.

```
============================================================
     AGENTE SG-SST - MENÚ PRINCIPAL
============================================================
1. Generar Sistema Integral Completo
2. Generar Documento Individual (Bajo Demanda)
3. Listar Documentos Disponibles
4. Actualizar Datos de la Empresa
5. Ver Estado Actual
0. Salir
------------------------------------------------------------
```

## Estructura de salida (PHVA)

Cada documento se guarda en **Word (.docx) o Excel (.xlsx)** en la carpeta PHVA que le asigna el catálogo, con nombre corto `FT-SST-XXX_Nombre.ext`:

```
sistema_gestion/
├── 01_PLANEAR/
│   ├── 1.1_Recursos/
│   └── 1.2_Gestion_Integral/
├── 02_HACER/
│   ├── 2.1_Gestion_Salud/
│   ├── 2.2_ATEL/
│   ├── 2.3_Peligros_Riesgos/
│   ├── 2.4_Operacion_Seguridad/
│   └── 2.5_Emergencias/
├── 03_VERIFICAR/
│   └── 3.1_Verificacion/
├── 04_ACTUAR/
│   └── 4.1_Mejoramiento/
└── 99_INFORMES_EJECUTIVOS/         # Diagnóstico FT-SST-001 (.xlsx + .md vista previa), INF-01, INF-02
```

## Catálogo de documentos

El catálogo vive en `src/agente_sgsst/domain/data/catalogo_entregables.json` (cargado por `domain/catalogo.py`) y se aprobó en [`tasks/catalogo_propuesto.md`](tasks/catalogo_propuesto.md), donde está la tabla completa de los 60 entregables. Reglas:

- **Clave = numeral** del instrumento oficial; los informes complementarios usan `INF-01` e `INF-02`.
- **Tipo**: Excel si la columna L del `.xls` dice Excel (27); Word si dice Word o está vacía (33).
- **Códigos**: FT-SST-001 es la evaluación inicial (2.3.1), FT-SST-002 el acta del responsable (1.1.1); el resto sigue el orden de los numerales (FT-SST-003 a FT-SST-062).
- **Por capítulo**: Cap. I = 7 numerales + 2.3.1 + 2 informes (10); Cap. II = 21 + 3 (24); Cap. III = 62.

`docs/catalogo_documental.md` es histórico y no se usa.

## Comandos rápidos con Make

Todas las ejecuciones comunes están en el [`Makefile`](Makefile) (GNU Make; en Windows: `choco install make`). El shell se resuelve solo: cmd en Windows, sh en Linux/CI.

| Comando | Acción |
|---|---|
| `make install` | Instala dependencias (`uv sync`) |
| `make test` | Ejecuta la suite de pytest |
| `make web` | Lanza la interfaz web Streamlit → http://localhost:8501 |
| `make cli` | Lanza el menú CLI interactivo |
| `make demo` | Regenera el diagnóstico DEMO de validación (no toca datos reales) |
| `make lint` | Verifica estilo con ruff (`ruff check .`) |
| `make lint-format` | Verifica formato con ruff (`ruff format --check .`) |
| `make docker-build` / `make docker-up` | Construye / levanta el contenedor |
| `make build` | Empaqueta con `uv build` |
| `make clean` | Elimina caches y artefactos de build (Windows) |

## Pruebas

```bash
uv run pytest        # o: make test
uv run ruff check .  # o: make lint
```

La suite (323 tests al 2026-12-06) cubre:

- **`tests/domain/`** (139) → clasificación, motor de ponderación, fidelidad del diagnóstico y del catálogo contra el `.xls` oficial.
- **`tests/generation/`** (32) → registro de prompts por numeral, datos verificados y reglas contra nombres inventados, ubicación de `master_prompts.md` y cliente LLM (errores explícitos, reintentos 429, Gemini por HTTP).
- **`tests/rendering/`** (95) → diagnóstico .xlsx, Word con plantilla sin datos de terceros, Excel de entregables, tablas y bordes, tabla de resultados, formato (Arial 12, Markdown interpretado, listas y numeración).
- **`tests/generador/`** (27) → catálogo expuesto, filtrado por capítulo, contenido completo, marca de demostración, fallos sin documentos de relleno.
- **`tests/empresa/`** (13) → contexto, riesgo ARL canónico, capítulo sin valor por defecto, rutas.
- **`tests/cli/`** (12) → RUT, CLI único y actualización de datos; **`tests/interfaz/`** (5) → pruebas de humo de la web.

Cada fix del backlog en [`docs/CONSTITUTION.md` §5](docs/CONSTITUTION.md) exige un test que reproduzca el bug original antes de la corrección (definición de "hecho", §9).

## Docker

La imagen arranca la **interfaz web** (Streamlit) en el puerto 8501:

```bash
# Construir y levantar (web en http://localhost:8501)
docker compose up -d --build

# Alternativa: CLI interactiva dentro del contenedor
docker compose run --rm agente-sgsst python -m agente_sgsst.main
```

El `docker-compose.yml` monta `.env`, `data/` y `sistema_gestion/`, y publica el puerto solo en `127.0.0.1` (esta PC).

## Despliegue para el cliente (Opción A — local)

Para entregar la aplicación a un cliente que la ejecutará en un computador propio:

1. Copie al equipo del cliente el directorio del proyecto (o la imagen) con:
   `Dockerfile`, `docker-compose.yml`, `.env.example`, `app.py`, `src/`, `data/`,
   `scripts/`, `instalar_agente_sgsst.bat` y `MANUAL_CLIENTE.md`.
2. En el equipo del cliente: doble clic en `instalar_agente_sgsst.bat`
   (requiere [Docker Desktop](https://www.docker.com/products/docker-desktop/)).
   Construye la imagen, crea `.env` desde `.env.example` y abre `http://localhost:8501`.
3. El cliente añade su propia `GROQ_API_KEY` en `.env` (sin clave opera en modo
   simulado, solo para demostración).
4. Respaldos: copiar periódicamente `data\` y `sistema_gestion\`.

Instrucciones de operación para el cliente: [`MANUAL_CLIENTE.md`](MANUAL_CLIENTE.md).

## Seguridad y secretos

En cumplimiento del Principio X de [`docs/CONSTITUTION.md`](docs/CONSTITUTION.md), **nunca se versionan**:

- `.env` (claves de API y proveedor LLM)
- documentos reales con datos personales en `docs/` (p. ej. actas firmadas)
- `data/contexto_empresa.json` (NIT y datos reales de la empresa)
- `sistema_gestion/` (documentos generados con datos de empresa)

El `.gitignore` los excluye explícitamente. No ejecutes `git add -A` sin revisar antes `git status`.

## Proyectos pendientes

Los hallazgos 5.1–5.29 de [`docs/CONSTITUTION.md` §5](docs/CONSTITUTION.md) están resueltos, salvo:

- **Google Drive (5.27)**: no desarrollado ni validado; retirado de la etapa 1 junto con su código y dependencias. Requiere su propia especificación.
- **Servicio del consultor (etapa 2, 5.28)**: varias empresas con datos y documentos aislados. Las rutas ya están centralizadas en `rutas.py`.
- **Verificación en equipo limpio (CE-14)**: instalar con `instalar_agente_sgsst.bat` en un PC con Docker Desktop y recorrer el flujo completo.

## Licencia

Proyecto privado — uso interno. Autor: **Julian Correa**.