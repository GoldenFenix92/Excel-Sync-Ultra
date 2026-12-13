"""Entrypoint de Flet — ExcelSync Ultra Suite v3.0 (Fase 2).

Ventana principal con:
- Barra de título y toggle claro/oscuro (persistido en client_storage).
- NavigationRail lateral con 5 destinos (Sync, Unlock, Clean, Repair, Audit)
  usando los colores de la paleta de styles.json.
- Contenedor principal que muestra la vista activa (vistas modulares de views/).
- Cada módulo es una vista separada (crear_*_view) que devuelve ft.Control.
- Al iniciar se muestra la vista de Sync por defecto.

Este archivo integra las vistas modulares de views/ (Fase 2), reemplazando las
vistas INLINE de la Fase 1. No modifica archivos originales (*_ui.py,
*_logic.py, main.py, ui_theme.py, services/*_service.py).
"""

import flet as ft

from ui_theme_flet import (
    MODULOS,
    EstadoUI,
    configurar_tema,
)

from views.sync_view import crear_sync_view
from views.unlock_view import crear_unlock_view
from views.clean_view import crear_clean_view
from views.repair_view import crear_repair_view
from views.audit_view import crear_audit_view

# Íconos de Flet para cada módulo (Flet 1.1.4: ft.icons.Icons.<NOMBRE>)
ICONOS = {
    "sync": ft.icons.Icons.SYNC,
    "unlock": ft.icons.Icons.LOCK_OPEN,
    "clean": ft.icons.Icons.DELETE,
    "repair": ft.icons.Icons.BUILD,
    "audit": ft.icons.Icons.DOCUMENT_SCANNER,
}

NOMBRES_MODULOS = {
    "sync": "Sync",
    "unlock": "Unlock",
    "clean": "Clean",
    "repair": "Repair",
    "audit": "Audit",
}

TITULO_APP = "ExcelSync Ultra Suite v3.0"

# Mapeo de módulo -> función creadora de vista (alias crear_*_view).
VISTAS = {
    "sync": crear_sync_view,
    "unlock": crear_unlock_view,
    "clean": crear_clean_view,
    "repair": crear_repair_view,
    "audit": crear_audit_view,
}


def on_archivo_seleccionado(ruta: str, tipo: str | None = None) -> None:
    """Callback simple recibido por las vistas al seleccionar un archivo.

    Las vistas modulares gestionan su propio FilePicker internamente; este
    callback se pasa por consistencia y puede usarse para notificar o registrar
    la selección si fuera necesario.
    """
    # placeholder intencionalmente vacío: las views son autosuficientes
    pass


