@echo off
rem ============================================================================
rem  Agente SG-SST - Instalacion y arranque local (Docker)
rem  Uso: doble clic, o desde terminal:  instalar_agente_sgsst.bat
rem ============================================================================
setlocal
chcp 65001 >nul
cd /d "%~dp0"

where docker >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] No se encontro Docker Desktop instalado.
    echo Se abrira la pagina de descarga en su navegador.
    echo Instale Docker Desktop, incielo una vez y vuelva a ejecutar este script.
    echo.
    start "" "https://www.docker.com/products/docker-desktop/"
    pause
    exit /b 1
)

if not exist ".env" (
    if exist ".env.example" (
        echo Creando archivo .env desde la plantilla...
        copy /y ".env.example" ".env" >nul
    )
)

echo.
REM Docker crea una CARPETA si el archivo montado no existe (credentials.json,
REM token.pickle). Se crean vacios para que se monten como archivos; la app los
REM trata como ausentes mientras esten vacios. Si quedaron carpetas vacias de una
REM instalacion anterior, se eliminan (rmdir sin /s no borra carpetas con contenido).
for %%F in (credentials.json token.pickle) do (
    if exist "%%F\" rmdir "%%F" 2>nul
    if not exist "%%F" type nul > "%%F"
)

echo [1/3] Construyendo la imagen (la primera vez puede tardar varios minutos)...
docker compose build
if errorlevel 1 (
    echo.
    echo [ERROR] No se pudo construir la imagen. Revise que Docker Desktop este en marcha
    echo "Engine running" y vuelva a intentar.
    pause
    exit /b 1
)

echo.
echo [2/3] Arrancando el contenedor...
docker compose up -d
if errorlevel 1 (
    echo.
    echo [ERROR] No se pudo arrancar la aplicacion.
    pause
    exit /b 1
)

echo.
echo [3/3] Abriendo la aplicacion en el navegador...
start "" "http://localhost:8501"
echo.
echo Listo. Si no se abrio el navegador, visite  http://localhost:8501
echo.
echo Para DETENER la aplicacion:   docker compose down
echo Para VER los registros:       docker compose logs -f
echo.
pause