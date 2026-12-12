"""Interfaz del módulo de recuperación y reparación."""

import os
import subprocess
import threading

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import repair_logic
import ui_theme


class RepairFrame(ttk.Frame):
    """Frame principal para rescatar datos y convertir formatos."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de recuperación."""
        super().__init__(master, **kwargs)
        self.bandeja = ui_theme.BandejaUI(self)
        self.ruta_archivo = ""
        self.prog_var = ttk.DoubleVar(value=0)
        color = ui_theme.PALETA["repair"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.cuerpo = ttk.Frame(self, padding=(36, 28))
        self.cuerpo.grid(row=0, column=0, sticky="nsew")

        ui_theme.crear_encabezado(
            self.cuerpo,
            "04",
            "Recuperación y reparación",
            "Extrae datos de archivos dañados o convierte formatos antiguos.",
            color,
        ).pack(fill="x", pady=(0, 20))

        self.selector = ui_theme.SelectorArchivo(
            self.cuerpo,
            "1 · Archivo a recuperar",
            "Selecciona el libro dañado. El rescate trabaja sobre una copia.",
            "Seleccionar archivo",
            "danger",
            self.seleccionar,
            self.limpiar,
        )
        self.selector.pack(fill="x")

        tarjeta_acciones = ui_theme.Tarjeta(
            self.cuerpo,
            "2 · Acciones",
            "El rescate reconstruye las hojas desde el XML interno; "
            "la conversión moderniza .xls y .csv.",
        )
        tarjeta_acciones.pack(fill="x", pady=12)

        acciones = ttk.Frame(tarjeta_acciones.cuerpo)
        acciones.pack(fill="x")

        self.btn_run = ttk.Button(
            acciones,
            text="Iniciar extracción de datos",
            command=self.ejecutar_rescate,
            bootstyle="danger",
            state="disabled",
            padding=(18, 10),
        )
        self.btn_run.pack(side="left")

        self.btn_convert = ttk.Button(
            acciones,
            text="Convertir .xls / .csv a .xlsx",
            command=self.ejecutar_conversion,
            bootstyle="danger-link",
        )
        self.btn_convert.pack(side="right")

        self.bar = ttk.Progressbar(
            acciones,
            variable=self.prog_var,
            maximum=1.0,
            bootstyle="danger",
        )

        tarjeta_resultados = ui_theme.Tarjeta(
            self.cuerpo, "3 · Archivos recuperados"
        )
        tarjeta_resultados.pack(fill="both", expand=True)

        contenedor = ttk.Frame(tarjeta_resultados.cuerpo)
        contenedor.pack(fill="both", expand=True)

        self.tree_files = ttk.Treeview(
            contenedor,
            columns=("name", "status", "size"),
            show="headings",
            height=6,
        )
        self.tree_files.heading("name", text="Nombre")
        self.tree_files.heading("status", text="Estado")
        self.tree_files.heading("size", text="Tamaño")
        self.tree_files.column("name", width=380, anchor="w")
        self.tree_files.column("status", width=120, anchor="w")
        self.tree_files.column("size", width=100, anchor="e")

        scrollbar = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.tree_files.yview
        )
        self.tree_files.configure(yscrollcommand=scrollbar.set)
        self.tree_files.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.estado = ui_theme.BarraEstado(self, color)
        self.estado.grid(row=1, column=0, sticky="ew", padx=36, pady=(0, 14))
        self.status_var = self.estado.var

    def seleccionar(self) -> None:
        """Selecciona el archivo dañado a recuperar."""
        ruta = filedialog.askopenfilename(
            filetypes=[
                ("Excel / CSV", "*.xlsx *.xlsm *.xls *.csv"),
                ("Todos los archivos", "*.*"),
            ]
        )
        if not ruta:
            return

        self.ruta_archivo = ruta
        try:
            tamano = os.path.getsize(ruta) / 1024
            meta = f"{tamano:.1f} KB · listo para recuperar"
        except OSError:
            meta = "Listo para recuperar"

        self.selector.mostrar(ruta, meta)
        self.btn_run.configure(state="normal")
        self.estado.set("Archivo listo para recuperar", "ok")

    def limpiar(self) -> None:
        """Limpia la selección y los resultados."""
        self.ruta_archivo = ""
        self.selector.limpiar()
        self.btn_run.configure(state="disabled")
        self.prog_var.set(0)
        self.estado.set("Listo", "muted")
        for item in self.tree_files.get_children():
            self.tree_files.delete(item)

    def _mostrar_barra(self, visible: bool) -> None:
        """Muestra u oculta la barra de progreso según la actividad."""
        if visible:
            self.bar.pack(side="left", fill="x", expand=True, padx=16)
        else:
            self.bar.pack_forget()

    def ejecutar_rescate(self) -> None:
        """Inicia la extracción forense en segundo plano."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo dañado."
            )
            return

        ruta = self.ruta_archivo
        self.btn_run.configure(state="disabled", text="Rescatando...")
        self.btn_convert.configure(state="disabled")
        self.prog_var.set(0)
        self.estado.set("Extrayendo datos...", "busy")
        self._mostrar_barra(True)

        hilo = threading.Thread(
            target=self._tarea_rescate, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_rescate(self, ruta: str) -> None:
        """Ejecuta la extracción forense en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.bandeja.enviar(self.prog_var.set, float(valor))

        try:
            exito, resultado = repair_logic.rescatar_datos_crudos(
                ruta, actualizar_progreso
            )
        except Exception as error:
            exito, resultado = False, str(error)

        self.bandeja.enviar(self._fin_rescate, exito, resultado, "Rescatado")

    def _fin_rescate(self, exito: bool, resultado: str, estado: str) -> None:
        """Muestra el resultado del rescate forense."""
        self.btn_run.configure(
            state="normal", text="Iniciar extracción de datos"
        )
        self.btn_convert.configure(state="normal")
        self.prog_var.set(1.0)
        self._mostrar_barra(False)

        if exito:
            self._agregar_resultado(resultado, estado)
            self.estado.set("Recuperación completada", "ok")
            if messagebox.askyesno(
                "Rescate exitoso",
                "Se extrajeron los datos en un archivo nuevo.\n\n"
                f"{os.path.basename(resultado)}\n\n"
                "¿Deseas abrir la ubicación del archivo?",
            ):
                self.abrir_resaltar(resultado)
        else:
            self.estado.set("Fallo de rescate", "error")
            messagebox.showerror(
                "Fallo de rescate",
                f"No se pudo recuperar la información:\n{resultado}",
            )

    def ejecutar_conversion(self) -> None:
        """Convierte un archivo .xls o .csv a .xlsx."""
        ruta = filedialog.askopenfilename(
            filetypes=[
                ("Formatos antiguos/planos", "*.xls *.csv"),
                ("Todos los archivos", "*.*"),
            ]
        )
        if not ruta:
            return

        self.btn_convert.configure(state="disabled", text="Convirtiendo...")
        self.btn_run.configure(state="disabled")
        self._mostrar_barra(True)
        self.bar.configure(mode="indeterminate")
        self.bar.start(10)
        self.estado.set("Convirtiendo archivo...", "busy")

        hilo = threading.Thread(
            target=self._tarea_conversion, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_conversion(self, ruta: str) -> None:
        """Convierte el archivo en segundo plano."""
        try:
            exito, resultado = repair_logic.convertir_a_xlsx(ruta)
        except Exception as error:
            exito, resultado = False, str(error)

        self.bandeja.enviar(self._fin_conversion, exito, resultado)

    def _fin_conversion(self, exito: bool, resultado: str) -> None:
        """Muestra el resultado de la conversión."""
        self.bar.stop()
        self.bar.configure(mode="determinate")
        self.prog_var.set(0)
        self._mostrar_barra(False)
        self.btn_convert.configure(
            state="normal", text="Convertir .xls / .csv a .xlsx"
        )
        self.btn_run.configure(state="normal")

        if exito:
            self._agregar_resultado(resultado, "Convertido")
            self.estado.set("Conversión completada", "ok")
            messagebox.showinfo(
                "Conversión exitosa",
                f"Archivo convertido a .xlsx moderno:\n"
                f"{os.path.basename(resultado)}",
            )
            self.abrir_resaltar(resultado)
        else:
            self.estado.set("Error de conversión", "error")
            messagebox.showerror(
                "Error de conversión",
                f"No se pudo convertir el archivo:\n{resultado}",
            )

    def _agregar_resultado(self, ruta: str, estado: str) -> None:
        """Agrega un archivo generado a la lista de resultados."""
        try:
            tamano = os.path.getsize(ruta) / 1024
            texto_tamano = f"{tamano:.1f} KB"
        except OSError:
            texto_tamano = "-"

        self.tree_files.insert(
            "",
            "end",
            values=(os.path.basename(ruta), estado, texto_tamano),
        )

    def abrir_resaltar(self, ruta: str) -> None:
        """Abre el explorador y resalta el archivo generado."""
        ruta = os.path.normpath(ruta)
        try:
            if os.name == "nt":
                subprocess.run(["explorer", "/select,", ruta], check=False)
            else:
                subprocess.run(["open", os.path.dirname(ruta)], check=False)
        except Exception as error:
            messagebox.showwarning(
                "Aviso",
                f"No se pudo abrir la carpeta automáticamente:\n{error}",
            )


if __name__ == "__main__":
    app = ttk.Window(themename=ui_theme.TEMAS["dark"])
    ui_theme.configurar_estilos()
    frame = RepairFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
