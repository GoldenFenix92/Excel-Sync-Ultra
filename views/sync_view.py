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
    headers_nativa: list[str] = []
    headers_externa: list[str] = []

    # ------------------------------------------------------------------
    # Textos de archivos seleccionados
    # ------------------------------------------------------------------
    txt_archivo_nativa = ft.Text(
        "Ningún archivo seleccionado",
        size=12,
        color=ft.Colors.ON_SURFACE,
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    txt_archivo_externa = ft.Text(
        "Ningún archivo seleccionado",
        size=12,
        color=ft.Colors.ON_SURFACE,
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
    )

    def _actualizar_textos_archivos():
        txt_archivo_nativa.value = archivo_nombre_nativa or "Ningún archivo seleccionado (origen nativo)"
        txt_archivo_externa.value = archivo_nombre_externa or "Ningún archivo seleccionado (fuente externa)"
        page.update()

    # ------------------------------------------------------------------
    # Configuración (dropdowns se llenan al cargar archivos)
    # ------------------------------------------------------------------
    mapeo_rows = ft.Column([], spacing=4)

    def _cargar_columnas(es_nativa: bool, hoja: str | None, actualizar: bool = True):
        nonlocal headers_nativa, headers_externa
        ruta = ruta_nativa if es_nativa else ruta_externa
        dropdown_col = col_llave_nativa_dropdown if es_nativa else col_llave_externa_dropdown
        if not ruta or not hoja:
            if es_nativa:
                headers_nativa = []
            else:
                headers_externa = []
            dropdown_col.options = []
            dropdown_col.value = None
            dropdown_col.disabled = True
            if actualizar:
                page.update()
            return

        headers, _ = sync_service.detectar_tabla_inteligente(ruta, hoja)
        if es_nativa:
            headers_nativa = list(headers)
        else:
            headers_externa = list(headers)

        dropdown_col.options = [ft.dropdown.Option(c) for c in headers]
        dropdown_col.disabled = not bool(headers)
        dropdown_col.value = headers[0] if headers else None

        _autollenar_mapeo_si_vacio()
        if actualizar:
            page.update()

    def _cargar_hojas(es_nativa: bool):
        ruta = ruta_nativa if es_nativa else ruta_externa
        dropdown_hoja = hoja_nativa_dropdown if es_nativa else hoja_externa_dropdown
        if not ruta:
            return

        hojas = sync_service.obtener_hojas(ruta)
        dropdown_hoja.options = [ft.dropdown.Option(h) for h in hojas]
        dropdown_hoja.disabled = not bool(hojas)
        if hojas:
            dropdown_hoja.value = hojas[0]
            _cargar_columnas(es_nativa, hojas[0], actualizar=False)
        else:
            dropdown_hoja.value = None
            _cargar_columnas(es_nativa, None, actualizar=False)
            estado.mostrar_mensaje("No se encontraron hojas legibles en el archivo seleccionado.", "advertencia")
        page.update()

    def _autollenar_mapeo_si_vacio():
        if not (headers_nativa and headers_externa) or mapeo_rows.controls:
            return
        llave_nat = col_llave_nativa_dropdown.value
        llave_ext = col_llave_externa_dropdown.value
        nat_por_norm = {sync_service.normalizar_para_match(h): h for h in headers_nativa}
        for h_ext in headers_externa:
            if h_ext == llave_ext:
                continue
            norm = sync_service.normalizar_para_match(h_ext)
            h_nat = nat_por_norm.get(norm)
            if h_nat and h_nat != llave_nat:
                agregar_fila_mapeo(col_ext=h_ext, col_nat=h_nat, actualizar=False)

    hoja_nativa_dropdown = ft.Dropdown(
        label="Hoja (nativa)",
        options=[],
        value=None,
        expand=True,
        disabled=True,
        on_select=lambda _: _cargar_columnas(True, hoja_nativa_dropdown.value),
    )
    hoja_externa_dropdown = ft.Dropdown(
        label="Hoja (externa)",
        options=[],
        value=None,
        expand=True,
        disabled=True,
        on_select=lambda _: _cargar_columnas(False, hoja_externa_dropdown.value),
    )
    col_llave_nativa_dropdown = ft.Dropdown(
        label="Columna clave (nativa)",
        options=[],
        value=None,
        expand=True,
        disabled=True,
    )
    col_llave_externa_dropdown = ft.Dropdown(
        label="Columna clave (externa)",
        options=[],
        value=None,
        expand=True,
        disabled=True,
    )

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
            _cargar_hojas(es_nativa)

        ancho_dlg = min(440.0, max(280.0, float(getattr(page, "width", None) or 680) - 80.0))
        dlg_origen = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Icon(ft.icons.Icons.SYNC, color=SYNC, size=28),
                ft.Text("Sincronización", size=20, weight=ft.FontWeight.BOLD, expand=True),
            ], spacing=12),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(
                        f"Archivo: {archivo['nombre']}",
                        size=14,
                        color=ft.Colors.ON_SURFACE,
                        max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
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
                    ], spacing=12, run_spacing=8, alignment=ft.MainAxisAlignment.CENTER, wrap=True),
                ], tight=True),
                width=ancho_dlg,
            ),
        )
        page.show_dialog(dlg_origen)

    _actualizar_textos_archivos()

    # Indicadores de carga
    loading_nativa = ft.ProgressRing(width=20, height=20, stroke_width=2, color=SYNC, visible="sync_nativa" in loading_pickers)
    loading_externa = ft.ProgressRing(width=20, height=20, stroke_width=2, color=SYNC, visible="sync_externa" in loading_pickers)

    # Handlers async para pick_files (Flet 1.1.4 retorna list[FilePickerFile])
    async def _pick_nativa(e):
        nonlocal ruta_nativa, archivo_nombre_nativa
        loading_pickers.add("sync_nativa")
        loading_nativa.visible = True
        page.update()
        seleccionado = False
        try:
            files = await file_picker_nativa.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"],
            )
            if files and files[0].path:
                ruta_nativa = files[0].path
                archivo_nombre_nativa = files[0].name
                seleccionado = True
        finally:
            loading_pickers.discard("sync_nativa")
            loading_nativa.visible = False
            _actualizar_textos_archivos()
        if seleccionado:
            _cargar_hojas(True)

    async def _pick_externa(e):
        nonlocal ruta_externa, archivo_nombre_externa
        loading_pickers.add("sync_externa")
        loading_externa.visible = True
        page.update()
        seleccionado = False
        try:
            files = await file_picker_externa.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"],
            )
            if files and files[0].path:
                ruta_externa = files[0].path
                archivo_nombre_externa = files[0].name
                seleccionado = True
        finally:
            loading_pickers.discard("sync_externa")
            loading_externa.visible = False
            _actualizar_textos_archivos()
        if seleccionado:
            _cargar_hojas(False)

    # ------------------------------------------------------------------
    # Mapeo de columnas
    # ------------------------------------------------------------------
    def limpiar_mapeo():
        mapeo_rows.controls.clear()
        page.update()

    def agregar_fila_mapeo(col_ext="", col_nat="", actualizar=True):
        fila = ft.Row(
            [
                ft.TextField(label="Col externa", value=col_ext, expand=True),
                ft.Text("→", size=16, weight=ft.FontWeight.BOLD),
                ft.TextField(label="Col nativa", value=col_nat, expand=True),
                ft.IconButton(ft.icons.Icons.DELETE, icon_color=SYNC, tooltip="Eliminar",
                              on_click=lambda _: _remover_fila(fila)),
            ],
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        )
        mapeo_rows.controls.append(fila)
        if actualizar:
            page.update()

    def _remover_fila(fila):
        try:
            mapeo_rows.controls.remove(fila)
        except ValueError:
            pass
        page.update()

    # Si hay archivo inicial, preguntar dónde colocarlo (una vez definidos los dropdowns)
    if archivo_inicial and archivo_inicial.get("ruta"):
        _mostrar_dialogo_origen_externo(archivo_inicial)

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

        if not hoja_nat or not hoja_ext:
            estado.mostrar_mensaje("Seleccione las hojas de origen (nativa) y fuente (externa).", "advertencia")
            return
        if not col_llave_nat or not col_llave_ext:
            estado.mostrar_mensaje("Seleccione las columnas clave (nativa y externa).", "advertencia")
            return

        # sync_logic espera {columna_destino_nativa: columna_origen_externa}
        mapeo = {}
        for ctrl in mapeo_rows.controls:
            if not isinstance(ctrl, ft.Row):
                continue
            campos = [c for c in ctrl.controls if isinstance(c, (ft.TextField, ft.Dropdown))]
            if len(campos) >= 2:
                col_ext_val = (campos[0].value or "").strip()
                col_nat_val = (campos[1].value or "").strip()
                if col_ext_val and col_nat_val:
                    mapeo[col_nat_val] = col_ext_val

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
                    progreso.visible = False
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
                                ], spacing=8, tight=True),
                                ft.Row([
                                    ft.FilledButton(
                                        "Seleccionar archivo externo",
                                        icon=ft.icons.Icons.CLOUD_DOWNLOAD,
                                        on_click=lambda e: page.run_task(_pick_externa, e),
                                        visible="sync_externa" not in loading_pickers,
                                    ),
                                    loading_externa,
                                ], spacing=8, tight=True),
                            ],
                            spacing=12,
                            run_spacing=8,
                            wrap=True,
                        ),
                        ft.Container(height=8),
                        ft.ResponsiveRow(
                            [
                                ft.Container(
                                    content=ft.Column([ft.Text("ORIGEN (Nativa)", size=12, weight=ft.FontWeight.BOLD, color=SYNC), txt_archivo_nativa], spacing=4),
                                    col={"xs": 12, "sm": 6},
                                    padding=12,
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    border_radius=8,
                                    border=ft.Border.all(1, ft.Colors.GREY_700),
                                ),
                                ft.Container(
                                    content=ft.Column([ft.Text("FUENTE (Externa)", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY), txt_archivo_externa], spacing=4),
                                    col={"xs": 12, "sm": 6},
                                    padding=12,
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                                    border_radius=8,
                                    border=ft.Border.all(1, ft.Colors.GREY_700),
                                ),
                            ],
                            spacing=12,
                            run_spacing=12,
                        ),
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
                        ft.ResponsiveRow(
                            [
                                ft.Container(content=hoja_nativa_dropdown, col={"xs": 12, "sm": 6}),
                                ft.Container(content=hoja_externa_dropdown, col={"xs": 12, "sm": 6}),
                                ft.Container(content=col_llave_nativa_dropdown, col={"xs": 12, "sm": 6}),
                                ft.Container(content=col_llave_externa_dropdown, col={"xs": 12, "sm": 6}),
                            ],
                            spacing=12,
                            run_spacing=10,
                        ),
                        ft.Container(height=8),
                        ft.Text("Mapeo de columnas (externa → nativa)", size=13, weight=ft.FontWeight.W_500, color=ft.Colors.ON_SURFACE),
                        mapeo_rows,
                        ft.Row([
                            ft.FilledButton("+ Agregar mapeo", icon=ft.icons.Icons.ADD, on_click=lambda _: agregar_fila_mapeo()),
                            ft.FilledButton("Limpiar mapeo", icon=ft.icons.Icons.CLEAR, on_click=lambda _: limpiar_mapeo()),
                        ], spacing=8, run_spacing=8, wrap=True),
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
