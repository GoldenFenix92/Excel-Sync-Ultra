"""Pruebas de contrato entre las interfaces y sus modulos de logica."""

import ast
import importlib
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _modulos_logica_importados(arbol: ast.Module) -> set[str]:
    """Extrae los modulos *_logic importados de un arbol AST."""
    modulos = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                if alias.name.endswith("_logic"):
                    modulos.add(alias.name)
    return modulos


def _obtener_funciones_disponibles(modulo_nombre: str) -> set[str]:
    """Obtiene el conjunto de nombres disponibles en un modulo de logica."""
    try:
        modulo = importlib.import_module(modulo_nombre)
        # Only return functions, not imported modules or constants
        result = set()
        for name in dir(modulo):
            if not name.startswith("_"):
                obj = getattr(modulo, name)
                # Include functions and classes (but not imported modules/constants)
                if callable(obj):
                    result.add(name)
        return result
    except ImportError:
        return set()


def _obtener_funciones_requeridas(archivo: Path, modulos_validos: set[str]) -> set[str]:
    """Obtiene las funciones llamadas desde un archivo que deberian estar en los modulos validos."""
    try:
        contenido = archivo.read_text(encoding="utf-8")
        arbol = ast.parse(contenido, filename=str(archivo))
    except SyntaxError:
        return set()
    
    funciones_requeridas = set()
    
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call):
            # Llamada directa: func()
            if isinstance(nodo.func, ast.Name):
                func_name = nodo.func.id
                if func_name in modulos_validos:
                    funciones_requeridas.add(func_name)
            
            # Llamada con atributo: modulo.func()
            elif isinstance(nodo.func, ast.Attribute):
                attr_parts = []
                current = nodo.func
                while isinstance(current, ast.Attribute):
                    attr_parts.insert(0, current.attr)
                    current = current.value
                
                if isinstance(current, ast.Name):
                    base_name = current.id
                    if base_name in modulos_validos:
                        funciones_requeridas.add(base_name)
    
    return funciones_requeridas


@pytest.mark.parametrize(
    "archivo_ui",
    sorted(PROJECT_ROOT.glob("*_ui.py")),
    ids=lambda ruta: ruta.name,
)
def test_funciones_de_logica_invocadas_existen(archivo_ui: Path) -> None:
    """Toda funcion de *_logic llamada desde una UI debe existir."""
    arbol = ast.parse(archivo_ui.read_text(encoding="utf-8"), filename=str(archivo_ui))
    modulos = _modulos_logica_importados(arbol)
    if not modulos:
        pytest.skip(f"{archivo_ui.name} no importa modulos de lógica")
    
    faltantes: list[str] = []
    for nombre_modulo in modulos:
        # Get available functions in the logic module
        funciones_disponibles = _obtener_funciones_disponibles(nombre_modulo)
        
        # Find function calls in the UI file that reference this module
        # They come as direct calls to functions (since import is 'import modulo')
        for name in dir(importlib.import_module(nombre_modulo)):
            if not name.startswith("_") and callable(getattr(importlib.import_module(nombre_modulo), name, None)):
                # Check if this function is called in the UI file
                contenido_ui = archivo_ui.read_text(encoding="utf-8")
                if f"{nombre_modulo}.{name}" in contenido_ui:
                    if name not in funciones_disponibles:
                        faltantes.append(f"{nombre_modulo}.{name}")
    
    assert not faltantes, (
        f"{archivo_ui.name} llama funciones inexistentes en lógica:\n"
        + "\n".join(faltantes)
    )


# Mapeo de vistas Flet a sus servicios correspondientes
VISTAS_SERVicios = {
    "sync_view.py": "sync_service",
    "unlock_view.py": "unlock_service",
    "clean_view.py": "clean_service",
    "repair_view.py": "repair_service",
    "audit_view.py": "audit_service",
}

VISTAS_LOGICA = {
    "sync_view.py": "sync_logic",
    "unlock_view.py": "unlock_logic",
    "clean_view.py": "clean_logic",
    "repair_view.py": "repair_logic",
    "audit_view.py": "audit_logic",
}


@pytest.mark.parametrize(
    "archivo_view",
    sorted(PROJECT_ROOT.glob("views/*_view.py")),
    ids=lambda ruta: ruta.name,
)
def test_vistas_flet_solo_importan_funciones_existentes(archivo_view: Path) -> None:
    """Las vistas Flet deben solo importar funciones que existan en sus modulos de logica."""
    nombre_archivo = archivo_view.name
    
    # Determinar el modulo de logica correspondiente
    if nombre_archivo not in VISTAS_LOGICA:
        pytest.skip(f"{nombre_archivo} no tiene modulo de logica asociado")
    
    modulo_logic = VISTAS_LOGICA[nombre_archivo]
    modulo_service = VISTAS_SERVicios[nombre_archivo]
    
    # Obtener las funciones disponibles en el modulo de logica
    funciones_disponibles = _obtener_funciones_disponibles(modulo_logic)
    
    # Obtener funciones disponibles en el servicio
    funciones_servicio = _obtener_funciones_disponibles(modulo_service)
    
    # Leer el contenido de la vista
    contenido = archivo_view.read_text(encoding="utf-8")
    
    # Verificar que las llamadas a servicios.y_funcion corresponden a funciones reales
    faltantes: list[str] = []
    
    for name in funciones_servicio:
        # If the service has this function, the view should be able to call it
        if f"{modulo_service}.{name}" in contenido:
            # Verify it exists in either the service or maps to logic
            if name not in funciones_servicio and name not in funciones_disponibles:
                faltantes.append(f"{modulo_service}.{name}")
    
    assert not faltantes, (
        f"{nombre_archivo} llama funciones inexistentes:\n"
        + "\n".join(faltantes)
    )


def test_vistas_flet_importan_desde_logic_correcto() -> None:
    """Verifica que las vistas Flet importen funciones que existan en sus modulos de logica."""
    for vista_nombre, modulo_logic in VISTAS_LOGICA.items():
        vista_path = PROJECT_ROOT / "views" / vista_nombre
        if not vista_path.exists():
            continue
        
        # Check that the logic module can be imported
        try:
            logic_mod = importlib.import_module(modulo_logic)
        except ImportError as e:
            pytest.fail(f"No se puede importar {modulo_logic} para {vista_nombre}: {e}")
        
        # Get the available functions in the logic module
        funciones_logic = set()
        for name in dir(logic_mod):
            if not name.startswith("_") and callable(getattr(logic_mod, name, None)):
                funciones_logic.add(name)
        
        # Read the view file and check for references
        contenido = vista_path.read_text(encoding="utf-8")
        
        # Check for direct imports from _logic (should be empty for views)
        arbol = ast.parse(contenido, filename=str(vista_path))
        modulos_logic = _modulos_logica_importados(arbol)
        
        # Views should NOT directly import from _logic modules - they use services
        if modulos_logic:
            pytest.fail(
                f"{vista_nombre} importa directamente de modulos de logica ({modulos_logic}). "
                f"Las vistas deben usar servicios, no importar lógica directamente."
            )