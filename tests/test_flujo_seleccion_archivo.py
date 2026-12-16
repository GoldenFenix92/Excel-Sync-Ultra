"""Pruebas unitarias para el flujo seleccion de archivo -> menu de modulos -> vista."""

import asyncio
from typing import Any
from unittest.mock import AsyncMock, patch

import flet as ft
import pytest

import main as app_main
from ui_theme_flet import EstadoUI
from views.audit_view import crear_audit_view
from views.clean_view import crear_clean_view
from views.repair_view import crear_repair_view
from views.sync_view import crear_sync_view
from views.unlock_view import crear_unlock_view


class FakeWindow:
    """Fake ligero de ft.Window para pruebas headless."""

    def __init__(self) -> None:
        self.width = 0
        self.height = 0
        self.min_width = 0
        self.min_height = 0
        self.resizable = False
        self.icon = ""
        self.center_calls = 0

    async def center(self) -> None:
        self.center_calls += 1


class FakePage:
    """Fake de ft.Page para validar main() y vistas sin ventana grafica."""

    def __init__(self) -> None:
        self.controls: list[Any] = []
        self.dialogs_shown: list[Any] = []
        self.update_calls: int = 0
        self.theme_mode = ft.ThemeMode.DARK
        self.bgcolor = None
        self.title = ""
        self.width = 680
        self.height = 700
        self.on_resize = None
        self.window = FakeWindow()

    def add(self, *controls: Any) -> None:
        self.controls.extend(controls)

    def show_dialog(self, dialog: Any) -> None:
        dialog.open = True
        self.dialogs_shown.append(dialog)

    def update(self) -> None:
        self.update_calls += 1

    def run_task(self, handler, *args, **kwargs) -> None:
        asyncio.run(handler(*args, **kwargs))


def _encontrar_controles(raiz: Any, tipo: type) -> list[Any]:
    encontrados: list[Any] = []
    if isinstance(raiz, tipo):
        encontrados.append(raiz)
    contenido = getattr(raiz, "content", None)
    if contenido is not None:
        encontrados.extend(_encontrar_controles(contenido, tipo))
    for hijo in getattr(raiz, "controls", []) or []:
        encontrados.extend(_encontrar_controles(hijo, tipo))
    return encontrados


def _archivo_fake(ruta: str = "C:/tmp/datos.xlsx", nombre: str = "datos.xlsx") -> ft.FilePickerFile:
    return ft.FilePickerFile(id=1, name=nombre, size=1024, path=ruta)


def test_seleccion_archivo_inicial_abre_dialogo_modulos(monkeypatch: pytest.MonkeyPatch) -> None:
    page = FakePage()
    pick_mock = AsyncMock(return_value=[_archivo_fake()])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    app_main.main(page)

    botones = _encontrar_controles(page.controls[0], ft.FilledButton)
    btn_seleccionar = next(b for b in botones if "Seleccionar archivo" in str(b.content))
    btn_seleccionar.on_click(None)

    pick_mock.assert_awaited_once()
    dialogos = [d for d in page.dialogs_shown if isinstance(d, ft.AlertDialog)]
    assert len(dialogos) == 1
    dlg = dialogos[0]
    assert dlg.open is True
    assert dlg.modal is True

    textos = _encontrar_controles(dlg.content, ft.Text)
    valores = [t.value for t in textos]
    assert "datos.xlsx" in valores
    for nombre_modulo in app_main.NOMBRES_MODULOS.values():
        assert nombre_modulo in valores


def test_cancelar_selector_inicial_no_abre_dialogo(monkeypatch: pytest.MonkeyPatch) -> None:
    page = FakePage()
    pick_mock = AsyncMock(return_value=[])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    app_main.main(page)

    botones = _encontrar_controles(page.controls[0], ft.FilledButton)
    btn_seleccionar = next(b for b in botones if "Seleccionar archivo" in str(b.content))
    btn_seleccionar.on_click(None)

    pick_mock.assert_awaited_once()
    dialogos = [d for d in page.dialogs_shown if isinstance(d, ft.AlertDialog)]
    assert dialogos == []


