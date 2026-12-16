"""Pruebas unitarias para los modulos clean, audit, repair y sync."""

import asyncio
import os
import shutil
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import flet as ft
import openpyxl
import pytest

from ui_theme_flet import EstadoUI
from views.audit_view import crear_audit_view
from views.clean_view import crear_clean_view
from views.repair_view import crear_repair_view
from views.sync_view import crear_sync_view


class FakePageSync:
    """Fake de ft.Page que ejecuta run_thread de forma sincrona para tests."""

    def __init__(self) -> None:
        self.controls: list[Any] = []
        self.dialogs_shown: list[Any] = []
        self.update_calls: int = 0

    def show_dialog(self, dialog: Any) -> None:
        dialog.open = True
        self.dialogs_shown.append(dialog)

    def update(self) -> None:
        self.update_calls += 1

    def run_thread(self, handler, *args, **kwargs) -> None:
        handler(*args, **kwargs)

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


def test_clean_view_pasa_page_y_genera_archivo_limpio(tmp_path: Path) -> None:
    archivo = tmp_path / "pesado.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws["A1"] = "Dato"
    ws["A2000"] = "Fantasma"
    wb.save(archivo)
    wb.close()

    page = FakePageSync()
    estado = EstadoUI(page)
    vista = crear_clean_view(
        page,
        estado,
        archivo_inicial={"ruta": str(archivo), "nombre": archivo.name},
    )

    btn_limpiar = next(
        b for b in _encontrar_controles(vista, ft.FilledButton) if str(b.content) == "Limpiar"
    )
    btn_limpiar.on_click(None)

    textos = [t.value for t in _encontrar_controles(vista, ft.Text)]
    assert "Limpieza completada" in textos
    assert "100%" in textos
    assert (tmp_path / "pesado_LIMPIO.xlsx").exists()


def test_clean_view_error_no_marca_100_por_ciento(tmp_path: Path) -> None:
    inexistente = tmp_path / "no_existe.xlsx"
    page = FakePageSync()
    estado = EstadoUI(page)
    vista = crear_clean_view(
        page,
        estado,
        archivo_inicial={"ruta": str(inexistente), "nombre": inexistente.name},
    )

    btn_limpiar = next(
        b for b in _encontrar_controles(vista, ft.FilledButton) if str(b.content) == "Limpiar"
    )
    btn_limpiar.on_click(None)

    textos = [t.value for t in _encontrar_controles(vista, ft.Text)]
    assert "Error al limpiar" in textos
    assert "0%" in textos
    progreso = _encontrar_controles(vista, ft.ProgressBar)[0]
    assert progreso.visible is False


def test_audit_view_pasa_page_y_mapea_errores_y_vinculos(tmp_path: Path) -> None:
    archivo = tmp_path / "auditar.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Hoja1"
    ws["A1"] = "#DIV/0!"
    ws["B2"] = "=[externo.xlsx]Datos!A1"
    wb.save(archivo)
    wb.close()

    page = FakePageSync()
    estado = EstadoUI(page)
    vista = crear_audit_view(
        page,
        estado,
        archivo_inicial={"ruta": str(archivo), "nombre": archivo.name},
    )

    btn_auditar = next(
        b for b in _encontrar_controles(vista, ft.FilledButton) if str(b.content) == "Auditar"
    )
    btn_auditar.on_click(None)

    tabla = _encontrar_controles(vista, ft.DataTable)[0]
    assert len(tabla.rows) == 2

    fila_err = [c.content.value for c in tabla.rows[0].cells]
    assert fila_err == ["Error", "Hoja1", "A1", "#DIV/0!"]

    fila_vin = [c.content.value for c in tabla.rows[1].cells]
    assert fila_vin == ["Vínculo", "Hoja1", "B2", "=[externo.xlsx]Datos!A1"]