def main(page: ft.Page) -> None:
    """Función principal de Flet."""
    page.title = TITULO_APP
    page.window.width = 1250
    page.window.height = 850
    page.run_task(page.window.center)
    page.padding = 0
    page.spacing = 0

    # --- Persistencia de tema (JSON local, robusto y sincrono) ---------------
    # page.client_storage no existe en Flet 1.1.4. Usamos EstadoUI para leer/
    # escribir preferences.json junto al ejecutable.
    estado = EstadoUI(page)
    modo_oscuro_guardado = estado.cargar_preferencia("tema_oscuro", None)
    modo_oscuro = True if modo_oscuro_guardado is None else bool(modo_oscuro_guardado)
    configurar_tema(page, modo_oscuro, modulo_activo="sync")

    contenido_actual = {"modulo": "sync"}

    contenedor = ft.Container(
        content=crear_sync_view(page, estado, on_archivo_seleccionado),
        expand=True,
        padding=20,
    )

    def cambiar_vista(modulo: str):
        # Remove old FilePicker from overlay before switching views
        # to prevent "Unknown control: FilePicker" error from
        # accumulating multiple FilePickers
        for ctrl in list(page.overlay):
            if isinstance(ctrl, ft.FilePicker):
                page.overlay.remove(ctrl)

        contenido_actual["modulo"] = modulo
        configurar_tema(page, modo_oscuro, modulo_activo=modulo)
        creadora = VISTAS[modulo]
        contenedor.content = creadora(page, estado, on_archivo_seleccionado)
        page.update()

    # --- Colores segun tema ---------------------------------------------------
    COLOR_FONDO_OSCURO = "#2a2a2a"
    COLOR_FONDO_CLARO = "#f0f0f0"
    COLOR_HEADER_OSCURO = "#333333"
    COLOR_HEADER_CLARO = "#ffffff"
    COLOR_TEXTO_OSCURO = "#eeeeee"
    COLOR_TEXTO_CLARO = "#222222"

    def aplicar_colores_tema():
        """Sincroniza colores del rail y header segun el tema activo."""
        es_oscuro = modo_oscuro
        rail.bgcolor = COLOR_FONDO_OSCURO if es_oscuro else COLOR_FONDO_CLARO
        rail.selected_label_text_style = ft.TextStyle(
            weight=ft.FontWeight.BOLD, size=13,
            color=COLOR_TEXTO_OSCURO if es_oscuro else COLOR_TEXTO_CLARO,
        )
        rail.unselected_label_text_style = ft.TextStyle(
            size=12,
            color=COLOR_TEXTO_OSCURO if es_oscuro else COLOR_TEXTO_CLARO,
        )
        header.bgcolor = COLOR_HEADER_OSCURO if es_oscuro else COLOR_HEADER_CLARO
        txt_titulo.color = COLOR_TEXTO_OSCURO if es_oscuro else COLOR_TEXTO_CLARO,
        page.update()

    # --- NavigationRail ------------------------------------------------------
    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=160,
        min_extended_width=220,
        group_alignment=-0.9,
        destinations=[
            ft.NavigationRailDestination(
                icon=ICONOS["sync"],
                selected_icon=ICONOS["sync"],
                label=NOMBRES_MODULOS["sync"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["unlock"],
                selected_icon=ICONOS["unlock"],
                label=NOMBRES_MODULOS["unlock"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["clean"],
                selected_icon=ICONOS["clean"],
                label=NOMBRES_MODULOS["clean"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["repair"],
                selected_icon=ICONOS["repair"],
                label=NOMBRES_MODULOS["repair"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["audit"],
                selected_icon=ICONOS["audit"],
                label=NOMBRES_MODULOS["audit"],
            ),
        ],
        on_change=lambda e: cambiar_vista(MODULOS[e.control.selected_index]),
        bgcolor=COLOR_FONDO_OSCURO if modo_oscuro else COLOR_FONDO_CLARO,
        indicator_color="#3498db",
        selected_label_text_style=ft.TextStyle(
            weight=ft.FontWeight.BOLD, size=13,
            color=COLOR_TEXTO_OSCURO if modo_oscuro else COLOR_TEXTO_CLARO,
        ),
        unselected_label_text_style=ft.TextStyle(
            size=12,
            color=COLOR_TEXTO_OSCURO if modo_oscuro else COLOR_TEXTO_CLARO,
        ),
    )

    # --- Toggle tema ---------------------------------------------------------
    btn_tema = ft.IconButton(
        icon=ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE,
        tooltip="Cambiar tema",
    )

    txt_titulo = ft.Text(TITULO_APP, size=20, weight=ft.FontWeight.BOLD,
                         color=COLOR_TEXTO_CLARO if modo_oscuro else COLOR_TEXTO_OSCURO)

    header = ft.Container(
        content=ft.Row(
            [
                txt_titulo,
                ft.Container(expand=True),
                btn_tema,
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=20, vertical=12),
        bgcolor=COLOR_HEADER_OSCURO if modo_oscuro else COLOR_HEADER_CLARO,
        height=56,
    )

    def toggle_tema(e):
        nonlocal modo_oscuro
        modo_oscuro = not modo_oscuro
        estado.guardar_preferencia("tema_oscuro", modo_oscuro)
        btn_tema.icon = ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE
        configurar_tema(page, modo_oscuro, modulo_activo=contenido_actual["modulo"])
        aplicar_colores_tema()
        estado.mostrar_mensaje("Tema oscuro" if modo_oscuro else "Tema claro", tipo="info")
        page.update()

    btn_tema.on_click = toggle_tema

    columna_principal = ft.Column(
        [
            header,
            contenedor,
        ],
        expand=True,
    )

    page.add(
        ft.Row(
            [
                rail,
                ft.VerticalDivider(width=1),
                columna_principal,
            ],
            expand=True,
        )
    )


if __name__ == "__main__":
    ft.run(main, assets_dir=None)
