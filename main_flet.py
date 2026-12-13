"""Entrypoint Flet ExcelSync Ultra Suite v3.0 (Fase 2).

Ventana principal con:
- Barra título toggle claro/oscuro (persistido en client_storage).
- NavigationRail lateral con 5 destinos (Sync, Unlock, Clean, Repair, Audit) usando los colores paleta styles.json.
- Contenedor principal que muestra vista activa (vistas modulares de views/).
- Cada módulo una vista separada (crear_*_view) que devuelve ft.Control.
- Inicia mostrando vista Sync por defecto.

Este archivo integra las vistas modulares views/ (Fase 2), reemplazando las
vistas INLINE Fase 1. No modifica archivos originales (*_ui.py,
*_logic.py, main.py, ui_theme.py, services/*_service.py).
"""

import flet as ft
from ui_theme_flet import COLORES_POR_MODULO, MODULOS, EstadoUI, configurar_tema

from views.sync_view import crear_sync_view
from views.unlock_view import crear_unlock_view
from views.clean_view import crear_clean_view
from views.repair_view import crear_repair_view
from views.audit_view import crear_audit_view

# Iconos Flet para cada módulo (Flet 1.1.4: ft.icons.Icons.<NOMBRE>)
ICONOS = {
    "sync": ft.icons.Icons.SYNC,
    "unlock": ft.icons.Icons.LOCK_OPEN,
    "clean": ft.icons.Icons.DELETE,
    "repair": ft.icons.Icons.BUILD,
    "audit": ft.icons.Icons.DOCUMENT_SCANNER,
}

# Nombres de módulo
NOMBRES_MODULOS = {
    "sync": "Sync",
    "unlock": "Unlock",
    "clean": "Clean",
    "repair": "Repair",
    "audit": "Audit",
}

TITULO_APP = "ExcelSync Ultra Suite v3.0"

# Mapeo módulo -> función creadora de vista (alias crear_*_view)
VISTAS = {
    "sync": crear_sync_view,
    "unlock": crear_unlock_view,
    "clean": crear_clean_view,
    "repair": crear_repair_view,
    "audit": crear_audit_view,
}


def on_archivo_seleccionado(ruta: str, tipo: str | None = None) -> None:
    """Callback cuando se selecciona un archivo desde cualquier módulo."""
    try:
        estado.mostrar_mensaje(f"Archivo: {ruta}", tipo="info")
    except Exception as exc:
        import traceback
        traceback.print_exc()
        print(f"[ERROR on_archivo_seleccionado] {exc}")


