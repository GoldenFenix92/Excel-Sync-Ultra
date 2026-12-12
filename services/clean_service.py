"""Adaptador de clean_logic para Flet — ExcelSync Ultra v3.0.

Expone un wrapper que llama a clean_logic.limpiar_excel_extremo con
progreso hacia Flet (ejecutado en el hilo principal mediante page.run_thread).
Genera un archivo de salida nuevo (_LIMPIO) sin modificar el original.

Este archivo es NUEVO y no modifica clean_logic.py ni ningún archivo existente.
"""

import logging
from collections.abc import Callable
from typing import Optional

import flet as ft

import clean_logic  # noqa: E402

LOG = logging.getLogger(__name__)


def _hacer_callback_progreso(page: ft.Page, progreso_control: Optional[ft.Control] = None) -> Callable[[float], None]:
    """Crea un callback de progreso que se ejecuta en el hilo principal de Flet."""

    def callback(valor: float) -> None:
        def _actualizar() -> None:
            try:
                if progreso_control is not None:
                    progreso_control.value = max(0.0, min(1.0, float(valor)))
                page.update()
            except Exception as error:  # pragma: no cover - defensa
                LOG.error("Error actualizando progreso en UI (clean): %s", error)

        page.run_thread(_actualizar)

    return callback


def limpiar_excel_extremo(
    page: ft.Page,
    ruta_original: str,
    progreso_control: Optional[ft.Control] = None,
) -> tuple[bool, str]:
    """Elimina rangos fantasma y filas/columnas vacías de un libro.

    Delegado a clean_logic.limpiar_excel_extremo con callback de progreso
    adaptado a Flet. Genera un archivo nuevo con sufijo _LIMPIO.

    Returns:
        (exito, ruta_salida_o_mensaje)
    """
    callback = _hacer_callback_progreso(page, progreso_control)
    try:
        exito, resultado = clean_logic.limpiar_excel_extremo(
            ruta_original,
            progreso_callback=callback,
        )
        return exito, resultado
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error en limpiar_excel_extremo: %s", error)
        return False, f"Error: {str(error)}"
