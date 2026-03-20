import os
import zipfile
import tempfile
import shutil
import re

def quitar_proteccion_excel(ruta_original):
    if not os.path.exists(ruta_original):
        return False, "El archivo no existe."

    nombre, ext = os.path.splitext(ruta_original)
    ruta_salida = f"{nombre}_LIBERADO{ext}"
    tmp_dir = tempfile.mkdtemp()
    
    try:
        with zipfile.ZipFile(ruta_original, 'r') as zip_ref:
            zip_ref.extractall(tmp_dir)
        
        # Patrones para buscar y eliminar (Surgical Strike)
        # Busca desde <sheetProtection hasta /> incluyendo todo lo de adentro
        patron_hoja = re.compile(r'<sheetProtection [^>]*/>')
        patron_libro = re.compile(r'<workbookProtection [^>]*/>')

        # 1. Procesar Hojas
        ws_path = os.path.join(tmp_dir, 'xl', 'worksheets')
        if os.path.exists(ws_path):
            for xml_file in os.listdir(ws_path):
                if xml_file.endswith('.xml'):
                    file_path = os.path.join(ws_path, xml_file)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        contenido = f.read()
                    
                    # Limpieza sin alterar el resto del XML
                    nuevo_contenido = patron_hoja.sub('', contenido)
                    
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(nuevo_contenido)

        # 2. Procesar Libro
        wb_path = os.path.join(tmp_dir, 'xl', 'workbook.xml')
        if os.path.exists(wb_path):
            with open(wb_path, 'r', encoding='utf-8') as f:
                contenido = f.read()
            
            nuevo_contenido = patron_libro.sub('', contenido)
            
            with open(wb_path, 'w', encoding='utf-8') as f:
                f.write(nuevo_contenido)

        # 3. Re-empaquetar
        with zipfile.ZipFile(ruta_salida, 'w', zipfile.ZIP_DEFLATED) as zip_out:
            for root_dir, _, files in os.walk(tmp_dir):
                for file in files:
                    full_path = os.path.join(root_dir, file)
                    rel_path = os.path.relpath(full_path, tmp_dir)
                    zip_out.write(full_path, rel_path)
        
        return True, ruta_salida

    except Exception as e:
        return False, str(e)
    finally:
        shutil.rmtree(tmp_dir)