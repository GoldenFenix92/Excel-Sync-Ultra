"""Eliminación de protecciones de hojas y libros OpenXML."""

import os
import re
import shutil
import tempfile
import zipfile

# Cubre tanto etiquetas autocerradas (<sheetProtection .../>) como
# etiquetas con contenido (<sheetProtection ...>...</sheetProtection>).
PATRON_HOJA = re.compile(
    r"<sheetProtection\b[^>]*/>|<sheetProtection\b[^>]*>.*?</sheetProtection>",
    re.DOTALL,
)
PATRON_LIBRO = re.compile(
    r"<workbookProtection\b[^>]*/>|<workbookProtection\b[^>]*>.*?</workbookProtection>",
    re.DOTALL,
)


def quitar_proteccion_excel(ruta_original: str) -> tuple[bool, str]:
    """Genera una copia ``_LIBERADO`` sin protecciones de hoja/libro."""
    if not os.path.exists(ruta_original):
        return False, "El archivo no existe."

    nombre, extension = os.path.splitext(ruta_original)
    ruta_salida = f"{nombre}_LIBERADO{extension}"
    tmp_dir = tempfile.mkdtemp()

    try:
        with zipfile.ZipFile(ruta_original, "r") as zip_ref:
            zip_ref.extractall(tmp_dir)

        # 1. Procesar hojas
        ws_path = os.path.join(tmp_dir, "xl", "worksheets")
        if os.path.exists(ws_path):
            for xml_file in os.listdir(ws_path):
                if not xml_file.endswith(".xml"):
                    continue
                file_path = os.path.join(ws_path, xml_file)
                with open(file_path, "r", encoding="utf-8") as archivo:
                    contenido = archivo.read()
                nuevo_contenido = PATRON_HOJA.sub("", contenido)
                with open(file_path, "w", encoding="utf-8") as archivo:
                    archivo.write(nuevo_contenido)

        # 2. Procesar libro
        wb_path = os.path.join(tmp_dir, "xl", "workbook.xml")
        if os.path.exists(wb_path):
            with open(wb_path, "r", encoding="utf-8") as archivo:
                contenido = archivo.read()
            nuevo_contenido = PATRON_LIBRO.sub("", contenido)
            with open(wb_path, "w", encoding="utf-8") as archivo:
                archivo.write(nuevo_contenido)

        # 3. Re-empaquetar
        with zipfile.ZipFile(ruta_salida, "w", zipfile.ZIP_DEFLATED) as zip_out:
            for root_dir, _, files in os.walk(tmp_dir):
                for file in files:
                    full_path = os.path.join(root_dir, file)
                    rel_path = os.path.relpath(full_path, tmp_dir)
                    zip_out.write(full_path, rel_path)

        return True, ruta_salida

    except Exception as error:
        return False, str(error)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
