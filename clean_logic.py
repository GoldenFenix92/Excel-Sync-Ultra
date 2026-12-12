"""Lógica de limpieza y optimización de libros de Excel."""

import os
from collections.abc import Callable

import openpyxl

# Distancia máxima (en filas/columnas) entre datos consecutivos para
# considerarlos parte del mismo bloque. Lo que quede más lejos se trata
# como rango fantasma y se elimina.
MAX_GAP = 500


def _limite_bloque(valores: list[int], gap: int = MAX_GAP) -> int:
    """Devuelve el último índice del bloque principal de datos."""
    if not valores:
        return 0

    ordenados = sorted(set(valores))
    limite = ordenados[0]
    for valor in ordenados[1:]:
        if valor - limite > gap:
            break
        limite = valor
    return limite


def _celdas_con_datos(ws: openpyxl.worksheet.worksheet.Worksheet) -> list[tuple[int, int]]:
    """Obtiene coordenadas de celdas con contenido real."""
    coordenadas: list[tuple[int, int]] = []
    for (fila, columna), celda in ws._cells.items():
        valor = celda.value
        if valor is not None and str(valor).strip() != "":
            coordenadas.append((fila, columna))
    return coordenadas


def limpiar_excel_extremo(
    ruta_original: str,
    progreso_callback: Callable[[float], None] | None = None,
) -> tuple[bool, str]:
    """Elimina rangos fantasma y filas/columnas vacías de un libro.

    Genera un archivo nuevo con sufijo ``_LIMPIO`` sin modificar el original.
    """
    try:
        if not os.path.exists(ruta_original):
            return False, "El archivo no existe."

        nombre, extension = os.path.splitext(ruta_original)
        ruta_salida = f"{nombre}_LIMPIO{extension}"

        if progreso_callback:
            progreso_callback(0.1)

        wb = openpyxl.load_workbook(ruta_original)
        total_hojas = len(wb.sheetnames)
        filas_eliminadas = 0
        columnas_eliminadas = 0

        for indice, nombre_hoja in enumerate(wb.sheetnames):
            ws = wb[nombre_hoja]
            coordenadas = _celdas_con_datos(ws)

            if not coordenadas:
                continue

            limite_fila = _limite_bloque([fila for fila, _ in coordenadas])
            limite_columna = _limite_bloque([columna for _, columna in coordenadas])

            if ws.max_row > limite_fila:
                filas_eliminadas += ws.max_row - limite_fila
                ws.delete_rows(limite_fila + 1, ws.max_row - limite_fila)

            if ws.max_column > limite_columna:
                columnas_eliminadas += ws.max_column - limite_columna
                ws.delete_cols(limite_columna + 1, ws.max_column - limite_columna)

            # openpyxl conserva la dimensión calculada tras borrar filas.
            # Se resetea para que Excel no siga viendo el rango inflado.
            if hasattr(ws, "reset_dimensions"):
                ws.reset_dimensions()

            if progreso_callback:
                progreso_callback(0.1 + (0.8 * (indice + 1) / total_hojas))

        wb.save(ruta_salida)
        wb.close()

        if progreso_callback:
            progreso_callback(1.0)

        return True, ruta_salida

    except Exception as error:
        return False, str(error)


def generar_archivo_basura(nombre: str = "PRUEBA_PESADA.xlsx") -> str:
    """Crea un archivo con 50,000 filas de datos y una celda fantasma."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DatosPesados"

    for fila in range(1, 50001):
        for columna in range(1, 10):
            ws.cell(
                row=fila,
                column=columna,
                value=f"Dato_{fila}_{columna}",
            )

    # Simula el rango fantasma que infla el libro.
    ws.cell(row=100000, column=20, value=" ")

    ruta = os.path.abspath(nombre)
    wb.save(ruta)
    return ruta
