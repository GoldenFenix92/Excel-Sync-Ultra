"""Entrypoint de Flet — ExcelSync Ultra Suite v3.0 (Fase 1).

Ventana principal con:
- Barra de título y toggle claro/oscuro (persistido en client_storage).
- NavigationRail lateral con 5 destinos (Sync, Unlock, Clean, Repair, Audit)
  usando los colores de la paleta de styles.json.
- Contenedor principal que muestra la vista activa.
- ft.FilePicker para seleccionar archivos de entrada.
- Cada módulo es una vista separada (función que devuelve ft.Control).
- Al iniciar se muestra la vista de Sync por defecto.

Este archivo es NUEVO y no modifica archivos existentes.
"""

import flet as ft

from ui_theme_flet import (
    SYNC,
    UNLOCK,
    CLEAN,
    REPAIR,
    AUDIT,
    MODULOS,
    EstadoUI,
    configurar_tema,
    obtener_color_modulo,
    resource_path,
)

import services.sync_service as sync_service
import services.unlock_service as unlock_service
import services.clean_service as clean_service
import services.repair_service as repair_service
import services.audit_service as audit_service

# Íconos de Flet para cada módulo
ICONOS = {
    "sync": ft.icons.Icons.SYNC,
    "unlock": ft.icons.Icons.LOCK_OPEN,
    "clean": ft.icons.Icons.DELETE,
    "repair": ft.icons.Icons.BUILD,
    "audit": ft.icons.Icons.DOCUMENT_SCANNER,
}

NOMBRES_MODULOS = {
    "sync": "Sync",
    "unlock": "Unlock",
    "clean": "Clean",
    "repair": "Repair",
    "audit": "Audit",
}

TITULO_APP = "ExcelSync Ultra Suite v3.0"


def _seleccionar_archivo(page: ft.Page, on_seleccionado) -> None:
    """Abre un FilePicker para seleccionar un archivo de entrada."""

    def _on_resultado(e: ft.FilePickerResultEvent):
        if e.files:
            on_seleccionado(e.files[0].path)

    file_picker = ft.FilePicker(on_result=_on_resultado)
    page.overlay.append(file_picker)
    page.update()
    file_picker.pick_files(
        allow_multiple=False,
        allowed_extensions=["xlsx", "xls", "csv"],
    )


def _ejecutar_en_fondo(page: ft.Page, trabajo, on_resultado) -> None:
    """Ejecuta `trabajo` en un hilo de fondo y `on_resultado` en la UI."""

    def _correr():
        try:
            resultado = trabajo()
        except Exception as error:  # pragma: no cover - defensa
            resultado = ("error", str(error))
        page.run_thread(lambda: on_resultado(resultado))

    page.run_thread(_correr)


def _campo_texto(etiqueta: str, valor: str = "", ancho: int = 320) -> ft.TextField:
    return ft.TextField(label=etiqueta, value=valor, width=ancho)


# =====================================================================
# VISTA: SYNC
# =====================================================================