def test_audit_view_error_no_itera_mensaje_como_filas(tmp_path: Path) -> None:
    inexistente = tmp_path / "faltante.xlsx"
    page = FakePageSync()
    estado = EstadoUI(page)
    vista = crear_audit_view(
        page,
        estado,
        archivo_inicial={"ruta": str(inexistente), "nombre": inexistente.name},
    )

    btn_auditar = next(
        b for b in _encontrar_controles(vista, ft.FilledButton) if str(b.content) == "Auditar"
    )
    btn_auditar.on_click(None)

    tabla = _encontrar_controles(vista, ft.DataTable)[0]
    assert len(tabla.rows) == 0
    textos = [t.value for t in _encontrar_controles(vista, ft.Text)]
    assert "Error al auditar" in textos


def test_repair_view_rescate_y_conversion_y_manejo_error(tmp_path: Path) -> None:
    xlsx = tmp_path / "libro.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws["A1"] = "Nombre"
    ws["A2"] = "Ana"
    wb.save(xlsx)
    wb.close()

    csv_copia = tmp_path / "tabla.csv"
    shutil.copy2("tests/data/repair_test_dañado.csv", csv_copia)

    # Rescate en .xlsx funciona
    page1 = FakePageSync()
    vista1 = crear_repair_view(
        page1,
        EstadoUI(page1),
        archivo_inicial={"ruta": str(xlsx), "nombre": xlsx.name},
    )
    btn_rescatar = next(
        b for b in _encontrar_controles(vista1, ft.FilledButton) if "Rescatar" in str(b.content)
    )
    btn_rescatar.on_click(None)
    assert (tmp_path / "libro_RESCATADO_FORCE.xlsx").exists()

    # Conversion de .csv funciona y rescate de .csv da mensaje claro sin barra al 100%
    page2 = FakePageSync()
    vista2 = crear_repair_view(
        page2,
        EstadoUI(page2),
        archivo_inicial={"ruta": str(csv_copia), "nombre": csv_copia.name},
    )
    btn_rescatar_csv = next(
        b for b in _encontrar_controles(vista2, ft.FilledButton) if "Rescatar" in str(b.content)
    )
    btn_rescatar_csv.on_click(None)
    progreso2 = _encontrar_controles(vista2, ft.ProgressBar)[0]
    assert progreso2.visible is False
    snackbar_err = [d for d in page2.dialogs_shown if isinstance(d, ft.SnackBar)][-1]
    assert "Convertir moderno" in snackbar_err.content.value

    btn_convertir = next(
        b for b in _encontrar_controles(vista2, ft.FilledButton) if "Convertir" in str(b.content)
    )
    btn_convertir.on_click(None)
    assert (tmp_path / "tabla_CONVERTIDO.xlsx").exists()


