"""Tests unitarios para la integracion de SnackBar, AlertDialog y Banner
desde EstadoUI (ui_theme_flet.py) y BaseView (views/base_view.py).

Usa un FakePage headless que registra show_dialog() y update() para evitar
depender de una ventana real de Flet.
"""

from typing import Any, List

import flet as ft
import pytest

from ui_theme_flet import EstadoUI


class FakePage:
    """Fake de ft.Page para tests headless.

    Registra los controles pasados a show_dialog() y las llamadas a update().
    """

    def __init__(self) -> None:
        self.dialogs_shown: List[Any] = []
        self.update_calls: int = 0

    def show_dialog(self, control: Any) -> None:
        self.dialogs_shown.append(control)

    def update(self) -> None:
        self.update_calls += 1


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def page() -> FakePage:
    return FakePage()


@pytest.fixture
def estado(page: FakePage) -> EstadoUI:
    return EstadoUI(page)


# ---------------------------------------------------------------------------
# SnackBar (mostrar_mensaje)
# ---------------------------------------------------------------------------

def test_snackar_info_muestra_color_sync(estado: EstadoUI, page: FakePage) -> None:
    estado.mostrar_mensaje("Mensaje info", tipo="info")
    assert len(page.dialogs_shown) == 1
    snackbar = page.dialogs_shown[0]
    assert isinstance(snackbar, ft.SnackBar)
    assert snackbar.bgcolor == "#3498db"  # SYNC


def test_snackar_error_muestra_color_repair(estado: EstadoUI, page: FakePage) -> None:
    estado.mostrar_mensaje("Mensaje error", tipo="error")
    snackbar = page.dialogs_shown[0]
    assert isinstance(snackbar, ft.SnackBar)
    assert snackbar.bgcolor == "#e74c3c"  # REPAIR


def test_snackar_exito_muestra_color_clean(estado: EstadoUI, page: FakePage) -> None:
    estado.mostrar_mensaje("Mensaje exito", tipo="exito")
    snackbar = page.dialogs_shown[0]
    assert isinstance(snackbar, ft.SnackBar)
    assert snackbar.bgcolor == "#2ecc71"  # CLEAN


# ---------------------------------------------------------------------------
# AlertDialog info
# ---------------------------------------------------------------------------

def test_dialogo_info_tiene_una_accion_y_cierra(estado: EstadoUI, page: FakePage) -> None:
    estado.mostrar_dialogo_info("Titulo", "Mensaje", texto_boton="Aceptar")
    assert len(page.dialogs_shown) == 1
    dlg = page.dialogs_shown[0]
    assert isinstance(dlg, ft.AlertDialog)
    assert dlg.title.value == "Titulo"
    assert isinstance(dlg.content, ft.Text)
    assert dlg.content.value == "Mensaje"
    assert len(dlg.actions) == 1
    assert dlg.open is True

    # Simular click del boton de cierre
    boton = dlg.actions[0]
    boton.on_click(None)
    assert dlg.open is False
    assert page.update_calls >= 1


# ---------------------------------------------------------------------------
# AlertDialog confirmacion
# ---------------------------------------------------------------------------

def test_dialogo_confirmacion_ejecuta_callback_al_aceptar(
    estado: EstadoUI, page: FakePage
) -> None:
    ejecutado = {"valor": False}

    def al_confirmar() -> None:
        ejecutado["valor"] = True

    estado.mostrar_dialogo_confirmacion(
        "Confirmar", "¿Seguro?", al_confirmar=al_confirmar
    )
    dlg = page.dialogs_shown[0]
    assert isinstance(dlg, ft.AlertDialog)
    assert len(dlg.actions) == 2
    assert dlg.open is True

    # Aceptar: ejecuta callback y cierra
    dlg.actions[1].on_click(None)
    assert ejecutado["valor"] is True
    assert dlg.open is False


def test_dialogo_confirmacion_no_ejecuta_callback_al_cancelar(
    estado: EstadoUI, page: FakePage
) -> None:
    ejecutado = {"valor": False}

    def al_confirmar() -> None:
        ejecutado["valor"] = True

    estado.mostrar_dialogo_confirmacion(
        "Confirmar", "¿Seguro?", al_confirmar=al_confirmar
    )
    dlg = page.dialogs_shown[0]

    # Cancelar: no ejecuta callback pero cierra
    dlg.actions[0].on_click(None)
    assert ejecutado["valor"] is False
    assert dlg.open is False


# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------

def test_banner_atributos_exactos_al_tester(estado: EstadoUI, page: FakePage) -> None:
    banner = estado.mostrar_banner(
        "Ten cuidado: los cambios no guardados se perderan al cerrar.",
        texto_principal="Entendido",
    )
    assert banner is not None
    assert isinstance(banner, ft.Banner)
    assert banner.open is True
    assert len(page.dialogs_shown) == 1

    # bgcolor por defecto AMBER_100
    assert banner.bgcolor == ft.Colors.AMBER_100

    # leading = Icon(WARNING, AMBER)
    assert isinstance(banner.leading, ft.Icon)
    assert banner.leading.color == ft.Colors.AMBER

    # content = Row con Text(mensaje, BLACK), alineacion START
    assert isinstance(banner.content, ft.Row)
    assert banner.content.alignment == ft.MainAxisAlignment.START
    texto = banner.content.controls[0]
    assert isinstance(texto, ft.Text)
    assert texto.color == ft.Colors.BLACK
    assert "cambios no guardados" in texto.value

    # content_padding vertical=4, horizontal=16
    assert banner.content_padding.top == 4
    assert banner.content_padding.bottom == 4
    assert banner.content_padding.left == 16
    assert banner.content_padding.right == 16

    # actions = [Row([TextButton style BLACK], alignment=END)]
    assert len(banner.actions) == 1
    actions_row = banner.actions[0]
    assert isinstance(actions_row, ft.Row)
    assert actions_row.alignment == ft.MainAxisAlignment.END
    boton = actions_row.controls[0]
    assert isinstance(boton, ft.TextButton)
    assert boton.style.color == ft.Colors.BLACK


def test_banner_ocultar(estado: EstadoUI, page: FakePage) -> None:
    banner = estado.mostrar_banner("Mensaje banner")
    assert estado._banner_activo is banner
    assert banner.open is True

    estado.ocultar_banner()
    assert banner.open is False
    assert estado._banner_activo is None
    assert page.update_calls >= 1


def test_ocultar_banner_sin_activo_no_rompe(estado: EstadoUI, page: FakePage) -> None:
    # No hay banner activo; no debe lanzar excepcion
    estado.ocultar_banner()
    assert estado._banner_activo is None
