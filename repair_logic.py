"""Recuperación forense y conversión de archivos de Excel."""

import html
import os
import re
import shutil
import tempfile
import zipfile
from collections.abc import Callable

import pandas as pd
from openpyxl.utils import column_index_from_string

# Formatos que el módulo puede modernizar a .xlsx.
EXTENSIONES_CONVERSION = {".xls", ".csv", ".xlsx", ".xlsm", ".xltx", ".xltm"}

PATRON_CELDA = re.compile(
    r'<c r="([A-Z]+[0-9]+)"([^>]*)>(.*?)</c>',
    re.DOTALL,
)
PATRON_VALOR = re.compile(r"<v>(.*?)</v>", re.DOTALL)
PATRON_TEXTO = re.compile(r"<t[^>]*>(.*?)</t>", re.DOTALL)

# Límite máximo de filas para rescate forense.
# Evita que celdas aisladas en filas altas consuman memoria.
MAX_FILAS_RESCATE = 100_000


def _nombres_hojas(tmp_dir: str) -> list[str]:
    """Extrae los nombres de hojas desde workbook.xml si es legible."""
    wb_path = os.path.join(tmp_dir, "xl", "workbook.xml")
    if not os.path.exists(wb_path):
        return []
    try:
        with open(wb_path, "r", encoding="utf-8", errors="ignore") as archivo:
            contenido = archivo.read()
        nombres = re.findall(r'<sheet\b[^>]*name="([^"]+)"', contenido)
        return [html.unescape(nombre) for nombre in nombres]
    except OSError:
        return []


def _decodificar_celda(attrs: str, contenido: str, shared_strings: list[str]) -> str:
    """Convierte el XML de una celda en texto legible."""
    valor_match = PATRON_VALOR.search(contenido)
    if valor_match:
        valor = valor_match.group(1)
        if 't="s"' in attrs:
            try:
                indice = int(valor)
                valor = (
                    shared_strings[indice] if indice < len(shared_strings) else valor
                )
            except (TypeError, ValueError):
                pass
        return html.unescape(valor)

    if 't="inlineStr"' in attrs or 't="str"' in attrs:
        texto_match = PATRON_TEXTO.search(contenido)
        if texto_match:
            return html.unescape(texto_match.group(1))

    return ""


def _hoja_a_dataframe(
    xml_content: str,
    shared_strings: list[str],
    max_filas: int = MAX_FILAS_RESCATE,
) -> pd.DataFrame:
    """Reconstruye una hoja a partir de su XML interno.

    El parámetro max_filas limita la altura máxima de la hoja para evitar
    consumos de memoria excesivos en archivos corruptos con celdas aisladas
    en filas muy altas (ej. celda en F1000000 pero nada más).
    """
    celdas: dict[tuple[int, int], str] = {}

    for referencia, attrs, contenido in PATRON_CELDA.findall(xml_content):
        coincidencia = re.match(r"([A-Z]+)([0-9]+)", referencia)
        if not coincidencia:
            continue
        columna = column_index_from_string(coincidencia.group(1))
        fila = int(coincidencia.group(2))
        if fila > max_filas:
            continue
        valor = _decodificar_celda(attrs, contenido, shared_strings)
        if valor != "":
            celdas[(fila, columna)] = valor

    if not celdas:
        return pd.DataFrame()

    max_fila = min(max(filas for filas, _ in celdas), max_filas)
    max_columna = max(columna for _, columna in celdas)
    grid = [["" for _ in range(max_columna)] for _ in range(max_fila)]

    for (fila, columna), valor in celdas.items():
        grid[fila - 1][columna - 1] = valor

    return pd.DataFrame(grid)


