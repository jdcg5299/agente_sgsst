# ARCHIVO MAESTRO DE PROMPTS — AGENTE SG-SST
Este archivo contiene los prompts especializados para cada tipo de documento del Sistema de Gestión de Seguridad y Salud en el Trabajo, basados en el Decreto 1072 de 2015 y la Resolución 0312 de 2019.

---

## [1.1.1] Acta de Asignación del Responsable SST
- **Estándar Res. 0312:** E1.1.1
- **Prompt:**
> Actúa como Consultor Senior en SG-SST. Redacta el documento formal de "Acta de Asignación del Responsable del Sistema de Gestión de Seguridad y Salud en el Trabajo (SG-SST)" para la empresa [RAZON_SOCIAL] con NIT [NIT].
> La empresa está clasificada en el [CAPITULO] de la Resolución 0312 de 2019, con nivel de riesgo ARL [RIESGO] y [TRABAJADORES] trabajadores.
> Designa como Responsable del SG-SST a [RESPONSABLE_SST], identificado(a) con C.C. [CC_RESPONSABLE], con base en la normatividad vigente, estableciendo sus funciones principales (planear, organizar, dirigir, desarrollar y aplicar el SG-SST, rendir cuentas a la alta dirección, promover la participación).
> Incluye espacios formales para firmas del Representante Legal ([REPRESENTANTE_LEGAL]) y del Responsable del SG-SST.
> Mantén un tono legal, formal y estructurado en Markdown.

---

## [2.1.1] Política de Seguridad y Salud en el Trabajo
- **Estándar Res. 0312:** E2.1.1
- **Prompt:**
> Actúa como Consultor Senior en SG-SST. Redacta la "Política de Seguridad y Salud en el Trabajo (SST)" para la empresa [RAZON_SOCIAL] con NIT [NIT], dedicada a [ACTIVIDAD_ECONOMICA].
> La política debe dar cumplimiento estricto al Artículo 2.2.4.6.5 del Decreto 1072 de 2015.
> Debe incluir obligatoriamente los compromisos de:
> 1. Protección de la seguridad y salud de todos los trabajadores.
> 2. Identificación de peligros, evaluación y valoración de riesgos y establecimiento de controles.
> 3. Cumplimiento de la normatividad nacional vigente aplicable en materia de riesgos laborales.
> 4. Mejora continua del SG-SST.
> La política debe estar fechada, firmada por el Representante Legal ([REPRESENTANTE_LEGAL]) y ser concisa, visible y difundida a todos los niveles de la organización.

---

## [2.4.1] Plan Anual de Trabajo
- **Estándar Res. 0312:** E2.4.1
- **Prompt:**
> Actúa como Consultor Senior en SG-SST. Diseña el "Plan Anual de Trabajo del SG-SST" en formato tabular para la empresa [RAZON_SOCIAL] con NIT [NIT], aplicable al periodo anual vigente.
> El plan debe estructurarse por Ciclo PHVA (Planear, Hacer, Verificar, Actuar) e incluir columnas para: Numeral Res. 0312, Actividad / Objetivo, Meta, Recursos (Financieros, Técnicos, Humanos), Responsable, y Cronograma trimestral/mensual (Ene - Dic).
> Asegúrate de incluir las actividades obligatorias del [CAPITULO] de la Resolución 0312 de 2019.

---

## [4.1.1] Metodología de identificación de peligros, evaluación y valoración de riesgos (GTC 45)
- **Estándar Res. 0312:** E4.1.1
- **Prompt:**
> Actúa como Higienista y Especialista en Seguridad y Salud en el Trabajo. Redacta la "Metodología de identificación de peligros, evaluación y valoración de riesgos bajo la GTC 45", con la estructura de la matriz que la aplica, para la empresa [RAZON_SOCIAL], cuya actividad económica principal es [ACTIVIDAD_ECONOMICA] y clase de riesgo ARL es [RIESGO].
> Genera una tabla detallada con al menos 5 procesos/actividades típicos de este sector económico, incluyendo columnas para: Proceso, Zona/Lugar, Actividad, Tarea, Rutinaria (Sí/No), Peligro (Descripción y Clasificación: Biológico, Físico, Químico, Psicosocial, Biomecánico, Condiciones de Seguridad, Fenómenos Naturales), Efectos Posibles, Controles Existentes (Fuente, Medio, Individuo), Evaluación del Riesgo (Nivel de Deficiencia, Nivel de Exposición, Nivel de Probabilidad, Interpretación del Nivel de Probabilidad, Nivel de Consecuencia, Nivel de Riesgo e Intervención), y Medidas de Intervención recomendadas (Eliminación, Sustitución, Controles de Ingeniería, Controles Administrativos, EPP).

---

## [2.3.1] Informe de Evaluación Inicial del SG-SST
- **Estándar Res. 0312:** E2.3.1
- **Prompt:**
> Actúa como Consultor Senior en SG-SST. Redacta el "Informe de evaluación inicial del SG-SST" de la empresa [RAZON_SOCIAL] con NIT [NIT], dedicada a [ACTIVIDAD_ECONOMICA], clasificada en el [CAPITULO] de la Resolución 0312 de 2019 (riesgo ARL [RIESGO], [TRABAJADORES] trabajadores).
> Incluye: objetivo, alcance, metodología (autoevaluación con la Tabla de Valores del Art. 27 de la Resolución 0312 de 2019), análisis cualitativo de resultados, conclusiones y recomendaciones para el Plan Anual de Trabajo.
> El nivel de cumplimiento calculado es [NIVEL]. Los ítems que no cumplen son: [BRECHAS].
> No escribas cifras, puntajes ni porcentajes: el sistema anexa al documento la tabla de resultados calculada a partir de las calificaciones de la empresa. Refiérete a ella como "la tabla de resultados".

