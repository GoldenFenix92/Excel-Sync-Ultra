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


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de liberación de protecciones como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (ruta, tipo) llamado al
            seleccionar un archivo.
        file_pickers: dict de FilePicker ya registrados en page.overlay (opcional;
            si se omite, se crea uno nuevo para retrocompatibilidad con tests).
        rutas_seleccionadas: dict de rutas seleccionadas por módulo (opcional;
            para unlock: "unlock").

    Returns:
        ft.Control (ft.Column) con la vista completa de Unlock.
    """

    # ------------------------------------------------------------------
    # Selector de archivo
    # ------------------------------------------------------------------
    # FilePicker ya creado y registrado en page.overlay por main_flet.py.
    if file_pickers:
        file_picker = file_pickers["unlock"]
    else:
        file_picker = ft.FilePicker()

    txt_archivo = ft.Text(
        rutas_seleccionadas.get("unlock") if rutas_seleccionadas else None
        or "Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE
    )

    # ------------------------------------------------------------------
    # Progreso y estado
    # ------------------------------------------------------------------
    progreso = ft.ProgressBar(visible=False, value=0, color=UNLOCK, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE)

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

    # ------------------------------------------------------------------
    # Acción: Liberar protecciones
    # ------------------------------------------------------------------
    def _liberar(e):
        ruta = txt_archivo.value
        if not ruta:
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
                    ruta_original=ruta,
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
        content=ft.Row(
            [
                ft.Container(width=4, height=32, bgcolor=UNLOCK, border_radius=2),
                ft.Column(
                    [
                        ft.Text("Liberación de protecciones", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        ft.Text("Elimina protecciones de hoja y libro de un archivo Excel. Genera una copia _LIBERADO sin modificar el original.",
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
                            "Seleccionar archivo objetivo",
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


def crear_unlock_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None) -> ft.Control:
    """Alias público para crear la vista de liberación de protecciones."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers)