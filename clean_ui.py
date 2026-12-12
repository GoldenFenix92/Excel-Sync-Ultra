"""Interfaz del módulo de limpieza extrema."""

import os
import subprocess
import threading

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import clean_logic


class CleanFrame(ttk.Frame):
    """Frame principal para reducir el peso de libros de Excel."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de limpieza."""
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""
        self.prog_var = ttk.DoubleVar(value=0)

        ttk.Label(
            self,
            text="Limpieza Extrema",
            font=("Roboto", 28, "bold"),
            foreground="#2ecc71",
        ).pack(pady=(20, 5))
        ttk.Label(
            self,
            text="Reduce el peso y elimina basura invisible de tus archivos.",
            font=("Roboto", 13),
        ).pack(pady=(0, 20))

        self.btn_prueba = ttk.Button(
            self,
            text="Generar archivo de prueba pesado",
            command=self.crear_prueba,
            bootstyle="success-link",
        )
        self.btn_prueba.pack(pady=5)

        # --- TARJETA DE SELECCIÓN ---
        self.f_card = ttk.LabelFrame(self, text="Archivo a optimizar", padding=15)
        self.f_card.pack(pady=15, padx=60, fill="x")

        self.lbl_path = ttk.Label(self.f_card, text="Sin archivo seleccionado")
        self.lbl_path.pack(pady=(0, 10))

        self.f_btns = ttk.Frame(self.f_card)
        self.f_btns.pack(pady=5)

        self.btn_select = ttk.Button(
            self.f_btns,
            text="SELECCIONAR ARCHIVO LENTO",
            command=self.seleccionar,
            bootstyle="success",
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
            bootstyle="success-striped",
            length=480,
        )
        self.bar.pack(pady=15)

        # --- BOTÓN DE EJECUCIÓN ---
        self.btn_run = ttk.Button(
            self,
            text="INICIAR OPTIMIZACIÓN",
            command=self.ejecutar,
            bootstyle="success",
            state="disabled",
            width=300,
        )
        self.btn_run.pack(pady=10)

        self.status_var = ttk.StringVar(value="Listo")
        ttk.Label(
            self,
            textvariable=self.status_var,
            bootstyle="secondary",
        ).pack(side="bottom", pady=10)

    def seleccionar(self) -> None:
        """Selecciona el libro a limpiar."""
        ruta = filedialog.askopenfilename(
            filetypes=[
                ("Excel OpenXML", "*.xlsx *.xlsm"),
                ("Todos los archivos", "*.*"),
            ]
        )
        if not ruta:
            return

        self.ruta_archivo = ruta
        self.lbl_path.configure(
            text=os.path.basename(ruta), foreground="#2ecc71"
        )
        self.btn_select.configure(state="disabled")
        self.btn_run.configure(state="normal")
        self.status_var.set("Archivo listo para optimizar")

    def limpiar(self) -> None:
        """Limpia la selección actual."""
        self.ruta_archivo = ""
        self.lbl_path.configure(text="Sin archivo seleccionado", foreground="#8b949e")
        self.btn_select.configure(state="normal")
        self.btn_run.configure(state="disabled")
        self.prog_var.set(0)
        self.status_var.set("Listo")

    def crear_prueba(self) -> None:
        """Genera un archivo pesado de prueba."""
        self.btn_prueba.configure(state="disabled")
        self.status_var.set("Generando archivo de prueba...")
        self.bar.configure(mode="indeterminate")
        self.bar.start(10)

        hilo = threading.Thread(target=self._tarea_prueba, daemon=True)
        hilo.start()

    def _tarea_prueba(self) -> None:
        """Genera el archivo de prueba en segundo plano."""
        try:
            ruta = clean_logic.generar_archivo_basura()
            error = ""
        except Exception as exc:
            ruta, error = "", str(exc)

        self.after(0, self._fin_prueba, ruta, error)

    def _fin_prueba(self, ruta: str, error: str) -> None:
        """Actualiza la interfaz al terminar la generación de prueba."""
        self.bar.stop()
        self.bar.configure(mode="determinate")
        self.prog_var.set(0)
        self.btn_prueba.configure(state="normal")

        if ruta:
            self.ruta_archivo = ruta
            self.lbl_path.configure(
                text=os.path.basename(ruta), foreground="#2ecc71"
            )
            self.btn_select.configure(state="disabled")
            self.btn_run.configure(state="normal")
            self.status_var.set("Archivo de prueba generado")
            messagebox.showinfo(
                "Prueba creada",
                f"Se creó un archivo pesado en:\n{ruta}\n\n"
                "Úsalo para probar la limpieza.",
            )
        else:
            self.status_var.set("Error")
            messagebox.showerror(
                "Error",
                f"No se pudo generar el archivo de prueba:\n{error}",
            )

    def ejecutar(self) -> None:
        """Ejecuta la limpieza en un hilo separado."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo."
            )
            return

        ruta = self.ruta_archivo
        self.tamano_antes = os.path.getsize(ruta) if os.path.exists(ruta) else 0

        self.btn_run.configure(state="disabled", text="OPTIMIZANDO...")
        self.btn_select.configure(state="disabled")
        self.prog_var.set(0)
        self.status_var.set("Optimizando archivo...")

        hilo = threading.Thread(
            target=self._tarea_limpieza, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_limpieza(self, ruta: str) -> None:
        """Ejecuta la limpieza del libro en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.after(0, self.prog_var.set, float(valor))

        try:
            exito, resultado = clean_logic.limpiar_excel_extremo(
                ruta, actualizar_progreso
            )
        except Exception as error:
            exito, resultado = False, str(error)

        self.after(0, self._fin_limpieza, exito, resultado)

    def _fin_limpieza(self, exito: bool, resultado: str) -> None:
        """Muestra el resultado de la limpieza."""
        self.btn_run.configure(state="normal", text="INICIAR OPTIMIZACIÓN")
        self.prog_var.set(1.0)

        if exito:
            tamano_despues = (
                os.path.getsize(resultado) if os.path.exists(resultado) else 0
            )
            ahorrado = max(self.tamano_antes - tamano_despues, 0)
            self.status_var.set("Optimización completada")
            mensaje = (
                "Limpieza completada correctamente.\n\n"
                f"Archivo: {os.path.basename(resultado)}\n"
                f"Tamaño anterior: {self.tamano_antes / 1024:.1f} KB\n"
                f"Tamaño nuevo: {tamano_despues / 1024:.1f} KB\n"
                f"Ahorro: {ahorrado / 1024:.1f} KB\n\n"
                "¿Deseas abrir la ubicación del archivo?"
            )
            self.ruta_archivo = resultado
            self.lbl_path.configure(text=os.path.basename(resultado))
            if messagebox.askyesno("Éxito", mensaje):
                self.abrir_resaltar(resultado)
        else:
            self.status_var.set("Error")
            messagebox.showerror(
                "Error", f"No se pudo limpiar el archivo:\n{resultado}"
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
    frame = CleanFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