def _vista_sync(page: ft.Page, estado: EstadoUI) -> ft.Control:
    txt_nat = _campo_texto("Archivo nativo (.xlsx)")
    txt_ext = _campo_texto("Archivo externo (.xlsx)")
    txt_hoja_nat = _campo_texto("Hoja nativa", ancho=200)
    txt_hoja_ext = _campo_texto("Hoja externa", ancho=200)
    txt_llave_nat = _campo_texto("Columna llave nativa", ancho=200)
    txt_llave_ext = _campo_texto("Columna llave externa", ancho=200)
    txt_mapeo = _campo_texto("Mapeo (destino=origen, ...)", valor="", ancho=420)

    progreso = ft.ProgressBar(value=0, visible=False, width=400)
    btn_abrir = ft.ElevatedButton("Abrir archivo de salida", visible=False)
    ruta_salida_actual = {"ruta": None}

    def sel_nat(e):
        _seleccionar_archivo(page, lambda r: setattr(txt_nat, "value", r) or page.update())

    def sel_ext(e):
        _seleccionar_archivo(page, lambda r: setattr(txt_ext, "value", r) or page.update())

    def ejecutar(e):
        btn_abrir.visible = False
        progreso.visible = True
        progreso.value = 0
        page.update()

        def trabajo():
            mapeo = {}
            if txt_mapeo.value.strip():
                for par in txt_mapeo.value.split(","):
                    par = par.strip()
                    if "=" in par:
                        d, o = par.split("=", 1)
                        mapeo[d.strip()] = o.strip()
            return sync_service.procesar_actualizacion_adaptado(
                page=page,
                ruta_nat=txt_nat.value,
                hoja_nat=txt_hoja_nat.value,
                ruta_ext=txt_ext.value,
                hoja_ext=txt_hoja_ext.value,
                col_llave_nat=txt_llave_nat.value,
                col_llave_ext=txt_llave_ext.value,
                mapeo=mapeo,
                progreso_control=progreso,
            )

        def finalizar(resultado):
            progreso.visible = False
            page.update()
            if isinstance(resultado, tuple) and resultado[0] == "error":
                estado.mostrar_mensaje(resultado[1], tipo="error")
                return
            mensaje = resultado
            if mensaje and not mensaje.startswith("Error"):
                ruta_salida_actual["ruta"] = mensaje
                btn_abrir.visible = True
                estado.mostrar_mensaje("Sincronización completada.", tipo="exito")
            else:
                estado.mostrar_mensaje(mensaje or "Error desconocido.", tipo="error")
            page.update()

        _ejecutar_en_fondo(page, trabajo, finalizar)

    def abrir_salida(e):
        if ruta_salida_actual["ruta"]:
            sync_service.abrir_archivo_final(ruta_salida_actual["ruta"])

    btn_abrir.on_click = abrir_salida

    return ft.Column(
        [
            ft.Text("Sincronización de datos", size=22, weight=ft.FontWeight.BOLD, color=SYNC),
            ft.Divider(),
            ft.Row([ft.ElevatedButton("Seleccionar nativo", icon=ft.icons.Icons.FILE_OPEN, on_click=sel_nat), txt_nat], wrap=True),
            ft.Row([ft.ElevatedButton("Seleccionar externo", icon=ft.icons.Icons.FILE_OPEN, on_click=sel_ext), txt_ext], wrap=True),
            ft.Row([txt_hoja_nat, txt_hoja_ext, txt_llave_nat, txt_llave_ext], wrap=True),
            ft.Row([txt_mapeo], wrap=True),
            ft.Row([progreso], wrap=True),
            ft.Row([ft.ElevatedButton("Procesar actualización", icon=ft.icons.Icons.SYNC, on_click=ejecutar), btn_abrir], wrap=True),
            ft.Text("Nota: genera un archivo de salida nuevo; no modifica los originales.", size=12, color=ft.colors.ON_SURFACE_VARIANT),
        ],
        spacing=12,
    )


# =====================================================================
# VISTA: UNLOCK
# =====================================================================

def _vista_unlock(page: ft.Page, estado: EstadoUI) -> ft.Control:
    txt = _campo_texto("Archivo a liberar (.xlsx)")
    progreso = ft.ProgressBar(value=0, visible=False, width=400)
    btn_abrir = ft.ElevatedButton("Abrir archivo liberado", visible=False)
    ruta_salida_actual = {"ruta": None}

    def sel(e):
        _seleccionar_archivo(page, lambda r: setattr(txt, "value", r) or page.update())

    def ejecutar(e):
        btn_abrir.visible = False
        progreso.visible = True
        progreso.value = 0
        page.update()

        def trabajo():
            return unlock_service.quitar_proteccion_excel(page=page, ruta_original=txt.value)

        def finalizar(resultado):
            progreso.visible = False
            page.update()
            exito, mensaje = resultado
            if exito:
                ruta_salida_actual["ruta"] = mensaje
                btn_abrir.visible = True
                estado.mostrar_mensaje("Protección eliminada.", tipo="exito")
            else:
                estado.mostrar_mensaje(mensaje, tipo="error")
            page.update()

        _ejecutar_en_fondo(page, trabajo, finalizar)

    def abrir_salida(e):
        if ruta_salida_actual["ruta"]:
            sync_service.abrir_archivo_final(ruta_salida_actual["ruta"])

    btn_abrir.on_click = abrir_salida

    return ft.Column(
        [
            ft.Text("Unlock — Quitar protección", size=22, weight=ft.FontWeight.BOLD, color=UNLOCK),
            ft.Divider(),
            ft.Row([ft.ElevatedButton("Seleccionar archivo", icon=ft.icons.Icons.FILE_OPEN, on_click=sel), txt], wrap=True),
            ft.Row([progreso], wrap=True),
            ft.Row([ft.ElevatedButton("Liberar archivo", icon=ft.icons.Icons.LOCK_OPEN, on_click=ejecutar), btn_abrir], wrap=True),
            ft.Text("Genera una copia con sufijo _LIBERADO sin modificar el original.", size=12, color=ft.colors.ON_SURFACE_VARIANT),
        ],
        spacing=12,
    )


