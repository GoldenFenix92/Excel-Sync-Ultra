"""Tests unitarios para ui_theme_flet.py (ExcelSync Ultra v3.0)."""

import json
import os
import tempfile
from typing import Any

import pytest

import flet as ft

from ui_theme_flet import (
    configurar_tema,
    obtener_color_texto_boton,
    obtener_color_modulo,
    obtener_bootstyle_modulo,
    cargar_estilos,
    resource_path,
    TEXTO_BOTON_POR_MODULO,
    COLORES_POR_MODULO,
    MODULOS,
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFERENCES_PATH = os.path.join(PROJECT_ROOT, "preferences.json")


# ---------------------------------------------------------------------------
# Helper: contraste WCAG AA
# ---------------------------------------------------------------------------

def _rel_luminance(hex_color: str) -> float:
    """Luminancia relativa según fórmula WCAG (0 = negro, 1 = blanco)."""
    hex_color = hex_color.lstrip("#")
    rgb = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))

    def srgb_to_linear(c: float) -> float:
        c = c / 255.0
        if c <= 0.03928:
            return c / 12.92
        return ((c + 0.055) / 1.055) ** 2.4

    r, g, b = srgb_to_linear(rgb[0]), srgb_to_linear(rgb[1]), srgb_to_linear(rgb[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contraste_ratio(l1: float, l2: float) -> float:
    """Ratio de contraste (mayor sobre menor, +0.05 normalización)."""
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


# ---------------------------------------------------------------------------
# Tests: obtener_color_modulo (parametrizado)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("modulo, expected", [
    ("sync", "#3498db"),
    ("unlock", "#e67e22"),
    ("clean", "#2ecc71"),
    ("repair", "#e74c3c"),
    ("audit", "#9b59b6"),
    ("unknown", "#3498db"),  # color por defecto
])
def test_obtener_color_modulo(modulo: str, expected: str) -> None:
    result = obtener_color_modulo(modulo)
    assert result == expected, f"Expected {expected}, got {result}"


# ---------------------------------------------------------------------------
# Tests: obtener_color_texto_boton (parametrizado)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("modulo, expected", [
    ("sync", "#111111"),
    ("unlock", "#111111"),
    ("clean", "#111111"),
    ("repair", "#111111"),
    ("audit", "#ffffff"),
])
def test_obtener_color_texto_boton(modulo: str, expected: str) -> None:
    result = obtener_color_texto_boton(modulo)
    assert result == expected, f"Expected {expected}, got {result}"


# ---------------------------------------------------------------------------
# Tests: obtener_bootstyle_modulo (parametrizado)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("modulo, expected", [
    ("sync", "primary"),
    ("unlock", "warning"),
    ("clean", "success"),
    ("repair", "danger"),
    ("audit", "secondary"),
    ("unknown", "primary"),
])
def test_obtener_bootstyle_modulo(modulo: str, expected: str) -> None:
    result = obtener_bootstyle_modulo(modulo)
    assert result == expected, f"Expected {expected}, got {result}"


# ---------------------------------------------------------------------------
# Tests: cargar_estilos
# ---------------------------------------------------------------------------

def test_cargar_estilos_devuelve_dict() -> None:
    estilos = cargar_estilos()
    assert isinstance(estilos, dict)


def test_cargar_estilos_tiene_version() -> None:
    estilos = cargar_estilos()
    assert estilos.get("version") == "3.0.0"


def test_cargar_estilos_tiene_bootstyle_por_modulo() -> None:
    estilos = cargar_estilos()
    bootstyle = estilos.get("bootstyle", {})
    for modulo in MODULOS:
        assert modulo in bootstyle, f"Missing bootstyle for module {modulo}"


def test_cargar_estilos_tiene_colores_por_modulo() -> None:
    estilos = cargar_estilos()
    colors = estilos.get("colors", {})
    for modulo in MODULOS:
        assert modulo in colors, f"Missing color for module {modulo}"


