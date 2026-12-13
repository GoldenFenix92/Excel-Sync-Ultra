"""Sistema de tema para Flet — ExcelSync Ultra v3.0.

Lee styles.json para obtener la paleta y el bootstyle por módulo.
Define colores por módulo, configuración de tema (claro/oscuro),
resource_path compatible con PyInstaller (_MEIPASS) y la clase EstadoUI
para mostrar snack_bar (toast) en Flet.

Este archivo es NUEVO y no modifica archivos existentes.
"""

import json
import logging
import os
import sys
from typing import Optional

import flet as ft

LOG = logging.getLogger(__name__)

MODULOS = ("sync", "unlock", "clean", "repair", "audit")

# --- Colores por módulo (hex), leídos de styles.json -------------------------

SYNC = "#3498db"
UNLOCK = "#e67e22"
CLEAN = "#2ecc71"
REPAIR = "#e74c3c"
AUDIT = "#9b59b6"

COLORES_POR_MODULO = {
    "sync": SYNC,
    "unlock": UNLOCK,
    "clean": CLEAN,
    "repair": REPAIR,
    "audit": AUDIT,
}

# Color de texto sobre el botón principal de cada módulo.
# Elegido por contraste WCAG AA (>= 4.5:1) contra el color del módulo:
# - Texto oscuro (#111111) sobre sync/unlock/clean/repair: 6.0 / 6.7 / 9.0 / 4.9 : 1
# - Texto blanco sobre audit (#9b59b6): 4.67 : 1 (el oscuro solo daría ~3.7 : 1)
TEXTO_BOTON_POR_MODULO = {
    "sync": "#111111",
    "unlock": "#111111",
    "clean": "#111111",
    "repair": "#111111",
    "audit": "#ffffff",
}


def obtener_color_texto_boton(modulo: str) -> str:
    """Devuelve el color de texto con contraste AA sobre el botón del módulo."""
    return TEXTO_BOTON_POR_MODULO.get(modulo, "#ffffff")

# bootstyle por módulo (equivalente al uso en ttkbootstrap)
BOOTSTYLE_POR_MODULO = {
    "sync": "primary",
    "unlock": "warning",
    "clean": "success",
    "repair": "danger",
    "audit": "secondary",
}

COLORES_THEMA = {
    "dark": {
        "texto": "#c9d1d9",
        "tenue": "#8b949e",
        "sidebar": "#1f1f1f",
        "surface": "#2d2d2d",
        "reporte_bg": "#2d2d2d",
        "reporte_texto": "#c9d1d9",
        "reporte_insert": "#c9d1d9",
        "reporte_sel": "#3d4451",
    },
    "light": {
        "texto": "#1f2328",
        "tenue": "#6e7681",
        "sidebar": "#f0f0f0",
        "surface": "#ffffff",
        "reporte_bg": "#ffffff",
        "reporte_texto": "#1f2328",
        "reporte_insert": "#1f2328",
        "reporte_sel": "#dfe6ee",
    },
}


