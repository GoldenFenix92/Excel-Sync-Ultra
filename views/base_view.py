"""Componente base para vistas Flet — ExcelSync Ultra v3.0.

Encapsula patrones comunes entre los 5 módulos: FilePicker como Service,
ProgressBar con color de módulo, FilledButton con contraste WCAG AA,
SnackBar feedback via EstadoUI, y utilidades de color/tema.
"""

import flet as ft

from ui_theme_flet import (
    EstadoUI,
    obtener_color_modulo,
    obtener_color_texto_boton,
)


class BaseView:
    """Clase base para vistas de módulos Flet.

    Proporciona:
    - FilePicker(s) registrados como Service (sin page.overlay.append)
    - ProgressBar tematizado por módulo
    - Botones de acción con color de módulo y texto con contraste AA
    - Métodos de feedback (SnackBar) via EstadoUI
    - Encabezado estándar con barra de acento del módulo
    - Contenedor estilo "tarjeta" consistente
    """

    def __init__(
        self,
        page: ft.Page,
        estado: EstadoUI,
        modulo: str,
        titulo: str,
        subtitulo: str,
        on_archivo_seleccionado=None,
    ):
        """
        Args:
            page: página de Flet.
            estado: instancia de EstadoUI para snack_bar y mensajes.
            modulo: nombre del módulo ("sync", "unlock", "clean", "repair", "audit").
            titulo: título principal del módulo.
            subtitulo: descripción breve del módulo.
            on_archivo_seleccionado: callback opcional (ruta, tipo) al seleccionar archivo.
        """
        self.page = page
        self.estado = estado
        self.modulo = modulo.lower()
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.on_archivo_seleccionado = on_archivo_seleccionado

        # Color del módulo y color de texto para botones (contraste WCAG AA)
        self.color_modulo = obtener_color_modulo(self.modulo)
        self.color_texto_boton = obtener_color_texto_boton(self.modulo)

        # ------------------------------------------------------------------
        # FilePicker(s) como Service — NO se añade a page.overlay
        # ------------------------------------------------------------------
        self._file_pickers: dict[str, ft.FilePicker] = {}
        self._txt_archivos: dict[str, ft.Text] = {}

        # ------------------------------------------------------------------
        # Progreso y estado (creados por defecto, pueden sobrescribirse)
        # ------------------------------------------------------------------
        self.progreso = self.crear_progress_bar()
        self.txt_estado = ft.Text("Listo", size=13, color=ft.Colors.ON_SURFACE_VARIANT)

    # ----------------------------------------------------------------------
    # FilePicker management
    # ----------------------------------------------------------------------
    def crear_file_picker(self, nombre: str = "default") -> ft.FilePicker:
        """Crea y registra un FilePicker como Service.

        Args:
            nombre: identificador único para este FilePicker (ej. "nativa", "externa").

        Returns:
            Instancia de ft.FilePicker ya registrada.
        """
        if nombre in self._file_pickers:
            return self._file_pickers[nombre]

        picker = ft.FilePicker()
        self._file_pickers[nombre] = picker
        return picker

    def get_file_picker(self, nombre: str = "default") -> ft.FilePicker:
        """Obtiene un FilePicker existente o lo crea si no existe."""
        if nombre not in self._file_pickers:
            return self.crear_file_picker(nombre)
        return self._file_pickers[nombre]

    def configurar_file_picker(
        self,
        nombre: str,
        on_result_callback=None,
        texto_archivo: ft.Text = None,
        tipo_archivo: str = "target",
    ) -> tuple[ft.FilePicker, ft.Text]:
        """Configura un FilePicker con callback estándar y texto de ruta.

        Args:
            nombre: identificador del FilePicker.
            on_result_callback: callback personalizado (recibe e: FilePickerResultEvent).
                                Si es None, usa el callback por defecto.
            texto_archivo: control Text existente para mostrar la ruta.
                           Si es None, se crea uno nuevo.
            tipo_archivo: tipo que se pasa a on_archivo_seleccionado ("nativa", "externa", "target", etc.)

        Returns:
            Tupla (file_picker, txt_archivo).
        """
        picker = self.crear_file_picker(nombre)

        if texto_archivo is None:
            texto_archivo = ft.Text(
                "Ningún archivo seleccionado",
                size=12,
                color=ft.Colors.ON_SURFACE_VARIANT,
            )
        self._txt_archivos[nombre] = texto_archivo

        def _on_result(e: ft.FilePickerResultEvent):
            if e.files:
                ruta = e.files[0].path
                texto_archivo.value = ruta
                self.page.update()
                if self.on_archivo_seleccionado:
                    try:
                        self.on_archivo_seleccionado(ruta, tipo_archivo)
                    except Exception as ex:
                        self.estado.mostrar_mensaje(f"Error callback {nombre}: {ex}", "error")
            if on_result_callback:
                on_result_callback(e)

        picker.on_result = _on_result
        return picker, texto_archivo

    def get_txt_archivo(self, nombre: str = "default") -> ft.Text:
        """Obtiene el control Text asociado a un FilePicker."""
        return self._txt_archivos.get(nombre)

    # ----------------------------------------------------------------------
    # UI Components factory methods
    # ----------------------------------------------------------------------
    def crear_progress_bar(self, visible: bool = False, value: float = 0) -> ft.ProgressBar:
        """Crea un ProgressBar con el color del módulo."""
        return ft.ProgressBar(
            visible=visible,
            value=value,
            color=self.color_modulo,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        )

    def crear_boton_accion(
        self,
        texto: str,
        icon: str,
        on_click,
        **kwargs,
    ) -> ft.FilledButton:
        """Crea un FilledButton con color de módulo y texto con contraste WCAG AA.

        Args:
            texto: etiqueta del botón.
            icon: nombre del icono (ej. ft.icons.Icons.SYNC).
            on_click: handler del click.
            **kwargs: argumentos adicionales para FilledButton.

        Returns:
            ft.FilledButton tematizado.
        """
        return ft.FilledButton(
            texto,
            icon=icon,
            bgcolor=self.color_modulo,
            color=self.color_texto_boton,
            on_click=on_click,
            **kwargs,
        )

    def crear_boton_secundario(
        self,
        texto: str,
        icon: str,
        on_click,
        **kwargs,
    ) -> ft.FilledButton:
        """Crea un botón secundario (usando el tema por defecto de Flet)."""
        return ft.FilledButton(
            texto,
            icon=icon,
            on_click=on_click,
            **kwargs,
        )

    def crear_encabezado(self) -> ft.Container:
        """Crea el encabezado estándar con barra de acento del módulo."""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        width=4,
                        height=32,
                        bgcolor=self.color_modulo,
                        border_radius=2,
                    ),
                    ft.Column(
                        [
                            ft.Text(
                                self.titulo,
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.ON_SURFACE,
                            ),
                            ft.Text(
                                self.subtitulo,
                                size=13,
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            ),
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

    def crear_tarjeta(self, contenido: ft.Control) -> ft.Container:
        """Crea un contenedor estilo tarjeta consistente."""
        return ft.Container(
            content=contenido,
            border_radius=12,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            padding=16,
            border=ft.Border.all(1, ft.Colors.GREY_700),
        )

    def crear_selector_archivo(
        self,
        etiqueta_boton: str,
        icono_boton: str,
        file_picker_nombre: str = "default",
        txt_archivo: ft.Text = None,
    ) -> ft.Column:
        """Crea la UI estándar de selección de archivo (botón + texto ruta)."""
        picker = self.get_file_picker(file_picker_nombre)

        controles = [
            ft.FilledButton(
                etiqueta_boton,
                icon=icono_boton,
                on_click=lambda _: picker.pick_files(allow_multiple=False),
            ),
        ]

        if txt_archivo is not None:
            controles.append(ft.Container(height=8))
            controles.append(txt_archivo)

        return ft.Column(controles, spacing=4)

    # ----------------------------------------------------------------------
    # Feedback / Estado
    # ----------------------------------------------------------------------
    def mostrar_exito(self, mensaje: str, duracion: int = 4000) -> None:
        """Muestra mensaje de éxito (SnackBar verde)."""
        self.estado.mostrar_mensaje(mensaje, "exito", duracion)

    def mostrar_error(self, mensaje: str, duracion: int = 4000) -> None:
        """Muestra mensaje de error (SnackBar rojo)."""
        self.estado.mostrar_mensaje(mensaje, "error", duracion)

    def mostrar_advertencia(self, mensaje: str, duracion: int = 4000) -> None:
        """Muestra mensaje de advertencia (SnackBar naranja)."""
        self.estado.mostrar_mensaje(mensaje, "advertencia", duracion)

    def mostrar_info(self, mensaje: str, duracion: int = 4000) -> None:
        """Muestra mensaje informativo (SnackBar azul)."""
        self.estado.mostrar_mensaje(mensaje, "info", duracion)

    # ----------------------------------------------------------------------
    # Delegaciones de Alertas UI (SnackBar / AlertDialog / Banner) via EstadoUI
    # ----------------------------------------------------------------------
    def mostrar_dialogo_info(
        self,
        titulo: str,
        mensaje: str,
        texto_boton: str = "Aceptar",
    ) -> None:
        """Muestra un AlertDialog informativo via EstadoUI."""
        self.estado.mostrar_dialogo_info(titulo, mensaje, texto_boton)

    def mostrar_dialogo_confirmacion(
        self,
        titulo: str,
        mensaje: str,
        al_confirmar=None,
        texto_confirmar: str = "Aceptar",
        texto_cancelar: str = "Cancelar",
    ) -> None:
        """Muestra un AlertDialog de confirmacion via EstadoUI."""
        self.estado.mostrar_dialogo_confirmacion(
            titulo, mensaje, al_confirmar, texto_confirmar, texto_cancelar
        )

    def mostrar_banner(
        self,
        mensaje: str,
        accion_principal=None,
        texto_principal: str = "Entendido",
        texto_secundario=None,
        funcion_secundaria=None,
        bgcolor=ft.Colors.AMBER_100,
    ):
        """Muestra un Banner persistente via EstadoUI."""
        return self.estado.mostrar_banner(
            mensaje,
            accion_principal=accion_principal,
            texto_principal=texto_principal,
            texto_secundario=texto_secundario,
            funcion_secundaria=funcion_secundaria,
            bgcolor=bgcolor,
        )

    def ocultar_banner(self) -> None:
        """Oculta el banner activo via EstadoUI."""
        self.estado.ocultar_banner()

    # ----------------------------------------------------------------------
    # Helpers de ejecución en hilo
    # ----------------------------------------------------------------------
    def ejecutar_en_hilo(self, func, *args, **kwargs):
        """Ejecuta una función en hilo separado usando page.run_thread."""
        self.page.run_thread(lambda: func(*args, **kwargs))

    def iniciar_progreso(self, mensaje: str = "Procesando..."):
        """Inicia la barra de progreso y actualiza estado."""
        self.progreso.visible = True
        self.progreso.value = 0
        self.txt_estado.value = mensaje
        self.page.update()

    def finalizar_progreso(self, exito: bool, mensaje_exito: str = None, mensaje_error: str = None):
        """Finaliza la barra de progreso y muestra feedback."""
        self.progreso.value = 1
        if exito:
            self.txt_estado.value = "Completado"
            if mensaje_exito:
                self.mostrar_exito(mensaje_exito)
        else:
            self.txt_estado.value = "Error"
            if mensaje_error:
                self.mostrar_error(mensaje_error)
        self.page.update()

    def error_progreso(self, excepcion: Exception, mensaje: str = "Excepción"):
        """Maneja error en progreso: oculta barra y muestra error."""
        self.progreso.visible = False
        self.txt_estado.value = f"{mensaje}: {excepcion}"
        self.mostrar_error(f"{mensaje}: {excepcion}")
        self.page.update()

    # ----------------------------------------------------------------------
    # Construcción de vista (método template)
    # ----------------------------------------------------------------------
    def construir_vista(self) -> ft.Control:
        """Método template que las subclases deben implementar.

        Returns:
            ft.Control (típicamente ft.Column) con la vista completa.
        """
        raise NotImplementedError("Subclases deben implementar construir_vista()")