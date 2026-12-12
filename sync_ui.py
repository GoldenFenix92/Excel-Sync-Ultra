"""Interfaz del módulo de sincronización."""

import os
import threading
import tkinter as tk

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import sync_logic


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
        self.ruta_ext = ""
        self.ruta_nat = ""
        self.h_ext: list[str] = []
        self.h_nat: list[str] = []
        self.mapeo_widgets: list[dict] = []
        self.prog_scan = ttk.DoubleVar(value=0)
        self.prog_run = ttk.DoubleVar(value=0)

        # --- CABECERA ---
        ttk.Label(
            self,
            text="Módulo de Sincronización",
            font=("Roboto", 26, "bold"),
        ).pack(pady=(10, 5))
        ttk.Label(
            self,
            text="Sincroniza datos entre Excels de forma inteligente",
            font=("Roboto", 12),
        ).pack(pady=(0, 10))

        # --- SELECCIÓN DE ARCHIVOS ---
        f_files = ttk.LabelFrame(self, text="Archivos de trabajo", padding=10)
        f_files.pack(pady=5, padx=20, fill="x")

        self.btn_ext = ttk.Button(
            f_files,
            text="1. Origen (archivo nuevo)",
            command=lambda: self.cargar("ext"),
            bootstyle="primary",
        )
        self.btn_ext.grid(row=0, column=0, padx=8, pady=6, sticky="ew")

        self.combo_ext = ttk.Combobox(f_files, width=42, state="readonly")
        self.combo_ext.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

        self.btn_clear_ext = ttk.Button(
            f_files,
            text="Limpiar",
            command=lambda: self.limpiar_seleccion("ext"),
            bootstyle="danger-link",
        )
        self.btn_clear_ext.grid(row=0, column=2, padx=8, pady=6)

        ttk.Label(f_files, text="Hoja origen:").grid(
            row=0, column=3, padx=8, pady=6
        )

        self.btn_nat = ttk.Button(
            f_files,
            text="2. Destino (archivo base)",
            command=lambda: self.cargar("nat"),
            bootstyle="primary",
        )
        self.btn_nat.grid(row=1, column=0, padx=8, pady=6, sticky="ew")

        self.combo_nat = ttk.Combobox(f_files, width=42, state="readonly")
        self.combo_nat.grid(row=1, column=1, padx=8, pady=6, sticky="ew")

        self.btn_clear_nat = ttk.Button(
            f_files,
            text="Limpiar",
            command=lambda: self.limpiar_seleccion("nat"),
            bootstyle="danger-link",
        )
        self.btn_clear_nat.grid(row=1, column=2, padx=8, pady=6)

        ttk.Label(f_files, text="Hoja destino:").grid(
            row=1, column=3, padx=8, pady=6
        )

        f_files.grid_columnconfigure(1, weight=1)

        # --- ANÁLISIS DE TABLAS ---
        self.btn_scan = ttk.Button(
            self,
            text="ANALIZAR TABLAS",
            command=self.iniciar_escaneo,
            bootstyle="primary-outline",
            state="disabled",
        )
        self.btn_scan.pack(pady=(10, 4))

        self.bar_scan = ttk.Progressbar(
            self,
            variable=self.prog_scan,
            maximum=1.0,
            bootstyle="primary-striped",
            length=420,
        )
        self.bar_scan.pack(pady=(0, 10))

        # --- LLAVES DE CRUCE ---
        self.f_keys = ttk.LabelFrame(
            self, text="Columna llave (identificador único)", padding=10
        )
        self.f_keys.pack(pady=5, padx=20, fill="x")

        ttk.Label(self.f_keys, text="Llave origen:").grid(
            row=0, column=0, padx=(10, 5), pady=4, sticky="w"
        )
        self.key_ext_ui = ttk.Combobox(
            self.f_keys, values=[], width=32, state="readonly"
        )
        self.key_ext_ui.grid(row=0, column=1, padx=(0, 20), pady=4, sticky="w")

        ttk.Label(self.f_keys, text="Llave destino:").grid(
            row=0, column=2, padx=(10, 5), pady=4, sticky="w"
        )
        self.key_nat_ui = ttk.Combobox(
            self.f_keys, values=[], width=32, state="readonly"
        )
        self.key_nat_ui.grid(row=0, column=3, padx=(0, 10), pady=4, sticky="w")

        # --- MAPEO DE COLUMNAS ---
        self.f_mapping = ttk.LabelFrame(
            self, text="Mapeo de columnas (destino ← origen)", padding=8
        )
        self.f_mapping.pack(pady=5, padx=20, fill="both", expand=True)

        self.scroll = ScrollableFrame(self.f_mapping, height=230)
        self.scroll.pack(fill="both", expand=True)

        # --- EJECUCIÓN ---
        self.btn_run = ttk.Button(
            self,
            text="INICIAR PROCESO DE ACTUALIZACIÓN",
            command=self.ejecutar,
            bootstyle="primary",
            state="disabled",
        )
        self.btn_run.pack(pady=(12, 6))

        self.bar_run = ttk.Progressbar(
            self,
            variable=self.prog_run,
            maximum=1.0,
            bootstyle="success-striped",
            length=480,
        )
        self.bar_run.pack(pady=(0, 10))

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
            self.btn_ext.configure(
                text=f"1. Origen: {self._archivo_legible(ruta)}"
            )
        else:
            self.ruta_nat = ruta
            self.combo_nat.configure(values=hojas)
            self.combo_nat.set(hojas[0])
            self.btn_nat.configure(
                text=f"2. Destino: {self._archivo_legible(ruta)}"
            )

        self._reset_mapeo()
        self._actualizar_botones()

    def limpiar_seleccion(self, tipo: str) -> None:
        """Limpia la selección de un archivo y el mapeo."""
        if tipo == "ext":
            self.ruta_ext = ""
            self.combo_ext.configure(values=[])
            self.combo_ext.set("")
            self.btn_ext.configure(text="1. Origen (archivo nuevo)")
        else:
            self.ruta_nat = ""
            self.combo_nat.configure(values=[])
            self.combo_nat.set("")
            self.btn_nat.configure(text="2. Destino (archivo base)")

        self._reset_mapeo()
        self._actualizar_botones()

    def _reset_mapeo(self) -> None:
        """Limpia el estado del análisis y del mapeo."""
        self.h_ext = []
        self.h_nat = []
        self.mapeo_widgets = []
        self.scroll.limpiar()
        self.key_ext_ui.configure(values=[])
        self.key_ext_ui.set("")
        self.key_nat_ui.configure(values=[])
        self.key_nat_ui.set("")
        self.prog_scan.set(0)
        self.prog_run.set(0)
        self.btn_run.configure(state="disabled")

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
            messagebox.showwarning("Advertencia", "Selecciona una hoja en cada archivo.")
            return

        self.btn_scan.configure(state="disabled")
        self.btn_run.configure(state="disabled")
        self.prog_scan.set(0.1)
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

        self.after(0, self._fin_analisis, headers_ext, headers_nat, mensaje)

    def _fin_analisis(
        self,
        headers_ext: list[str],
        headers_nat: list[str],
        mensaje: str = "",
    ) -> None:
        """Pinta las llaves y el mapeo detectado."""
        self.prog_scan.set(1.0)

        if not headers_ext or not headers_nat:
            self.btn_scan.configure(state="normal")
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

    def _elegir_llave(self, headers: list[str]) -> str:
        """Elige una columna llave probable según su nombre."""
        candidatos = ["id", "clave", "codigo", "rfc", "matricula", "folio"]
        for candidato in candidatos:
            for header in headers:
                if sync_logic.normalizar_para_match(header) == sync_logic.normalizar_para_match(candidato):
                    return header
        return headers[0] if headers else ""

    def _dibujar_mapeo(self) -> None:
        """Crea una fila de mapeo por cada columna destino."""
        self.scroll.limpiar()
        self.mapeo_widgets = []

        if not self.h_nat:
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
            fila.pack(fill="x", pady=2, padx=4)

            var = ttk.BooleanVar(value=bool(coincidencia))
            ttk.Checkbutton(
                fila,
                variable=var,
                bootstyle="primary",
            ).pack(side="left", padx=(4, 8))

            ttk.Label(fila, text=header_nat, width=30, anchor="w").pack(
                side="left"
            )

            ttk.Label(fila, text="←").pack(side="left", padx=6)

            combo = ttk.Combobox(
                fila,
                values=self.h_ext,
                state="readonly",
                width=30,
            )
            combo.pack(side="left", padx=4, fill="x", expand=True)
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

        self.btn_run.configure(state="disabled")
        self.prog_run.set(0)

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
            self.after(0, self.prog_run.set, float(valor))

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

        self.after(0, self.finalizar, resultado)

    def finalizar(self, mensaje: str) -> None:
        """Muestra el resultado final y restaura los botones."""
        self.btn_run.configure(state="normal")
        self.prog_run.set(1.0)

        if mensaje.startswith("Error"):
            messagebox.showerror("Sincronización", mensaje)
            return

        if messagebox.askyesno(
            "Sincronización completada",
            f"{mensaje}\n\n¿Deseas abrir el archivo actualizado?",
        ):
            sync_logic.abrir_archivo_final(self.ruta_nat)


if __name__ == "__main__":
    app = ttk.Window(themename="darkly")
    frame = SyncFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
