import openpyxl
import zipfile
import os
import shutil

def crear_archivo_pesado(nombre="TEST_MODULO_LIMPIEZA.xlsx"):
    print(f"--- Generando {nombre} ---")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Datos_Normales"
    
    # Llenamos datos reales
    for r in range(1, 101):
        ws.cell(row=r, column=1, value=f"ID_{r}")
        ws.cell(row=r, column=2, value="Dato de ejemplo")
    
    # EL ERROR: Una celda "fantasma" muy lejos
    # Esto infla el tamaño percibido por Excel
    ws.cell(row=1048576, column=16, value="BASURA_INVISIBLE")
    
    path = os.path.abspath(nombre)
    wb.save(path)
    print(f"✅ Creado: {path} (Prueba el módulo de Limpieza aquí)")
    return path

def crear_archivo_danado_extremo(nombre="TEST_MODULO_RESCATE.xlsx"):
    print(f"\n--- Generando {nombre} ---")
    temp_base = "temp_base.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DATOS_IMPORTANTES"
    ws.append(["CLIENTE", "SALDO", "ESTADO"])
    ws.append(["Empresa Alfa", 50000, "Vencido"])
    ws.append(["Beta Corp", 12500, "Al corriente"])
    wb.save(temp_base)

    # Corrupción del ZIP interno para que Excel no pueda abrirlo
    nombre_salida = os.path.abspath(nombre)
    with zipfile.ZipFile(temp_base, 'r') as zin:
        with zipfile.ZipFile(nombre_salida, 'w') as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                # Inyectamos errores XML en el workbook
                if item.filename == 'xl/workbook.xml':
                    data = data.replace(b'state="visible"', b'state="hidden"')
                    data = data.replace(b'<workbook', b'<workbook_CORRUPTO_TOTAL')
                zout.writestr(item, data)
    
    if os.path.exists(temp_base): os.remove(temp_base)
    print(f"✅ Creado: {nombre_salida}")
    print("⚠️  AVISO: Este archivo marcará error en Excel, usa tu Recuperación Forense.")
    return nombre_salida

def crear_archivo_errores(nombre="TEST_MODULO_AUDITORIA.xlsx"):
    print(f"\n--- Generando {nombre} ---")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Revision_Formulas"
    
    # 1. Insertar errores comunes
    ws["A1"] = "CONCEPTO"; ws["B1"] = "VALOR"
    ws["A2"] = "Error Ref"; ws["B2"] = "=#REF! + 100"
    ws["A3"] = "Error Division"; ws["B3"] = "=10/0"
    ws["A4"] = "Error Nombre"; ws["B4"] = "=SUMA_INVENTADA(A1:A5)"
    
    # 2. Insertar Vínculo Externo (Ruta a un archivo inexistente)
    ws["A6"] = "Vinculo Externo"
    ws["B6"] = "='C:\\Users\\Admin\\Documents\\[Contabilidad_2020.xlsx]Hoja1'!$A$1"
    
    path = os.path.abspath(nombre)
    wb.save(path)
    print(f"✅ Creado: {path} (Prueba el módulo de Auditoría aquí)")
    return path

if __name__ == "__main__":
    print("🚀 INICIANDO GENERADOR DE PRUEBAS PARA EXCELSYNC ULTRA\n")
    try:
        crear_archivo_pesado()
        crear_archivo_danado_extremo()
        crear_archivo_errores()
        print("\n✨ ¡Pruebas generadas con éxito!")
        print("Ahora abre tu aplicación y usa cada módulo con su respectivo archivo.")
    except Exception as e:
        print(f"❌ Error al generar las pruebas: {e}")