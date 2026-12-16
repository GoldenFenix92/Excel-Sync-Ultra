"""Entrypoint Flet ExcelSync Ultra Suite v3.0.

Flujo:
1. Pantalla inicial: selector de archivo Ãºnico.
2. Al seleccionar archivo â†’ diÃ¡logo para elegir mÃ³dulo (5 opciones).
3. Al elegir mÃ³dulo â†’ navega a la vista del mÃ³dulo con archivo pre-cargado.
4. Sync: pregunta "Â¿Origen o Externo?" â†’ coloca en slot correspondiente â†’ espera el otro archivo.

Los FilePicker son servicios creados UNA SOLA VEZ y registrados
automaticamente por Flet 1.1.4 (Service.__post_init__ -> page._services).
Nunca se aÃ±aden a page.overlay: eso causa "Unknown control: FilePicker".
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

# Nombres de modulo
NOMBRES_MODULOS = {
    "sync": "SincronizaciÃ³n",
    "unlock": "Liberar protecciones",
    "clean": "Limpieza extrema",
    "repair": "RecuperaciÃ³n y reparaciÃ³n",
    "audit": "AuditorÃ­a de fÃ³rmulas",
}

# Descripciones cortas para el diÃ¡logo de selecciÃ³n
DESCRIPCIONES_MODULOS = {
    "sync": "Actualiza datos de hoja externa â†’ hoja nativa (requiere 2 archivos)",
    "unlock": "Elimina protecciones de hoja y libro (.xlsx)",
    "clean": "Optimiza peso y elimina rangos fantasma (.xlsx)",
    "repair": "Rescata datos de corruptos o convierte a XLSX moderno",
    "audit": "Detecta errores de fÃ³rmulas y vÃ­nculos rotos",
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
    page.window_centered = True
    # TamaÃ±o reducido: ~mitad del original (850x750 -> 480x600)
    page.window_width = 480
    page.window_height = 600
    page.window_icon = "logo.ico"
    page.window_resizable = True
    page.window_min_width = 420
    page.window_min_height = 500

    estado = EstadoUI(page)
    modo_oscuro = bool(estado.leer_preferencia("tema_oscuro", True))
    page.theme_mode = ft.ThemeMode.DARK if modo_oscuro else ft.ThemeMode.LIGHT

    # Constantes de color segÃºn modo
    COLOR_TEXTO_VAR = "#8b949e" if modo_oscuro else "#6e7681"

    # ------------------------------------------------------------------
    # FilePickers de los mÃ³dulos (servicios, se auto-registran al instanciarse)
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
    # (NO se aÃ±ade a page.overlay)
    file_picker_inicial = ft.FilePicker()

    # Estado compartido
    archivo_inicial: dict = {}  # {"ruta": str, "nombre": str}
    modulo_seleccionado: dict = {}  # {"modulo": str}
    loading_pickers: set[str] = set()

    # Handlers de FilePickers de mÃ³dulos (centralizados)
    def _crear_handler_modulo(clave: str):
        def handler(e: ft.FilePickerResultEvent):
            try:
                if e.files and e.files[0].path:
                    ruta = e.files[0].path
                    modulo = modulo_seleccionado.get("modulo")
                    if modulo:
                        _guardar_ruta_modulo(modulo, clave, ruta)
                    _refrescar_vista_modulo()
                loading_pickers.discard(clave)
                _refrescar_vista_modulo()
            except Exception as exc:
                import traceback
                traceback.print_exc()
                print(f"[ERROR handler modulo/{clave}] {exc}")
                loading_pickers.discard(clave)
                _refrescar_vista_modulo()
        return handler

    for clave, picker in file_pickers_modulos.items():
        picker.on_result = _crear_handler_modulo(clave)

    # Handler inicial
    def _on_archivo_inicial_seleccionado(e: ft.FilePickerResultEvent):
        try:
            if e.files and e.files[0].path:
                archivo_inicial["ruta"] = e.files[0].path
                archivo_inicial["nombre"] = e.files[0].name
                print("[DEBUG] Archivo seleccionado: " + archivo_inicial["nombre"])
                _mostrar_dialogo_modulos()
            else:
                print("[DEBUG] No se selecciono archivo (cancelado)")
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print("[ERROR _on_archivo_inicial_seleccionado] " + str(ex))
        page.update()

    file_picker_inicial.on_result = _on_archivo_inicial_seleccionado

    def _guardar_ruta_modulo(modulo: str, clave: str, ruta: str):
        # Las vistas leen directo del archivo_inicial o estado
        pass

    def _refrescar_vista_modulo():
        modulo = modulo_seleccionado.get("modulo")
        if modulo and modulo in VISTAS:
            creadora = VISTAS[modulo]
            contenedor_modulo.content = creadora(
                page, estado, None,
                file_pickers=file_pickers_modulos,
                archivo_inicial=archivo_inicial if modulo == "sync" else None,
                loading_pickers=loading_pickers,
            )
            page.update()

    def _mostrar_dialogo_modulos():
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
                            ft.Text(nombre, weight=ft.FontWeight.BOLD, size=16, color=ft.Colors.ON_SURFACE),
                            ft.Text(DESCRIPCIONES_MODULOS[key], size=12, color=COLOR_TEXTO_VAR),
                        ], spacing=2, tight=True),
                    ], spacing=16),
                    padding=16,
                    border_radius=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border=ft.Border.all(1, ft.Colors.GREY_700),
                    on_click=lambda e, m=key: _on_modulo_click(m),
                    ink=True,
                    animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
                )
            )

        dlg_modulos = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Icon(ft.icons.Icons.FILE_OPEN, color=ft.Colors.PRIMARY, size=28),
                ft.Text("Archivo seleccionado:", size=18, weight=ft.FontWeight.BOLD),
            ], spacing=12),
            content=ft.Container(
                content=ft.Column([
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.icons.Icons.INSERT_DRIVE_FILE, color=ft.Colors.PRIMARY),
                            ft.Text(archivo_inicial.get("nombre", ""), size=14, expand=True),
                        ], spacing=12),
                        padding=12,
                        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                        border_radius=8,
                        border=ft.Border.all(1, ft.Colors.GREY_700),
                    ),
                    ft.Text("Â¿QuÃ© deseas hacer con este archivo?", size=16, weight=ft.FontWeight.W_500),
                    ft.Column(botones, spacing=10, scroll=ft.ScrollMode.AUTO),
                ], spacing=16, tight=True),
                width=420,
                height=480,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: _cerrar_dialogo_modulos(dlg_modulos)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        # Use traditional dialog API for compatibility
        page.dialog = dlg_modulos
        dlg_modulos.open = True
        page.update()

    def _cerrar_dialogo_modulos(dlg):
        dlg.open = False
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
        txt_titulo.value = f"{NOMBRES_MODULOS[modulo]} â€” {archivo_inicial.get('nombre', '')}"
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
        # Actualizar el color del texto bajo el icono segÃºn modo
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

    txt_titulo = ft.Text(TITULO_APP, size=20, weight=ft.FontWeight.BOLD, color=COLOR_TEXTO_OSCURO if modo_oscuro else COLOR_TEXTO_CLARO)

    header = ft.Container(
        content=ft.Row([
            btn_volver,
            txt_titulo,
            ft.Container(expand=True),
            btn_tema,
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
        padding=ft.Padding.symmetric(horizontal=16, vertical=8),
        bgcolor=COLOR_HEADER_OSCURO if modo_oscuro else COLOR_HEADER_CLARO,
        height=50,
    )

    def _toggle_tema(e):
        nonlocal modo_oscuro
        modo_oscuro = not modo_oscuro
        estado.guardar_preferencia("tema_oscuro", modo_oscuro)
        btn_tema.icon = ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE
        _aplicar_tema()
        estado.mostrar_mensaje("Tema oscuro" if modo_oscuro else "Tema claro", tipo="info")

    # --- Vista Inicial (selector de archivo) ---
    # Handler async para file_picker_inicial (pick_files es async en Flet 1.1.4)
    async def _pick_inicial(e):
        await file_picker_inicial.pick_files(
            allow_multiple=False,
            allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "xls", "csv"],
            dialog_title="Seleccionar archivo Excel",
        )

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
    txt_subtitulo = ft.Text("Selecciona un archivo para comenzar", size=14, color=COLOR_TEXTO_VAR)
    txt_formatos = ft.Text("Formatos: .xlsx, .xlsm, .xltx, .xltm, .xls, .csv", size=11, color=COLOR_TEXTO_VAR)
    txt_titulo_app = ft.Text("ExcelSync Ultra Suite", size=26, weight=ft.FontWeight.BOLD, color=COLOR_TEXTO_VAR)
    _todos_textos_inicial = [txt_subtitulo, txt_formatos, txt_titulo_app]

    contenedor_inicial = ft.Container(
        content=ft.Column([
            ft.Container(expand=True),
            ft.Icon(ft.icons.Icons.TABLE_CHART, size=64, color=ft.Colors.PRIMARY),
            ft.Container(height=16),
            txt_titulo_app,
            txt_subtitulo,
            ft.Container(height=24),
            btn_seleccionar,
            ft.Container(height=12),
            txt_formatos,
            ft.Container(expand=True),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0),
        expand=True,
        padding=20,
    )

    # --- Contenedor del mÃ³dulo activo ---
    contenedor_modulo = ft.Container(
        content=ft.Text(""),
        expand=True,
        visible=False,
        padding=16,
    )

    # --- Layout principal ---
    columna_principal = ft.Column([
        header,
        ft.Container(content=contenedor_inicial, expand=True),
        ft.Container(content=contenedor_modulo, expand=True),
    ], expand=True, spacing=0)

    page.add(columna_principal)

    # Inicializar tema
    _aplicar_tema()


if __name__ == "__main__":
    ft.run(main, assets_dir=None)