@pytest.mark.parametrize("indice_modulo,nombre_esperado", [
    (1, "Liberar protecciones"),
    (2, "Limpieza extrema"),
    (3, "Recuperaci"),
    (4, "Auditor"),
])
def test_elegir_modulo_precarga_archivo_y_oculta_inicio(
    monkeypatch: pytest.MonkeyPatch,
    indice_modulo: int,
    nombre_esperado: str,
) -> None:
    page = FakePage()
    pick_mock = AsyncMock(return_value=[_archivo_fake("C:/tmp/prueba.xlsx", "prueba.xlsx")])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    app_main.main(page)

    columna_principal = page.controls[0]
    contenedor_inicial = columna_principal.controls[1]
    contenedor_modulo = columna_principal.controls[2]

    botones = _encontrar_controles(columna_principal, ft.FilledButton)
    btn_seleccionar = next(b for b in botones if "Seleccionar archivo" in str(b.content))
    btn_seleccionar.on_click(None)

    dlg = page.dialogs_shown[0]
    lista_modulos = dlg.content.content.controls[2]
    tarjetas = lista_modulos.controls
    assert len(tarjetas) == 5

    tarjetas[indice_modulo].on_click(None)

    assert dlg.open is False
    assert contenedor_inicial.visible is False
    assert contenedor_modulo.visible is True
    assert nombre_esperado in app_main.NOMBRES_MODULOS[list(app_main.NOMBRES_MODULOS.keys())[indice_modulo]]

    textos_vista = [t.value for t in _encontrar_controles(contenedor_modulo, ft.Text)]
    assert "prueba.xlsx" in textos_vista


def test_elegir_modulo_sync_abre_dialogo_origen_externo(monkeypatch: pytest.MonkeyPatch) -> None:
    page = FakePage()
    pick_mock = AsyncMock(return_value=[_archivo_fake("C:/tmp/sync_input.xlsx", "sync_input.xlsx")])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    app_main.main(page)

    botones = _encontrar_controles(page.controls[0], ft.FilledButton)
    btn_seleccionar = next(b for b in botones if "Seleccionar archivo" in str(b.content))
    btn_seleccionar.on_click(None)

    dlg_modulos = page.dialogs_shown[0]
    tarjetas = dlg_modulos.content.content.controls[2].controls
    tarjetas[0].on_click(None)  # sync

    assert dlg_modulos.open is False
    dialogos = [d for d in page.dialogs_shown if isinstance(d, ft.AlertDialog)]
    assert len(dialogos) == 2
    dlg_origen = dialogos[1]
    assert dlg_origen.open is True
    textos = [t.value for t in _encontrar_controles(dlg_origen.content, ft.Text)]
    assert any("sync_input.xlsx" in v for v in textos)


@pytest.mark.parametrize("creadora,clave", [
    (crear_unlock_view, "unlock"),
    (crear_clean_view, "clean"),
    (crear_repair_view, "repair"),
    (crear_audit_view, "audit"),
])
def test_vistas_modulo_actualizan_archivo_con_retorno_pick_files(
    monkeypatch: pytest.MonkeyPatch,
    creadora,
    clave: str,
) -> None:
    page = FakePage()
    estado = EstadoUI(page)
    pick_mock = AsyncMock(return_value=[_archivo_fake("C:/tmp/interno.xlsx", "interno.xlsx")])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    loading_pickers: set[str] = set()
    pickers = {clave: ft.FilePicker()}
    vista = creadora(page, estado, file_pickers=pickers, loading_pickers=loading_pickers)

    botones = _encontrar_controles(vista, ft.FilledButton)
    btn_pick = next(b for b in botones if "Seleccionar archivo" in str(b.content))
    btn_pick.on_click(None)

    assert clave not in loading_pickers
    textos = [t.value for t in _encontrar_controles(vista, ft.Text)]
    assert "interno.xlsx" in textos


def test_sync_view_pickers_nativa_y_externa(monkeypatch: pytest.MonkeyPatch) -> None:
    page = FakePage()
    estado = EstadoUI(page)
    loading_pickers: set[str] = set()
    pickers = {"sync_nativa": ft.FilePicker(), "sync_externa": ft.FilePicker()}

    with patch.object(
        ft.FilePicker,
        "pick_files",
        new=AsyncMock(side_effect=[
            [_archivo_fake("C:/tmp/nativa.xlsx", "nativa.xlsx")],
            [_archivo_fake("C:/tmp/externa.xlsx", "externa.xlsx")],
        ]),
    ):
        vista = crear_sync_view(page, estado, file_pickers=pickers, loading_pickers=loading_pickers)
        botones = _encontrar_controles(vista, ft.FilledButton)
        btn_nat = next(b for b in botones if "nativo" in str(b.content))
        btn_ext = next(b for b in botones if "externo" in str(b.content))

        btn_nat.on_click(None)
        btn_ext.on_click(None)

    assert "sync_nativa" not in loading_pickers
    assert "sync_externa" not in loading_pickers
    textos = [t.value for t in _encontrar_controles(vista, ft.Text)]
    assert "nativa.xlsx" in textos
    assert "externa.xlsx" in textos


