"""Vista de limpieza extrema (Fase 2 — Módulos y características dinámicas).

Crea la UI del módulo Clean como un ft.Control de Flet.
No modifica archivos existentes (*_ui.py, *_logic.py, main.py, ui_theme.py).
"""

import flet as ft

from ui_theme_flet import (
    CLEAN,
    EstadoUI,
    obtener_color_modulo,
    obtener_color_texto_boton,
)
import services.clean_service as clean_service


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de limpieza extrema como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (ruta, tipo) llamado al
            seleccionar un archivo.
        file_pickers: dict de FilePicker ya registrados en page.overlay (opcional;
            si se omite, se crea uno nuevo para retrocompatibilidad con tests).
        rutas_seleccionadas: dict de rutas seleccionadas por módulo (opcional;
            para clean: "clean").

    Returns:
        ft.Control (ft.Column) con la vista completa de Clean.
    """

    # ------------------------------------------------------------------
    # Controles de selección de archivo
    # ------------------------------------------------------------------
    # FilePicker ya creado y registrado en page.overlay por main_flet.py.
    if file_pickers:
        file_picker = file_pickers["clean"]
    else:
        file_picker = ft.FilePicker()

    txt_archivo = ft.Text(
        rutas_seleccionadas.get("clean") if rutas_seleccionadas else None
        or "Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE
    )

    # ------------------------------------------------------------------
    # Callback FilePicker
    # ------------------------------------------------------------------
    def _on_result(e: ft.FilePickerResultEvent):
        if e.files:
            ruta = e.files[0].path
            txt_archivo.value = ruta
            page.update()
            if on_archivo_seleccionado:
                try:
                    on_archivo_seleccionado(ruta, "target")
                except Exception as ex:
                    estado.mostrar_mensaje(f"Error callback: {ex}", "error")

    file_picker.on_result = _on_result

    def _on_page_load(e):
        pass

    page.on_load = _on_page_load

    # ------------------------------------------------------------------
    # Progreso y estado
    # ------------------------------------------------------------------
    progreso = ft.ProgressBar(visible=False, value=0, color=CLEAN, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE)
    txt_porcentaje = ft.Text("0%", size=12, color=ft.Colors.ON_SURFACE)

    # ------------------------------------------------------------------
    # Callbacks de FilePicker (serán asignados en _on_page_load)
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # Acción: Limpiar
    # ------------------------------------------------------------------
    def _limpiar(e):
        ruta = txt_archivo.value
        if not ruta:
            estado.mostrar_mensaje("Seleccione un archivo Excel (.xlsx).", "advertencia")
            return

        progreso.visible = True
        progreso.value = 0
        txt_estado.value = "Limpiando archivo..."
        txt_porcentaje.value = "0%"
        page.update()

        def _ejecutar():
            try:
                exito, resultado = clean_service.limpiar_excel_extremo(
                    ruta_original=ruta,
                    progreso_control=progreso,
                )
                progreso.value = 1
                txt_porcentaje.value = "100%"
                if exito:
                    txt_estado.value = "Limpieza completada"
                    estado.mostrar_mensaje(f"Archivo limpio generado:\n{resultado}", "exito")
                else:
                    txt_estado.value = "Error al limpiar"
                    estado.mostrar_mensaje(resultado or "Error desconocido.", "error")
            except Exception as ex:
                txt_estado.value = "Excepción al limpiar"
                progreso.visible = False
                txt_porcentaje.value = "0%"
                estado.mostrar_mensaje(f"Excepción: {ex}", "error")
            finally:
                page.update()

        page.run_thread(_ejecutar)

    btn_limpiar = ft.FilledButton(
        "Limpiar",
        icon=ft.icons.Icons.DELETE_SWEEP,
        bgcolor=CLEAN,
        color=obtener_color_texto_boton("clean"),
        on_click=_limpiar,
    )

    # ------------------------------------------------------------------
    # Encabezado
    # ------------------------------------------------------------------
    encabezado = ft.Container(
        content=ft.Row(
            [
                ft.Container(width=4, height=32, bgcolor=CLEAN, border_radius=2),
                ft.Column(
                    [
                        ft.Text("Limpieza extrema", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        ft.Text("Optimiza el peso del archivo y elimina rangos fantasma. Genera una copia _LIMPIO sin modificar el original.",
                                size=13, color=ft.Colors.ON_SURFACE),
                    ],
                    spacing=2,
                ),
            ],
            spacing=12,
        ),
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
                        ft.FilledButton(
                            "Seleccionar archivo",
                            icon=ft.icons.Icons.FOLDER,
                            on_click=lambda _: page.run_task(
                                lambda: file_picker.pick_files(
                                    allow_multiple=False,
                                    allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"]
                                )
                            ),
                        ),
                        ft.Container(height=8),
                        txt_archivo,
                    ],
                    spacing=4,
                ),
                border_radius=12,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                padding=16,
                border=ft.Border.all(1, ft.Colors.GREY_700),
            ),
            ft.Container(height=12),
            btn_limpiar,
            ft.Container(height=10),
            progreso,
            ft.Row([txt_estado, txt_porcentaje], spacing=12),
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
    )

    return cuerpo


def crear_clean_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None) -> ft.Control:
    """Alias público para crear la vista de limpieza extrema."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers)