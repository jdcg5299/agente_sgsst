from agente_sgsst import rutas
from agente_sgsst.cli.ingesta import solicitar_datos_usuario
from agente_sgsst.generation.llm_client import LLMCallError
from agente_sgsst.contexto import capitulo_de, cargar_contexto, guardar_contexto
from agente_sgsst.rendering.diagnostico import generar_diagnostico_base
from agente_sgsst.generador import (
    DocumentoNoGeneradoError,
    cargar_catalogo,
    generar_documento_individual,
    generar_documentos_por_capitulo,
)


def asegurar_estructura():
    """Crea la estructura de carpetas PHVA si no existe."""
    rutas.asegurar_estructura_phva()


def cargar_o_crear_contexto():
    """Carga el contexto o crea uno nuevo desde la plantilla."""
    return cargar_contexto()


def mostrar_menu():
    """Muestra el menú principal."""
    print("\n" + "=" * 60)
    print("     AGENTE SG-SST - MENÚ PRINCIPAL")
    print("=" * 60)
    print("1. Generar Sistema Integral Completo")
    print("2. Generar Documento Individual (Bajo Demanda)")
    print("3. Listar Documentos Disponibles")
    print("4. Actualizar Datos de la Empresa")
    print("5. Ver Estado Actual")
    print("6. Sincronizar con Google Drive")
    print("0. Salir")
    print("-" * 60)


def listar_documentos():
    """Muestra los documentos disponibles en el catálogo."""
    catalogo = cargar_catalogo()
    print("\n--- DOCUMENTOS DISPONIBLES EN CATÁLOGO ---")
    for doc_id, info in catalogo.items():
        print(f"  {doc_id}: {info['nombre']} (Estándar: {info['estandar']} · {info['tipo']})")


def menu_principal(contexto):
    """Bucle principal del menú interactivo."""
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            print("\n--- GENERANDO SISTEMA INTEGRAL COMPLETO ---")
            try:
                contexto = generar_diagnostico_base(contexto)
                generar_documentos_por_capitulo(contexto)
            except (ValueError, LLMCallError, DocumentoNoGeneradoError) as e:
                print(f"No se pudo generar: {e}")
                guardar_contexto(contexto)
                continue
            guardar_contexto(contexto)
            print("Sistema Integral generado exitosamente.")

        elif opcion == "2":
            listar_documentos()
            doc_id = input("\nIngrese el ID del documento a generar (ej: 1.1.1 o INF-01): ").strip().upper()
            if doc_id:
                try:
                    exito = generar_documento_individual(contexto, doc_id)
                except (ValueError, LLMCallError, DocumentoNoGeneradoError) as e:
                    print(f"No se pudo generar: {e}")
                    continue
                if exito:
                    guardar_contexto(contexto)
                    print("\nDocumento generado exitosamente.")
                else:
                    print("Error al generar el documento.")
            else:
                print("ID no valido.")

        elif opcion == "3":
            listar_documentos()

        elif opcion == "4":
            print("\n--- ACTUALIZANDO DATOS DE LA EMPRESA ---")
            contexto = solicitar_datos_usuario(contexto)
            guardar_contexto(contexto)
            print("Datos actualizados.")

        elif opcion == "5":
            print("\n--- ESTADO ACTUAL ---")
            print(f"Empresa: {contexto['empresa']['razon_social']}")
            print(f"NIT: {contexto['empresa']['nit']}")
            try:
                print(f"Capítulo: {capitulo_de(contexto)}")
            except ValueError:
                print("Capítulo: no determinado (faltan trabajadores o riesgo ARL)")
            print(f"Documentos generados: {len(contexto['estado_sistema'].get('documentos_generados', []))}")

        elif opcion == "6":
            print("\n--- SINCRONIZANDO CON GOOGLE DRIVE ---")
            from agente_sgsst.integrations.gdrive_sync import DriveNoDisponibleError, GoogleDriveSync

            try:
                subidos = GoogleDriveSync().sincronizar_directorio()
                print(f"Sincronización finalizada: {subidos} archivos revisados.")
            except DriveNoDisponibleError as e:
                print(f"Google Drive no disponible: {e}")
            except Exception as e:
                print(f"Error en sincronización con Google Drive: {e}")

        elif opcion == "0":
            print("\n¡Hasta luego!")
            break

        else:
            print("Opción no válida. Intente nuevamente.")


def main():
    """Punto de entrada principal para el comando de terminal o script."""
    print("--- Motor del Agente SG-SST ---")

    asegurar_estructura()
    contexto = cargar_o_crear_contexto()

    # Ingesta interactiva solo si no hay datos
    if not contexto["empresa"]["razon_social"]:
        contexto = solicitar_datos_usuario(contexto)
        guardar_contexto(contexto)

    # Ejecutar diagnóstico inicial (Paso 1) si no existe
    if not contexto["estado_sistema"].get("capitulo_aplicable"):
        contexto = generar_diagnostico_base(contexto)
        guardar_contexto(contexto)
        print("Paso 1 (Diagnóstico) completado.")

    # Entrar al menú principal
    menu_principal(contexto)


if __name__ == "__main__":
    main()
