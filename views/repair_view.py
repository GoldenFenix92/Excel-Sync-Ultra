"""Vista de recuperación y reparación (Fase 2 — Módulos y características dinámicas).

Crea la UI del módulo Repair como un ft.Control de Flet.
No modifica archivos existentes (*_ui.py, *_logic.py, main.py, ui_theme.py).
"""

import flet as ft

from ui_theme_flet import (
    REPAIR,
    EstadoUI,
    obtener_color_modulo,
    obtener_color_texto_boton,
)
import services.repair_service as repair_service


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de reparación como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (ruta, tipo) llamado al
            seleccionar un archivo.
        file_pickers: dict de FilePicker ya registrados en page.overlay (opcional;
            si se omite, se crea uno nuevo para retrocompatibilidad con tests).
        rutas_seleccionadas: dict de rutas seleccionadas por módulo (opcional;
            para repair: "repair").

    Returns:
        ft.Control (ft.Column) con la vista completa de Repair.
    """

    # ------------------------------------------------------------------
    # Controles de selección de archivo
    # ------------------------------------------------------------------
    # FilePicker ya creado y registrado en page.overlay por main_flet.py.
    if file_pickers:
        file_picker = file_pickers["repair"]
    else:
        file_picker = ft.FilePicker()

    txt_archivo = ft.Text(
        rutas_seleccionadas.get("repair") if rutas_seleccionadas else None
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
    progreso = ft.ProgressBar(visible=False, value=0, color=REPAIR, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE)

    # ------------------------------------------------------------------
    # Callbacks de FilePicker (serán asignados en _on_page_load)
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # Acción: Rescatar datos forense
    # ------------------------------------------------------------------
    def _rescatar(e):
        ruta = txt_archivo.value
        if not ruta:
            estado.mostrar_mensaje("Seleccione un archivo Excel (.xlsx).", "advertencia")
            return

        progreso.visible = True
        progreso.value = 0
        txt_estado.value = "Rescatando datos forense..."
        page.update()

        def _ejecutar():
            try:
                exito, resultado = repair_service.recuperar_datos_forense(
                    page=page,
                    ruta_original=ruta,
                    progreso_control=progreso,
                )
                progreso.value = 1
                if exito:
                    txt_estado.value = "Rescate completado"
                    estado.mostrar_mensaje(f"Datos rescatados:\n{resultado}", "exito")
                else:
                    txt_estado.value = "Error al rescatar"
                    estado.mostrar_mensaje(resultado or "Error desconocido.", "error")
            except Exception as ex:
                txt_estado.value = "Excepción al rescatar"
                progreso.visible = False
                estado.mostrar_mensaje(f"Excepción: {ex}", "error")
            finally:
                page.update()

        page.run_thread(_ejecutar)

    btn_rescatar = ft.FilledButton(
        "Rescatar datos",
        icon=ft.icons.Icons.SAVE,
        bgcolor=REPAIR,
        color=obtener_color_texto_boton("repair"),
        on_click=_rescatar,
    )

    # ------------------------------------------------------------------
    # Acción: Convertir a moderno
    # ------------------------------------------------------------------
    def _convertir(e):
        ruta = txt_archivo.value
        if not ruta:
            estado.mostrar_mensaje("Seleccione un archivo Excel (.xlsx).", "advertencia")
            return

        progreso.visible = True
        progreso.value = 0
        txt_estado.value = "Convirtiendo a formato moderno..."
        page.update()

        def _ejecutar():
            try:
                exito, resultado = repair_service.convertir_a_moderno(
                    page=page,
                    ruta_original=ruta,
                    progreso_control=progreso,
                )
                progreso.value = 1
                if exito:
                    txt_estado.value = "Conversión completada"
                    estado.mostrar_mensaje(f"Archivo moderno generado:\n{resultado}", "exito")
                else:
                    txt_estado.value = "Error al convertir"
                    estado.mostrar_mensaje(resultado or "Error desconocido.", "error")
            except Exception as ex:
                txt_estado.value = "Excepción al convertir"
                progreso.visible = False
                estado.mostrar_mensaje(f"Excepción: {ex}", "error")
            finally:
                page.update()

        page.run_thread(_ejecutar)

    btn_convertir = ft.FilledButton(
        "Convertir moderno",
        icon=ft.icons.Icons.UPDATE,
        bgcolor=REPAIR,
        color=obtener_color_texto_boton("repair"),
        on_click=_convertir,
    )

    # ------------------------------------------------------------------
    # Encabezado
    # ------------------------------------------------------------------
    encabezado = ft.Container(
        content=ft.Row(
            [
                ft.Container(width=4, height=32, bgcolor=REPAIR, border_radius=2),
                ft.Column(
                    [
                        ft.Text("Recuperación y reparación", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        ft.Text("Rescata datos de archivos corruptos o convierte a formato XLSX moderno. Genera archivos nuevos sin modificar el original.",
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
                                    allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "xls", "csv"]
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
            ft.Text("Acciones", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
            ft.Container(height=8),
            ft.Row(
                [btn_rescatar, btn_convertir],
                spacing=12,
                wrap=True,
            ),
            ft.Container(height=10),
            progreso,
            txt_estado,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
    )

    return cuerpo


def crear_repair_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None) -> ft.Control:
    """Alias público para crear la vista de reparación."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers)