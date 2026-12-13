"""Smoke tests para main_flet.py - ExcelSync Ultra v3.0."""
import pytest


def test_main_flet_sin_errores():
    """Test que main_flet.py se importa sin errores."""
    import main_flet  # noqa: F401


def test_main_funcion_existente_y_invocable():
    """Test que la función main(page: ft.Page) existe y es invocable."""
    import main_flet as mf
    assert callable(mf.main), "main() debe ser callable"


def test_vistas_contiene_modulos():
    """Test que VISTAS contiene los 5 módulos (sync, unlock, clean, repair, audit)."""
    import main_flet as mf
    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    modulos_titulares = set(mf.VISTAS.keys())
    assert modulos_esperados == modulos_titulares, (
        f"Faltan módulos en VISTAS: {modulos_esperados - modulos_titulares}"
    )


def test_iconos_definidos_para_5_modulos():
    """Test que ICONOS está definido para los 5 módulos."""
    import main_flet as mf
    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    iconos_titulares = set(mf.ICONOS.keys())
    assert modulos_esperados == iconos_titulares, (
        f"Faltan iconos para módulos: {modulos_esperados - iconos_titulares}"
    )


def test_nombres_modulos_definidos_para_5_modulos():
    """Test que NOMBRES_MODULOS está definido para los 5 módulos."""
    import main_flet as mf
    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    nombres_titulares = set(mf.NOMBRES_MODULOS.keys())
    assert modulos_esperados == nombres_titulares, (
        f"Faltan nombres de módulos: {modulos_esperados - nombres_titulares}"
    )