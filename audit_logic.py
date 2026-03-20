import openpyxl
import os

def auditar_formulas(ruta_archivo, progreso_callback=None):
    """
    Analiza el archivo en busca de errores comunes y dependencias externas.
    """
    try:
        if not os.path.exists(ruta_archivo):
            return False, "El archivo no existe.", []

        # Cargamos con data_only=False para ver las fórmulas reales
        wb = openpyxl.load_workbook(ruta_archivo, data_only=False)
        
        reporte_errores = []
        reporte_vinculos = []
        
        # Lista de errores estándar de Excel
        errores_excel = ["#REF!", "#VALUE!", "#DIV/0!", "#NAME?", "#N/A", "#NUM!", "#NULL!"]
        
        hojas = wb.sheetnames
        total_hojas = len(hojas)

        for i, nombre_hoja in enumerate(hojas):
            ws = wb[nombre_hoja]
            
            for row in ws.iter_rows():
                for cell in row:
                    # Solo auditamos si la celda tiene contenido
                    if cell.value is not None:
                        val_str = str(cell.value)
                        
                        # 1. Buscar Errores de Referencia o Cálculo
                        if any(err in val_str for err in errores_excel):
                            reporte_errores.append({
                                "hoja": nombre_hoja,
                                "celda": cell.coordinate,
                                "valor": val_str
                            })
                        
                        # 2. Buscar Vínculos Externos (Rutas a otros libros)
                        # Excel marca vínculos externos con corchetes '[' seguido de '.xl'
                        if "[" in val_str and ".xl" in val_str:
                            reporte_vinculos.append({
                                "hoja": nombre_hoja,
                                "celda": cell.coordinate,
                                "formula": val_str
                            })
            
            if progreso_callback:
                progreso_callback((i + 1) / total_hojas)

        return True, reporte_errores, reporte_vinculos

    except Exception as e:
        return False, f"Error en auditoría: {str(e)}", []