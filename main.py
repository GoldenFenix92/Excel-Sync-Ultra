"""Entrypoint Flet ExcelSync Ultra Suite v3.0.

Flujo:
1. Pantalla inicial: selector de archivo único.
2. Al seleccionar archivo → diálogo para elegir módulo (5 opciones).
3. Al elegir módulo → navega a la vista del módulo con archivo pre-cargado.
4. Sync: pregunta "¿Origen o Externo?" → coloca en slot correspondiente → espera el otro archivo.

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

# Nombres de módulo
NOMBRES_MODULOS = {
    "sync": "Sincronización",
    "unlock": "Liberar protecciones",
    "clean": "Limpieza extrema",
    "repair": "Recuperación y reparación",
    "audit": "Auditoría de fórmulas",
}

# Descripciones cortas para el diálogo de selección
DESCRIPCIONES_MODULOS = {
    "sync": "Actualiza datos de hoja externa → hoja nativa (requiere 2 archivos)",
    "unlock": "Elimina protecciones de hoja y libro (.xlsx)",
    "clean": "Optimiza peso y elimina rangos fantasma (.xlsx)",
    "repair": "Rescata datos de corruptos o convierte a XLSX moderno",
    "audit": "Detecta errores de fórmulas y vínculos rotos",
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
    if getattr(page, "window", None) is not None:
        page.window.width = 680
        page.window.height = 700
        page.window.min_width = 380
        page.window.min_height = 480
        page.window.resizable = True
        page.window.icon = "logo.ico"

    async def _centrar_ventana():
        if getattr(page, "window", None) is not None:
            await page.window.center()

    estado = EstadoUI(page)
    modo_oscuro = bool(estado.leer_preferencia("tema_oscuro", True))
    page.theme_mode = ft.ThemeMode.DARK if modo_oscuro else ft.ThemeMode.LIGHT

    # Constantes de color según modo
    COLOR_TEXTO_VAR = "#8b949e" if modo_oscuro else "#6e7681"

    # ------------------------------------------------------------------
    # FilePickers de los módulos (servicios, se auto-registran al instanciarse)
    # IMPORTANTE: Crear ANTES de cualquier uso
    # ------------------------------------------------------------------
    file_pickers_modulos = {
        "sync_nativa": ft.FilePicker(),
        "sync_externa": ft.FilePicker(),
        "unlock": ft.FilePicker(),
        "clean": ft.FilePicker(),
        "repair": ft.FilePicker(),
        "audit": ft.FilePicker(),
    }

    # FilePicker inicial: es un Service, se auto-registra al instanciarse
    # (NO se añade a page.overlay)
    file_picker_inicial = ft.FilePicker()

    # Estado compartido
    archivo_inicial: dict = {}  # {"ruta": str, "nombre": str}
    modulo_seleccionado: dict = {}  # {"modulo": str}
    loading_pickers: set[str] = set()
    dialogo_modulos_activo: dict = {"dlg": None, "contenedor": None}

    def _dimensiones_dialogo_modulos() -> tuple[float, float]:
        ancho_v = float(getattr(page, "width", None) or 680)
        alto_v = float(getattr(page, "height", None) or 700)
        ancho_dlg = min(660.0, max(280.0, round(ancho_v * 0.80)))
        alto_dlg = min(560.0, max(260.0, alto_v - 220.0))
        return ancho_dlg, alto_dlg

    def _procesar_archivo_inicial(ruta: str, nombre: str):
        archivo_inicial["ruta"] = ruta
        archivo_inicial["nombre"] = nombre
        _mostrar_dialogo_modulos()

    # Handler de respaldo si se dispara on_result
    def _on_archivo_inicial_seleccionado(e: ft.FilePickerResultEvent):
        try:
            if e.files and e.files[0].path:
                _procesar_archivo_inicial(e.files[0].path, e.files[0].name)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print("[ERROR _on_archivo_inicial_seleccionado] " + str(ex))

    file_picker_inicial.on_result = _on_archivo_inicial_seleccionado

    def _refrescar_vista_modulo():
        modulo = modulo_seleccionado.get("modulo")
        if modulo and modulo in VISTAS:
            creadora = VISTAS[modulo]
            contenedor_modulo.content = creadora(
                page, estado, None,
                file_pickers=file_pickers_modulos,
                archivo_inicial=dict(archivo_inicial) if archivo_inicial.get("ruta") else None,
                loading_pickers=loading_pickers,
            )
            page.update()

    def _mostrar_dialogo_modulos():
        color_secundario = "#8b949e" if modo_oscuro else "#6e7681"

        def _on_modulo_click(modulo: str):
            dlg_modulos.open = False
            page.update()
            _navegar_a_modulo(modulo)

        botones = []
        for key, nombre in NOMBRES_MODULOS.items():
            color = COLORES_POR_MODULO.get(key, "#3498db")
            botones.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ICONOS[key], color=color, size=24),
                        ft.Column([
                            ft.Text(nombre, weight=ft.FontWeight.BOLD, size=15, color=ft.Colors.ON_SURFACE),
                            ft.Text(DESCRIPCIONES_MODULOS[key], size=12, color=color_secundario),
                        ], spacing=2, tight=True, expand=True),
                    ], spacing=14),
                    padding=14,
                    border_radius=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border=ft.Border.all(1, ft.Colors.GREY_700),
                    on_click=lambda e, m=key: _on_modulo_click(m),
                    ink=True,
                    animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
                )
            )

        ancho_dlg, alto_dlg = _dimensiones_dialogo_modulos()
        contenedor_dlg = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.icons.Icons.INSERT_DRIVE_FILE, color=ft.Colors.PRIMARY),
                        ft.Text(
                            archivo_inicial.get("nombre", ""),
                            size=14,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ], spacing=12),
                    padding=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=8,
                    border=ft.Border.all(1, ft.Colors.GREY_700),
                ),
                ft.Text("¿Qué deseas hacer con este archivo?", size=15, weight=ft.FontWeight.W_500),
                ft.Column(botones, spacing=10, scroll=ft.ScrollMode.AUTO, expand=True),
            ], spacing=12),
            width=ancho_dlg,
            height=alto_dlg,
        )

        dlg_modulos = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Icon(ft.icons.Icons.FILE_OPEN, color=ft.Colors.PRIMARY, size=26),
                ft.Text("Archivo seleccionado", size=18, weight=ft.FontWeight.BOLD, expand=True),
            ], spacing=10),
            content=contenedor_dlg,
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: _cerrar_dialogo_modulos(dlg_modulos)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        dialogo_modulos_activo["dlg"] = dlg_modulos
        dialogo_modulos_activo["contenedor"] = contenedor_dlg
        # En Flet 1.1.4 el API oficial de dialogos es page.show_dialog()
        page.show_dialog(dlg_modulos)

    def _cerrar_dialogo_modulos(dlg):
        dlg.open = False
        dialogo_modulos_activo["dlg"] = None
        dialogo_modulos_activo["contenedor"] = None
        page.update()

    def _navegar_a_modulo(modulo: str):
        modulo_seleccionado["modulo"] = modulo
        contenedor_inicial.visible = False
        contenedor_modulo.visible = True
        _refrescar_vista_modulo()
        _actualizar_header_modulo(modulo)

    def _volver_a_inicio():
        modulo_seleccionado.clear()
        archivo_inicial.clear()
        contenedor_modulo.visible = False
        contenedor_inicial.visible = True
        _actualizar_header_inicio()

    def _actualizar_header_inicio():
        txt_titulo.value = TITULO_APP
        btn_volver.visible = False
        btn_tema.visible = True
        page.update()

    def _actualizar_header_modulo(modulo: str):
        txt_titulo.value = f"{NOMBRES_MODULOS[modulo]} — {archivo_inicial.get('nombre', '')}"
        btn_volver.visible = True
        btn_tema.visible = True
        page.update()

    # --- Colores tema ---
    COLOR_FONDO_OSCURO = "#2a2a2a"
    COLOR_FONDO_CLARO = "#f0f0f0"
    COLOR_HEADER_OSCURO = "#333333"
    COLOR_HEADER_CLARO = "#ffffff"
    COLOR_TEXTO_OSCURO = "#eeeeee"
    COLOR_TEXTO_CLARO = "#222222"

    def _aplicar_tema():
        es_oscuro = modo_oscuro
        page.bgcolor = COLOR_FONDO_OSCURO if es_oscuro else COLOR_FONDO_CLARO
        header.bgcolor = COLOR_HEADER_OSCURO if es_oscuro else COLOR_HEADER_CLARO
        txt_titulo.color = COLOR_TEXTO_OSCURO if es_oscuro else COLOR_TEXTO_CLARO
        # Actualizar el color del texto bajo el icono según modo
        for t in _todos_textos_inicial:
            t.color = COLOR_TEXTO_OSCURO if es_oscuro else COLOR_TEXTO_CLARO
        page.update()

    # Guardar referencias a los textos de la pantalla inicial
    _todos_textos_inicial: list = []

    # --- Header ---
    btn_volver = ft.IconButton(
        icon=ft.icons.Icons.ARROW_BACK,
        tooltip="Volver al inicio",
        on_click=lambda _: _volver_a_inicio(),
        visible=False,
    )

    btn_tema = ft.IconButton(
        icon=ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE,
        tooltip="Cambiar tema",
        on_click=lambda e: _toggle_tema(e),
    )

    txt_titulo = ft.Text(
        TITULO_APP,
        size=18,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXTO_OSCURO if modo_oscuro else COLOR_TEXTO_CLARO,
        expand=True,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )

    header = ft.Container(
        content=ft.Row([
            btn_volver,
            txt_titulo,
            btn_tema,
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        bgcolor=COLOR_HEADER_OSCURO if modo_oscuro else COLOR_HEADER_CLARO,
        height=52,
    )

    def _toggle_tema(e):
        nonlocal modo_oscuro
        modo_oscuro = not modo_oscuro
        estado.guardar_preferencia("tema_oscuro", modo_oscuro)
        btn_tema.icon = ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE
        _aplicar_tema()
        estado.mostrar_mensaje("Tema oscuro" if modo_oscuro else "Tema claro", tipo="info")

    # --- Vista Inicial (selector de archivo) ---
    # En Flet 1.1.4, pick_files() es async y retorna list[FilePickerFile] directamente
    async def _pick_inicial(e):
        try:
            files = await file_picker_inicial.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "xls", "csv"],
                dialog_title="Seleccionar archivo Excel",
            )
            if files and files[0].path:
                _procesar_archivo_inicial(files[0].path, files[0].name)
            elif files and files[0].name:
                estado.mostrar_mensaje(
                    "No se pudo obtener la ruta local del archivo seleccionado.",
                    tipo="advertencia",
                )
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print(f"[ERROR _pick_inicial] {ex}")
            estado.mostrar_mensaje(f"Error al seleccionar archivo: {ex}", tipo="error")

    btn_seleccionar = ft.FilledButton(
        "Seleccionar archivo Excel",
        icon=ft.icons.Icons.FOLDER_OPEN,
        style=ft.ButtonStyle(
            padding=ft.Padding.symmetric(horizontal=24, vertical=14),
            text_style=ft.TextStyle(size=15, weight=ft.FontWeight.W_500),
        ),
        on_click=lambda e: page.run_task(_pick_inicial, e),
    )

    # Textos de la pantalla inicial (se actualizan al cambiar tema)
    txt_subtitulo = ft.Text(
        "Selecciona un archivo para comenzar",
        size=14,
        color=COLOR_TEXTO_VAR,
        text_align=ft.TextAlign.CENTER,
    )
    txt_formatos = ft.Text(
        "Formatos: .xlsx, .xlsm, .xltx, .xltm, .xls, .csv",
        size=11,
        color=COLOR_TEXTO_VAR,
        text_align=ft.TextAlign.CENTER,
    )
    txt_titulo_app = ft.Text(
        "ExcelSync Ultra Suite",
        size=26,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXTO_VAR,
        text_align=ft.TextAlign.CENTER,
    )
    _todos_textos_inicial = [txt_subtitulo, txt_formatos, txt_titulo_app]

    contenedor_inicial = ft.Container(
        content=ft.Column([
            ft.Icon(ft.icons.Icons.TABLE_CHART, size=64, color=ft.Colors.PRIMARY),
            ft.Container(height=16),
            txt_titulo_app,
            txt_subtitulo,
            ft.Container(height=24),
            btn_seleccionar,
            ft.Container(height=12),
            txt_formatos,
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=0, scroll=ft.ScrollMode.AUTO, expand=True),
        expand=True,
        padding=20,
    )

    # --- Contenedor del módulo activo ---
    contenedor_modulo = ft.Container(
        content=ft.Text(""),
        expand=True,
        visible=False,
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
    )

    # --- Adaptación al redimensionar la ventana ---
    def _on_page_resize(e):
        dlg_activo = dialogo_modulos_activo.get("dlg")
        cont_dlg = dialogo_modulos_activo.get("contenedor")
        if dlg_activo is not None and dlg_activo.open and cont_dlg is not None:
            ancho_dlg, alto_dlg = _dimensiones_dialogo_modulos()
            cont_dlg.width = ancho_dlg
            cont_dlg.height = alto_dlg

        vista_actual = contenedor_modulo.content
        datos_vista = getattr(vista_actual, "data", None)
        if isinstance(datos_vista, dict) and callable(datos_vista.get("on_resize")):
            datos_vista["on_resize"](e)

        page.update()

    page.on_resize = _on_page_resize

    # --- Layout principal ---
    columna_principal = ft.Column([
        header,
        contenedor_inicial,
        contenedor_modulo,
    ], expand=True, spacing=0)

    page.add(columna_principal)

    # Inicializar tema y centrar ventana
    _aplicar_tema()
    page.run_task(_centrar_ventana)


if __name__ == "__main__":
    ft.run(main, assets_dir=None)
