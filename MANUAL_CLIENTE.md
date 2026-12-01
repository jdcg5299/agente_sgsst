# Manual del Cliente — Agente SG-SST (Decreto 1072 / Res. 0312)

> Versión de entrega: **v0.2.0** — Modo de instalación: **A (local, con Docker)**.

Este manual explica cómo instalar y usar el Agente SG-SST en el computador de
la empresa. No se requiere conexión a internet permanente, excepto cuando se
generan documentos con IA (API key) o se sincroniza Google Drive.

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
> **modo simulado** (contenido de ejemplo). Para generar documentos reales,
> cree su clave en la sección 5.

## 3. Dónde quedan los archivos

| Carpeta | Contenido |
|---|---|
| `data\contexto_empresa.json` | Datos de la empresa y avance del diagnóstico |
| `sistema_gestion\` | Todo lo generado (estructura PHVA: documentos, informes) |
| `sistema_gestion\99_INFORMES_EJECUTIVOS\` | Diagnóstico `Resolucion_0312.{md,xlsx}` |
| `.env` | Su clave de IA (no debe compartirse) |

**Respaldos:** copie periódicamente las carpetas `data` y `sistema_gestion`
a una USB o al Google Drive de la empresa. Son el corazón del sistema.

## 4. Uso de la aplicación (4 secciones)

1. **Configuración de Empresa** — cargo el logo, los datos legales, la clase
   de riesgo ARL (I–V) y el número de trabajadores. La aplicación clasifica
   automáticamente el capítulo aplicable del Decreto 1072.
2. **Diagnóstico Inicial (FT-SST-001)** — se marcan los ítems aplicables como
   **C** (cumple), **NC** (no cumple) o **NA** (no aplica; exige justificación).
   Al calcular, se obtiene el puntaje y el archivo **Excel** oficial (11 columnas,
   Res. 0312) se puede descargar con un clic.
3. **Generación de Documentos** — genera todos los documentos del SG-SST o uno
   individual. Cada documento sale en formato **FT-SST-002** (Word `.docx`, con
   el logo y la tabla de control).
4. **Google Drive** — sube la estructura PHVA generada a Google Drive
   (requiere credenciales, sección 6).

## 5. Conectar su propia clave de IA (opcional, recomendado)

1. Cree una API key en el proveedor que prefiera, por ejemplo en
   **Groq Cloud** (<https://console.groq.com/keys>) — cuenta gratuita con límite
   diario.
2. En la carpeta de la aplicación, abra el archivo `.env` con el Bloc de notas.
3. Escriba su clave: `GROQ_API_KEY=su_clave_aqui` (sin comillas).
4. Guarde, cierre y vuelva a ejecutar `instalar_agente_sgsst.bat`.

Sin clave, la app sigue funcionando (modo simulado) para revisar el flujo.

## 6. Google Drive (opcional)

En esta instalación (Docker) la app **no puede autorizar Google Drive por sí
misma**: la autorización de Google abre el navegador y espera la respuesta en el
mismo equipo donde corre la app, y eso no es posible dentro del contenedor. Por
eso, en la sección 4 de la web el botón **Sincronizar** aparece deshabilitado
con una explicación. La app nunca muestra una sincronización como completada si
no subió los archivos.

Opciones para respaldar en Drive:

1. **Recomendada: Google Drive para escritorio.** Instale la aplicación oficial
   de Google Drive en este equipo y agregue la carpeta `sistema_gestion` como
   carpeta sincronizada. Todo documento que genere la app se sube solo, sin
   configurar credenciales.
2. **Sincronización desde la app (soporte técnico).** El implementador coloca en
   la carpeta de la aplicación el archivo **`credentials.json`** (credenciales
   OAuth del proyecto Google Cloud de su empresa) y un **`token.pickle`**
   autorizado una sola vez, con la cuenta de Google de la empresa, desde un equipo con Python
   (`uv run python -m agente_sgsst.main`, opción 6). Con ese token la app sí
   sincroniza dentro de Docker y lo renueva sola.

## 7. Si algo no funciona

- **No abre la página** → confirme que Docker Desktop está en ejecución y
  vuelva a ejecutar el `.bat`.
- **Documentos con el aviso "Modo Simulación"** → el `.env` no tiene API key
  (sección 5); ese contenido es solo de demostración.
- **El botón de Google Drive está deshabilitado** → es lo esperado en la
  instalación Docker sin `token.pickle`; lea el aviso de la sección 4 y la
  sección 6 de este manual.
- **La generación se detiene con un error de la IA** → la app no entrega
  documentos de relleno: revise la clave del `.env` (sección 5) o espere unos
  minutos si el mensaje habla de límite de uso.

Para soporte, contacte a su implementador indicando los mensajes en la
consola de Docker (ventana negra del `.bat`).