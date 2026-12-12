"""Adaptador de sync_logic para Flet — ExcelSync Ultra v3.0.

Expone funciones wrapper que llaman a sync_logic.* y manejan el
progreso_callback hacia Flet (ejecutado en el hilo principal de Flet
mediante page.run_thread).

Este archivo es NUEVO y no modifica sync_logic.py ni ningún archivo existente.
"""

import logging
from collections.abc import Callable
from typing import Optional

import flet as ft

# Importación de la lógica original (no se modifica).
import sync_logic  # noqa: E402

LOG = logging.getLogger(__name__)


def _hacer_callback_progreso(page: ft.Page, progreso_control: Optional[ft.Control] = None) -> Callable[[float], None]:
    """Crea un callback de progreso que se ejecuta en el hilo principal de Flet.

    Usa page.run_thread para garantizar que las actualizaciones de UI
    (value de ProgressBar, page.update) ocurran en el hilo UI de Flet.
    """

    def callback(valor: float) -> None:
        def _actualizar() -> None:
            try:
                if progreso_control is not None:
                    progreso_control.value = max(0.0, min(1.0, float(valor)))
                page.update()
            except Exception as error:  # pragma: no cover - defensa
                LOG.error("Error actualizando progreso en UI: %s", error)

        page.run_thread(_actualizar)

    return callback


# ---------------------------------------------------------------------------
# Wrapper: obtener_hojas
# ---------------------------------------------------------------------------

def obtener_hojas(ruta_archivo: str) -> list[str]:
    """Devuelve los nombres de hojas del libro (delegado a sync_logic)."""
    try:
        return sync_logic.obtener_hojas(ruta_archivo)
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error obteniendo hojas: %s", error)
        return []


# ---------------------------------------------------------------------------
# Wrapper: detectar_tabla_inteligente
# ---------------------------------------------------------------------------

def detectar_tabla_inteligente(ruta_archivo: str, pestana: str) -> tuple[list[str], int]:
    """Detecta encabezados y fila de inicio de la tabla (delegado a sync_logic)."""
    try:
        return sync_logic.detectar_tabla_inteligente(ruta_archivo, pestana)
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error detectando tabla inteligente: %s", error)
        return [], 0


# ---------------------------------------------------------------------------
# Wrapper: normalizar_para_match
# ---------------------------------------------------------------------------

def normalizar_para_match(texto: object) -> str:
    """Normaliza el contenido de una celda para comparar registros (delegado a sync_logic)."""
    try:
        return sync_logic.normalizar_para_match(texto)
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error normalizando para match: %s", error)
        return ""


# ---------------------------------------------------------------------------
# Wrapper: abrir_archivo_final
# ---------------------------------------------------------------------------

def abrir_archivo_final(ruta: str) -> None:
    """Abre el archivo en la aplicación predeterminada del sistema (delegado a sync_logic)."""
    try:
        sync_logic.abrir_archivo_final(ruta)
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error abriendo archivo final: %s", error)


# ---------------------------------------------------------------------------
# Wrapper adaptado: procesar_actualizacion_adaptado
# ---------------------------------------------------------------------------

def procesar_actualizacion_adaptado(
    page: ft.Page,
    ruta_nat: str,
    hoja_nat: str,
    ruta_ext: str,
    hoja_ext: str,
    col_llave_nat: str,
    col_llave_ext: str,
    mapeo: dict,
    progreso_control: Optional[ft.Control] = None,
) -> str:
    """Ejecuta sync_logic.procesar_actualizacion con callback de progreso Flet.

    No modifica sync_logic.py. Crea un callback que usa page.run_thread para
    actualizar la barra de progreso en el hilo principal de Flet.

    Returns:
        str: mensaje de resultado (ruta de salida o mensaje de error).
    """
    callback = _hacer_callback_progreso(page, progreso_control)
    try:
        resultado = sync_logic.procesar_actualizacion(
            ruta_nat=ruta_nat,
            hoja_nat=hoja_nat,
            ruta_ext=ruta_ext,
            hoja_ext=hoja_ext,
            col_llave_nat=col_llave_nat,
            col_llave_ext=col_llave_ext,
            mapeo=mapeo,
            progreso_cb=callback,
        )
        return resultado
    except Exception as error:  # pragma: no cover - defensa
        LOG.error("Error en procesar_actualizacion_adaptado: %s", error)
        return f"Error: {str(error)}"


# Compatibilidad: alias por si algún módulo llama con otro nombre.
procesar_actualizacion = procesar_actualizacion_adaptado
