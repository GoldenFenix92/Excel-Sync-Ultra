"""Adaptador de audit_logic para Flet — ExcelSync Ultra v3.0.

Expone un wrapper que llama a audit_logic.auditar_formulas con progreso
hacia Flet (ejecutado en el hilo principal mediante page.run_thread).

Este archivo es NUEVO y no modifica audit_logic.py ni ningún archivo existente.
"""

import logging
from collections.abc import Callable
from typing import Optional

import flet as ft

import audit_logic  # noqa: E402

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
                LOG.error("Error actualizando progreso en UI (audit): %s", error)

        page.run_thread(_actualizar)

    return callback


def auditar_formulas(
    page: ft.Page,
    ruta_archivo: str,
    progreso_control: Optional[ft.Control] = None,
) -> tuple[bool, object, list[dict]]:
    """Analiza el libro en busca de errores de cálculo y vínculos externos.

    Delegado a audit_logic.auditar_formulas con callback de progreso
    adaptado a Flet.

    Returns:
        (exito, errores_o_mensaje, vinculos)
    """
    callback = _hacer_callback_progreso(page, progreso_control)
    try:
        exito, errores, vinculos = audit_logic.auditar_formulas(
            ruta_archivo,
            progreso_callback=callback,
        )
        return exito, errores, vinculos
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error en auditar_formulas: %s", error)
        return False, f"Error: {str(error)}", []
