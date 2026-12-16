"""Vista de sincronización (Fase 2 — Módulos y características dinámicas).

Crea la UI del módulo Sync como un ft.Control de Flet.
No modifica archivos existentes (*_ui.py, *_logic.py, main.py, ui_theme.py).
"""

import flet as ft

from ui_theme_flet import (
    SYNC,
    EstadoUI,
    obtener_color_modulo,
    obtener_color_texto_boton,
)
import services.sync_service as sync_service


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, archivo_inicial: dict | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de sincronización como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (no usado en nuevo flujo).
        file_pickers: dict de FilePicker ya registrados.
        archivo_inicial: dict con {"ruta": str, "nombre": str} del archivo ya seleccionado.
        loading_pickers: set de claves de pickers que están cargando.

    Returns:
        ft.Control (ft.Column) con la vista completa de Sync.
    """

    # ------------------------------------------------------------------
    # FilePickers
    # ------------------------------------------------------------------
    if file_pickers:
        file_picker_nativa = file_pickers["sync_nativa"]
        file_picker_externa = file_pickers["sync_externa"]
    else:
        file_picker_nativa = ft.FilePicker()
        file_picker_externa = ft.FilePicker()

    loading_pickers = loading_pickers or set()

    # Estado de los dos archivos
    ruta_nativa = ""
    ruta_externa = ""
    archivo_nombre_nativa = ""
    archivo_nombre_externa = ""

    # ------------------------------------------------------------------
    # Textos de archivos seleccionados
    # ------------------------------------------------------------------
    txt_archivo_nativa = ft.Text("Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE)
    txt_archivo_externa = ft.Text("Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE)

    def _actualizar_textos_archivos():
        txt_archivo_nativa.value = archivo_nombre_nativa or "Ningún archivo seleccionado (origen nativo)"
        txt_archivo_externa.value = archivo_nombre_externa or "Ningún archivo seleccionado (fuente externa)"
        page.update()

    def _mostrar_dialogo_origen_externo(archivo: dict):
        """Diálogo para elegir si el archivo es Origen (nativa) o Externo."""
        def _on_eleccion(es_nativa: bool):
            nonlocal ruta_nativa, ruta_externa, archivo_nombre_nativa, archivo_nombre_externa
            dlg_origen.open = False
            page.update()
            if es_nativa:
                ruta_nativa = archivo["ruta"]
                archivo_nombre_nativa = archivo["nombre"]
            else:
                ruta_externa = archivo["ruta"]
                archivo_nombre_externa = archivo["nombre"]
            _actualizar_textos_archivos()

        dlg_origen = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Icon(ft.icons.Icons.SYNC, color=SYNC, size=28),
                ft.Text("Sincronización", size=20, weight=ft.FontWeight.BOLD),
            ], spacing=12),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(f"Archivo: {archivo['nombre']}", size=14, color=ft.Colors.ON_SURFACE),
                    ft.Container(height=8),
                    ft.Text("¿Este archivo es el ORIGEN (nativa) o el EXTERNO (fuente de datos)?", size=15, weight=ft.FontWeight.W_500),
                    ft.Container(height=16),
                    ft.Row([
                        ft.FilledButton(
                            "ORIGEN (nativa)",
                            icon=ft.icons.Icons.STORAGE,
                            style=ft.ButtonStyle(bgcolor=SYNC, color=obtener_color_texto_boton("sync")),
                            on_click=lambda _: _on_eleccion(True),
                            width=170,
                        ),
                        ft.FilledButton(
                            "EXTERNO (fuente)",
                            icon=ft.icons.Icons.CLOUD_DOWNLOAD,
                            style=ft.ButtonStyle(bgcolor=ft.Colors.PRIMARY_CONTAINER, color=ft.Colors.ON_PRIMARY_CONTAINER),
                            on_click=lambda _: _on_eleccion(False),
                            width=170,
                        ),
                    ], spacing=12, alignment=ft.MainAxisAlignment.CENTER, wrap=True),
                ], tight=True),
                width=400,
            ),
        )
        page.show_dialog(dlg_origen)

    _actualizar_textos_archivos()

    # Si hay archivo inicial, preguntar dónde colocarlo
    if archivo_inicial and archivo_inicial.get("ruta"):
        _mostrar_dialogo_origen_externo(archivo_inicial)

    # Indicadores de carga
    loading_nativa = ft.ProgressRing(width=20, height=20, stroke_width=2, color=SYNC, visible="sync_nativa" in loading_pickers)
    loading_externa = ft.ProgressRing(width=20, height=20, stroke_width=2, color=SYNC, visible="sync_externa" in loading_pickers)

    # Handlers async para pick_files (Flet 1.1.4 retorna list[FilePickerFile])
    async def _pick_nativa(e):
        nonlocal ruta_nativa, archivo_nombre_nativa
        loading_pickers.add("sync_nativa")
        loading_nativa.visible = True
        page.update()
        try:
            files = await file_picker_nativa.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"],
            )
            if files and files[0].path:
                ruta_nativa = files[0].path
                archivo_nombre_nativa = files[0].name
        finally:
            loading_pickers.discard("sync_nativa")
            loading_nativa.visible = False
            _actualizar_textos_archivos()

    async def _pick_externa(e):
        nonlocal ruta_externa, archivo_nombre_externa
        loading_pickers.add("sync_externa")
        loading_externa.visible = True
        page.update()
        try:
            files = await file_picker_externa.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"],
            )
            if files and files[0].path:
                ruta_externa = files[0].path
                archivo_nombre_externa = files[0].name
        finally:
            loading_pickers.discard("sync_externa")
            loading_externa.visible = False
            _actualizar_textos_archivos()

    # ------------------------------------------------------------------
    # Configuración (dropdowns se llenarán al cargar archivos)
    # ------------------------------------------------------------------
    hoja_nativa_dropdown = ft.Dropdown(label="Hoja (nativa)", options=[], value=None, width=220, disabled=True)
    hoja_externa_dropdown = ft.Dropdown(label="Hoja (externa)", options=[], value=None, width=220, disabled=True)
    col_llave_nativa_dropdown = ft.Dropdown(label="Columna clave (nativa)", options=[], value=None, width=220, disabled=True)
    col_llave_externa_dropdown = ft.Dropdown(label="Columna clave (externa)", options=[], value=None, width=220, disabled=True)

    # ------------------------------------------------------------------
    # Mapeo de columnas
    # ------------------------------------------------------------------
    mapeo_rows = ft.Column([], spacing=4)

    def limpiar_mapeo():
        mapeo_rows.controls.clear()
        page.update()

    def agregar_fila_mapeo(col_ext="", col_nat=""):
        fila = ft.Row(
            [
                ft.TextField(label="Col externa", value=col_ext, width=150),
                ft.Text("→", size=16, weight=ft.FontWeight.BOLD),
                ft.TextField(label="Col nativa", value=col_nat, width=150),
                ft.IconButton(ft.icons.Icons.DELETE, icon_color=SYNC, tooltip="Eliminar",
                              on_click=lambda _: _remover_fila(fila)),
            ],
            alignment=ft.MainAxisAlignment.START,
        )
        mapeo_rows.controls.append(fila)

    def _remover_fila(fila):
        try:
            mapeo_rows.controls.remove(fila)
        except ValueError:
            pass
        page.update()

    # ------------------------------------------------------------------
    # Progreso y estado
    # ------------------------------------------------------------------
    progreso = ft.ProgressBar(visible=False, value=0, color=SYNC, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)
    txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE)

    # ------------------------------------------------------------------
    # Acción: Sincronizar
    # ------------------------------------------------------------------
    def _sincronizar(e):
        if not ruta_nativa or not ruta_externa:
            estado.mostrar_mensaje("Seleccione ambos archivos (nativa y externa).", "advertencia")
            return

        hoja_nat = hoja_nativa_dropdown.value or None
        hoja_ext = hoja_externa_dropdown.value or None
        col_llave_nat = col_llave_nativa_dropdown.value or None
        col_llave_ext = col_llave_externa_dropdown.value or None

        mapeo = {}
        for ctrl in mapeo_rows.controls:
            if not isinstance(ctrl, ft.Row):
                continue
            campos = [c for c in ctrl.controls if isinstance(c, ft.TextField)]
            if len(campos) >= 2:
                col_ext_val = campos[0].value.strip()
                col_nat_val = campos[1].value.strip()
                if col_ext_val and col_nat_val:
                    mapeo[col_ext_val] = col_nat_val

        progreso.visible = True
        progreso.value = 0
        txt_estado.value = "Sincronizando..."
        page.update()

        def _ejecutar():
            try:
                resultado = sync_service.procesar_actualizacion_adaptado(
                    page=page,
                    ruta_nat=ruta_nativa,
                    hoja_nat=hoja_nat,
                    ruta_ext=ruta_externa,
                    hoja_ext=hoja_ext,
                    col_llave_nat=col_llave_nat,
                    col_llave_ext=col_llave_ext,
                    mapeo=mapeo,
                    progreso_control=progreso,
                )
                mensaje = str(resultado)
                exito = not mensaje.startswith("Error")

                if exito:
                    txt_estado.value = "Sincronización completada"
                    progreso.value = 1
                    estado.mostrar_mensaje(mensaje or "Sincronización completada con éxito.", "exito")
                else:
                    txt_estado.value = "Error en sincronización"
                    estado.mostrar_mensaje(mensaje or "Error desconocido al sincronizar.", "error")
            except Exception as ex:
                txt_estado.value = "Excepción en sincronización"
                progreso.visible = False
                estado.mostrar_mensaje(f"Excepción: {ex}", "error")
            finally:
                page.update()

        page.run_thread(_ejecutar)

    btn_sincronizar = ft.FilledButton(
        "Sincronizar",
        icon=ft.icons.Icons.SYNC,
        bgcolor=SYNC,
        color=obtener_color_texto_boton("sync"),
        on_click=_sincronizar,
    )

    # ------------------------------------------------------------------
    # Encabezado
    # ------------------------------------------------------------------
    encabezado = ft.Container(
        content=ft.Row([
            ft.Container(width=4, height=32, bgcolor=SYNC, border_radius=2),
            ft.Column([
                ft.Text("Sincronización de datos", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                ft.Text("Actualiza datos de una hoja externa hacia una hoja nativa usando columnas clave.", size=13, color=ft.Colors.ON_SURFACE),
            ], spacing=2),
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
                        ft.Row(
                            [
                                ft.Row([
                                    ft.FilledButton(
                                        "Seleccionar archivo nativo",
                                        icon=ft.icons.Icons.FOLDER,
                                        on_click=lambda e: page.run_task(_pick_nativa, e),
                                        visible="sync_nativa" not in loading_pickers,
                                    ),
                                    loading_nativa,
                                ], spacing=8),
                                ft.Row([
                                    ft.FilledButton(
                                        "Seleccionar archivo externo",
                                        icon=ft.icons.Icons.CLOUD_DOWNLOAD,
                                        on_click=lambda e: page.run_task(_pick_externa, e),
                                        visible="sync_externa" not in loading_pickers,
                                    ),
                                    loading_externa,
                                ], spacing=8),
                            ],
                            spacing=12,
                        ),
                        ft.Container(height=8),
                        ft.Row([
                            ft.Container(content=ft.Column([ft.Text("ORIGEN (Nativa)", size=12, weight=ft.FontWeight.BOLD, color=SYNC), txt_archivo_nativa], spacing=4), expand=True, padding=12, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, border_radius=8, border=ft.Border.all(1, ft.Colors.GREY_700)),
                            ft.Container(content=ft.Column([ft.Text("FUENTE (Externa)", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY), txt_archivo_externa], spacing=4), expand=True, padding=12, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, border_radius=8, border=ft.Border.all(1, ft.Colors.GREY_700)),
                        ], spacing=12),
                    ],
                    spacing=4,
                ),
                border_radius=12,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                padding=16,
                border=ft.Border.all(1, ft.Colors.GREY_700),
            ),
            ft.Container(height=12),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Configuración", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        ft.Container(height=8),
                        ft.Row([hoja_nativa_dropdown, hoja_externa_dropdown], spacing=12, wrap=True),
                        ft.Row([col_llave_nativa_dropdown, col_llave_externa_dropdown], spacing=12, wrap=True),
                        ft.Container(height=8),
                        ft.Text("Mapeo de columnas (externa → nativa)", size=13, weight=ft.FontWeight.W_500, color=ft.Colors.ON_SURFACE),
                        mapeo_rows,
                        ft.Row([
                            ft.FilledButton("+ Agregar mapeo", icon=ft.icons.Icons.ADD, on_click=lambda _: agregar_fila_mapeo()),
                            ft.FilledButton("Limpiar mapeo", icon=ft.icons.Icons.CLEAR, on_click=lambda _: limpiar_mapeo()),
                        ], spacing=8),
                    ],
                    spacing=4,
                ),
                border_radius=12,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                padding=16,
                border=ft.Border.all(1, ft.Colors.GREY_700),
            ),
            ft.Container(height=12),
            btn_sincronizar,
            ft.Container(height=10),
            progreso,
            txt_estado,
        ],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
    )

    return cuerpo


def crear_sync_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, archivo_inicial: dict | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Alias público para crear la vista de sincronización."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers, archivo_inicial=archivo_inicial, loading_pickers=loading_pickers)
