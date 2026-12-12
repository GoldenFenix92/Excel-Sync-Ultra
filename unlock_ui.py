"""Interfaz del módulo de liberación de protecciones."""

import os
import subprocess

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import unlock_logic


class UnlockFrame(ttk.Frame):
    """Frame principal para quitar protecciones de hojas y libros."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de liberación."""
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""

        # --- CABECERA ---
        ttk.Label(
            self,
            text="Módulo de Liberación",
            font=("Roboto", 28, "bold"),
            foreground="#d35400",
        ).pack(pady=(20, 5))

        ttk.Label(
            self,
            text="Elimina protecciones de hojas y libros sin pérdida de datos.",
            font=("Roboto", 13),
        ).pack(pady=(0, 20))

        # --- TARJETA DE SELECCIÓN ---
        self.f_card = ttk.LabelFrame(self, text="Archivo objetivo", padding=15)
        self.f_card.pack(pady=10, padx=60, fill="x")

        self.lbl_path = ttk.Label(self.f_card, text="Sin archivo seleccionado")
        self.lbl_path.pack(pady=(0, 10))

        self.f_btns = ttk.Frame(self.f_card)
        self.f_btns.pack(pady=5)

        self.btn_select = ttk.Button(
            self.f_btns,
            text="SELECCIONAR EXCEL BLOQUEADO",
            command=self.seleccionar,
            bootstyle="warning",
        )
        self.btn_select.pack(side="left", padx=10)

        self.btn_clear = ttk.Button(
            self.f_btns,
            text="Limpiar",
            command=self.limpiar,
            bootstyle="danger-link",
        )
        self.btn_clear.pack(side="left", padx=10)

        # --- NOTAS TÉCNICAS ---
        info = (
            "Conserva macros (VBA) y formatos condicionales.\n"
            "Mantiene tablas dinámicas y gráficos intactos.\n"
            "Soporta .xlsx, .xlsm, .xltx, .xltm\n"
            "Crea un archivo nuevo: 'nombre_LIBERADO.ext'."
        )
        ttk.Label(self, text=info, justify="left").pack(pady=10)

        # --- BOTÓN DE EJECUCIÓN ---
        self.btn_run = ttk.Button(
            self,
            text="QUITAR TODAS LAS PROTECCIONES",
            command=self.ejecutar,
            bootstyle="warning",
            state="disabled",
            width=300,
        )
        self.btn_run.pack(pady=20)

        # --- STATUS BAR ---
        self.status_var = ttk.StringVar(value="Listo")
        ttk.Label(
            self,
            textvariable=self.status_var,
            bootstyle="secondary",
        ).pack(side="bottom", pady=10)

    def seleccionar(self) -> None:
        """Selecciona el archivo a liberar."""
        ruta = filedialog.askopenfilename(
            filetypes=[
                ("Excel OpenXML", "*.xlsx *.xlsm *.xltx *.xltm"),
                ("Todos los archivos", "*.*"),
            ]
        )
        if not ruta:
            return

        self.ruta_archivo = ruta
        self.lbl_path.configure(
            text=f"Seleccionado: {os.path.basename(ruta)}",
            foreground="#2ecc71",
        )
        self.btn_select.configure(state="disabled")
        self.btn_run.configure(state="normal")
        self.status_var.set("Archivo listo para liberar")

    def limpiar(self) -> None:
        """Limpia la selección actual."""
        self.ruta_archivo = ""
        self.lbl_path.configure(
            text="Sin archivo seleccionado",
            foreground="#8b949e",
        )
        self.btn_select.configure(state="normal")
        self.btn_run.configure(state="disabled")
        self.status_var.set("Listo")

    def ejecutar(self) -> None:
        """Quita las protecciones del archivo seleccionado."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo."
            )
            return

        self.btn_run.configure(state="disabled", text="Procesando...")
        self.status_var.set("Procesando...")
        self.update_idletasks()

        try:
            exito, resultado = unlock_logic.quitar_proteccion_excel(
                self.ruta_archivo
            )
        except Exception as error:
            exito, resultado = False, f"Error inesperado: {error}"

        if exito:
            self.status_var.set("Completado")
            if messagebox.askyesno(
                "Liberación completada",
                "Protecciones eliminadas correctamente.\n\n"
                f"Archivo: {os.path.basename(resultado)}\n\n"
                "¿Deseas abrir la ubicación del archivo?",
            ):
                self.abrir_resaltar(resultado)
        else:
            self.status_var.set("Error")
            messagebox.showerror(
                "Error de liberación",
                f"No se pudo procesar:\n{resultado}",
            )

        self.btn_run.configure(
            state="normal", text="QUITAR TODAS LAS PROTECCIONES"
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
    frame = UnlockFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