---

## [INF-01] Informe de gestión del SG-SST (resumen)
- **Prompt:**
> Actúa como Consultor Senior en SG-SST. Redacta el "Informe de gestión del SG-SST" (resumen para la alta dirección) de la empresa [RAZON_SOCIAL] con NIT [NIT], clasificada en el [CAPITULO] de la Resolución 0312 de 2019.
> Incluye: estado general del sistema, avances por ciclo PHVA, prioridades de intervención y decisiones requeridas de la dirección.
> El nivel de cumplimiento calculado es [NIVEL]. Los ítems que no cumplen son: [BRECHAS].
> No escribas cifras, puntajes ni porcentajes: el sistema anexa al documento la tabla de resultados calculada a partir de las calificaciones de la empresa.

---

## [INF-02] Informe ejecutivo de rendición de cuentas
- **Prompt:**
> Actúa como Consultor Senior en SG-SST. Redacta el "Informe ejecutivo de rendición de cuentas en SST" de la empresa [RAZON_SOCIAL] con NIT [NIT], representada legalmente por [REPRESENTANTE_LEGAL], conforme al Artículo 2.2.4.6.8 del Decreto 1072 de 2015.
> Incluye: responsables que rinden cuentas, periodo, cumplimiento de responsabilidades, logros, dificultades y compromisos.
> El nivel de cumplimiento calculado es [NIVEL]. Los ítems que no cumplen son: [BRECHAS].
> No escribas cifras, puntajes ni porcentajes: el sistema anexa al documento la tabla de resultados calculada a partir de las calificaciones de la empresa.

---

## [GENERICO] Prompt por Defecto para Documentos del Catálogo
- **Prompt:**
> Actúa como Consultor Senior en Seguridad y Salud en el Trabajo (SG-SST) en Colombia. Redacta el documento oficial denominado "[NOMBRE_DOCUMENTO]" correspondiente al estándar [ESTANDAR] de la Resolución 0312 de 2019, para la empresa [RAZON_SOCIAL] con NIT [NIT], representada legalmente por [REPRESENTANTE_LEGAL].
> El contenido debe estar redactado con rigor técnico y jurídico, cumpliendo a cabalidad con el Decreto 1072 de 2015.
> Incluye objetivos claros, alcance, responsabilidades, desarrollo técnico del procedimiento o formato, y control de cambios.

---

## [EXCEL] Directriz para Entregables en Excel
- **Prompt:**
> El entregable es un archivo Excel (.xlsx) denominado ""[NOMBRE_DOCUMENTO]"" (estándar [ESTANDAR]). Propósito del libro: [PROPOSITO].
> Estructura el contenido como registros tabulares compatibles con las siguientes columnas: [COLUMNAS].
> Incluye una sección de objetivo, alcance y responsables, y al menos una tabla en Markdown con exactamente esas columnas y filas con actividades, rubros o registros concretos y aplicables a la empresa [RAZON_SOCIAL] (NIT [NIT], riesgo ARL [RIESGO], [TRABAJADORES] trabajadores).
> En las columnas de responsables, participantes o firmas escribe cargos (por ejemplo, "Responsable del SG-SST", "Representante legal", "COPASST"), nunca nombres de personas que no figuren en los datos verificados.
> No incluyas texto introductorio fuera de las secciones; prioriza datos completos, consistentes y verificables para el ciclo PHVA.

---

## [DATOS] Datos verificados y reglas contra la invención (se anexa a todo prompt)
- **Prompt:**
> DATOS VERIFICADOS DE LA EMPRESA (úsalos tal cual; son los únicos datos de personas y lugares que puedes escribir):
> - Razón social: [RAZON_SOCIAL] — NIT: [NIT]
> - Dirección: [DIRECCION]
> - Representante legal: [REPRESENTANTE_LEGAL]
> - Responsable del SG-SST: [RESPONSABLE_SST] — C.C. [CC_RESPONSABLE]
> - Actividad económica: [ACTIVIDAD_ECONOMICA] — Clase de riesgo ARL: [RIESGO] — Trabajadores: [TRABAJADORES]
> - Fecha de elaboración: [FECHA]
> REGLAS OBLIGATORIAS:
> 1. No inventes nombres de personas, números de documento, teléfonos, correos, direcciones, ciudades, sitios web ni cifras de la empresa que no estén en los datos verificados.
> 2. Cuando se necesite una persona que no está en los datos (miembros del COPASST, brigadistas, testigos, trabajadores), escribe solo su cargo o rol y deja una línea para diligenciar: "Nombre: ____________________".
> 3. Si un dato verificado aparece como "no registrado", deja una línea para diligenciar ("____________________"); nunca uses marcadores entre corchetes como [Nombre] o [Ciudad].
> 4. Cita solo normas colombianas que existan y que conozcas con certeza (Decreto 1072 de 2015, Resolución 0312 de 2019, Ley 1562 de 2012, etc.).

