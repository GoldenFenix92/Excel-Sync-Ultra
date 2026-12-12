"""Generador de archivos de prueba para ExcelSync Ultra."""

import os
import zipfile

import openpyxl


def crear_archivo_pesado(nombre: str = "TEST_MODULO_LIMPIEZA.xlsx") -> str:
    """Crea un libro con una celda fantasma en la última fila."""
    print(f"--- Generando {nombre} ---")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Datos_Normales"

    for fila in range(1, 101):
        ws.cell(row=fila, column=1, value=f"ID_{fila}")
        ws.cell(row=fila, column=2, value="Dato de ejemplo")

    ws.cell(row=1048576, column=16, value="BASURA_INVISIBLE")

    ruta = os.path.abspath(nombre)
    wb.save(ruta)
    print(f"Creado: {ruta} (prueba el módulo de limpieza)")
    return ruta


def crear_archivo_danado_extremo(
    nombre: str = "TEST_MODULO_RESCATE.xlsx",
) -> str:
    """Crea un libro con el XML del workbook corrupto."""
    print(f"\n--- Generando {nombre} ---")
    temp_base = "temp_base.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DATOS_IMPORTANTES"
    ws.append(["CLIENTE", "SALDO", "ESTADO"])
    ws.append(["Empresa Alfa", 50000, "Vencido"])
    ws.append(["Beta Corp", 12500, "Al corriente"])
    wb.save(temp_base)
    wb.close()

    nombre_salida = os.path.abspath(nombre)
    with zipfile.ZipFile(temp_base, "r") as origen:
        with zipfile.ZipFile(nombre_salida, "w") as destino:
            for item in origen.infolist():
                data = origen.read(item.filename)
                if item.filename == "xl/workbook.xml":
                    data = data.replace(b'state="visible"', b'state="hidden"')
                    data = data.replace(b"<workbook", b"<workbook_CORRUPTO_TOTAL")
                destino.writestr(item, data)

    if os.path.exists(temp_base):
        os.remove(temp_base)
    print(f"Creado: {nombre_salida}")
    print("Aviso: este archivo fallará en Excel; usa Recuperación forense.")
    return nombre_salida


def crear_archivo_errores(nombre: str = "TEST_MODULO_AUDITORIA.xlsx") -> str:
    """Crea un libro con errores de fórmula y un vínculo externo."""
    print(f"\n--- Generando {nombre} ---")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Revision_Formulas"

    ws["A1"] = "CONCEPTO"
    ws["B1"] = "VALOR"
    ws["A2"] = "Error Ref"
    ws["B2"] = "=#REF! + 100"
    ws["A3"] = "Error Division"
    ws["B3"] = "=10/0"
    ws["A4"] = "Error Nombre"
    ws["B4"] = "=SUMA_INVENTADA(A1:A5)"
    ws["A6"] = "Vinculo Externo"
    ws["B6"] = "='C:\\Users\\Admin\\Documents\\[Contabilidad_2020.xlsx]Hoja1'!$A$1"

    ruta = os.path.abspath(nombre)
    wb.save(ruta)
    print(f"Creado: {ruta} (prueba el módulo de auditoría)")
    return ruta


if __name__ == "__main__":
    print("INICIANDO GENERADOR DE PRUEBAS PARA EXCELSYNC ULTRA\n")
    try:
        crear_archivo_pesado()
        crear_archivo_danado_extremo()
        crear_archivo_errores()
        print("\nPruebas generadas con éxito.")
        print("Abre la aplicación y usa cada módulo con su archivo.")
    except Exception as error:
        print(f"Error al generar las pruebas: {error}")
