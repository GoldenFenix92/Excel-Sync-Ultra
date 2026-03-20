import openpyxl
import os

def limpiar_excel_extremo(ruta_original, progreso_callback=None):
    try:
        if not os.path.exists(ruta_original):
            return False, "El archivo no existe."

        nombre, ext = os.path.splitext(ruta_original)
        ruta_salida = f"{nombre}_LIMPIO{ext}"
        
        # Cargar el libro
        if progreso_callback: progreso_callback(0.2)
        wb = openpyxl.load_all(ruta_original) if hasattr(openpyxl, 'load_all') else openpyxl.load_workbook(ruta_original)
        
        total_hojas = len(wb.sheetnames)
        
        for i, nombre_hoja in enumerate(wb.sheetnames):
            ws = wb[nombre_hoja]
            
            # 1. Reset de Rango Usado (Eliminar filas/columnas vacías al final)
            max_row = ws.max_row
            max_col = ws.max_column
            
            # Encontrar la última fila con datos reales
            last_real_row = 0
            for row in range(max_row, 0, -1):
                if any(cell.value is not None for cell in ws[row]):
                    last_real_row = row
                    break
            
            # Eliminar lo sobrante
            if max_row > last_real_row:
                ws.delete_rows(last_real_row + 1, max_row - last_real_row)

            # 2. Eliminar Comentarios y Objetos (Opcional pero recomendado para peso)
            ws._images = [] # Limpia imágenes/formas que suelen pesar mucho
            
            if progreso_callback:
                progreso_callback(0.2 + (0.6 * (i + 1) / total_hojas))

        # Guardar el resultado
        wb.save(ruta_salida)
        if progreso_callback: progreso_callback(1.0)
        
        return True, ruta_salida

    except Exception as e:
        return False, str(e)

def generar_archivo_basura(nombre="PRUEBA_PESADA.xlsx"):
    """Crea un archivo con 50,000 filas de datos basura para probar."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DatosPesados"
    
    # Llenar con datos basura
    for r in range(1, 50001):
        for c in range(1, 10):
            ws.cell(row=r, column=c, value=f"Dato_{r}_{c}")
    
    # Simular error de rango usado (Excel creerá que hay datos hasta la fila 100,000)
    ws.cell(row=100000, column=20, value=" ") 
    
    path = os.path.abspath(nombre)
    wb.save(path)
    return path