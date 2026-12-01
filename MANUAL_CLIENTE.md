# Manual del Cliente — Agente SG-SST (Decreto 1072 / Res. 0312)

> Versión de entrega: **v0.2.0** — Modo de instalación: **A (local, con Docker)**.

Este manual explica cómo instalar y usar el Agente SG-SST en el computador de
la empresa. No se requiere conexión a internet permanente, excepto cuando se
generan documentos con IA (API key).

---

## 1. Requisitos del equipo

- Windows 10/11 de 64 bits (o Linux).
- **Docker Desktop** instalado y en marcha.
  - Descarga: <https://www.docker.com/products/docker-desktop/>
  - Después de instalarlo, ábralo una vez y acepte el acuerdo; espere a que
    aparezca "Engine running".
- 4 GB de RAM libres recomendados.

## 2. Instalación (una sola vez)

1. Descomprima el paquete recibido (por ejemplo en `C:\Agente_SGSST`).
2. Doble clic sobre **`instalar_agente_sgsst.bat`**.
3. Se descargará la imagen (solo la primera vez, puede tardar varios minutos).
4. Al terminar se abre el navegador en **http://localhost:8501**.

Para volver a arrancar la aplicación los siguientes días, solo repita el
clic en `instalar_agente_sgsst.bat` (o use Docker Desktop).

> Si el script no encuentra una clave de IA, la aplicación arranca en
> **modo demostración** (contenido de ejemplo, marcado "DEMOSTRACIÓN — documento no válido"). Para generar documentos reales,
> cree su clave en la sección 5.

## 3. Dónde quedan los archivos

| Carpeta | Contenido |
|---|---|
| `data\contexto_empresa.json` | Datos de la empresa y avance del diagnóstico |
| `sistema_gestion\` | Todo lo generado (estructura PHVA: documentos, informes) |
| `sistema_gestion\99_INFORMES_EJECUTIVOS\` | Diagnóstico `Resolucion_0312.{md,xlsx}` |
| `.env` | Su clave de IA (no debe compartirse) |

**Respaldos:** copie periódicamente las carpetas `data` y `sistema_gestion`
a una USB o a otra ubicación segura de la empresa. Son el corazón del sistema.

## 4. Uso de la aplicación (3 secciones)

1. **Configuración de Empresa** — cargue el logo, los datos legales, la clase
   de riesgo ARL (I a V) y el número de trabajadores. Con eso la app determina
   automáticamente el capítulo aplicable de la Resolución 0312 de 2019
   (I: 7 estándares, II: 21, III: 60).
2. **Diagnóstico Inicial (FT-SST-001)** — se marcan los ítems aplicables como
   **C** (cumple), **NC** (no cumple) o **NA** (no aplica; exige justificación).
   Al calcular, se obtiene el puntaje y el archivo **Excel** oficial (Res. 0312)
   se puede descargar con un clic. **Este paso es obligatorio antes de generar
   documentos:** el informe de evaluación inicial (2.3.1) y los informes de
   gestión y de rendición de cuentas toman sus puntajes de estas calificaciones.
3. **Generación de Documentos** — genera todos los documentos del capítulo o
   uno individual. Hay un documento por cada numeral de la Resolución 0312
   (60 en total, más 2 informes complementarios), en **Word** o **Excel** según
   el instrumento oficial, con el diseño FT-SST-002 y los datos de su empresa.
   Cada documento se elige por su numeral (por ejemplo, `4.2.5`).
   - Capítulo I: 10 documentos · Capítulo II: 24 · Capítulo III: 62.
   - Los campos de firma sin dato quedan en blanco para diligenciarlos a mano.
   - Si la IA falla, **no se genera el documento** y se muestra el motivo.

## 5. Conectar su propia clave de IA (opcional, recomendado)

1. Cree una API key en el proveedor que prefiera, por ejemplo en
   **Groq Cloud** (<https://console.groq.com/keys>) — cuenta gratuita con límite
   diario.
2. En la carpeta de la aplicación, abra el archivo `.env` con el Bloc de notas.
3. Escriba su clave: `GROQ_API_KEY=su_clave_aqui` (sin comillas).
4. Guarde, cierre y vuelva a ejecutar `instalar_agente_sgsst.bat`.

Sin clave, la app sigue funcionando en modo demostración para revisar el flujo; esos documentos dicen
"DEMOSTRACIÓN — documento no válido" y no deben usarse.

## 6. Si algo no funciona

- **No abre la página** → confirme que Docker Desktop está en ejecución y
  vuelva a ejecutar el `.bat`.
- **Documentos con el aviso "DEMOSTRACIÓN — documento no válido"** → el `.env` no tiene API key
  (sección 5); ese contenido es solo de demostración.
- **No deja generar documentos** → complete los datos de la empresa
  (sección 1 de la app) y guarde las calificaciones del diagnóstico (sección 2).
- **La generación se detiene con un error de la IA** → la app no entrega
  documentos de relleno: revise la clave del `.env` (sección 5) o espere unos
  minutos si el mensaje habla de límite de uso.

Para soporte, contacte a su implementador indicando los mensajes en la
consola de Docker (ventana negra del `.bat`).