def main(page: ft.Page):
    page.title = TITULO_APP
    # Centrar ventana y dimensiones específicas
    page.window_centered = True
    page.window_width = 850
    page.window_height = 750
    page.window_icon = "logo.ico"

    estado = EstadoUI(page)
    # Leer la preferencia de tema guardada (preferences.json); por defecto oscuro.
    modo_oscuro = bool(estado.leer_preferencia("tema_oscuro", True))
    page.theme_mode = ft.ThemeMode.DARK if modo_oscuro else ft.ThemeMode.LIGHT

    # ------------------------------------------------------------------
    # FilePicker como Service — creados UNA SOLA VEZ y registrados en
    # page.overlay UNA SOLA VEZ. Nunca dentro de las vistas, nunca
    # limpiar/reemplazar page.overlay al cambiar de vista (causa
    # TimeoutException y "Unknown control: FilePicker").
    # ------------------------------------------------------------------
    file_pickers = {
        "sync_nativa": ft.FilePicker(on_result=lambda e: _on_pick_result(e, "nativa")),
        "sync_externa": ft.FilePicker(on_result=lambda e: _on_pick_result(e, "externa")),
        "unlock": ft.FilePicker(on_result=lambda e: _on_pick_result(e, "unlock")),
        "clean": ft.FilePicker(on_result=lambda e: _on_pick_result(e, "clean")),
        "repair": ft.FilePicker(on_result=lambda e: _on_pick_result(e, "repair")),
        "audit": ft.FilePicker(on_result=lambda e: _on_pick_result(e, "audit")),
    }
    for picker in file_pickers.values():
        page.overlay.append(picker)
    page.update()

    def _on_pick_result(e, modulo: str):
        """Maneja el resultado de FilePicker para cualquier módulo."""
        import traceback
        try:
            if e.files:
                ruta = e.files[0].path
                on_archivo_seleccionado(ruta, tipo=modulo)
        except Exception as exc:
            traceback.print_exc()
            print(f"[ERROR _on_pick_result/{modulo}] {exc}")

    contenido_actual = {"modulo": "sync"}

    def cambiar_vista(modulo: str):
        """Cambia la vista activa del módulo."""
        if modulo not in VISTAS:
            return
        # NO usar page.overlay.clear() ni reasignar page.overlay:
        # Flet no detecta cambios al reemplazar la referencia y causa
        # TimeoutException en FilePicker. Los FilePicker se crearon una
        # sola vez arriba y permanecen en el overlay permanentemente.
        contenido_actual["modulo"] = modulo
        configurar_tema(page, modo_oscuro, modulo_activo=modulo)
        aplicar_colores_tema()
        creadora = VISTAS[modulo]
        contenedor.content = creadora(page, estado, on_archivo_seleccionado, file_pickers=file_pickers)
        page.update()

    # --- Colores según tema ---------------------------------------------------
    COLOR_FONDO_OSCURO = "#2a2a2a"
    COLOR_FONDO_CLARO = "#f0f0f0"
    COLOR_HEADER_OSCURO = "#333333"
    COLOR_HEADER_CLARO = "#ffffff"
    COLOR_TEXTO_OSCURO = "#eeeeee"
    COLOR_TEXTO_CLARO = "#222222"
    COLOR_TEXTO_OSCURO_SELECCIONADO = "#eeeeee"
    COLOR_TEXTO_CLARO_SELECCIONADO = "#222222"
    COLOR_TEXTO_OSCURO_NO_SELECCIONADO = "#8b949e"
    COLOR_TEXTO_CLARO_NO_SELECCIONADO = "#6e7681"

    def aplicar_colores_tema():
        """Sincroniza colores del rail y header según tema activo y módulo activo."""
        es_oscuro = modo_oscuro
        rail.bgcolor = COLOR_FONDO_OSCURO if es_oscuro else COLOR_FONDO_CLARO
        rail.indicator_color = COLORES_POR_MODULO.get(
            contenido_actual["modulo"], COLORES_POR_MODULO["sync"]
        )
        # Etiqueta seleccionada: color del módulo (o blanco en oscuro)
        color_seleccionado = (
            COLOR_TEXTO_OSCURO_SELECCIONADO
            if es_oscuro
            else COLORES_POR_MODULO[contenido_actual["modulo"]]
        )
        # Etiqueta no seleccionada: tono tenue
        color_no_seleccionado = (
            COLOR_TEXTO_OSCURO_NO_SELECCIONADO
            if es_oscuro
            else COLOR_TEXTO_CLARO_NO_SELECCIONADO
        )
        rail.selected_label_text_style = ft.TextStyle(
            weight=ft.FontWeight.BOLD,
            size=13,
            color=color_seleccionado,
        )
        rail.unselected_label_text_style = ft.TextStyle(
            size=12,
            color=color_no_seleccionado,
        )
        header.bgcolor = None if es_oscuro else COLOR_HEADER_CLARO
        txt_titulo.color = COLOR_TEXTO_OSCURO if es_oscuro else COLOR_TEXTO_CLARO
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
        indicator_color=COLORES_POR_MODULO["sync"],
        selected_label_text_style=ft.TextStyle(
            weight=ft.FontWeight.BOLD,
            size=13,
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

    txt_titulo = ft.Text(
        TITULO_APP,
        size=20,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXTO_OSCURO if modo_oscuro else COLOR_TEXTO_CLARO,
    )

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
        estado.mostrar_mensaje(
            "Tema oscuro" if modo_oscuro else "Tema claro", tipo="info"
        )
        page.update()

    btn_tema.on_click = toggle_tema

    # Contenedor de la vista activa
    contenedor = ft.Container(
        content=crear_sync_view(page, estado, on_archivo_seleccionado),
        expand=True,
        padding=20,
    )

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

    # Inicializar con vista Sync
    configurar_tema(page, modo_oscuro, modulo_activo="sync")
    aplicar_colores_tema()
    page.update()


if __name__ == "__main__":
    ft.run(main, assets_dir=None)
