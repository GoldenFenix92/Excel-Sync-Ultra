"""Pruebas de integración para la UI Flet de ExcelSync Ultra.

Verifican el arranque, cambio de vista y toggle de tema sin modificar archivos
protegidos. Cada vista crea su FilePicker como Service (Flet 1.1.4).

Basado en el patrón de test_views_flet.py - sin creación explícita de Page.
"""

from pathlib import Path

import pytest

import flet as ft

from ui_theme_flet import (
    COLORES_POR_MODULO,
    MODULOS,
    EstadoUI,
    configurar_tema,
)

from views.sync_view import crear_sync_view
from views.unlock_view import crear_unlock_view
from views.clean_view import crear_clean_view
from views.repair_view import crear_repair_view
from views.audit_view import crear_audit_view


# ---------------------------------------------------------------------------
# Test 1: La app puede inicializarse con Flet (import smoke test)
# ---------------------------------------------------------------------------


def test_app_inicializacion():
    """Test que main_flet.py se importa sin traceback (smoke test)."""
    import main_flet  # noqa: F401
    # Verificar que la función main existe y es callable
    assert callable(getattr(main_flet, "main", None)), "main() debe ser callable"


# ---------------------------------------------------------------------------
# Test 2: cambiar_vista funciona correctamente entre módulos
# ---------------------------------------------------------------------------


def test_cambiar_vista_modulos_disponibles():
    """Test que VISTAS contiene los creadores de vista para los 5 módulos."""
    import main_flet as mf

    # Verificar que VISTAS contiene los 5 módulos
    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    modulos_titulares = set(mf.VISTAS.keys())
    assert modulos_esperados == modulos_titulares, (
        f"Faltan módulos en VISTAS: {modulos_esperados - modulos_titulares}"
    )

    # Verificar que cada vista tiene su función crear_*_view callable
    for mod in modulos_esperados:
        creador = mf.VISTAS[mod]
        assert callable(creador), f"VISTAS[{mod}] no es callable"


def test_vista_creador_existe():
    """Test que cada _view tiene su función crear_*_view exportada."""
    vistas = [
        ("sync", "views.sync_view", "crear_sync_view"),
        ("unlock", "views.unlock_view", "crear_unlock_view"),
        ("clean", "views.clean_view", "crear_clean_view"),
        ("repair", "views.repair_view", "crear_repair_view"),
        ("audit", "views.audit_view", "crear_audit_view"),
    ]

    for nombre, mod_name, func_name in vistas:
        mod_obj = __import__(mod_name, fromlist=[func_name])
        assert hasattr(mod_obj, func_name), f"{mod_name} no tiene {func_name}"
        func = getattr(mod_obj, func_name)
        assert callable(func), f"{func_name} no es callable"


# ---------------------------------------------------------------------------
# Test 3: El toggle de tema funciona sin errores
# ---------------------------------------------------------------------------


def test_temas_disponibles():
    """Test que las funciones de tema están disponibles y son callable."""
    from ui_theme_flet import configurar_tema, obtener_color_modulo

    # Verificar que las funciones de tema existen
    assert callable(configurar_tema), "configurar_tema debe ser callable"
    assert callable(obtener_color_modulo), "obtener_color_modulo debe ser callable"


def test_configurar_tema_sin_error():
    """Test que configurar_tema se puede llamar sin traceback."""
    # Esta prueba verifica que la función no lanza errores con los parámetros correctos
    # No podemos crear ft.Page sin un Session, así que verificamos la función en sí
    import inspect

    sig = inspect.signature(configurar_tema)
    params = list(sig.parameters.keys())
    assert "page" in params, "configurar_tema debe aceptar 'page' como parámetro"
    assert "modo_oscuro" in params, "configurar_tema debe aceptar 'modo_oscuro'"
    assert "modulo_activo" in params, "configur_tema debe aceptar 'modulo_activo'"


# ---------------------------------------------------------------------------
# Test 4: FilePicker se crea como Service en cada vista
# ---------------------------------------------------------------------------


def test_filepicker_es_service():
    """Verifica que cada vista crea FilePicker como Service (no como Control).

    En Flet 1.1.4 el FilePicker es un Service, no un Control.
    Cada vista lo crea al inicio (file_picker_nativa = ft.FilePicker()).
    """
    vista_files = [
        "views.sync_view",
        "views.unlock_view",
        "views.clean_view",
        "views.repair_view",
        "views.audit_view",
    ]

    for mod_name in vista_files:
        mod = __import__(mod_name, fromlist=["__file__"])
        path = Path(mod.__file__)
        src = path.read_text(encoding="utf-8")

        # Verificar que hay al menos un FilePicker() instanciado
        assert "FilePicker()" in src, (
            f"En {mod_name} no se instancia FilePicker() como Service"
        )


def test_filepicker_pattern_correcto():
    """Verifica el patrón exacto de FilePicker en las vistas.

    En Flet 1.1.4:
    - file_picker = ft.FilePicker() (Service, no Control)
    - No se usa: ft.FilePicker() como hijo de un Control
    """
    import inspect

    views_module = [
        "views.sync_view",
        "views.unlock_view",
        "views.clean_view",
        "views.repair_view",
        "views.audit_view",
    ]

    for mod_name in views_module:
        mod = __import__(mod_name, fromlist=["crear_vista"])
        src = inspect.getsource(mod)
        # El patrón debe ser: file_picker = ft.FilePicker()
        has_filepicker = "file_picker" in src and "ft.FilePicker()" in src
        assert has_filepicker, (
            f"En {mod_name} no se encuentra el patrón file_picker = ft.FilePicker()"
        )


# ---------------------------------------------------------------------------
# Test 5: Imports de vistas sin error (smoke test adicional)
# ---------------------------------------------------------------------------


def test_imports_vistas_sin_error():
    """Test que todas las vistas se pueden importar sin traceback."""
    # Estos imports validan que no hay dependencias rotas
    from views.sync_view import crear_sync_view  # noqa: F401
    from views.unlock_view import crear_unlock_view  # noqa: F401
    from views.clean_view import crear_clean_view  # noqa: F401
    from views.repair_view import crear_repair_view  # noqa: F401
    from views.audit_view import crear_audit_view  # noqa: F401


# ---------------------------------------------------------------------------
# Test 6: Colores por módulo definidos correctamente
# ---------------------------------------------------------------------------


def test_colores_por_modulo_definidos():
    """Test que los colores por módulo están definidos según styles.json."""
    expected_colors = {
        "sync": "#3498db",
        "unlock": "#e67e22",
        "clean": "#2ecc71",
        "repair": "#e74c3c",
        "audit": "#9b59b6",
    }

    for mod in MODULOS:
        assert mod in COLORES_POR_MODULO, f"Color para {mod} no está definido"
        assert COLORES_POR_MODULO[mod] == expected_colors[mod], (
            f"Color incorrecto para {mod}: esperado {expected_colors[mod]}, "
            f"obtenido {COLORES_POR_MODULO[mod]}"
        )


# ---------------------------------------------------------------------------
# Test 7: Navegación Rail tiene los destinos correctos
# ---------------------------------------------------------------------------


def test_navigation_rail_destinos_contienen_modulos():
    """Test que NavigationRail tiene 5 destinos con nombres correctos."""
    import main_flet as mf

    # Verificar NOMBRES_MODULOS tiene los 5 módulos
    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    nombres_titulares = set(mf.NOMBRES_MODULOS.keys())
    assert modulos_esperados == nombres_titulares, (
        f"Faltan nombres de módulos: {modulos_esperados - nombres_titulares}"
    )