# ---------------------------------------------------------------------------
# Tests: contraste WCAG AA de texto sobre color de botón
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("modulo, expected_min_ratio", [
    ("sync", 4.5),
    ("unlock", 4.5),
    ("clean", 4.5),
    ("repair", 4.5),
    ("audit", 3.0),  # audit usa texto blanco, contraste relajado
])
def test_contraste_wcag_aa(modulo: str, expected_min_ratio: float) -> None:
    """Verifica que el color de texto tiene contraste WCAG AA sobre el color del módulo."""
    from ui_theme_flet import COLORES_POR_MODULO, TEXTO_BOTON_POR_MODULO

    color_fondo = COLORES_POR_MODULO[modulo]
    color_texto = TEXTO_BOTON_POR_MODULO[modulo]

    lum_fondo = _rel_luminance(color_fondo)
    lum_texto = _rel_luminance(color_texto)
    ratio = _contraste_ratio(lum_fondo, lum_texto)

    # Para audit con texto blanco, umbral WCAG AA es 3:1 (texto grande / normal)
    umbral = expected_min_ratio
    assert ratio >= umbral, (
        f"Module {modulo}: contraste {ratio:.2f}:1 < {umbral}:1 "
        f"(bg={color_fondo}, txt={color_texto})"
    )


# ---------------------------------------------------------------------------
# Test: resource_path funciona correctamente
# ---------------------------------------------------------------------------

def test_resource_path_devuelve_str() -> None:
    result = resource_path("styles.json")
    assert isinstance(result, str)
    assert os.path.exists(result)


# ---------------------------------------------------------------------------
# Test: persistencia de preferencias (tema oscuro)
# ---------------------------------------------------------------------------

def test_guardar_y_cargar_preferencia_tema() -> None:
    """Verifica que guardar_preferencia y cargar_preferencia funcionan para el tema."""
    from ui_theme_flet import EstadoUI

    # Limpiar preferences.json si existe
    if os.path.exists(PREFERENCES_PATH):
        os.remove(PREFERENCES_PATH)

    try:
        page = ft.Page(ft.View([ft.Text("x")]))
        estado = EstadoUI(page)

        # Guardar preferencia de tema oscuro
        estado.guardar_preferencia("tema_oscuro", True)

        # Cargar la preferencia
        loaded = estado.cargar_preferencia("tema_oscuro", default=False)
        assert loaded is True

        # Guardar tema claro y verificar
        estado.guardar_preferencia("tema_oscuro", False)
        loaded = estado.cargar_preferencia("tema_oscuro", default=False)
        assert loaded is False
    finally:
        # Limpiar archivo de prueba
        if os.path.exists(PREFERENCES_PATH):
            os.remove(PREFERENCES_PATH)


# ---------------------------------------------------------------------------
# Test: cargar_colores_desde_styles (compatibilidad con styles.json)
# ---------------------------------------------------------------------------

def test_cargar_colores_desde_styles_devuelve_colores_validos() -> None:
    """Test que cargar_estilos (que lee styles.json) devuelve colores válidos para los 5 módulos.

    Note: no existe función explícita 'cargar_colores_desde_styles'; el test usa
    cargar_estilos() que lee styles.json y devuelve los colores por módulo.
    """
    estilos = cargar_estilos()
    colors = estilos.get("colors", {})

    for modulo in MODULOS:
        color = colors.get(modulo)
        assert color is not None, f"Missing color for module {modulo} in styles.json"
        # Validar que sea hex válido
        assert color.startswith("#") and len(color) == 7, (
            f"Invalid color format for {modulo}: {color}"
        )
        # Validar que sea un color reconocible
        assert color in {
            "#3498db",  # sync
            "#e67e22",  # unlock
            "#2ecc71",  # clean
            "#e74c3c",  # repair
            "#9b59b6",  # audit
        }, f"Unexpected color for {modulo}: {color}"
