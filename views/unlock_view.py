"""Vista de liberación de protecciones (Fase 2 — Módulos y características dinámicas).

Crea la UI del módulo Unlock como un ft.Control de Flet.
No modifica archivos existentes (*_ui.py, *_logic.py, main.py, ui_theme.py).
"""

import flet as ft

from ui_theme_flet import (
    UNLOCK,
    EstadoUI,
    obtener_color_modulo,
    obtener_color_texto_boton,
)
import services.unlock_service as unlock_service


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, archivo_inicial: dict | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de liberación de protecciones como ft.Control."""

    # ------------------------------------------------------------------
    # FilePicker
    # ------------------------------------------------------------------
    if file_pickers:
        file_picker = file_pickers["unlock"]
    else:
        file_picker = ft.FilePicker()

    loading_pickers = loading_pickers or set()

    # Si hay archivo inicial, usarlo directamente
    ruta_archivo = archivo_inicial["ruta"] if archivo_inicial else ""
    archivo_nombre = archivo_inicial["nombre"] if archivo_inicial else ""

    txt_archivo = ft.Text(
        archivo_nombre,
        expand=True,
        size=14,
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    archivo_card = ft.Container(
        content=ft.Row([
            ft.Icon(ft.icons.Icons.INSERT_DRIVE_FILE, color=UNLOCK),
            txt_archivo,
        ], spacing=12),
        padding=12,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border_radius=8,
        border=ft.Border.all(1, ft.Colors.GREY_700),
        visible=bool(archivo_nombre),
    )

    # Indicador de carga
    loading = ft.ProgressRing(width=20, height=20, stroke_width=2, color=UNLOCK, visible="unlock" in loading_pickers)

    # Handler async para pick_files (Flet 1.1.4 retorna list[FilePickerFile])
    async def _pick_archivo(e):
        nonlocal ruta_archivo, archivo_nombre
        loading_pickers.add("unlock")
        loading.visible = True
        page.update()
        try:
            files = await file_picker.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"],
            )
            if files and files[0].path:
                ruta_archivo = files[0].path
                archivo_nombre = files[0].name
                txt_archivo.value = archivo_nombre
                archivo_card.visible = True
        finally:
            loading_pickers.discard("unlock")
            loading.visible = False
            page.update()

    # ------------------------------------------------------------------
    # Progreso y estado
    # ------------------------------------------------------------------
    progreso = ft.ProgressBar(visible=False, value=0, color=UNLOCK, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE)

    # ------------------------------------------------------------------
    # Acción: Liberar protecciones
    # ------------------------------------------------------------------
    def _liberar(e):
        if not ruta_archivo:
            estado.mostrar_mensaje("Seleccione un archivo Excel (.xlsx).", "advertencia")
            return

        progreso.visible = True
        progreso.value = 0
        txt_estado.value = "Liberando protecciones..."
        page.update()

        def _ejecutar():
            try:
                exito, resultado = unlock_service.quitar_proteccion_excel(
                    page=page,
                    ruta_original=ruta_archivo,
                    progreso_control=progreso,
                )
                if exito:
                    txt_estado.value = "Protecciones liberadas"
                    progreso.value = 1
                    estado.mostrar_mensaje(f"Archivo liberado generado:\n{resultado}", "exito")
                else:
                    txt_estado.value = "Error al liberar"
                    estado.mostrar_mensaje(resultado or "Error desconocido.", "error")
            except Exception as ex:
                txt_estado.value = "Excepción al liberar"
                progreso.visible = False
                estado.mostrar_mensaje(f"Excepción: {ex}", "error")
            finally:
                page.update()

        page.run_thread(_ejecutar)

    btn_liberar = ft.FilledButton(
        "Liberar protecciones",
        icon=ft.icons.Icons.LOCK_OPEN,
        bgcolor=UNLOCK,
        color=obtener_color_texto_boton("unlock"),
        on_click=_liberar,
    )

    # ------------------------------------------------------------------
    # Encabezado
    # ------------------------------------------------------------------
    encabezado = ft.Container(
        content=ft.Row([
            ft.Container(width=4, height=32, bgcolor=UNLOCK, border_radius=2),
            ft.Column([
                ft.Text("Liberación de protecciones", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                ft.Text("Elimina protecciones de hoja y libro de un archivo Excel. Genera una copia _LIBERADO sin modificar el original.", size=13, color=ft.Colors.ON_SURFACE),
            ], spacing=2, expand=True),
        ], spacing=12),
        padding=16,
        bgcolor=ft.Colors.SURFACE,
        border_radius=12,
    )

    # ------------------------------------------------------------------
    # Cuerpo
    # ------------------------------------------------------------------
    cuerpo = ft.Column(
        [
            encabezado,
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row([
                            ft.FilledButton(
                                "Seleccionar archivo",
                                icon=ft.icons.Icons.FOLDER,
                                on_click=lambda e: page.run_task(_pick_archivo, e),
                                visible="unlock" not in loading_pickers,
                            ),
                            loading,
                        ], spacing=8, run_spacing=8, wrap=True),
                        ft.Container(height=8),
                        archivo_card,
                    ],
                    spacing=4,
                ),
                border_radius=12,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                padding=16,
                border=ft.Border.all(1, ft.Colors.GREY_700),
            ),
            ft.Container(height=12),
            btn_liberar,
            ft.Container(height=10),
            progreso,
            txt_estado,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
    )

    return cuerpo


def crear_unlock_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, archivo_inicial: dict | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Alias público para crear la vista de liberación de protecciones."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers, archivo_inicial=archivo_inicial, loading_pickers=loading_pickers)