# =====================================================================
# VISTA: CLEAN
# =====================================================================

def _vista_clean(page: ft.Page, estado: EstadoUI) -> ft.Control:
    txt = _campo_texto("Archivo a limpiar (.xlsx)")
    progreso = ft.ProgressBar(value=0, visible=False, width=400)
    btn_abrir = ft.ElevatedButton("Abrir archivo limpio", visible=False)
    ruta_salida_actual = {"ruta": None}

    def sel(e):
        _seleccionar_archivo(page, lambda r: setattr(txt, "value", r) or page.update())

    def ejecutar(e):
        btn_abrir.visible = False
        progreso.visible = True
        progreso.value = 0
        page.update()

        def trabajo():
            return clean_service.limpiar_excel_extremo(page=page, ruta_original=txt.value, progreso_control=progreso)

        def finalizar(resultado):
            progreso.visible = False
            page.update()
            exito, mensaje = resultado
            if exito:
                ruta_salida_actual["ruta"] = mensaje
                btn_abrir.visible = True
                estado.mostrar_mensaje("Archivo limpiado.", tipo="exito")
            else:
                estado.mostrar_mensaje(mensaje, tipo="error")
            page.update()

        _ejecutar_en_fondo(page, trabajo, finalizar)

    def abrir_salida(e):
        if ruta_salida_actual["ruta"]:
            sync_service.abrir_archivo_final(ruta_salida_actual["ruta"])

    btn_abrir.on_click = abrir_salida

    return ft.Column(
        [
            ft.Text("Clean — Optimizar archivo", size=22, weight=ft.FontWeight.BOLD, color=CLEAN),
            ft.Divider(),
            ft.Row([ft.ElevatedButton("Seleccionar archivo", icon=ft.icons.Icons.FILE_OPEN, on_click=sel), txt], wrap=True),
            ft.Row([progreso], wrap=True),
            ft.Row([ft.ElevatedButton("Limpiar", icon=ft.icons.Icons.DELETE, on_click=ejecutar), btn_abrir], wrap=True),
            ft.Text("Elimina rangos fantasma y filas/columnas vacías. Genera _LIMPIO.", size=12, color=ft.colors.ON_SURFACE_VARIANT),
        ],
        spacing=12,
    )


# =====================================================================
# VISTA: REPAIR
# =====================================================================

def _vista_repair(page: ft.Page, estado: EstadoUI) -> ft.Control:
    txt = _campo_texto("Archivo a reparar/convertir")
    progreso = ft.ProgressBar(value=0, visible=False, width=400)
    btn_abrir = ft.ElevatedButton("Abrir archivo de salida", visible=False)
    ruta_salida_actual = {"ruta": None}

    def sel(e):
        _seleccionar_archivo(page, lambda r: setattr(txt, "value", r) or page.update())

    def ejecutar_rescatar(e):
        btn_abrir.visible = False
        progreso.visible = True
        progreso.value = 0
        page.update()

        def trabajo():
            return repair_service.recuperar_datos_forense(page=page, ruta_original=txt.value, progreso_control=progreso)

        def finalizar(resultado):
            progreso.visible = False
            page.update()
            exito, mensaje = resultado
            if exito:
                ruta_salida_actual["ruta"] = mensaje
                btn_abrir.visible = True
                estado.mostrar_mensaje("Datos rescatados forense.", tipo="exito")
            else:
                estado.mostrar_mensaje(mensaje, tipo="error")
            page.update()

        _ejecutar_en_fondo(page, trabajo, finalizar)

    def ejecutar_convertir(e):
        btn_abrir.visible = False
        progreso.visible = True
        progreso.value = 0
        page.update()

        def trabajo():
            return repair_service.convertir_a_moderno(page=page, ruta_original=txt.value, progreso_control=progreso)

        def finalizar(resultado):
            progreso.visible = False
            page.update()
            exito, mensaje = resultado
            if exito:
                ruta_salida_actual["ruta"] = mensaje
                btn_abrir.visible = True
                estado.mostrar_mensaje("Convertido a .xlsx.", tipo="exito")
            else:
                estado.mostrar_mensaje(mensaje, tipo="error")
            page.update()

        _ejecutar_en_fondo(page, trabajo, finalizar)

    def abrir_salida(e):
        if ruta_salida_actual["ruta"]:
            sync_service.abrir_archivo_final(ruta_salida_actual["ruta"])

    btn_abrir.on_click = abrir_salida

    return ft.Column(
        [
            ft.Text("Repair — Recuperación forense", size=22, weight=ft.FontWeight.BOLD, color=REPAIR),
            ft.Divider(),
            ft.Row([ft.ElevatedButton("Seleccionar archivo", icon=ft.icons.Icons.FILE_OPEN, on_click=sel), txt], wrap=True),
            ft.Row([progreso], wrap=True),
            ft.Row(
                [
                    ft.ElevatedButton("Rescatar forense", icon=ft.icons.Icons.SEARCH, on_click=ejecutar_rescatar),
                    ft.ElevatedButton("Convertir a moderno", icon=ft.icons.Icons.BUILD, on_click=ejecutar_convertir),
                    btn_abrir,
                ],
                wrap=True,
            ),
            ft.Text("Extrae datos del XML interno o convierte .xls/.csv a .xlsx moderno.", size=12, color=ft.colors.ON_SURFACE_VARIANT),
        ],
        spacing=12,
    )


# =====================================================================
# VISTA: AUDIT
# =====================================================================

def _vista_audit(page: ft.Page, estado: EstadoUI) -> ft.Control:
    txt = _campo_texto("Archivo a auditar (.xlsx)")
    progreso = ft.ProgressBar(value=0, visible=False, width=400)
    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Hoja")),
            ft.DataColumn(ft.Text("Celda")),
            ft.DataColumn(ft.Text("Fórmula/Valor")),
        ],
        rows=[],
        column_spacing=12,
    )
    cont_tabla = ft.Column([tabla], scroll=ft.ScrollMode.AUTO, height=260)

    def sel(e):
        _seleccionar_archivo(page, lambda r: setattr(txt, "value", r) or page.update())

    def ejecutar(e):
        tabla.rows.clear()
        cont_tabla.update()
        progreso.visible = True
        progreso.value = 0
        page.update()

        def trabajo():
            return audit_service.auditar_formulas(page=page, ruta_archivo=txt.value, progreso_control=progreso)

        def finalizar(resultado):
            progreso.visible = False
            page.update()
            exito, errores, vinculos = resultado
            if not exito:
                estado.mostrar_mensaje(errores, tipo="error")
                page.update()
                return
            for err in errores or []:
                tabla.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text("Error")),
                            ft.DataCell(ft.Text(err.get("hoja", ""))),
                            ft.DataCell(ft.Text(err.get("celda", ""))),
                            ft.DataCell(ft.Text(err.get("formula", ""))),
                        ]
                    )
                )
            for vinc in vinculos or []:
                tabla.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text("Vínculo")),
                            ft.DataCell(ft.Text(vinc.get("hoja", ""))),
                            ft.DataCell(ft.Text(vinc.get("celda", ""))),
                            ft.DataCell(ft.Text(str(vinc.get("vinculo", "")))),
                        ]
                    )
                )
            total = len(tabla.rows)
            estado.mostrar_mensaje(f"Auditoría completada: {total} hallazgos.", tipo="exito" if total else "info")
            cont_tabla.update()
            page.update()

        _ejecutar_en_fondo(page, trabajo, finalizar)

    return ft.Column(
        [
            ft.Text("Audit — Auditoría de fórmulas", size=22, weight=ft.FontWeight.BOLD, color=AUDIT),
            ft.Divider(),
            ft.Row([ft.ElevatedButton("Seleccionar archivo", icon=ft.icons.Icons.FILE_OPEN, on_click=sel), txt], wrap=True),
            ft.Row([progreso], wrap=True),
            ft.Row([ft.ElevatedButton("Auditar fórmulas", icon=ft.icons.Icons.AUDIT, on_click=ejecutar)], wrap=True),
            ft.Text("Hallazgos", weight=ft.FontWeight.BOLD),
            cont_tabla,
            ft.Text("Detecta errores de cálculo y vínculos externos.", size=12, color=ft.colors.ON_SURFACE_VARIANT),
        ],
        spacing=12,
    )


VISTAS = {
    "sync": _vista_sync,
    "unlock": _vista_unlock,
    "clean": _vista_clean,
    "repair": _vista_repair,
    "audit": _vista_audit,
}


def main(page: ft.Page) -> None:
    """Función principal de Flet."""
    page.title = TITULO_APP
    page.window_width = 1250
    page.window_height = 850
    page.window_center()
    page.padding = 0
    page.spacing = 0

    # --- Persistencia de tema ------------------------------------------------
    modo_oscuro_guardado = page.client_storage.get("tema_oscuro")
    modo_oscuro = True if modo_oscuro_guardado is None else bool(modo_oscuro_guardado)

    estado = EstadoUI(page)
    configurar_tema(page, modo_oscuro, modulo_activo="sync")

    contenido_actual = {"modulo": "sync"}

    contenedor = ft.Container(
        content=VISTAS["sync"](page, estado),
        expand=True,
        padding=20,
    )

    def cambiar_vista(modulo: str):
        contenido_actual["modulo"] = modulo
        configurar_tema(page, modo_oscuro, modulo_activo=modulo)
        contenedor.content = VISTAS[modulo](page, estado)
        page.update()

    # --- NavigationRail ------------------------------------------------------
    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=160,
        min_extended_width=220,
        group_alignment=-0.9,
        destinations=[
            ft.NavigationRailDestination(
                icon=ICONOS["sync"],
                selected_icon=ICONOS["sync"],
                label=NOMBRES_MODULOS["sync"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["unlock"],
                selected_icon=ICONOS["unlock"],
                label=NOMBRES_MODULOS["unlock"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["clean"],
                selected_icon=ICONOS["clean"],
                label=NOMBRES_MODULOS["clean"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["repair"],
                selected_icon=ICONOS["repair"],
                label=NOMBRES_MODULOS["repair"],
            ),
            ft.NavigationRailDestination(
                icon=ICONOS["audit"],
                selected_icon=ICONOS["audit"],
                label=NOMBRES_MODULOS["audit"],
            ),
        ],
        on_change=lambda e: cambiar_vista(MODULOS[e.control.selected_index]),
        bgcolor=ft.colors.SURFACE_VARIANT,
    )

    # --- Toggle tema ---------------------------------------------------------
    btn_tema = ft.IconButton(
        icon=ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE,
        tooltip="Cambiar tema",
    )

    header = ft.Container(
        content=ft.Row(
            [
                ft.Text(TITULO_APP, size=20, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                btn_tema,
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.symmetric(horizontal=20, vertical=12),
        bgcolor=ft.colors.SURFACE_VARIANT,
        height=56,
    )

    def toggle_tema(e):
        nonlocal modo_oscuro
        modo_oscuro = not modo_oscuro
        page.client_storage.set("tema_oscuro", modo_oscuro)
        btn_tema.icon = ft.icons.Icons.DARK_MODE if modo_oscuro else ft.icons.Icons.LIGHT_MODE
        configurar_tema(page, modo_oscuro, modulo_activo=contenido_actual["modulo"])
        estado.mostrar_mensaje("Tema oscuro" if modo_oscuro else "Tema claro", tipo="info")
        page.update()

    btn_tema.on_click = toggle_tema

    columna_principal = ft.Column(
        [
            header,
            contenedor,
        ],
        expand=True,
    )

    page.add(
        ft.Row(
            [
                rail,
                ft.VerticalDivider(width=1),
                columna_principal,
            ],
            expand=True,
        )
    )


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
