"""Interfaz del módulo de recuperación y reparación."""

import os
import subprocess
import threading

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import repair_logic


class RepairFrame(ttk.Frame):
    """Frame principal para rescatar datos y convertir formatos."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de recuperación."""
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""
        self.prog_var = ttk.DoubleVar(value=0)

        # --- CABECERA ---
        ttk.Label(
            self,
            text="Recuperación y Reparación",
            font=("Roboto", 28, "bold"),
            foreground="#e74c3c",
        ).pack(pady=(20, 5))
        ttk.Label(
            self,
            text="Extrae datos de archivos dañados o convierte formatos antiguos.",
            font=("Roboto", 13),
        ).pack(pady=(0, 20))

        # --- PANEL DE SELECCIÓN ---
        self.f_card = ttk.LabelFrame(self, text="Archivo a recuperar", padding=15)
        self.f_card.pack(pady=10, padx=60, fill="x")

        self.lbl_path = ttk.Label(self.f_card, text="Sin archivo seleccionado")
        self.lbl_path.pack(pady=(0, 10))

        self.f_btns = ttk.Frame(self.f_card)
        self.f_btns.pack(pady=5)

        self.btn_select = ttk.Button(
            self.f_btns,
            text="SELECCIONAR ARCHIVO DAÑADO",
            command=self.seleccionar,
            bootstyle="danger",
        )
        self.btn_select.pack(side="left", padx=10)

        self.btn_clear = ttk.Button(
            self.f_btns,
            text="Limpiar",
            command=self.limpiar,
            bootstyle="danger-link",
        )
        self.btn_clear.pack(side="left", padx=10)

        # --- PROGRESO ---
        self.bar = ttk.Progressbar(
            self,
            variable=self.prog_var,
            maximum=1.0,
            bootstyle="danger-striped",
            length=480,
        )
        self.bar.pack(pady=15)

        # --- BOTONES DE ACCIÓN ---
        self.btn_run = ttk.Button(
            self,
            text="INICIAR EXTRACCIÓN DE DATOS",
            command=self.ejecutar_rescate,
            bootstyle="danger",
            state="disabled",
            width=300,
        )
        self.btn_run.pack(pady=5)

        self.btn_convert = ttk.Button(
            self,
            text="Convertir .xls / .csv a .xlsx",
            command=self.ejecutar_conversion,
            bootstyle="danger-link",
        )
        self.btn_convert.pack(pady=5)

        # --- LISTA DE RESULTADOS ---
        ttk.Label(
            self,
            text="Archivos recuperados:",
            font=("Roboto", 12, "bold"),
        ).pack(anchor="w", padx=30, pady=(15, 5))

        contenedor = ttk.Frame(self)
        contenedor.pack(fill="both", expand=True, padx=30, pady=(0, 10))

        self.tree_files = ttk.Treeview(
            contenedor, columns=("name", "status", "size"), show="headings"
        )
        self.tree_files.heading("name", text="Nombre")
        self.tree_files.heading("status", text="Estado")
        self.tree_files.heading("size", text="Tamaño")
        self.tree_files.column("name", width=380)
        self.tree_files.column("status", width=120)
        self.tree_files.column("size", width=100)

        scrollbar = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.tree_files.yview
        )
        self.tree_files.configure(yscrollcommand=scrollbar.set)
        self.tree_files.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_var = ttk.StringVar(value="Listo")
        ttk.Label(
            self,
            textvariable=self.status_var,
            bootstyle="secondary",
        ).pack(side="bottom", pady=10)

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
        self.lbl_path.configure(
            text=os.path.basename(ruta), foreground="#e74c3c"
        )
        self.btn_select.configure(state="disabled")
        self.btn_run.configure(state="normal")
        self.status_var.set("Archivo listo para recuperar")

    def limpiar(self) -> None:
        """Limpia la selección y los resultados."""
        self.ruta_archivo = ""
        self.lbl_path.configure(text="Sin archivo seleccionado", foreground="#8b949e")
        self.btn_select.configure(state="normal")
        self.btn_run.configure(state="disabled")
        self.prog_var.set(0)
        self.status_var.set("Listo")
        for item in self.tree_files.get_children():
            self.tree_files.delete(item)

    def ejecutar_rescate(self) -> None:
        """Inicia la extracción forense en segundo plano."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo dañado."
            )
            return

        ruta = self.ruta_archivo
        self.btn_run.configure(state="disabled", text="RESCATANDO...")
        self.btn_select.configure(state="disabled")
        self.prog_var.set(0)
        self.status_var.set("Extrayendo datos...")

        hilo = threading.Thread(
            target=self._tarea_rescate, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_rescate(self, ruta: str) -> None:
        """Ejecuta la extracción forense en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.after(0, self.prog_var.set, float(valor))

        try:
            exito, resultado = repair_logic.rescatar_datos_crudos(
                ruta, actualizar_progreso
            )
        except Exception as error:
            exito, resultado = False, str(error)

        self.after(0, self._fin_rescate, exito, resultado, "Rescatado")

    def _fin_rescate(self, exito: bool, resultado: str, estado: str) -> None:
        """Muestra el resultado del rescate forense."""
        self.btn_run.configure(
            state="normal", text="INICIAR EXTRACCIÓN DE DATOS"
        )
        self.prog_var.set(1.0)

        if exito:
            self._agregar_resultado(resultado, estado)
            self.status_var.set("Recuperación completada")
            if messagebox.askyesno(
                "Rescate exitoso",
                "Se extrajeron los datos en un archivo nuevo.\n\n"
                f"{os.path.basename(resultado)}\n\n"
                "¿Deseas abrir la ubicación del archivo?",
            ):
                self.abrir_resaltar(resultado)
        else:
            self.status_var.set("Error")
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
        self.bar.configure(mode="indeterminate")
        self.bar.start(10)
        self.status_var.set("Convirtiendo archivo...")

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

        self.after(0, self._fin_conversion, exito, resultado)

    def _fin_conversion(self, exito: bool, resultado: str) -> None:
        """Muestra el resultado de la conversión."""
        self.bar.stop()
        self.bar.configure(mode="determinate")
        self.prog_var.set(0)
        self.btn_convert.configure(
            state="normal", text="Convertir .xls / .csv a .xlsx"
        )

        if exito:
            self._agregar_resultado(resultado, "Convertido")
            self.status_var.set("Conversión completada")
            messagebox.showinfo(
                "Conversión exitosa",
                f"Archivo convertido a .xlsx moderno:\n"
                f"{os.path.basename(resultado)}",
            )
            self.abrir_resaltar(resultado)
        else:
            self.status_var.set("Error")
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
    app = ttk.Window(themename="darkly")
    frame = RepairFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
