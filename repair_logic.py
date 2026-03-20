import os
import zipfile
import tempfile
import shutil
import pandas as pd
import re

def rescatar_datos_crudos(ruta_original, progreso_callback=None):
    """Extracción forense de datos: Lee XML directamente para evitar errores de estructura."""
    if not os.path.exists(ruta_original):
        return False, "El archivo no existe."

    nombre, ext = os.path.splitext(ruta_original)
    ruta_salida = f"{nombre}_RESCATADO_FORCE.xlsx"
    tmp_dir = tempfile.mkdtemp()

    try:
        if progreso_callback: progreso_callback(0.2)
        
        # 1. Descomprimir manual
        with zipfile.ZipFile(ruta_original, 'r') as zip_ref:
            zip_ref.extractall(tmp_dir)

        # 2. Cargar Shared Strings (Textos compartidos)
        shared_strings = []
        ss_path = os.path.join(tmp_dir, 'xl', 'sharedStrings.xml')
        if os.path.exists(ss_path):
            with open(ss_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                shared_strings = re.findall(r'<t.*?>(.*?)</t>', content)

        if progreso_callback: progreso_callback(0.5)

        # 3. Procesar hojas XLM directamente
        hojas_dir = os.path.join(tmp_dir, 'xl', 'worksheets')
        datos_finales = {}

        for archivo_xml in os.listdir(hojas_dir):
            if archivo_xml.endswith('.xml'):
                path_h = os.path.join(hojas_dir, archivo_xml)
                with open(path_h, 'r', encoding='utf-8', errors='ignore') as f:
                    xml_content = f.read()
                
                # Extraer celdas y sus valores/índices
                # Buscamos patrones de celdas <c r="A1" ...><v>123</v></c>
                celdas = re.findall(r'<c r="([A-Z]+[0-9]+)".*?>(.*?)</c>', xml_content)
                
                data_list = []
                for ref, contenido in celdas:
                    v_match = re.search(r'<v>(.*?)</v>', contenido)
                    if v_match:
                        val = v_match.group(1)
                        # Si la celda tiene t="s", es un índice de sharedStrings
                        if 't="s"' in xml_content[xml_content.find(ref)-20:xml_content.find(ref)+20]:
                            idx = int(val)
                            val = shared_strings[idx] if idx < len(shared_strings) else val
                        data_list.append({'Celda': ref, 'Valor': val})
                
                if data_list:
                    datos_finales[archivo_xml.replace('.xml', '')] = pd.DataFrame(data_list)

        # 4. Guardar rescate
        if not datos_finales:
            return False, "No se encontraron datos legibles en el XML."

        with pd.ExcelWriter(ruta_salida, engine='openpyxl') as writer:
            for sheet, df in datos_finales.items():
                df.to_excel(writer, sheet_name=sheet, index=False)

        if progreso_callback: progreso_callback(1.0)
        return True, ruta_salida

    except Exception as e:
        return False, f"Error en rescate forense: {str(e)}"
    finally:
        shutil.rmtree(tmp_dir)

def convertir_a_xlsx(ruta_original):
    try:
        nombre, ext = os.path.splitext(ruta_original)
        df = pd.read_csv(ruta_original) if ext.lower() == '.csv' else pd.read_excel(ruta_original)
        out = f"{nombre}_CONVERTIDO.xlsx"
        df.to_excel(out, index=False)
        return True, out
    except Exception as e: return False, str(e)