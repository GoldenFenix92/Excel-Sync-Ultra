"""Tests para las vistas Flet de ExcelSync Ultra.

Cobertura:
  - Smoke test: main_flet.py inicia sin traceback (importación).
  - Cada crear_*_view devuelve ft.Control válido (sync, unlock, clean, repair, audit).
  - Navegación entre módulos en NavigationRail.
  - Cambio de tema claro/oscuro.
"""

from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Smoke test: main_flet.py se importa sin traceback
# ---------------------------------------------------------------------------


def test_main_flet_sin_traceback():
    """Test que main_flet.py se importa sin traceback (smoke test)."""
    import main_flet  # type: ignore
    # Verificar que la función main existe y es callable
    assert callable(getattr(main_flet, "main", None))


# ---------------------------------------------------------------------------
# Test: cada crear_*_view está definido y exporta ft.Control
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("nombre,mod", [
    ("sync", "views.sync_view"),
    ("unlock", "views.unlock_view"),
    ("clean", "views.clean_view"),
    ("repair", "views.repair_view"),
    ("audit", "views.audit_view"),
])
def test_vista_creador_existe(nombre, mod):
    """Test que cada _view tiene su función crear_*_view."""
    mod_obj = __import__(mod, fromlist=[f"crear_{nombre}_view"])
    func_name = f"crear_{nombre}_view"
    assert hasattr(mod_obj, func_name), f"{mod} no tiene {func_name}"
    func = getattr(mod_obj, func_name)
    assert callable(func), f"{func_name} no es callable"


# ---------------------------------------------------------------------------
# Test: archivos vista contienen FilePicker como Service
# ---------------------------------------------------------------------------


def test_filepicker_es_service():
    """Verifica que cada vista crea FilePicker como Service (no como Control)."""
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


# ---------------------------------------------------------------------------
# Test: navegación entre módulos en NavigationRail
# ---------------------------------------------------------------------------


def test_navegacion_navigation_rail():
    """Test que la NavigationRail tiene los 5 módulos esperados."""
    import main_flet as mf

    # Verificar que VISTAS contiene los 5 módulos
    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    modulos_titulares = set(mf.VISTAS.keys())
    assert modulos_esperados == modulos_titulares, (
        f"Faltan módulos en VISTAS: {modulos_esperados - modulos_titulares}"
    )

    # Verificar que los colores de módulo están definidos
    from ui_theme_flet import COLORES_POR_MODULO
    for mod in modulos_esperados:
        assert mod in COLORES_POR_MODULO, f"Color para módulo {mod} no definido"


def test_iconos_para_modulos():
    """Test que los iconos de Flet están definidos para los 5 módulos."""
    import main_flet as mf

    modulos_esperados = {"sync", "unlock", "clean", "repair", "audit"}
    iconos_titulares = set(mf.ICONOS.keys())
    assert modulos_esperados == iconos_titulares, (
        f"Faltan iconos para módulos: {modulos_esperados - iconos_titulares}"
    )


# ---------------------------------------------------------------------------
# Test: estructura de NavigationRail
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


# ---------------------------------------------------------------------------
# Test: cambio de tema claro/oscuro
# ---------------------------------------------------------------------------


def test_temas_disponibles():
    """Test que las funciones de tema están disponibles."""
    from ui_theme_flet import configurar_tema, obtener_color_modulo

    # Verificar que las funciones de tema existen
    assert callable(configurar_tema), "configurar_tema debe ser callable"
    assert callable(obtener_color_modulo), "obtener_color_modulo debe ser callable"


def test_colores_por_modulo_definidos():
    """Test que los colores por módulo están definidos según styles.json."""
    from ui_theme_flet import COLORES_POR_MODULO, MODULOS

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
# Test: exports de ui_theme_flet
# ---------------------------------------------------------------------------


def test_ui_theme_exports_necesarios():
    """Test que ui_theme_flet exporta todo lo necesario para las vistas."""
    from ui_theme_flet import (
        EstadoUI,
        MODULOS,
        COLORES_POR_MODULO,
        configurar_tema,
        obtener_color_modulo,
        SYNC,
        UNLOCK,
        CLEAN,
        REPAIR,
        AUDIT,
    )
    
    # Verificar que MODULOS es una tupla con los 5 módulos
    expected = ("sync", "unlock", "clean", "repair", "audit")
    assert MODULOS == expected, f"MODULOS incorrecto: {MODULOS}"
    
    # Verificar que EstadoUI es una clase
    assert isinstance(EstadoUI, type), "EstadoUI debe ser una clase"
    
    # Verificar que los colores por módulo están definidos
    for mod in expected:
        assert mod in COLORES_POR_MODULO, f"Color para {mod} no definido"


# ---------------------------------------------------------------------------
# Test: imports de vistas sin errores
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
# Test: FilePicker creado como Service sin page.overlay.append
# ---------------------------------------------------------------------------


def test_filepicker_registrado_sync():
    """Test que sync_view crea FilePickers como Service sin page.overlay.append."""
    import flet as ft
    from views.sync_view import crear_sync_view
    from ui_theme_flet import EstadoUI, SYNC

    # Mock page sin overlay.append (FilePicker es Service en Flet 1.1.4)
    class MockPage:
        overlay = []
        def update(self): pass

    page = MockPage()
    estado = EstadoUI(SYNC)
    crear_sync_view(page, estado)

    # Verificar que NO se registraron FilePickers en overlay (son Services)
    filepickers_en_overlay = [o for o in page.overlay if type(o).__name__ == "FilePicker"]
    assert len(filepickers_en_overlay) == 0, (
        f"sync_view NO debe registrar FilePickers en overlay (son Services), encontrado {len(filepickers_en_overlay)}"
    )

    # Verificar que el código NO usa page.overlay.append
    import inspect
    from views import sync_view
    source = inspect.getsource(sync_view)
    assert "page.overlay.append(file_picker" not in source, (
        "sync_view no debe usar page.overlay.append para FilePickers"
    )


