"""Vista de auditoría de fórmulas (Fase 2 — Módulos y características dinámicas).

Crea la UI del módulo Audit como un ft.Control de Flet.
No modifica archivos existentes (*_ui.py, *_logic.py, main.py, ui_theme.py).
"""

import flet as ft

from ui_theme_flet import (
    AUDIT,
    EstadoUI,
    obtener_color_modulo,
    obtener_color_texto_boton,
)
import services.audit_service as audit_service


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de auditoría de fórmulas como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (ruta, tipo) llamado al
            seleccionar un archivo.
        file_pickers: dict de FilePicker ya registrados en page.overlay (opcional;
            si se omite, se crea uno nuevo para retrocompatibilidad con tests).
        rutas_seleccionadas: dict de rutas seleccionadas por módulo (opcional;
            para audit: "audit").
        loading_pickers: set de claves de pickers que están cargando (opcional).

    Returns:
        ft.Control (ft.Column) con la vista completa de Audit.
    """

    # ------------------------------------------------------------------
    # Controles de selección de archivo
    # ------------------------------------------------------------------
    # FilePicker ya creado y registrado en page.overlay por main_flet.py.
    if file_pickers:
        file_picker = file_pickers["audit"]
    else:
        file_picker = ft.FilePicker()

    loading_pickers = loading_pickers or set()

    txt_archivo = ft.Text(
        rutas_seleccionadas.get("audit") if rutas_seleccionadas else None
        or "Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE
    )

    # Indicador de carga
    loading = ft.ProgressRing(width=20, height=20, stroke_width=2, color=AUDIT, visible="audit" in loading_pickers)

    # Handler async para pick_files (Flet 1.1.4: pick_files es async)
    async def _pick_archivo(e):
        loading_pickers.add("audit")
        loading.visible = True
        refrescar_vista()
        await file_picker.pick_files(
            allow_multiple=False,
            allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"]
        )

    def refrescar_vista():
        """Refresca la vista actual (llama a main.py para recrear)."""
        page.update()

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
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE)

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
        color=obtener_color_texto_boton("audit"),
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
                        ft.Row([
                            ft.FilledButton(
                                "Seleccionar archivo",
                                icon=ft.icons.Icons.FOLDER,
                                on_click=lambda e: page.run_task(_pick_archivo, e),
                                visible="audit" not in loading_pickers,
                            ),
                            loading,
                        ], spacing=8),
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


def crear_audit_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Alias público para crear la vista de auditoría de fórmulas."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers, rutas_seleccionadas=rutas_seleccionadas, loading_pickers=loading_pickers)
