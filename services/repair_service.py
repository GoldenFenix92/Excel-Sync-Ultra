"""Adaptador de repair_logic para Flet — ExcelSync Ultra v3.0.

Expone wrappers que llaman a repair_logic.rescatar_datos_crudos y
repair_logic.convertir_a_xlsx con progreso hacia Flet (ejecutado en el
hilo principal mediante page.run_thread). Generan archivos de salida
nuevos sin modificar el original.

Este archivo es NUEVO y no modifica repair_logic.py ni ningún archivo existente.
"""

import logging
from collections.abc import Callable
from typing import Optional

import flet as ft

import repair_logic  # noqa: E402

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
                LOG.error("Error actualizando progreso en UI (repair): %s", error)

        page.run_thread(_actualizar)

    return callback


def recuperar_datos_forense(
    page: ft.Page,
    ruta_original: str,
    progreso_control: Optional[ft.Control] = None,
) -> tuple[bool, str]:
    """Extrae datos leyendo directamente el XML interno del archivo.

    Delegado a repair_logic.rescatar_datos_crudos con callback de progreso
    adaptado a Flet. Genera un archivo nuevo con sufijo _RESCATADO_FORCE.xlsx.

    Returns:
        (exito, ruta_salida_o_mensaje)
    """
    callback = _hacer_callback_progreso(page, progreso_control)
    try:
        exito, resultado = repair_logic.rescatar_datos_crudos(
            ruta_original,
            progreso_callback=callback,
        )
        return exito, resultado
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error en recuperar_datos_forense: %s", error)
        return False, f"Error: {str(error)}"


def convertir_a_moderno(
    page: ft.Page,
    ruta_original: str,
    progreso_control: Optional[ft.Control] = None,
) -> tuple[bool, str]:
    """Convierte un archivo .xls o .csv a .xlsx moderno.

    Delegado a repair_logic.convertir_a_xlsx. Genera un archivo nuevo
    con sufijo _CONVERTIDO.xlsx.

    Returns:
        (exito, ruta_salida_o_mensaje)
    """
    # convertir_a_xlsx no acepta progreso_callback, así que solo envolvemos.
    try:
        exito, resultado = repair_logic.convertir_a_xlsx(ruta_original)
        if progreso_control is not None:
            try:
                progreso_control.value = 1.0
                page.update()
            except Exception:  # pragma: no cover - defensa
                pass
        return exito, resultado
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error en convertir_a_moderno: %s", error)
        return False, f"Error: {str(error)}"
