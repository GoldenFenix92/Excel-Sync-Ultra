"""Vista de auditoría de fórmulas (Fase 2 — Módulos y características dinámicas).

Crea la UI del módulo Audit como un ft.Control de Flet.
No modifica archivos existentes (*_ui.py, *_logic.py, main.py, ui_theme.py).
"""

import flet as ft

from ui_theme_flet import (
    AUDIT,
    EstadoUI,
    obtener_color_modulo,
)
import services.audit_service as audit_service


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None) -> ft.Control:
    """Construye y devuelve la vista de auditoría de fórmulas como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (ruta, tipo) llamado al
            seleccionar un archivo.

    Returns:
        ft.Control (ft.Column) con la vista completa de Audit.
    """

    # ------------------------------------------------------------------
    # Texto de estado de archivo (se creará después en page.on_load)
    # ------------------------------------------------------------------
    txt_archivo = ft.Text("Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    # FilePickers se crearán y configurarán en page.on_load para asegurar
    # que la página esté completamente inicializada (evita "Unknown control: FilePicker")
    file_picker = None

    def _on_page_load(e):
        nonlocal file_picker
        if file_picker is None:
            file_picker = ft.FilePicker()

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

            # No se añade a page.overlay; Flet registra el FilePicker automáticamente

    # Hook: configurar FilePicker cuando la página esté completamente inicializada
    page.on_load = _on_page_load

    # ------------------------------------------------------------------
    # Tabla de resultados (errores y vínculos)
    # ------------------------------------------------------------------
    tabla_resultados = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Tipo", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Hoja", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Celda / Referencia", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Descripción", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        column_spacing=12,
        data_row_min_height=30,
        data_row_max_height=40,
        heading_row_height=40,
    )

    contenedor_tabla = ft.Container(
        content=ft.Column(
            [tabla_resultados],
            scroll=ft.ScrollMode.AUTO,
            height=260,
        ),
        border=ft.Border.all(1, ft.Colors.GREY_700),
        border_radius=8,
        padding=4,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
    )

    # ------------------------------------------------------------------
    # Progreso y estado
    # ------------------------------------------------------------------
    progreso = ft.ProgressBar(visible=False, value=0, color=AUDIT, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE_VARIANT)

    # ------------------------------------------------------------------
    # Callbacks de FilePicker (serán asignados en _on_page_load)
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # Acción: Auditar
    # ------------------------------------------------------------------
    def _auditar(e):
        ruta = txt_archivo.value
        if not ruta:
            estado.mostrar_mensaje("Seleccione un archivo Excel (.xlsx).", "advertencia")
            return

        tabla_resultados.rows.clear()
        progreso.visible = True
        progreso.value = 0
        txt_estado.value = "Auditando fórmulas..."
        page.update()

        def _ejecutar():
            try:
                exito, errores, vinculos = audit_service.auditar_formulas(
                    ruta_archivo=ruta,
                    progreso_control=progreso,
                )
                progreso.value = 1

                # Llenar tabla con errores
                if errores:
                    for err in errores:
                        # err puede ser str o tupla/dict; normalizar a texto
                        if isinstance(err, (list, tuple)):
                            celdas = list(err) + [""] * (4 - len(err))
                        elif isinstance(err, dict):
                            celdas = [
                                err.get("tipo", ""),
                                err.get("hoja", ""),
                                err.get("celda", ""),
                                err.get("descripcion", ""),
                            ]
                        else:
                            celdas = ["Error", "", "", str(err)]
                        tabla_resultados.rows.append(
                            ft.DataRow(
                                cells=[
                                    ft.DataCell(ft.Text(str(celdas[0]), size=12)),
                                    ft.DataCell(ft.Text(str(celdas[1]), size=12)),
                                    ft.DataCell(ft.Text(str(celdas[2]), size=12)),
                                    ft.DataCell(ft.Text(str(celdas[3]), size=12)),
                                ]
                            )
                        )

                # Llenar tabla con vínculos
                if vinculos:
                    for vin in vinculos:
                        if isinstance(vin, (list, tuple)):
                            celdas = list(vin) + [""] * (4 - len(vin))
                        elif isinstance(vin, dict):
                            celdas = [
                                vin.get("tipo", "Vínculo"),
                                vin.get("hoja", ""),
                                vin.get("celda", ""),
                                vin.get("descripcion", str(vin)),
                            ]
                        else:
                            celdas = ["Vínculo", "", "", str(vin)]
                        tabla_resultados.rows.append(
                            ft.DataRow(
                                cells=[
                                    ft.DataCell(ft.Text(str(celdas[0]), size=12, color=AUDIT)),
                                    ft.DataCell(ft.Text(str(celdas[1]), size=12)),
                                    ft.DataCell(ft.Text(str(celdas[2]), size=12)),
                                    ft.DataCell(ft.Text(str(celdas[3]), size=12)),
                                ]
                            )
                        )

                total = len(tabla_resultados.rows)
                if exito:
                    txt_estado.value = f"Auditoría completada — {total} hallazgo(s)"
                    estado.mostrar_mensaje(
                        f"Auditoría finalizada. Se encontraron {total} hallazgo(s) entre errores y vínculos.",
                        "exito",
                    )
                else:
                    txt_estado.value = "Error al auditar"
                    estado.mostrar_mensaje(errores or "Error desconocido al auditar.", "error")
            except Exception as ex:
                txt_estado.value = "Excepción al auditar"
                progreso.visible = False
                estado.mostrar_mensaje(f"Excepción: {ex}", "error")
            finally:
                page.update()

        page.run_thread(_ejecutar)

    btn_auditar = ft.FilledButton(
        "Auditar",
        icon=ft.icons.Icons.REPORT,
        bgcolor=AUDIT,
        color=ft.Colors.WHITE,
        on_click=_auditar,
    )

    # ------------------------------------------------------------------
    # Encabezado
    # ------------------------------------------------------------------
    encabezado = ft.Container(
        content=ft.Row(
            [
                ft.Container(width=4, height=32, bgcolor=AUDIT, border_radius=2),
                ft.Column(
                    [
                        ft.Text("Auditoría de fórmulas", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        ft.Text("Detecta errores de fórmulas y vínculos rotos en el libro de Excel.",
                                size=13, color=ft.Colors.ON_SURFACE_VARIANT),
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
                            on_click=lambda _: file_picker.pick_files(allow_multiple=False) if file_picker else None,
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
            btn_auditar,
            ft.Container(height=10),
            progreso,
            txt_estado,
            ft.Container(height=8),
            ft.Text("Resultados (errores y vínculos)", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
            contenedor_tabla,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
    )

    return cuerpo


def crear_audit_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None) -> ft.Control:
    """Alias público para crear la vista de auditoría de fórmulas."""
    return crear_vista(page, estado, on_archivo_seleccionado)