def cargar_estilos() -> dict:
    """Carga styles.json o devuelve configuración por defecto."""
    try:
        with open(resource_path("styles.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as error:
        LOG.warning("No se pudo cargar styles.json (%s), usando valores por defecto.", error)
        return {
            "version": "3.0.0",
            "theme": "minty-dark",
            "bootstyle": {
                "sync": "primary",
                "unlock": "warning",
                "clean": "success",
                "repair": "danger",
                "audit": "secondary",
            },
            "colors": {
                "sync": "#3498db",
                "unlock": "#e67e22",
                "clean": "#2ecc71",
                "repair": "#e74c3c",
                "audit": "#9b59b6",
            },
        }


def obtener_color_modulo(modulo: str) -> str:
    """Devuelve el color hex del módulo indicado.

    Si el módulo no es reconocido, devuelve un color por defecto.
    """
    modulo = (modulo or "").lower()
    return COLORES_POR_MODULO.get(modulo, SYNC)


def obtener_bootstyle_modulo(modulo: str) -> str:
    """Devuelve el bootstyle del módulo indicado."""
    modulo = (modulo or "").lower()
    return BOOTSTYLE_POR_MODULO.get(modulo, "primary")


# --- resource_path compatible con PyInstaller --------------------------------

def resource_path(nombre: str) -> str:
    """Devuelve la ruta absoluta de un recurso empaquetado o local.

    Compatible con _MEIPASS (PyInstaller onedir/onefile).
    """
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, nombre)


# --- Configuración de tema Flet ----------------------------------------------

def configurar_tema(page: ft.Page, modo_oscuro: bool, modulo_activo: str = "sync") -> None:
    """Establece page.theme_mode y page.theme con color_scheme_seed.

    El color_scheme_seed se basa en el color del módulo activo o un color
    por defecto si no se reconoce el módulo.
    """
    page.theme_mode = ft.ThemeMode.DARK if modo_oscuro else ft.ThemeMode.LIGHT

    seed_color = obtener_color_modulo(modulo_activo)

    page.theme = ft.Theme(
        color_scheme_seed=seed_color,
        use_material3=True,
    )

    page.update()


class EstadoUI:
    """Estado compartido de la UI Flet.

    Almacena la referencia a page, el último mensaje y su tipo, y ofrece un
    método para mostrar un snack_bar (toast) en Flet.
    """

    def __init__(self, page: ft.Page):
        self.page = page
        self.mensaje: str = ""
        self.tipo: str = "info"  # info | exito | advertencia | error
        self._banner_activo: Optional[ft.Banner] = None

    def mostrar_mensaje(
        self,
        mensaje: str,
        tipo: str = "info",
        duracion: int = 4000,
    ) -> None:
        """Muestra un snack_bar (toast) en Flet.

        El color del toast depende del tipo:
        - exito  -> verde (#2ecc71)
        - advertencia -> naranja (#e67e22)
        - error  -> rojo (#e74c3c)
        - info   -> azul (#3498db)
        """
        self.mensaje = mensaje
        self.tipo = tipo

        colores = {
            "exito": CLEAN,
            "advertencia": UNLOCK,
            "error": REPAIR,
            "info": SYNC,
        }
        color = colores.get(tipo, SYNC)

        try:
            # Flet 1.1.4: page.snack_bar ya no existe. La API correcta es
            # page.show_dialog(ft.SnackBar(...)) donde SnackBar es un
            # DialogControl cuyo primer campo posicional es content.
            self.page.show_dialog(
                ft.SnackBar(
                    ft.Text(mensaje, color=ft.Colors.WHITE),
                    bgcolor=color,
                    duration=duracion,
                )
            )
        except Exception:
            # No romper la app si el toast falla por cualquier motivo.
            LOG.warning("No se pudo mostrar el toast: %s", mensaje)

    # ------------------------------------------------------------------
    # SnackBar / AlertDialog / Banner (integracion definitiva de alertas UI)
    # ------------------------------------------------------------------

    def mostrar_dialogo_info(
        self,
        titulo: str,
        mensaje: str,
        texto_boton: str = "Aceptar",
    ) -> None:
        """Muestra un AlertDialog informativo con un solo boton de cierre.

        Construido exactamente como valida test_alertas_ui.py:
        title, content=ft.Text, un TextButton que cierra con
        dlg.open = False; page.update(), open=True y page.show_dialog(dlg).
        """
        try:
            dlg = ft.AlertDialog(
                title=ft.Text(titulo),
                content=ft.Text(mensaje),
                actions=[
                    ft.TextButton(
                        texto_boton,
                        on_click=lambda _: self._cerrar_dialogo(dlg),
                    ),
                ],
                open=True,
            )
            self.page.show_dialog(dlg)
        except Exception as error:
            LOG.warning("No se pudo mostrar el dialogo informativo: %s", error)

    def mostrar_dialogo_confirmacion(
        self,
        titulo: str,
        mensaje: str,
        al_confirmar=None,
        texto_confirmar: str = "Aceptar",
        texto_cancelar: str = "Cancelar",
    ) -> None:
        """Muestra un AlertDialog de confirmacion con Cancelar y Aceptar.

        Cancelar solo cierra; Acepta cierra y ejecuta al_confirmar si se paso.
        open=True y page.show_dialog(dlg).
        """
        try:

            def aceptar(_):
                self._cerrar_dialogo(dlg)
                if al_confirmar:
                    try:
                        al_confirmar()
                    except Exception as ex:
                        LOG.warning("Callback al_confirmar fallo: %s", ex)

            def cancelar(_):
                self._cerrar_dialogo(dlg)

            dlg = ft.AlertDialog(
                title=ft.Text(titulo),
                content=ft.Text(mensaje),
                actions=[
                    ft.TextButton(texto_cancelar, on_click=cancelar),
                    ft.TextButton(texto_confirmar, on_click=aceptar),
                ],
                open=True,
            )
            self.page.show_dialog(dlg)
        except Exception as error:
            LOG.warning("No se pudo mostrar el dialogo de confirmacion: %s", error)

    def mostrar_banner(
        self,
        mensaje: str,
        accion_principal=None,
        texto_principal: str = "Entendido",
        texto_secundario=None,
        funcion_secundaria=None,
        bgcolor=ft.Colors.AMBER_100,
    ) -> ft.Banner:
        """Muestra un Banner persistente bajo y legible, exacto al tester.

        - leading=ft.Icon(ft.icons.Icons.WARNING, color=ft.Colors.AMBER)
        - content=ft.Row([ft.Text(mensaje, color=ft.Colors.BLACK)],
          alignment=ft.MainAxisAlignment.START)  # izquierda
        - content_padding=ft.Padding.symmetric(vertical=4, horizontal=16)
        - actions=[ft.Row([TextButton style=ft.ButtonStyle(color=ft.Colors.BLACK)],
          alignment=ft.MainAxisAlignment.END)]  # derecha
        - open=True, page.show_dialog(banner)
        Devuelve el Banner creado para poder ocultarlo luego.
        """
        try:

            def _cerrar_banner():
                self.ocultar_banner()

            def _accion_principal(_):
                self.ocultar_banner()
                if accion_principal:
                    try:
                        accion_principal()
                    except Exception as ex:
                        LOG.warning("accion_principal fallo: %s", ex)

            botones = [ft.TextButton(texto_principal, style=ft.ButtonStyle(color=ft.Colors.BLACK), on_click=_accion_principal)]

            if texto_secundario and funcion_secundaria:
                botones.append(
                    ft.TextButton(
                        texto_secundario,
                        style=ft.ButtonStyle(color=ft.Colors.BLACK),
                        on_click=lambda _: self._ejecutar_secundario(funcion_secundaria),
                    )
                )

            banner = ft.Banner(
                bgcolor=bgcolor,
                leading=ft.Icon(ft.icons.Icons.WARNING, color=ft.Colors.AMBER),
                content=ft.Row(
                    [ft.Text(mensaje, color=ft.Colors.BLACK)],
                    alignment=ft.MainAxisAlignment.START,
                ),
                content_padding=ft.Padding.symmetric(vertical=4, horizontal=16),
                actions=[
                    ft.Row(
                        botones,
                        alignment=ft.MainAxisAlignment.END,
                    ),
                ],
                open=True,
            )
            self._banner_activo = banner
            self.page.show_dialog(banner)
            return banner
        except Exception as error:
            LOG.warning("No se pudo mostrar el banner: %s", error)
            return None

    def ocultar_banner(self) -> None:
        """Oculta el banner activo guardado en self._banner_activo, si lo hay."""
        try:
            banner = self._banner_activo
            if banner is not None:
                banner.open = False
                self.page.update()
                self._banner_activo = None
        except Exception as error:
            LOG.warning("No se pudo ocultar el banner: %s", error)

    def _cerrar_dialogo(self, dlg: ft.AlertDialog) -> None:
        """Cierra un AlertDialog: dlg.open = False + page.update()."""
        try:
            dlg.open = False
            self.page.update()
        except Exception as error:
            LOG.warning("No se pudo cerrar el dialogo: %s", error)

    @staticmethod
    def _ejecutar_secundario(funcion) -> None:
        try:
            funcion()
        except Exception as ex:
            LOG.warning("funcion_secundaria fallo: %s", ex)

    # ------------------------------------------------------------------
    # Persistencia de preferencias (JSON local, robusto y sincrono)
    # ------------------------------------------------------------------

    def _preferences_path(self) -> str:
        """Ruta del archivo preferences.json junto al ejecutable/script."""
        base = getattr(sys, "_MEIPASS", None)
        if base:
            # En PyInstaller onedir, _MEIPASS es temporal; escribir junto al exe.
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, "preferences.json")

    def cargar_preferencia(self, clave: str, default=None):
        """Lee una preferencia desde preferences.json (devuelve default si no existe)."""
        try:
            with open(self._preferences_path(), "r", encoding="utf-8") as f:
                datos = json.load(f)
            return datos.get(clave, default)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return default

    def leer_preferencia(self, clave: str, default=None):
        """Alias de cargar_preferencia para mantener compatibilidad con main_flet.py."""
        return self.cargar_preferencia(clave, default)

    def guardar_preferencia(self, clave: str, valor) -> None:
        """Guarda una preferencia en preferences.json (crea el archivo si falta)."""
        try:
            ruta = self._preferences_path()
            try:
                with open(ruta, "r", encoding="utf-8") as f:
                    datos = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                datos = {}
            datos[clave] = valor
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)
        except OSError as error:
            LOG.warning("No se pudo guardar la preferencia %s: %s", clave, error)