def test_sin_mojibake_en_textos_ui() -> None:
    import pathlib

    patrones_rotos = ("\u00c3", "\u00c2", "\u00e2\u2020", "\u00e2\u20ac", "\ufffd")
    archivos = [pathlib.Path("main.py"), pathlib.Path("ui_theme_flet.py"), *pathlib.Path("views").glob("*.py")]
    for archivo in archivos:
        contenido = archivo.read_text(encoding="utf-8")
        for patron in patrones_rotos:
            assert patron not in contenido, f"Mojibake {patron!r} detectado en {archivo}"

    assert app_main.NOMBRES_MODULOS["sync"] == "Sincronización"
    assert app_main.NOMBRES_MODULOS["repair"] == "Recuperación y reparación"
    assert app_main.NOMBRES_MODULOS["audit"] == "Auditoría de fórmulas"


def test_ventana_inicia_centrada_y_dialogo_se_adapta_a_resize(monkeypatch: pytest.MonkeyPatch) -> None:
    page = FakePage()
    pick_mock = AsyncMock(return_value=[_archivo_fake()])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    app_main.main(page)

    assert page.window.width == 680
    assert page.window.height == 700
    assert page.window.min_width == 380
    assert page.window.min_height == 480
    assert page.window.resizable is True
    assert page.window.center_calls == 1
    assert callable(page.on_resize)

    # Abrir dialogo y simular redimensionamiento de ventana
    botones = _encontrar_controles(page.controls[0], ft.FilledButton)
    next(b for b in botones if "Seleccionar archivo" in str(b.content)).on_click(None)

    dlg = page.dialogs_shown[0]
    ancho_inicial = dlg.content.width
    alto_inicial = dlg.content.height

    page.width = 400
    page.height = 500
    page.on_resize(None)
    assert dlg.content.width < ancho_inicial
    assert dlg.content.height < alto_inicial

    page.width = 1280
    page.height = 900
    page.on_resize(None)
    assert dlg.content.width > ancho_inicial
    assert dlg.content.height > alto_inicial


def test_vistas_son_responsive_y_audit_adapta_altura_tabla(monkeypatch: pytest.MonkeyPatch) -> None:
    page = FakePage()
    pick_mock = AsyncMock(return_value=[_archivo_fake()])
    monkeypatch.setattr(ft.FilePicker, "pick_files", pick_mock)

    app_main.main(page)

    # Navegar a Audit mediante el flujo principal
    botones = _encontrar_controles(page.controls[0], ft.FilledButton)
    next(b for b in botones if "Seleccionar archivo" in str(b.content)).on_click(None)
    dlg = page.dialogs_shown[0]
    dlg.content.content.controls[2].controls[4].on_click(None)  # audit

    contenedor_modulo = page.controls[0].controls[2]
    vista_audit = contenedor_modulo.content
    tabla = _encontrar_controles(vista_audit, ft.DataTable)[0]
    scroll_cols = _encontrar_controles(vista_audit, ft.Column)
    scroll_tabla = next(c for c in scroll_cols if any(isinstance(h, ft.Row) and tabla in h.controls for h in c.controls))
    alto_700 = scroll_tabla.height

    page.height = 1000
    page.on_resize(None)
    assert scroll_tabla.height > alto_700

    # Verificar ResponsiveRow y campos expandibles en SyncView
    estado = EstadoUI(page)
    vista_sync = crear_sync_view(page, estado)
    responsive_rows = _encontrar_controles(vista_sync, ft.ResponsiveRow)
    assert len(responsive_rows) == 2
    assert all(dd.expand is True for dd in _encontrar_controles(vista_sync, ft.Dropdown))
    btn_add = next(b for b in _encontrar_controles(vista_sync, ft.FilledButton) if "Agregar mapeo" in str(b.content))
    btn_add.on_click(None)
    campos_mapeo = _encontrar_controles(vista_sync, ft.TextField)
    assert len(campos_mapeo) == 2
    assert all(c.expand is True for c in campos_mapeo)


