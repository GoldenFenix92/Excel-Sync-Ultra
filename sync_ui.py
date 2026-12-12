"""Interfaz del módulo de sincronización."""

import os
import threading
import tkinter as tk

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import sync_logic
import ui_theme


class ScrollableFrame(ttk.Frame):
    """Contenedor desplazable para el mapeo de columnas."""

    def __init__(
        self, master: object, height: int = 240, **kwargs: object
    ) -> None:
        """Crea un contenedor con barra de desplazamiento vertical."""
        super().__init__(master, **kwargs)
        self.canvas = tk.Canvas(self, height=height, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.inner = ttk.Frame(self.canvas)
        self._window = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw"
        )
        self.inner.bind("<Configure>", self._actualizar_region)
        self.canvas.bind("<Configure>", self._ajustar_ancho)

        fondo = ttk.Style().lookup("TFrame", "background")
        if fondo:
            self.canvas.configure(background=fondo)

    def _actualizar_region(self, _event: object = None) -> None:
        """Actualiza la región desplazable del canvas."""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _ajustar_ancho(self, event: object) -> None:
        """Ajusta el contenido al ancho del canvas."""
        self.canvas.itemconfigure(self._window, width=event.width)

    def limpiar(self) -> None:
        """Elimina todos los widgets del contenedor."""
        for widget in self.inner.winfo_children():
            widget.destroy()


