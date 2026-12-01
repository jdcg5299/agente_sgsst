# CATÁLOGO MAESTRO DE DOCUMENTOS SG-SST (RESOLUCIÓN 0312 DE 2019)

> **⚠️ DOCUMENTO HISTÓRICO — NO USAR (2026-11-30).** Este catálogo quedó desfasado respecto a los numerales del instrumento oficial (hallazgo 5.18 de `docs/CONSTITUTION.md`). El catálogo vigente es `src/agente_sgsst/domain/data/catalogo_entregables.json`, aprobado en `tasks/catalogo_propuesto.md`.


Este catálogo define la estructura, ubicación y requerimientos para la generación de cada uno de los estándares exigidos por la normatividad colombiana en el SG-SST.

## Convenciones
- **ID:** Código único para referencia interna.
- **Fase PHVA:** Ciclo al que pertenece.
- **Ruta Carpeta:** Ubicación predeterminada dentro de la estructura `01_PLANEAR`, `02_HACER`, etc.
- **Inputs:** Datos específicos (adicionales a los básicos de la empresa) necesarios para generar el documento.

| ID | Estándar | Nombre del Documento | Fase PHVA | Ruta Carpeta | Inputs Adicionales |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **D-001** | 1.1.1 | Acta de asignación del responsable SST | PLANEAR | 1.1_Recursos | Nombre, CC, Formación del Responsable |
| **D-002** | 1.1.2 | Manual de funciones con responsabilidades SST | PLANEAR | 1.1_Recursos | Perfiles de cargo de la empresa |
| **D-003** | 1.1.3 | Presupuesto anual de SST | PLANEAR | 1.1_Recursos | Monto total y rubros principales |
| **D-004** | 1.1.4 | Certificado de afiliación al Sistema de Seguridad Social | PLANEAR | 1.1_Recursos | ARL, EPS y Fondo de Pensiones |
| **D-005** | 1.1.5 | Identificación de trabajadores de alto riesgo | PLANEAR | 1.1_Recursos | Lista de trabajadores y actividades |
| **D-006** | 1.1.6 | Acta de conformación y reuniones COPASST | PLANEAR | 1.1_Recursos | Nombres de integrantes y fechas |
| **D-007** | 1.1.7 | Registro capacitación COPASST | PLANEAR | 1.1_Recursos | Temas impartidos |
| **D-008** | 1.1.8 | Acta conformación Comité Convivencia Laboral | PLANEAR | 1.1_Recursos | Nombres de integrantes y fechas |
| **D-009** | 1.2.1 | Programa de capacitación anual | PLANEAR | 1.1_Recursos | Temas prioritarios (de la Matriz IPARV) |
| **D-010** | 1.2.2 | Formato de inducción y reinducción | PLANEAR | 1.1_Recursos | Contenido técnico de la inducción |
| **D-011** | 1.2.3 | Certificados curso 50 horas | PLANEAR | 1.1_Recursos | Nombres de personas capacitadas |
| **D-012** | 2.1.1 | Política de SST | PLANEAR | 1.2_Gestion_Integral | Compromisos específicos |
| **D-013** | 2.2.1 | Fichas de objetivos de SST | PLANEAR | 1.2_Gestion_Integral | Metas cuantitativas |
| **D-014** | 2.3.1 | Evaluación Inicial SG-SST (FT-SST-001) | PLANEAR | 1.2_Gestion_Integral | (Autogenerado desde diagnóstico) |
| **D-015** | 2.4.1 | Plan Anual de Trabajo | PLANEAR | 1.2_Gestion_Integral | Cronograma y responsables |
| **D-016** | 2.5.1 | Procedimiento de archivo y retención | PLANEAR | 1.2_Gestion_Integral | Tiempo de retención (20 años) |
| **D-017** | 2.6.1 | Informe rendición de cuentas | PLANEAR | 1.2_Gestion_Integral | Logros del periodo |
| **D-018** | 2.7.1 | Matriz de requisitos legales | PLANEAR | 1.2_Gestion_Integral | Normas aplicables |
| **D-019** | 2.8.1 | Procedimiento de comunicación | PLANEAR | 1.2_Gestion_Integral | Canales de comunicación |
| **D-020** | 2.9.1 | Procedimiento de adquisiciones | PLANEAR | 1.2_Gestion_Integral | Criterios de evaluación |
| **D-021** | 2.10.1 | Procedimiento de contratistas | PLANEAR | 1.2_Gestion_Integral | Requisitos SST exigidos |
| **D-022** | 2.11.1 | Procedimiento gestión del cambio | PLANEAR | 1.2_Gestion_Integral | Descripción del cambio |
| **D-023** | 3.1.1 | Profesiogramas y exámenes médicos | HACER | 2.1_Gestion_Salud | Perfiles de cargo |
| **D-024** | 3.1.2 | Procedimiento custodia historias clínicas | HACER | 2.1_Gestion_Salud | IPS prestadora |
| **D-025** | 3.1.3 | Informe diagnóstico de salud | HACER | 2.1_Gestion_Salud | Informe de ARL/IPS |
| **D-026** | 3.1.4 | Programa medicina preventiva | HACER | 2.1_Gestion_Salud | Actividades de P y P |
| **D-027** | 3.1.5 | Perfiles de cargo (detallados) | HACER | 2.1_Gestion_Salud | Funciones y tareas |
| **D-028** | 3.1.6 | Actas seguimiento recomendaciones | HACER | 2.1_Gestion_Salud | Restricciones médicas |
| **D-029** | 3.1.7 | Programa estilos de vida saludable | HACER | 2.1_Gestion_Salud | Actividades (pausas, etc.) |
| **D-030** | 3.1.8 | Plan saneamiento (Agua, residuos) | HACER | 2.1_Gestion_Salud | Contratos aseo/lavado tanques |
| **D-031** | 3.1.9 | PGIR (Residuos) | HACER | 2.1_Gestion_Salud | Clase de residuos |
| **D-032** | 3.2.1 | Formato reporte ATEL | HACER | 2.2_ATEL | Datos del evento |
| **D-033** | 3.2.2 | Informe investigación ATEL | HACER | 2.2_ATEL | Descripción del evento |
| **D-034** | 3.2.3 | Matriz estadística ATEL | HACER | 2.2_ATEL | Datos mensuales |
| **D-035** | 3.3.1 - 3.3.6 | Indicadores de frecuencia, severidad, etc. | HACER | 2.2_ATEL | Fórmulas y valores |
| **D-036** | 4.1.1 | Matriz IPARV (GTC 45) | HACER | 2.3_Peligros_Riesgos | Peligros identificados |
| **D-037** | 4.1.2 | Registro participación en IPARV | HACER | 2.3_Peligros_Riesgos | Actas de reunión |
| **D-038** | 4.1.3 | Inventario sustancias químicas | HACER | 2.3_Peligros_Riesgos | Fichas técnicas/MSDS |
| **D-039** | 4.1.4 | Informe mediciones ambientales | HACER | 2.3_Peligros_Riesgos | Resultados técnicos |
| **D-040** | 4.2.1 | Plan de medidas de prevención | HACER | 2.4_Operacion_Seguridad | Jerarquía de controles |
| **D-041** | 4.2.2 | Plan de inspecciones | HACER | 2.4_Operacion_Seguridad | Cronograma |
| **D-042** | 4.2.3 | Programa mantenimiento | HACER | 2.4_Operacion_Seguridad | Inventario equipos |
| **D-043** | 4.2.4 | Formato entrega EPP | HACER | 2.4_Operacion_Seguridad | Inventario EPP |
| **D-044** | 4.2.5 | Plan de Emergencias | HACER | 2.4_Operacion_Seguridad | Análisis vulnerabilidad |
| **D-045** | 4.2.6 | Acta conformación brigada | HACER | 2.4_Operacion_Seguridad | Nombres brigadistas |
| **D-046** | 4.2.7 | Informe simulacro | HACER | 2.4_Operacion_Seguridad | Fecha y resultados |
| **D-047** | 4.2.8 | Permisos trabajo alto riesgo | HACER | 2.4_Operacion_Seguridad | Tipo de tarea |
| **D-048** | 4.2.9 | Procedimientos trabajo seguro (PETS) | HACER | 2.4_Operacion_Seguridad | Tareas críticas |
| **D-049** | 4.2.10 | Plan estratégico seguridad vial (PESV) | HACER | 2.4_Operacion_Seguridad | Parque automotor |
| **D-050** | 5.1.1 | Fichas indicadores | VERIFICAR | 3.1_Verificacion | Fórmulas y metas |
| **D-051** | 5.1.2 | Plan programa auditoría | VERIFICAR | 3.1_Verificacion | Auditor responsable |
| **D-052** | 5.1.3 | Acta auditoría con COPASST | VERIFICAR | 3.1_Verificacion | Hallazgos |
| **D-053** | 5.1.4 | Informe revisión por la dirección | VERIFICAR | 3.1_Verificacion | Análisis gerencial |
| **D-054** | 6.1.1 | Procedimiento acciones correctivas | ACTUAR | 4.1_Mejoramiento | Formato APCM |
| **D-055** | 6.1.2 | Registro seguimiento acciones | ACTUAR | 4.1_Mejoramiento | Eficacia medida |
| **D-056** | 6.1.3 | Plan mejoramiento (hallazgos MinTrabajo) | ACTUAR | 4.1_Mejoramiento | Hallazgos |
| **D-057** | 6.1.4 | Informe mejoramiento continuo | ACTUAR | 4.1_Mejoramiento | Análisis PHVA |
| **D-058** | N/A | Informe de Gestión (Resumen) | 99_INFORMES | 99_INFORMES_EJECUTIVOS | Datos generales |
| **D-059** | N/A | Informe Rendición Cuentas Ejecutivo | 99_INFORMES | 99_INFORMES_EJECUTIVOS | Datos generales |
| **D-060** | N/A | Diagnóstico Inicial SG-SST (Completo) | 99_INFORMES | 99_INFORMES_EJECUTIVOS | Resultados finales |

---
*Este catálogo es la base para la generación de cualquier documento del SG-SST.*