def test_sync_view_carga_hojas_columnas_y_direccion_mapeo(tmp_path: Path) -> None:
    nativa = tmp_path / "destino.xlsx"
    externa = tmp_path / "origen.xlsx"
    shutil.copy2("tests/data/sync_test_destino.xlsx", nativa)
    shutil.copy2("tests/data/sync_test_origen.xlsx", externa)

    page = FakePageSync()
    estado = EstadoUI(page)
    pickers = {"sync_nativa": ft.FilePicker(), "sync_externa": ft.FilePicker()}

    vista = crear_sync_view(
        page,
        estado,
        file_pickers=pickers,
        archivo_inicial={"ruta": str(nativa), "nombre": nativa.name},
    )

    # Elegir "ORIGEN (nativa)" en el dialogo inicial
    dlg_origen = next(d for d in page.dialogs_shown if isinstance(d, ft.AlertDialog))
    btn_origen = next(
        b for b in _encontrar_controles(dlg_origen.content, ft.FilledButton) if "ORIGEN" in str(b.content)
    )
    btn_origen.on_click(None)

    # Seleccionar archivo externo mediante picker
    ext_file = ft.FilePickerFile(id=1, name=externa.name, size=100, path=str(externa))
    with patch.object(ft.FilePicker, "pick_files", new=AsyncMock(return_value=[ext_file])):
        btn_ext = next(
            b for b in _encontrar_controles(vista, ft.FilledButton) if "externo" in str(b.content)
        )
        btn_ext.on_click(None)

    dropdowns = _encontrar_controles(vista, ft.Dropdown)
    hoja_nat_dd, hoja_ext_dd, key_nat_dd, key_ext_dd = dropdowns[:4]
    assert hoja_nat_dd.disabled is False
    assert hoja_nat_dd.value == "Datos"
    assert hoja_ext_dd.disabled is False
    assert hoja_ext_dd.value == "Datos"
    assert key_nat_dd.disabled is False
    assert key_nat_dd.value == "id"
    assert key_ext_dd.disabled is False
    assert key_ext_dd.value == "id"

    # Debe haberse auto-llenado el mapeo de las columnas comunes distintas de id
    campos_mapeo = _encontrar_controles(vista, ft.TextField)
    assert len(campos_mapeo) == 8  # 4 filas x 2 campos (nombre, fecha, monto, estado)

    capturado: dict[str, Any] = {}

    def fake_procesar(**kwargs):
        capturado.update(kwargs)
        return "Proceso Exitoso:\n- 1 Actualizaciones\n- 0 Registros nuevos acumulados."

    with patch("views.sync_view.sync_service.procesar_actualizacion_adaptado", side_effect=fake_procesar):
        btn_sync = next(
            b for b in _encontrar_controles(vista, ft.FilledButton) if str(b.content) == "Sincronizar"
        )
        btn_sync.on_click(None)

    assert capturado["hoja_nat"] == "Datos"
    assert capturado["hoja_ext"] == "Datos"
    assert capturado["col_llave_nat"] == "id"
    assert capturado["col_llave_ext"] == "id"
    assert capturado["mapeo"] == {
        "nombre": "nombre",
        "fecha": "fecha",
        "monto": "monto",
        "estado": "estado",
    }
    assert os.path.normpath(capturado["ruta_nat"]) == os.path.normpath(str(nativa))
    assert os.path.normpath(capturado["ruta_ext"]) == os.path.normpath(str(externa))


def test_sync_view_mapeo_manual_respeta_destino_desde_origen(tmp_path: Path) -> None:
    nativa = tmp_path / "nat.xlsx"
    externa = tmp_path / "ext.xlsx"
    for ruta, col in [(nativa, "Precio_Nat"), (externa, "Precio_Ext")]:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Hoja1"
        ws["A1"] = "ID"
        ws["B1"] = col
        ws["A2"] = 1
        ws["B2"] = 10
        wb.save(ruta)
        wb.close()

    page = FakePageSync()
    estado = EstadoUI(page)
    pickers = {"sync_nativa": ft.FilePicker(), "sync_externa": ft.FilePicker()}
    vista = crear_sync_view(page, estado, file_pickers=pickers)

    with patch.object(
        ft.FilePicker,
        "pick_files",
        new=AsyncMock(side_effect=[
            [ft.FilePickerFile(id=1, name=nativa.name, size=50, path=str(nativa))],
            [ft.FilePickerFile(id=2, name=externa.name, size=50, path=str(externa))],
        ]),
    ):
        botones = _encontrar_controles(vista, ft.FilledButton)
        next(b for b in botones if "nativo" in str(b.content)).on_click(None)
        next(b for b in botones if "externo" in str(b.content)).on_click(None)

    # Agregar fila manual: externa="Precio_Ext" -> nativa="Precio_Nat"
    btn_add = next(b for b in _encontrar_controles(vista, ft.FilledButton) if "Agregar mapeo" in str(b.content))
    btn_add.on_click(None)
    campos = _encontrar_controles(vista, ft.TextField)
    campos[0].value = "Precio_Ext"
    campos[1].value = "Precio_Nat"

    capturado: dict[str, Any] = {}
    with patch(
        "views.sync_view.sync_service.procesar_actualizacion_adaptado",
        side_effect=lambda **kw: capturado.update(kw) or "Proceso Exitoso:\n- 1 Actualizaciones\n- 0 Registros nuevos acumulados.",
    ):
        next(b for b in _encontrar_controles(vista, ft.FilledButton) if str(b.content) == "Sincronizar").on_click(None)

    assert capturado["mapeo"] == {"Precio_Nat": "Precio_Ext"}

