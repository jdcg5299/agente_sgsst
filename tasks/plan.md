# Plan de implementación — Agente SG-SST (etapa 1: instalación del cliente)

> **Fuente:** `SPEC.md` v0.3 · **Fecha:** 2026-11-30 · **Estado:** APROBADO (2026-11-30)
> **Alcance:** corregir los hallazgos 5.18–5.29 y cumplir CE-1 a CE-15 (excepto CE-10, que es de la etapa 2).
> La lista de tareas está en `tasks/todo.md`.

---

## 1. Componentes y dependencias

```
Fase 0  Línea base limpia ──────────────┐
                                        ▼
Fase 1  Plantilla sin datos personales ─┬─► Fase 3  Catálogo desde el .xls ──► Fase 4  Generación honesta
Fase 2  Empresa coherente ──────────────┘          (punto de control: tabla        │
                                                    de 60 entregables)             ▼
                                                                         Fase 5  CLI único
                                                                         Fase 6  Drive en Docker
                                                                                   ▼
                                                                         Fase 7  Docs y cierre
```

| Fase | Hallazgos | Criterios | Módulos | Por qué en este orden |
|---|---|---|---|---|
| 0. Línea base limpia | 5.25 | CE-13 | `distribucion` | Sin CI en verde no hay forma de saber si un cambio rompe algo. Además hay 17 archivos sin commitear en `main`. |
| 1. Plantilla sin datos personales | 5.19 | CE-7 | `documentos` | P0 de privacidad, pequeño y aislado. Todo documento que se genere después ya sale limpio. |
| 2. Empresa coherente | 5.20, 5.21 | CE-9, CE-11, CE-12 | `empresa`, `interfaz` | El catálogo filtra por capítulo; el capítulo debe venir de datos válidos, sin valores por defecto. |
| 3. Catálogo desde el `.xls` | 5.18, 5.23 | CE-4, CE-5, CE-6 | `catalogo`, `generacion`, `documentos` | Es el P0 de fondo. Requiere que usted revise la tabla de 60 entregables antes de codificar. |
| 4. Generación honesta | 5.22 | CE-8 | `generacion`, `documentos`, `interfaz` | Toca las mismas funciones que la fase 3; hacerlo después evita conflictos. |
| 5. CLI único | 5.24 | — | `interfaz` | Menor; mejor después de que el orquestador quede estable. |
| 6. Drive en Docker | 5.27 | CE-15 | `drive` | Se verifica con la app ya corregida. **Resultado:** retirado de la etapa 1 (S-13). |
| 7. Documentación y cierre | 5.26, 5.29 | CE-1–CE-3, CE-14 | docs, `distribucion` | Documenta lo que quedó, no lo que se planea. |

## 2. Decisiones técnicas

1. **Clave del catálogo = numeral del `.xls`** (p. ej. `"4.2.5"`), no `D-0xx`. Elimina de raíz el desfase de 5.18: el numeral ya no puede quedar "corrido" respecto al nombre.
2. **Datos del catálogo en `src/agente_sgsst/domain/data/catalogo_entregables.json`**: numeral, nombre del entregable, tipo (`word`/`excel`), carpeta PHVA y código FT-SST. Un test lo contrasta celda a celda contra la columna L del `.xls`, igual que `test_fidelidad_instrumento.py`.
3. **Códigos FT-SST:** se conservan FT-SST-001 (diagnóstico) y FT-SST-002 (acta del responsable, 1.1.1). Los demás se asignan en el orden de los numerales. La asignación final se revisa en la tabla del punto de control.
4. **Bloques de `docs/master_prompts.md`** pasan de `[D-001]` a `[1.1.1]`, etc. Los bloques sin equivalente usan `[GENERICO]` / `[EXCEL]` como hoy.
5. **2.3.1 (CE-5):** el Word se arma con los resultados del motor `ponderacion` (puntaje total, nivel Art. 27, puntaje por estándar). La IA solo redacta texto de contexto y no recibe instrucciones de producir cifras.
6. **Plantilla FT-SST-002:** los campos variables se marcan como `{{campo}}` (p. ej. `{{nombre_documento}}`, `{{codigo}}`, `{{fecha}}`, `{{elaboro}}`). El generador reemplaza cada marca con el dato o la deja en blanco. El código ancla a las marcas, nunca a textos de personas.
7. **Fallo de la IA:** `LLMClient` lanza `LLMCallError` en vez de devolver texto simulado. El modo `simulado` solo se usa cuando el proveedor configurado es `simulado`.
8. **Rutas:** un módulo `src/agente_sgsst/rutas.py` expone `ruta_contexto()` y `ruta_salida()`. En la etapa 2 se cambiará solo ese módulo.

## 3. Riesgos y mitigación

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Sacar el acta de git **no la borra del historial** (los commits anteriores la conservan). | Los datos personales siguen recuperables si el repositorio se comparte. | En la fase 1 se saca del índice. Limpiar el historial (`git filter-repo`) reescribe todos los commits y exige *force push*: se decide aparte y solo con su autorización. |
| Cambiar la clave del catálogo rompe a quien consuma `D-0xx` (app, CLI, prompts, tests). | Regresiones amplias. | La fase 3 se divide en tareas pequeñas; las pruebas de catálogo se escriben primero. |
| Editar la plantilla `.docx` por código altera el diseño (márgenes, fuentes). | Documentos con formato distinto al de referencia. | Script reproducible con `python-docx` y comparación de márgenes y fuentes antes y después, más revisión visual suya. |
| Nombres de entregables mal elegidos. | Documentos que no responden al numeral. | Punto de control obligatorio: usted aprueba la tabla de 60 antes de la tarea 3.2. |
| Algún contexto guardado lleva el riesgo ARL como entero. | La web falla al abrirlo. | La lectura acepta entero o romano y normaliza; la escritura siempre guarda romano. |
| OAuth de Drive inviable en Docker. | CE-15 no se cumple. | Si no hay alternativa simple, se deshabilita en la UI en modo Docker y se documenta. |

## 4. Paralelismo

- Las fases 1 y 2 son independientes entre sí; ambas dependen solo de la fase 0.
- La **tarea 3.1** (tabla para revisión) puede empezar en cuanto termine la fase 0. Mientras usted la revisa, se avanza con las fases 1 y 2.
- La fase 4 espera a la fase 3 (comparten `generador.py`). Las fases 5 y 6 pueden ir en cualquier orden.

## 5. Puntos de control

| Después de | Verificación | Quién |
|---|---|---|
| Fase 0 | `ruff check`, `ruff format --check` y `pytest` en verde | Automático |
| Tarea 3.1 | Tabla de 60 entregables aprobada | **Usted** |
| Fase 3 | CE-4, CE-5, CE-6 en verde; generación Cap. I, II y III en modo `simulado` | Automático + revisión manual |
| Fase 4 | Con una API key inválida, la web muestra el error y no crea archivos | Manual |
| Fase 7 | CE-14 en una máquina limpia con Docker Desktop | **Usted** |

## 6. Forma de trabajo

- Una rama por tarea o grupo pequeño de tareas (`fix/5.19-plantilla`, `feat/5.18-catalogo-xls`, …), creada desde `main`.
- TDD: primero el test que reproduce el hallazgo, luego el arreglo.
- Antes de cada commit: `uv run ruff check . && uv run ruff format --check . && uv run pytest -q`.
- **Commits:** solo en ramas de feature y con su autorización. Nunca *push* ni *merge* a `main` sin que usted lo pida.
