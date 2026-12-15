"""Entrypoint Flet ExcelSync Ultra Suite v3.0.

Ventana principal con:
- Barra título toggle claro/oscuro (persistido en preferences.json).
- NavigationRail lateral con 5 destinos (Sync, Unlock, Clean, Repair, Audit).
- Contenedor principal que muestra vista activa (vistas modulares de views/).
- Cada modulo una vista separada (crear_*_view) que devuelve ft.Control.
- Inicia mostrando vista Sync por defecto.

Los FilePicker son servicios creados UNA SOLA VEZ y registrados
automaticamente por Flet 1.1.4 (Service.__post_init__ -> page._services).
Nunca se añaden a page.overlay: eso causa "Unknown control: FilePicker".
"""

import flet as ft
from ui_theme_flet import COLORES_POR_MODULO, MODULOS, EstadoUI, configurar_tema

from views.sync_view import crear_sync_view
from views.unlock_view import crear_unlock_view
from views.clean_view import crear_clean_view
from views.repair_view import crear_repair_view
from views.audit_view import crear_audit_view

# Iconos Flet para cada modulo (Flet 1.1.4: ft.icons.Icons.<NOMBRE>)
ICONOS = {
    "sync": ft.icons.Icons.SYNC,
    "unlock": ft.icons.Icons.LOCK_OPEN,
    "clean": ft.icons.Icons.DELETE,
    "repair": ft.icons.Icons.BUILD,
    "audit": ft.icons.Icons.DOCUMENT_SCANNER,
}

# Nombres de modulo
NOMBRES_MODULOS = {
    "sync": "Sync",
    "unlock": "Unlock",
    "clean": "Clean",
    "repair": "Repair",
    "audit": "Audit",
}

TITULO_APP = "ExcelSync Ultra Suite v3.0"

# Mapeo modulo -> funcion creadora de vista (alias crear_*_view)
VISTAS = {
    "sync": crear_sync_view,
    "unlock": crear_unlock_view,
    "clean": crear_clean_view,
    "repair": crear_repair_view,
    "audit": crear_audit_view,
}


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
    # FilePicker como Servicio — creados UNA SOLA VEZ.
    # Son servicios de Flet 1.1.4: se auto-registran al instanciarse.
    # No se añaden a page.overlay (evita "Unknown control: FilePicker").
    # ------------------------------------------------------------------
    # Diccionario compartido con las rutas seleccionadas. Las vistas leen
    # de aqui en lugar de reasignar on_result, evitando conflictos de listener.
    rutas_seleccionadas: dict[str, str] = {}
    # Set de pickers que están cargando (diálogo abierto)
    loading_pickers: set[str] = set()

    file_pickers = {
        "sync_nativa": ft.FilePicker(),
        "sync_externa": ft.FilePicker(),
        "unlock": ft.FilePicker(),
        "clean": ft.FilePicker(),
        "repair": ft.FilePicker(),
        "audit": ft.FilePicker(),
    }

    def _on_pick_result(clave: str):
        """Fabrica el handler on_result para un FilePicker dado.

        El handler guarda la ruta en rutas_seleccionadas[clave], refresca la
        pagina para que las vistas la lean y notifica al callback central.
        """

        def handler(e: ft.FilePickerResultEvent):
            try:
                if e.files and e.files[0].path:
                    ruta = e.files[0].path
                    rutas_seleccionadas[clave] = ruta
                    on_archivo_seleccionado(ruta, tipo=clave)
                # Limpiar estado de carga y refrescar vista actual
                loading_pickers.discard(clave)
                refrescar_vista_actual()
            except Exception as exc:
                import traceback

                traceback.print_exc()
                print(f"[ERROR _on_pick_result/{clave}] {exc}")
                loading_pickers.discard(clave)
                refrescar_vista_actual()

        return handler

    for clave, picker in file_pickers.items():
        picker.on_result = _on_pick_result(clave)
    page.update()

    def on_archivo_seleccionado(ruta: str, tipo: str | None = None) -> None:
        """Callback cuando se selecciona un archivo desde cualquier modulo."""
        try:
            estado.mostrar_mensaje(f"Archivo: {ruta}", tipo="info")
        except Exception as exc:
            import traceback

            traceback.print_exc()
            print(f"[ERROR on_archivo_seleccionado] {exc}")

    contenido_actual = {"modulo": "sync"}

    def refrescar_vista_actual():
        """Refresca la vista actual con las rutas actualizadas."""
        modulo = contenido_actual["modulo"]
        creadora = VISTAS[modulo]
        contenedor.content = creadora(
            page, estado, on_archivo_seleccionado,
            file_pickers=file_pickers,
            rutas_seleccionadas=rutas_seleccionadas,
            loading_pickers=loading_pickers,
        )
        page.update()

    def cambiar_vista(modulo: str):
        """Cambia la vista activa del modulo."""
        if modulo not in VISTAS:
            return
        # NO usar page.overlay.clear() ni reasignar page.overlay:
        # Flet no detecta cambios al reemplazar la referencia y causa
        # TimeoutException en FilePicker. Los FilePicker se crearon una
        # sola vez arriba y permanecen registrados como servicios.
        contenido_actual["modulo"] = modulo
        configurar_tema(page, modo_oscuro, modulo_activo=modulo)
        aplicar_colores_tema()
        refrescar_vista_actual()

    # --- Colores segun tema ---------------------------------------------------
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
        """Sincroniza colores del rail y header segun tema activo y modulo activo."""
        es_oscuro = modo_oscuro
        rail.bgcolor = COLOR_FONDO_OSCURO if es_oscuro else COLOR_FONDO_CLARO
        rail.indicator_color = COLORES_POR_MODULO.get(
            contenido_actual["modulo"], COLORES_POR_MODULO["sync"]
        )
        # Etiqueta seleccionada: color del modulo (o blanco en oscuro)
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
        content=crear_sync_view(
            page, estado, on_archivo_seleccionado,
            file_pickers=file_pickers,
            rutas_seleccionadas=rutas_seleccionadas,
            loading_pickers=loading_pickers,
        ),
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
