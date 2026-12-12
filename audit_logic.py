"""Auditoría de fórmulas y vínculos externos en libros de Excel."""

import os
from collections.abc import Callable

import openpyxl

ERRORES_EXCEL = ["#REF!", "#VALUE!", "#DIV/0!", "#NAME?", "#N/A", "#NUM!", "#NULL!"]


def auditar_formulas(
    ruta_archivo: str,
    progreso_callback: Callable[[float], None] | None = None,
) -> tuple[bool, list[dict] | str, list[dict]]:
    """Analiza el libro en busca de errores de cálculo y vínculos externos.

    Devuelve ``(exito, errores, vinculos)``. Si ``exito`` es ``False``,
    el segundo elemento contiene el mensaje de error.
    """
    try:
        if not os.path.exists(ruta_archivo):
            return False, "El archivo no existe.", []

        wb = openpyxl.load_workbook(ruta_archivo, data_only=False)
        reporte_errores: list[dict] = []
        reporte_vinculos: list[dict] = []
        hojas = wb.sheetnames
        total_hojas = max(len(hojas), 1)

        for indice, nombre_hoja in enumerate(hojas):
            ws = wb[nombre_hoja]

            for row in ws.iter_rows():
                for cell in row:
                    if cell.value is None:
                        continue

                    valor = str(cell.value)
                    if any(error in valor for error in ERRORES_EXCEL):
                        reporte_errores.append(
                            {
                                "hoja": nombre_hoja,
                                "celda": cell.coordinate,
                                "valor": valor,
                            }
                        )

                    if "[" in valor and ".xl" in valor:
                        reporte_vinculos.append(
                            {
                                "hoja": nombre_hoja,
                                "celda": cell.coordinate,
                                "formula": valor,
                            }
                        )

            if progreso_callback:
                progreso_callback((indice + 1) / total_hojas)

        wb.close()
        return True, reporte_errores, reporte_vinculos

    except Exception as error:
        return False, f"Error en auditoría: {str(error)}", []