def rescatar_datos_crudos(
    ruta_original: str,
    progreso_callback: Callable[[float], None] | None = None,
) -> tuple[bool, str]:
    """Extrae datos leyendo directamente el XML interno del archivo."""
    if not os.path.exists(ruta_original):
        return False, "El archivo no existe."

    nombre, _ = os.path.splitext(ruta_original)
    ruta_salida = f"{nombre}_RESCATADO_FORCE.xlsx"
    tmp_dir = tempfile.mkdtemp()

    try:
        if progreso_callback:
            progreso_callback(0.2)

        with zipfile.ZipFile(ruta_original, "r") as zip_ref:
            zip_ref.extractall(tmp_dir)

        # 1. Cargar textos compartidos
        shared_strings: list[str] = []
        ss_path = os.path.join(tmp_dir, "xl", "sharedStrings.xml")
        if os.path.exists(ss_path):
            with open(ss_path, "r", encoding="utf-8", errors="ignore") as archivo:
                shared_strings = re.findall(r"<t.*?>(.*?)</t>", archivo.read(), re.DOTALL)

        if progreso_callback:
            progreso_callback(0.5)

        # 2. Procesar hojas XML
        hojas_dir = os.path.join(tmp_dir, "xl", "worksheets")
        if not os.path.isdir(hojas_dir):
            return False, "El archivo no contiene hojas XML legibles."

        nombres_hojas = _nombres_hojas(tmp_dir)
        archivos_xml = sorted(
            archivo for archivo in os.listdir(hojas_dir) if archivo.endswith(".xml")
        )
        datos_finales: dict[str, pd.DataFrame] = {}

        # Calcular cuántas hojas hay para distribuir progreso equitativamente
        total_hojas = len(archivos_xml)
        progreso_por_hoja = (0.9 - 0.5) / total_hojas if total_hojas > 0 else 0.4

        for indice, archivo_xml in enumerate(archivos_xml):
            path_hoja = os.path.join(hojas_dir, archivo_xml)
            with open(path_hoja, "r", encoding="utf-8", errors="ignore") as archivo:
                xml_content = archivo.read()

            df = _hoja_a_dataframe(xml_content, shared_strings)
            if df.empty:
                # Aún así actualizar progreso para no quedarse atado
                progreso_actual = 0.5 + (indice + 1) * progreso_por_hoja
                if progreso_callback:
                    progreso_callback(min(progreso_actual, 0.9))
                continue

            if indice < len(nombres_hojas) and nombres_hojas[indice].strip():
                nombre_hoja = nombres_hojas[indice].strip()[:31]
            else:
                nombre_hoja = archivo_xml.replace(".xml", "")

            datos_finales[nombre_hoja] = df

            if progreso_callback:
                progreso_callback(0.5 + (indice + 1) * progreso_por_hoja)

        # 3. Guardar rescate
        if not datos_finales:
            return False, "No se encontraron datos legibles en el XML."

        with pd.ExcelWriter(ruta_salida, engine="openpyxl") as writer:
            for nombre_hoja, df in datos_finales.items():
                df.to_excel(writer, sheet_name=nombre_hoja, index=False, header=False)

        if progreso_callback:
            progreso_callback(1.0)

        return True, ruta_salida

    except Exception as error:
        return False, f"Error en rescate forense: {str(error)}"
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def convertir_a_xlsx(ruta_original: str) -> tuple[bool, str]:
    """Convierte un archivo .xls o .csv a .xlsx moderno."""
    try:
        if not os.path.exists(ruta_original):
            return False, "El archivo no existe."

        nombre, extension = os.path.splitext(ruta_original)
        extension = extension.lower()
        if extension not in EXTENSIONES_CONVERSION:
            return False, (
                "Formato no soportado"
                f" ({extension or 'sin extensión'}). "
                "Usa .xls, .csv, .xlsx o .xlsm."
            )

        if extension == ".csv":
            df = pd.read_csv(ruta_original)
        else:
            try:
                df = pd.read_excel(ruta_original)
            except ImportError:
                return False, (
                    "Falta la dependencia 'xlrd' para leer archivos .xls. "
                    "Instálala con: pip install xlrd"
                )

        ruta_salida = f"{nombre}_CONVERTIDO.xlsx"
        df.to_excel(ruta_salida, index=False)
        return True, ruta_salida

    except Exception as error:
        return False, str(error)