class SyncFrame(ttk.Frame):
    """Frame principal para sincronizar datos entre dos libros."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de sincronización."""
        super().__init__(master, **kwargs)
        self.bandeja = ui_theme.BandejaUI(self)
        self.ruta_ext = ""
        self.ruta_nat = ""
        self.h_ext: list[str] = []
        self.h_nat: list[str] = []
        self.mapeo_widgets: list[dict] = []
        self.prog_scan = ttk.DoubleVar(value=0)
        self.prog_run = ttk.DoubleVar(value=0)
        color = ui_theme.PALETA["sync"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.cuerpo = ttk.Frame(self, padding=(36, 24))
        self.cuerpo.grid(row=0, column=0, sticky="nsew")

        ui_theme.crear_encabezado(
            self.cuerpo,
            "01",
            "Sincronización de datos",
            "Cruza dos libros por una llave y actualiza el destino.",
            color,
        ).pack(fill="x", pady=(0, 16))

        # --- 1 · ARCHIVOS ---
        tarjeta_archivos = ui_theme.Tarjeta(
            self.cuerpo,
            "1 · Archivos de trabajo",
            "El origen aporta los datos; el destino se actualiza sin perder "
            "su estructura.",
        )
        tarjeta_archivos.pack(fill="x")

        grid = ttk.Frame(tarjeta_archivos.cuerpo)
        grid.pack(fill="x")
        grid.grid_columnconfigure(1, weight=1)

        self.btn_ext = ttk.Button(
            grid,
            text="Seleccionar origen",
            command=lambda: self.cargar("ext"),
            bootstyle="primary-outline",
            padding=(12, 7),
        )
        self.btn_ext.grid(row=0, column=0, sticky="w")
        self.lbl_ext = ttk.Label(
            grid,
            text="Ningún archivo seleccionado",
            style="Caption.TLabel",
        )
        self.lbl_ext.grid(row=0, column=1, sticky="w", padx=10)

        hoja_ext = ttk.Frame(grid)
        hoja_ext.grid(row=0, column=2, sticky="e")
        ttk.Label(hoja_ext, text="Hoja", style="Caption.TLabel").pack(
            side="left", padx=(0, 6)
        )
        self.combo_ext = ttk.Combobox(
            hoja_ext, width=20, state="readonly"
        )
        self.combo_ext.pack(side="left")

        self.btn_clear_ext = ttk.Button(
            grid,
            text="Quitar",
            command=lambda: self.limpiar_seleccion("ext"),
            bootstyle="danger-link",
            state="disabled",
        )
        self.btn_clear_ext.grid(row=0, column=3, padx=(10, 0), sticky="e")

        ui_theme.separador(grid).grid(
            row=1, column=0, columnspan=4, sticky="ew", pady=8
        )

        self.btn_nat = ttk.Button(
            grid,
            text="Seleccionar destino",
            command=lambda: self.cargar("nat"),
            bootstyle="primary-outline",
            padding=(12, 7),
        )
        self.btn_nat.grid(row=2, column=0, sticky="w")
        self.lbl_nat = ttk.Label(
            grid,
            text="Ningún archivo seleccionado",
            style="Caption.TLabel",
        )
        self.lbl_nat.grid(row=2, column=1, sticky="w", padx=10)

        hoja_nat = ttk.Frame(grid)
        hoja_nat.grid(row=2, column=2, sticky="e")
        ttk.Label(hoja_nat, text="Hoja", style="Caption.TLabel").pack(
            side="left", padx=(0, 6)
        )
        self.combo_nat = ttk.Combobox(
            hoja_nat, width=20, state="readonly"
        )
        self.combo_nat.pack(side="left")

        self.btn_clear_nat = ttk.Button(
            grid,
            text="Quitar",
            command=lambda: self.limpiar_seleccion("nat"),
            bootstyle="danger-link",
            state="disabled",
        )
        self.btn_clear_nat.grid(row=2, column=3, padx=(10, 0), sticky="e")

        pie_archivos = ttk.Frame(tarjeta_archivos.cuerpo)
        pie_archivos.pack(fill="x", pady=(12, 0))

        self.btn_scan = ttk.Button(
            pie_archivos,
            text="Analizar tablas",
            command=self.iniciar_escaneo,
            bootstyle="primary",
            state="disabled",
            padding=(14, 8),
        )
        self.btn_scan.pack(side="left")

        self.bar_scan = ttk.Progressbar(
            pie_archivos,
            variable=self.prog_scan,
            maximum=1.0,
            bootstyle="primary",
        )

        ttk.Label(
            tarjeta_archivos.cuerpo,
            text="Detecta encabezados y sugiere el mapeo automáticamente.",
            style="Caption.TLabel",
        ).pack(anchor="w", pady=(8, 0))

        # --- 2 · LLAVES ---
        tarjeta_llaves = ui_theme.Tarjeta(
            self.cuerpo,
            "2 · Columnas llave",
            "Identificador único que relaciona cada fila entre ambos libros.",
        )
        tarjeta_llaves.pack(fill="x", pady=10)

        llaves = ttk.Frame(tarjeta_llaves.cuerpo)
        llaves.pack(fill="x")
        llaves.grid_columnconfigure(1, weight=1)
        llaves.grid_columnconfigure(3, weight=1)

        ttk.Label(llaves, text="Origen", style="H2.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.key_ext_ui = ttk.Combobox(
            llaves, values=[], state="readonly", width=26
        )
        self.key_ext_ui.grid(row=1, column=0, sticky="w", pady=(4, 0))

        ttk.Label(llaves, text="Destino", style="H2.TLabel").grid(
            row=0, column=2, sticky="w", padx=(24, 0)
        )
        self.key_nat_ui = ttk.Combobox(
            llaves, values=[], state="readonly", width=26
        )
        self.key_nat_ui.grid(
            row=1, column=2, sticky="w", padx=(24, 0), pady=(4, 0)
        )

        # --- 4 · EJECUCIÓN ---
        # Se ancla al fondo antes que el mapeo para que nunca quede fuera
        # de la ventana cuando el listado de columnas crece.
        ejecucion = ttk.Frame(self.cuerpo, padding=(0, 12, 0, 0))
        ejecucion.pack(side="bottom", fill="x")

        self.btn_run = ttk.Button(
            ejecucion,
            text="Iniciar actualización",
            command=self.ejecutar,
            bootstyle="primary",
            state="disabled",
            padding=(18, 10),
        )
        self.btn_run.pack(side="left")

        self.bar_run = ttk.Progressbar(
            ejecucion,
            variable=self.prog_run,
            maximum=1.0,
            bootstyle="success",
        )

        # --- 3 · MAPEO ---
        tarjeta_mapeo = ui_theme.Tarjeta(
            self.cuerpo,
            "3 · Mapeo de columnas",
        )
        tarjeta_mapeo.pack(fill="both", expand=True)

        cabecera = ttk.Frame(tarjeta_mapeo.cuerpo)
        cabecera.pack(fill="x", padx=(2, 18), pady=(0, 6))
        ttk.Label(
            cabecera, text="INCLUIR", style="Caption.TLabel", width=8
        ).pack(side="left")
        ttk.Label(
            cabecera, text="COLUMNA DESTINO", style="Caption.TLabel"
        ).pack(side="left")
        ttk.Label(
            cabecera, text="COLUMNA ORIGEN", style="Caption.TLabel"
        ).pack(side="right")

        self.scroll = ScrollableFrame(tarjeta_mapeo.cuerpo, height=170)
        self.scroll.pack(fill="both", expand=True)
        self._placeholder_mapeo()

        self.estado = ui_theme.BarraEstado(self, color)
        self.estado.grid(row=1, column=0, sticky="ew", padx=36, pady=(0, 12))
        self.status_var = self.estado.var

    def _mostrar_barra(self, cual: str, visible: bool) -> None:
        """Muestra u oculta la barra de progreso indicada."""
        barra = self.bar_scan if cual == "scan" else self.bar_run
        if visible:
            barra.pack(side="left", fill="x", expand=True, padx=14)
        else:
            barra.pack_forget()

    def _placeholder_mapeo(self) -> None:
        """Muestra un aviso cuando todavía no hay columnas que mapear."""
        self.scroll.limpiar()
        ttk.Label(
            self.scroll.inner,
            text="Selecciona ambos libros y analiza las tablas "
            "para ver las columnas disponibles.",
            style="Tenue.TLabel",
        ).pack(anchor="w", padx=8, pady=16)

    def _archivo_legible(self, ruta: str) -> str:
        """Devuelve el nombre corto de un archivo."""
        return os.path.basename(ruta)

    def cargar(self, tipo: str) -> None:
        """Carga un libro y muestra sus hojas disponibles."""
        ruta = filedialog.askopenfilename(
            filetypes=[
                ("Excel OpenXML", "*.xlsx *.xlsm"),
                ("Todos los archivos", "*.*"),
            ]
        )
        if not ruta:
            return

        self.config(cursor="watch")
        self.update_idletasks()
        try:
            hojas = sync_logic.obtener_hojas(ruta)
        finally:
            self.config(cursor="")

        if not hojas:
            messagebox.showerror(
                "Error",
                "No se pudieron leer las hojas del archivo.\n"
                "Verifica que el libro sea válido y que Excel esté instalado.",
            )
            return

        if tipo == "ext":
            self.ruta_ext = ruta
            self.combo_ext.configure(values=hojas)
            self.combo_ext.set(hojas[0])
            self.lbl_ext.configure(text=self._archivo_legible(ruta))
            self.btn_clear_ext.configure(state="normal")
        else:
            self.ruta_nat = ruta
            self.combo_nat.configure(values=hojas)
            self.combo_nat.set(hojas[0])
            self.lbl_nat.configure(text=self._archivo_legible(ruta))
            self.btn_clear_nat.configure(state="normal")

        self._reset_mapeo()
        self._actualizar_botones()

    def limpiar_seleccion(self, tipo: str) -> None:
        """Limpia la selección de un archivo y el mapeo."""
        if tipo == "ext":
            self.ruta_ext = ""
            self.combo_ext.configure(values=[])
            self.combo_ext.set("")
            self.lbl_ext.configure(text="Ningún archivo seleccionado")
            self.btn_clear_ext.configure(state="disabled")
        else:
            self.ruta_nat = ""
            self.combo_nat.configure(values=[])
            self.combo_nat.set("")
            self.lbl_nat.configure(text="Ningún archivo seleccionado")
            self.btn_clear_nat.configure(state="disabled")

        self._reset_mapeo()
        self._actualizar_botones()

    def _reset_mapeo(self) -> None:
        """Limpia el estado del análisis y del mapeo."""
        self.h_ext = []
        self.h_nat = []
        self.mapeo_widgets = []
        self._placeholder_mapeo()
        self.key_ext_ui.configure(values=[])
        self.key_ext_ui.set("")
        self.key_nat_ui.configure(values=[])
        self.key_nat_ui.set("")
        self.prog_scan.set(0)
        self.prog_run.set(0)
        self._mostrar_barra("scan", False)
        self._mostrar_barra("run", False)
        self.btn_run.configure(state="disabled")
        self.estado.set("Listo", "muted")

    def _actualizar_botones(self) -> None:
        """Habilita el análisis cuando ambos archivos están cargados."""
        listo = bool(self.ruta_ext and self.ruta_nat)
        self.btn_scan.configure(state="normal" if listo else "disabled")

    def iniciar_escaneo(self) -> None:
        """Analiza encabezados de ambos libros en segundo plano."""
        if not self.ruta_ext or not self.ruta_nat:
            messagebox.showwarning(
                "Advertencia", "Selecciona el archivo origen y destino."
            )
            return

        hoja_ext = self.combo_ext.get()
        hoja_nat = self.combo_nat.get()
        if not hoja_ext or not hoja_nat:
            messagebox.showwarning(
                "Advertencia", "Selecciona una hoja en cada archivo."
            )
            return

        self.btn_scan.configure(state="disabled")
        self.btn_run.configure(state="disabled")
        self.prog_scan.set(0.1)
        self.estado.set("Analizando encabezados...", "busy")
        self._mostrar_barra("scan", True)
        hilo = threading.Thread(
            target=self._tarea_analisis,
            args=(hoja_ext, hoja_nat),
            daemon=True,
        )
        hilo.start()

    def _tarea_analisis(self, hoja_ext: str, hoja_nat: str) -> None:
        """Detecta encabezados de ambas hojas en segundo plano."""
        try:
            headers_ext, _ = sync_logic.detectar_tabla_inteligente(
                self.ruta_ext, hoja_ext
            )
            headers_nat, _ = sync_logic.detectar_tabla_inteligente(
                self.ruta_nat, hoja_nat
            )
        except Exception as error:
            headers_ext, headers_nat = [], []
            mensaje = str(error)
        else:
            mensaje = ""

        self.bandeja.enviar(self._fin_analisis, headers_ext, headers_nat, mensaje)

    def _fin_analisis(
        self,
        headers_ext: list[str],
        headers_nat: list[str],
        mensaje: str = "",
    ) -> None:
        """Pinta las llaves y el mapeo detectado."""
        self.prog_scan.set(1.0)
        self._mostrar_barra("scan", False)

        if not headers_ext or not headers_nat:
            self.btn_scan.configure(state="normal")
            self.estado.set("No se detectaron encabezados", "error")
            detalle = f"\n\n{mensaje}" if mensaje else ""
            messagebox.showerror(
                "Análisis",
                "No se detectaron encabezados en una de las hojas."
                "\nVerifica que la hoja tenga datos y una fila de títulos."
                f"{detalle}",
            )
            return

        self.h_ext = headers_ext
        self.h_nat = headers_nat
        self.key_ext_ui.configure(values=self.h_ext)
        self.key_nat_ui.configure(values=self.h_nat)
        self.key_ext_ui.set(self._elegir_llave(self.h_ext))
        self.key_nat_ui.set(self._elegir_llave(self.h_nat))
        self._dibujar_mapeo()
        self.btn_scan.configure(state="normal")
        self.btn_run.configure(state="normal")
        self.estado.set(
            f"Análisis listo · {len(self.h_nat)} columnas en destino", "ok"
        )

    def _elegir_llave(self, headers: list[str]) -> str:
        """Elige una columna llave probable según su nombre."""
        candidatos = ["id", "clave", "codigo", "rfc", "matricula", "folio"]
        for candidato in candidatos:
            for header in headers:
                if sync_logic.normalizar_para_match(
                    header
                ) == sync_logic.normalizar_para_match(candidato):
                    return header
        return headers[0] if headers else ""

    def _dibujar_mapeo(self) -> None:
        """Crea una fila de mapeo por cada columna destino."""
        self.scroll.limpiar()
        self.mapeo_widgets = []

        if not self.h_nat:
            self._placeholder_mapeo()
            return

        for header_nat in self.h_nat:
            normalizado = sync_logic.normalizar_para_match(header_nat)
            coincidencia = next(
                (
                    header_ext
                    for header_ext in self.h_ext
                    if sync_logic.normalizar_para_match(header_ext) == normalizado
                ),
                None,
            )

            fila = ttk.Frame(self.scroll.inner)
            fila.pack(fill="x", pady=2, padx=2)

            var = ttk.BooleanVar(value=bool(coincidencia))
            ttk.Checkbutton(
                fila,
                variable=var,
                bootstyle="primary",
            ).pack(side="left", padx=(0, 10))

            ttk.Label(
                fila,
                text=header_nat,
                style="Cuerpo.TLabel",
                width=26,
                anchor="w",
            ).pack(side="left")

            ttk.Label(fila, text="←", style="Tenue.TLabel").pack(
                side="left", padx=8
            )

            combo = ttk.Combobox(
                fila,
                values=self.h_ext,
                state="readonly",
                width=24,
            )
            combo.pack(side="left", fill="x", expand=True)
            if coincidencia:
                combo.set(coincidencia)
            elif self.h_ext:
                combo.set(self.h_ext[0])

            self.mapeo_widgets.append(
                {"var": var, "destino": header_nat, "combo": combo}
            )

    def ejecutar(self) -> None:
        """Ejecuta la sincronización en un hilo separado."""
        if not self.ruta_nat or not self.ruta_ext:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar ambos archivos."
            )
            return

        llave_nat = self.key_nat_ui.get()
        llave_ext = self.key_ext_ui.get()
        if not llave_nat or not llave_ext:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar la columna llave de cada libro."
            )
            return

        mapeo = {
            item["destino"]: item["combo"].get()
            for item in self.mapeo_widgets
            if item["var"].get() and item["combo"].get()
        }
        if not mapeo:
            messagebox.showwarning(
                "Advertencia", "Debe incluir al menos una columna en el mapeo."
            )
            return

        hoja_nat = self.combo_nat.get()
        hoja_ext = self.combo_ext.get()

        self.btn_run.configure(state="disabled", text="Actualizando...")
        self.prog_run.set(0)
        self.estado.set("Sincronizando datos...", "busy")
        self._mostrar_barra("run", True)

        hilo = threading.Thread(
            target=self._tarea_actualizar,
            args=(mapeo, llave_nat, llave_ext, hoja_nat, hoja_ext),
            daemon=True,
        )
        hilo.start()

    def _tarea_actualizar(
        self,
        mapeo: dict[str, str],
        llave_nat: str,
        llave_ext: str,
        hoja_nat: str,
        hoja_ext: str,
    ) -> None:
        """Ejecuta la sincronización en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.bandeja.enviar(self.prog_run.set, float(valor))

        try:
            resultado = sync_logic.procesar_actualizacion(
                self.ruta_nat,
                hoja_nat,
                self.ruta_ext,
                hoja_ext,
                llave_nat,
                llave_ext,
                mapeo,
                actualizar_progreso,
            )
        except Exception as error:
            resultado = f"Error Crítico: {error}"

        self.bandeja.enviar(self.finalizar, resultado)

    def finalizar(self, mensaje: str) -> None:
        """Muestra el resultado final y restaura los botones."""
        self.btn_run.configure(state="normal", text="Iniciar actualización")
        self.prog_run.set(1.0)
        self._mostrar_barra("run", False)

        if mensaje.startswith("Error"):
            self.estado.set("Error de sincronización", "error")
            messagebox.showerror("Sincronización", mensaje)
            return

        self.estado.set("Sincronización completada", "ok")
        if messagebox.askyesno(
            "Sincronización completada",
            f"{mensaje}\n\n¿Deseas abrir el archivo actualizado?",
        ):
            sync_logic.abrir_archivo_final(self.ruta_nat)


if __name__ == "__main__":
    app = ttk.Window(themename=ui_theme.TEMAS["dark"])
    ui_theme.configurar_estilos()
    frame = SyncFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
