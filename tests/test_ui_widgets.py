"""Pruebas de regresion para widgets ttkbootstrap."""

import ast
import threading
import time
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UI_FILES = sorted(PROJECT_ROOT.glob("*_ui.py"))

# Estos widgets ttk no aceptan el parametro font=(...): lanzan
# TclError: unknown option "-font".
WIDGETS_SIN_FONT = {"Button", "Checkbutton", "Radiobutton"}


@pytest.mark.parametrize("archivo", UI_FILES, ids=[f.name for f in UI_FILES])
def test_widgets_ttk_sin_parametro_font(archivo: Path) -> None:
    """Verifica que ningun widget ttk reciba font= en su constructor."""
    arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
    ofensores = []

    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.Call):
            continue
        if not isinstance(nodo.func, ast.Attribute):
            continue
        if nodo.func.attr not in WIDGETS_SIN_FONT:
            continue
        if any(kw.arg == "font" for kw in nodo.keywords):
            ofensores.append(f"{archivo.name}:{nodo.lineno} -> {nodo.func.attr}(font=...)")

    assert not ofensores, "Widgets ttk con font= incompatible:\n" + "\n".join(ofensores)


def test_lambdas_de_command_no_exigen_argumentos() -> None:
    """Tkinter invoca command= sin argumentos; todo parametro debe tener default."""
    arbol = ast.parse(
        (PROJECT_ROOT / "main.py").read_text(encoding="utf-8"),
        filename="main.py",
    )
    ofensores = []

    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.Call):
            continue
        for kw in nodo.keywords:
            if kw.arg != "command" or not isinstance(kw.value, ast.Lambda):
                continue
            lambda_ = kw.value
            args = lambda_.args
            total = len(args.posonlyargs) + len(args.args)
            obligatorios = total - len(args.defaults)
            if obligatorios > 0:
                nombres = [
                    a.arg
                    for a in (args.posonlyargs + args.args)[:obligatorios]
                ]
                ofensores.append(
                    f"main.py:{nodo.lineno} -> command=lambda exige {nombres}"
                )

    assert not ofensores, "Callbacks incompatibles con Tkinter:\n" + "\n".join(
        ofensores
    )


def test_navegacion_cambia_de_pagina() -> None:
    """Cada boton de la barra lateral debe mostrar su modulo."""
    ttk = pytest.importorskip("ttkbootstrap")
    try:
        import main
    except Exception as error:  # pragma: no cover - entorno sin Tk
        pytest.skip(f"No se pudo importar la app: {error}")

    try:
        app = main.ExcelUltraApp()
    except Exception as error:  # pragma: no cover - entorno sin display
        pytest.skip(f"Tk no disponible: {error}")

    try:
        app.withdraw()
        for nombre, boton in app.btns.items():
            boton.invoke()
            app.update_idletasks()
            assert app.btn_var.get() == nombre
            assert app.paginas[nombre].winfo_manager() == "pack"
    finally:
        app.destroy()


def test_ui_no_programa_after_desde_hilos() -> None:
    """Los hilos deben usar BandejaUI, no llamar self.after directamente."""
    ofensores = [
        archivo.name
        for archivo in UI_FILES
        if "self.after(" in archivo.read_text(encoding="utf-8")
    ]
    assert not ofensores, "UIs con self.after directo: " + ", ".join(ofensores)


def test_bandeja_ui_ejecuta_callbacks_desde_hilos() -> None:
    """Un callback encolado desde otro hilo debe correr en el hilo de Tk."""
    ttk = pytest.importorskip("ttkbootstrap")
    try:
        import ui_theme
    except Exception as error:  # pragma: no cover - entorno sin Tk
        pytest.skip(f"No se pudo importar ui_theme: {error}")

    try:
        ventana = ttk.Window(themename=ui_theme.TEMAS["light"])
    except Exception as error:  # pragma: no cover - entorno sin display
        pytest.skip(f"Tk no disponible: {error}")

    bandeja = ui_theme.BandejaUI(ventana, intervalo_ms=10)
    try:
        ventana.withdraw()
        recibido: list[str] = []
        hilo = threading.Thread(
            target=bandeja.enviar, args=(recibido.append, "ok"), daemon=True
        )
        hilo.start()
        hilo.join()

        inicio = time.monotonic()
        while not recibido and time.monotonic() - inicio < 2:
            ventana.update()
            time.sleep(0.01)

        assert recibido == ["ok"]
    finally:
        bandeja.detener()
        ventana.destroy()
