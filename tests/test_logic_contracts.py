"""Pruebas de contrato entre las interfaces y sus modulos de logica."""

import ast
import importlib
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _modulos_logica_importados(arbol: ast.Module) -> set[str]:
    modulos = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                if alias.name.endswith("_logic"):
                    modulos.add(alias.name)
    return modulos


@pytest.mark.parametrize(
    "archivo_ui",
    sorted(PROJECT_ROOT.glob("*_ui.py")),
    ids=lambda ruta: ruta.name,
)
def test_funciones_de_logica_invocadas_existen(archivo_ui: Path) -> None:
    """Toda función de *_logic llamada desde una UI debe existir."""
    arbol = ast.parse(archivo_ui.read_text(encoding="utf-8"), filename=str(archivo_ui))
    modulos = _modulos_logica_importados(arbol)
    if not modulos:
        pytest.skip(f"{archivo_ui.name} no importa módulos de lógica")

    funciones_por_modulo: dict[str, set[str]] = {}
    for nombre_modulo in modulos:
        modulo = importlib.import_module(nombre_modulo)
        funciones_por_modulo[nombre_modulo] = {
            nombre
            for nombre in dir(modulo)
            if not nombre.startswith("_")
        }

    faltantes = []
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.Call):
            continue
        if not isinstance(nodo.func, ast.Attribute):
            continue
        if not isinstance(nodo.func.value, ast.Name):
            continue
        modulo = nodo.func.value.id
        if modulo not in funciones_por_modulo:
            continue
        funcion = nodo.func.attr
        if funcion not in funciones_por_modulo[modulo]:
            faltantes.append(f"{modulo}.{funcion} (línea {nodo.lineno})")

    assert not faltantes, (
        f"{archivo_ui.name} llama funciones inexistentes:\n"
        + "\n".join(faltantes)
    )
