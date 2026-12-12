"""Interfaz del módulo de liberación de protecciones."""

import os
import subprocess

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import ui_theme
import unlock_logic


class UnlockFrame(ttk.Frame):
    """Frame principal para quitar protecciones de hojas y libros."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de liberación."""
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""
        color = ui_theme.PALETA["unlock"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.cuerpo = ttk.Frame(self, padding=(36, 28))
        self.cuerpo.grid(row=0, column=0, sticky="nsew")

        ui_theme.crear_encabezado(
            self.cuerpo,
            "02",
            "Liberación de protecciones",
            "Retira la protección de hojas y libros sin alterar el contenido.",
            color,
        ).pack(fill="x", pady=(0, 20))

        self.selector = ui_theme.SelectorArchivo(
            self.cuerpo,
            "1 · Archivo objetivo",
            "Selecciona el libro bloqueado. Se generará una copia liberada.",
            "Seleccionar Excel",
            "warning",
            self.seleccionar,
            self.limpiar,
        )
        self.selector.pack(fill="x")

        tarjeta_garantias = ui_theme.Tarjeta(
            self.cuerpo, "2 · Qué se conserva"
        )
        tarjeta_garantias.pack(fill="x", pady=12)
        for linea in (
            "Macros (VBA) y formatos condicionales.",
            "Tablas dinámicas, gráficos y estilos originales.",
            "El archivo original nunca se modifica.",
            "Formatos admitidos: .xlsx, .xlsm, .xltx, .xltm.",
        ):
            ttk.Label(
                tarjeta_garantias.cuerpo,
                text=f"·   {linea}",
                style="Tenue.TLabel",
            ).pack(anchor="w", pady=1)

        tarjeta_ejecucion = ui_theme.Tarjeta(
            self.cuerpo, "3 · Ejecución"
        )
        tarjeta_ejecucion.pack(fill="x", pady=(0, 12))

        self.btn_run = ttk.Button(
            tarjeta_ejecucion.cuerpo,
            text="Quitar todas las protecciones",
            command=self.ejecutar,
            bootstyle="warning",
            state="disabled",
            padding=(18, 10),
        )
        self.btn_run.pack(anchor="w")
        ttk.Label(
            tarjeta_ejecucion.cuerpo,
            text="El resultado se guarda como 'nombre_LIBERADO.ext'.",
            style="Caption.TLabel",
        ).pack(anchor="w", pady=(10, 0))

        self.estado = ui_theme.BarraEstado(self, color)
        self.estado.grid(row=1, column=0, sticky="ew", padx=36, pady=(0, 14))
        self.status_var = self.estado.var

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
        try:
            tamano = os.path.getsize(ruta) / 1024
            meta = f"{tamano:.1f} KB · listo para liberar"
        except OSError:
            meta = "Listo para liberar"

        self.selector.mostrar(ruta, meta)
        self.btn_run.configure(state="normal")
        self.estado.set("Archivo listo para liberar", "ok")

    def limpiar(self) -> None:
        """Limpia la selección actual."""
        self.ruta_archivo = ""
        self.selector.limpiar()
        self.btn_run.configure(state="disabled")
        self.estado.set("Listo", "muted")

    def ejecutar(self) -> None:
        """Quita las protecciones del archivo seleccionado."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo."
            )
            return

        self.btn_run.configure(state="disabled", text="Procesando...")
        self.estado.set("Quitando protecciones...", "busy")
        self.update_idletasks()

        try:
            exito, resultado = unlock_logic.quitar_proteccion_excel(
                self.ruta_archivo
            )
        except Exception as error:
            exito, resultado = False, f"Error inesperado: {error}"

        if exito:
            self.estado.set("Liberación completada", "ok")
            if messagebox.askyesno(
                "Liberación completada",
                "Protecciones eliminadas correctamente.\n\n"
                f"Archivo: {os.path.basename(resultado)}\n\n"
                "¿Deseas abrir la ubicación del archivo?",
            ):
                self.abrir_resaltar(resultado)
        else:
            self.estado.set("Error de liberación", "error")
            messagebox.showerror(
                "Error de liberación",
                f"No se pudo procesar:\n{resultado}",
            )

        self.btn_run.configure(
            state="normal", text="Quitar todas las protecciones"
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
    frame = UnlockFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