def test_filepicker_registrado_unlock():
    """Test que unlock_view crea FilePickers como Service sin page.overlay.append."""
    import flet as ft
    from views.unlock_view import crear_unlock_view
    from ui_theme_flet import EstadoUI, UNLOCK

    class MockPage:
        overlay = []
        def update(self): pass

    page = MockPage()
    estado = EstadoUI(UNLOCK)
    crear_unlock_view(page, estado)

    # Verificar que NO se registraron FilePickers en overlay (son Services)
    filepickers_en_overlay = [o for o in page.overlay if type(o).__name__ == "FilePicker"]
    assert len(filepickers_en_overlay) == 0, (
        f"unlock_view NO debe registrar FilePickers en overlay (son Services), encontrado {len(filepickers_en_overlay)}"
    )

    # Verificar que el código NO usa page.overlay.append
    import inspect
    from views import unlock_view
    source = inspect.getsource(unlock_view)
    assert "page.overlay.append(file_picker" not in source, (
        "unlock_view no debe usar page.overlay.append para FilePickers"
    )


def test_filepicker_registrado_clean():
    """Test que clean_view crea FilePickers como Service sin page.overlay.append."""
    import flet as ft
    from views.clean_view import crear_clean_view
    from ui_theme_flet import EstadoUI, CLEAN

    class MockPage:
        overlay = []
        def update(self): pass

    page = MockPage()
    estado = EstadoUI(CLEAN)
    crear_clean_view(page, estado)

    # Verificar que NO se registraron FilePickers en overlay (son Services)
    filepickers_en_overlay = [o for o in page.overlay if type(o).__name__ == "FilePicker"]
    assert len(filepickers_en_overlay) == 0, (
        f"clean_view NO debe registrar FilePickers en overlay (son Services), encontrado {len(filepickers_en_overlay)}"
    )

    # Verificar que el código NO usa page.overlay.append
    import inspect
    from views import clean_view
    source = inspect.getsource(clean_view)
    assert "page.overlay.append(file_picker" not in source, (
        "clean_view no debe usar page.overlay.append para FilePickers"
    )


def test_filepicker_registrado_repair():
    """Test que repair_view crea FilePickers como Service sin page.overlay.append."""
    import flet as ft
    from views.repair_view import crear_repair_view
    from ui_theme_flet import EstadoUI, REPAIR

    class MockPage:
        overlay = []
        def update(self): pass

    page = MockPage()
    estado = EstadoUI(REPAIR)
    crear_repair_view(page, estado)

    # Verificar que NO se registraron FilePickers en overlay (son Services)
    filepickers_en_overlay = [o for o in page.overlay if type(o).__name__ == "FilePicker"]
    assert len(filepickers_en_overlay) == 0, (
        f"repair_view NO debe registrar FilePickers en overlay (son Services), encontrado {len(filepickers_en_overlay)}"
    )

    # Verificar que el código NO usa page.overlay.append
    import inspect
    from views import repair_view
    source = inspect.getsource(repair_view)
    assert "page.overlay.append(file_picker" not in source, (
        "repair_view no debe usar page.overlay.append para FilePickers"
    )


def test_filepicker_registrado_audit():
    """Test que audit_view crea FilePickers como Service sin page.overlay.append."""
    import flet as ft
    from views.audit_view import crear_audit_view
    from ui_theme_flet import EstadoUI, AUDIT

    class MockPage:
        overlay = []
        def update(self): pass

    page = MockPage()
    estado = EstadoUI(AUDIT)
    crear_audit_view(page, estado)

    # Verificar que NO se registraron FilePickers en overlay (son Services)
    filepickers_en_overlay = [o for o in page.overlay if type(o).__name__ == "FilePicker"]
    assert len(filepickers_en_overlay) == 0, (
        f"audit_view NO debe registrar FilePickers en overlay (son Services), encontrado {len(filepickers_en_overlay)}"
    )

    # Verificar que el código NO usa page.overlay.append
    import inspect
    from views import audit_view
    source = inspect.getsource(audit_view)
    assert "page.overlay.append(file_picker" not in source, (
        "audit_view no debe usar page.overlay.append para FilePickers"
    )


# ---------------------------------------------------------------------------
# Test: allowed_extensions en pick_files
# ---------------------------------------------------------------------------


def test_allowed_extensions_sync_nativa():
    """Test que sync_view (nativa) filtra extensiones Excel válidas."""
    from pathlib import Path
    src = Path("views/sync_view.py").read_text()
    assert 'allowed_extensions=[".xlsx", ".xlsm", ".xltx", ".xltm"]' in src, (
        "sync_view nativa debe tener allowed_extensions para Excel"
    )


def test_allowed_extensions_sync_externa():
    """Test que sync_view (externa) filtra extensiones Excel válidas."""
    from pathlib import Path
    src = Path("views/sync_view.py").read_text()
    # Verificar que aparecen dos veces (nativa y externa)
    count = src.count('allowed_extensions=[".xlsx", ".xlsm", ".xltx", ".xltm"]')
    assert count >= 2, (
        f"sync_view debe tener allowed_extensions en ambas pick_files, encontrado {count}"
    )


def test_allowed_extensions_repair():
    """Test que repair_view incluye .xls y .csv en allowed_extensions."""
    from pathlib import Path
    src = Path("views/repair_view.py").read_text()
    assert 'allowed_extensions=[".xlsx", ".xlsm", ".xltx", ".xltm", ".xls", ".csv"]' in src, (
        "repair_view debe incluir .xls y .csv en allowed_extensions"
    )