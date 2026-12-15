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


def crear_vista(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Construye y devuelve la vista de sincronización como ft.Control.

    Args:
        page: página de Flet.
        estado: instancia de EstadoUI (para snack_bar y mensajes).
        on_archivo_seleccionado: callback opcional (ruta, tipo) llamado al
            seleccionar un archivo. tipo es "nativa" o "externa".
        file_pickers: dict de FilePicker ya registrados en page.overlay (opcional;
            si se omite, se crean nuevos para retrocompatibilidad con tests).
        rutas_seleccionadas: dict de rutas seleccionadas por módulo (opcional;
            para sincronización: "sync_nativa", "sync_externa").
        loading_pickers: set de claves de pickers que están cargando (opcional).

    Returns:
        ft.Control (ft.Column) con la vista completa de Sync.
    """

    # ------------------------------------------------------------------
    # Controles de selección de archivo
    # ------------------------------------------------------------------
    # FilePicker Service: usarlos de main_flet.py si están disponibles.
    if file_pickers:
        file_picker_nativa = file_pickers["sync_nativa"]
        file_picker_externa = file_pickers["sync_externa"]
    else:
        file_picker_nativa = ft.FilePicker()
        file_picker_externa = ft.FilePicker()

    loading_pickers = loading_pickers or set()

    ruta_nativa_inicial = rutas_seleccionadas.get("sync_nativa") if rutas_seleccionadas else None
    ruta_externa_inicial = rutas_seleccionadas.get("sync_externa") if rutas_seleccionadas else None
    txt_archivo_nativa = ft.Text(ruta_nativa_inicial or "Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE)
    txt_archivo_externa = ft.Text(ruta_externa_inicial or "Ningún archivo seleccionado", size=12, color=ft.Colors.ON_SURFACE)

    # Indicadores de carga
    loading_nativa = ft.ProgressRing(width=20, height=20, stroke_width=2, color=SYNC, visible="sync_nativa" in loading_pickers)
    loading_externa = ft.ProgressRing(width=20, height=20, stroke_width=2, color=SYNC, visible="sync_externa" in loading_pickers)

    # Handlers async para pick_files (Flet 1.1.4: pick_files es async)
    async def _pick_nativa(e):
        loading_pickers.add("sync_nativa")
        loading_nativa.visible = True
        # Refrescar vista para mostrar loading
        refrescar_vista()
        await file_picker_nativa.pick_files(
            allow_multiple=False,
            allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"]
        )

    async def _pick_externa(e):
        loading_pickers.add("sync_externa")
        loading_externa.visible = True
        refrescar_vista()
        await file_picker_externa.pick_files(
            allow_multiple=False,
            allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "csv"]
        )

    def refrescar_vista():
        """Refresca la vista actual (llama a main.py para recrear)."""
        # La vista se refrescará automáticamente desde main.py via on_result
        # Aquí solo actualizamos los controles locales
        page.update()

    hoja_nativa_dropdown = ft.Dropdown(
        label="Hoja (nativa)",
        options=[],
        value=None,
        width=220,
        disabled=True,
    )
    hoja_externa_dropdown = ft.Dropdown(
        label="Hoja (externa)",
        options=[],
        value=None,
        width=220,
        disabled=True,
    )
    col_llave_nativa_dropdown = ft.Dropdown(
        label="Columna clave (nativa)",
        options=[],
        value=None,
        width=220,
        disabled=True,
    )
    col_llave_externa_dropdown = ft.Dropdown(
        label="Columna clave (externa)",
        options=[],
        value=None,
        width=220,
        disabled=True,
    )

    # ------------------------------------------------------------------
    # Mapeo de columnas (columna externa -> columna nativa)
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
        ruta_nativa = txt_archivo_nativa.value
        ruta_externa = txt_archivo_externa.value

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
                # La función retorna str: ruta de salida o mensaje de error.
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
    # Tarjetas (containers con hover)
    # ------------------------------------------------------------------
    def tarjeta(texto_acento, contenido):
        return ft.Container(
            content=contenido,
            border_radius=12,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            padding=16,
            border=ft.Border.all(1, ft.Colors.GREY_700),
            on_hover=lambda e: setattr(
                tarjeta_control, "bgcolor",
                ft.Colors.SURFACE_CONTAINER_HIGHEST if not e.data == "true" else ft.Colors.SURFACE,
            ) if False else None,
        )

    tarjeta_control = ft.Container()

    # ------------------------------------------------------------------
    # Encabezado
    # ------------------------------------------------------------------
    encabezado = ft.Container(
        content=ft.Row(
            [
                ft.Container(width=4, height=32, bgcolor=SYNC, border_radius=2),
                ft.Column(
                    [
                        ft.Text("Sincronización de datos", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        ft.Text("Actualiza datos de una hoja externa hacia una hoja nativa usando columnas clave.",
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
                                        icon=ft.icons.Icons.ATTACH_FILE,
                                        on_click=lambda e: page.run_task(_pick_externa, e),
                                        visible="sync_externa" not in loading_pickers,
                                    ),
                                    loading_externa,
                                ], spacing=8),
                            ],
                            spacing=12,
                        ),
                        ft.Container(height=8),
                        txt_archivo_nativa,
                        txt_archivo_externa,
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
                        ft.Row(
                            [hoja_nativa_dropdown, hoja_externa_dropdown],
                            spacing=12,
                            wrap=True,
                        ),
                        ft.Row(
                            [col_llave_nativa_dropdown, col_llave_externa_dropdown],
                            spacing=12,
                            wrap=True,
                        ),
                        ft.Container(height=8),
                        ft.Text("Mapeo de columnas (externa → nativa)", size=13, weight=ft.FontWeight.W_500, color=ft.Colors.ON_SURFACE),
                        mapeo_rows,
                        ft.Row(
                            [
                                ft.FilledButton("+ Agregar mapeo", icon=ft.icons.Icons.ADD, on_click=lambda _: agregar_fila_mapeo()),
                                ft.FilledButton("Limpiar mapeo", icon=ft.icons.Icons.CLEAR, on_click=lambda _: limpiar_mapeo()),
                            ],
                            spacing=8,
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


def crear_sync_view(page: ft.Page, estado: EstadoUI, on_archivo_seleccionado=None, file_pickers=None, rutas_seleccionadas: dict[str, str] | None = None, loading_pickers: set[str] | None = None) -> ft.Control:
    """Alias público para crear la vista de sincronización."""
    return crear_vista(page, estado, on_archivo_seleccionado, file_pickers=file_pickers, rutas_seleccionadas=rutas_seleccionadas, loading_pickers=loading_pickers)
