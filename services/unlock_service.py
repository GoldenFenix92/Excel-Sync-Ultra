"""Adaptador de unlock_logic para Flet — ExcelSync Ultra v3.0.

Expone un wrapper que llama a unlock_logic.quitar_proteccion_excel.
Genera un archivo de salida nuevo (_LIBERADO) sin modificar el original.

Este archivo es NUEVO y no modifica unlock_logic.py ni ningún archivo existente.
"""

import logging

import flet as ft

import unlock_logic  # noqa: E402

LOG = logging.getLogger(__name__)


def quitar_proteccion_excel(
    page: ft.Page,
    ruta_original: str,
    progreso_control=None,
) -> tuple[bool, str]:
    """Elimina protecciones de hoja/libro de un archivo Excel.

    Delegado a unlock_logic.quitar_proteccion_excel. Genera una copia
    con sufijo _LIBERADO sin modificar el archivo original.

    Args:
        page: página de Flet (se mantiene por coherencia con los demás
              servicios; la lógica de unlock no emite progreso).
        ruta_original: ruta del archivo .xlsx a liberar.
        progreso_control: control de progreso opcional (no usado por
                          unlock_logic, se acepta por interfaz común).

    Returns:
        (exito, ruta_salida_o_mensaje)
    """
    try:
        exito, resultado = unlock_logic.quitar_proteccion_excel(ruta_original)
        return exito, resultado
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error en quitar_proteccion_excel: %s", error)
        return False, f"Error: {str(error)}"
