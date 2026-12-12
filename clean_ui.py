"""Interfaz del módulo de limpieza extrema."""

import os
import subprocess
import threading

import ttkbootstrap as ttk
from tkinter import filedialog, messagebox

import clean_logic
import ui_theme


class CleanFrame(ttk.Frame):
    """Frame principal para reducir el peso de libros de Excel."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de limpieza."""
        super().__init__(master, **kwargs)
        self.bandeja = ui_theme.BandejaUI(self)
        self.ruta_archivo = ""
        self.tamano_antes = 0
        self.prog_var = ttk.DoubleVar(value=0)
        color = ui_theme.PALETA["clean"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.cuerpo = ttk.Frame(self, padding=(36, 28))
        self.cuerpo.grid(row=0, column=0, sticky="nsew")

        ui_theme.crear_encabezado(
            self.cuerpo,
            "03",
            "Limpieza extrema",
            "Elimina rangos fantasma y basura invisible para reducir el peso.",
            color,
        ).pack(fill="x", pady=(0, 20))

        self.selector = ui_theme.SelectorArchivo(
            self.cuerpo,
            "1 · Archivo a optimizar",
            "Selecciona el libro pesado. El original se conserva intacto.",
            "Seleccionar Excel",
            "success",
            self.seleccionar,
            self.limpiar,
        )
        self.selector.pack(fill="x")

        tarjeta = ui_theme.Tarjeta(
            self.cuerpo,
            "2 · Optimización",
            "Se recalculan los rangos usados y se genera "
            "'nombre_LIMPIO.xlsx'.",
        )
        tarjeta.pack(fill="x", pady=12)

        acciones = ttk.Frame(tarjeta.cuerpo)
        acciones.pack(fill="x")

        self.btn_run = ttk.Button(
            acciones,
            text="Iniciar optimización",
            command=self.ejecutar,
            bootstyle="success",
            state="disabled",
            padding=(18, 10),
        )
        self.btn_run.pack(side="left")

        self.btn_prueba = ttk.Button(
            acciones,
            text="Generar archivo de prueba",
            command=self.crear_prueba,
            bootstyle="success-link",
        )
        self.btn_prueba.pack(side="right")

        self.bar = ttk.Progressbar(
            acciones,
            variable=self.prog_var,
            maximum=1.0,
            bootstyle="success",
        )

        self.estado = ui_theme.BarraEstado(self, color)
        self.estado.grid(row=1, column=0, sticky="ew", padx=36, pady=(0, 14))
        self.status_var = self.estado.var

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
        self.tamano_antes = os.path.getsize(ruta) if os.path.exists(ruta) else 0
        meta = f"{self.tamano_antes / 1024:.1f} KB · listo para optimizar"
        self.selector.mostrar(ruta, meta)
        self.btn_run.configure(state="normal")
        self.estado.set("Archivo listo para optimizar", "ok")

    def limpiar(self) -> None:
        """Limpia la selección actual."""
        self.ruta_archivo = ""
        self.selector.limpiar()
        self.btn_run.configure(state="disabled")
        self.prog_var.set(0)
        self.estado.set("Listo", "muted")

    def _mostrar_barra(self, visible: bool) -> None:
        """Muestra u oculta la barra de progreso según la actividad."""
        if visible:
            self.bar.pack(side="left", fill="x", expand=True, padx=16)
        else:
            self.bar.pack_forget()

    def crear_prueba(self) -> None:
        """Genera un archivo pesado de prueba."""
        self.btn_prueba.configure(state="disabled")
        self.estado.set("Generando archivo de prueba...", "busy")
        self._mostrar_barra(True)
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

        self.bandeja.enviar(self._fin_prueba, ruta, error)

    def _fin_prueba(self, ruta: str, error: str) -> None:
        """Actualiza la interfaz al terminar la generación de prueba."""
        self.bar.stop()
        self.bar.configure(mode="determinate")
        self.prog_var.set(0)
        self._mostrar_barra(False)
        self.btn_prueba.configure(state="normal")

        if ruta:
            self.ruta_archivo = ruta
            self.tamano_antes = (
                os.path.getsize(ruta) if os.path.exists(ruta) else 0
            )
            meta = f"{self.tamano_antes / 1024:.1f} KB · archivo de prueba"
            self.selector.mostrar(ruta, meta)
            self.btn_run.configure(state="normal")
            self.estado.set("Archivo de prueba generado", "ok")
            messagebox.showinfo(
                "Prueba creada",
                f"Se creó un archivo pesado en:\n{ruta}\n\n"
                "Úsalo para probar la limpieza.",
            )
        else:
            self.estado.set("Error al generar la prueba", "error")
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

        self.btn_run.configure(state="disabled", text="Optimizando...")
        self.btn_prueba.configure(state="disabled")
        self.prog_var.set(0)
        self.estado.set("Optimizando archivo...", "busy")
        self._mostrar_barra(True)

        hilo = threading.Thread(
            target=self._tarea_limpieza, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_limpieza(self, ruta: str) -> None:
        """Ejecuta la limpieza del libro en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.bandeja.enviar(self.prog_var.set, float(valor))

        try:
            exito, resultado = clean_logic.limpiar_excel_extremo(
                ruta, actualizar_progreso
            )
        except Exception as error:
            exito, resultado = False, str(error)

        self.bandeja.enviar(self._fin_limpieza, exito, resultado)

    def _fin_limpieza(self, exito: bool, resultado: str) -> None:
        """Muestra el resultado de la limpieza."""
        self.btn_run.configure(state="normal", text="Iniciar optimización")
        self.btn_prueba.configure(state="normal")
        self.prog_var.set(1.0)
        self._mostrar_barra(False)

        if exito:
            tamano_despues = (
                os.path.getsize(resultado) if os.path.exists(resultado) else 0
            )
            ahorrado = max(self.tamano_antes - tamano_despues, 0)
            self.estado.set(
                f"Optimización completada · ahorro {ahorrado / 1024:.1f} KB",
                "ok",
            )
            mensaje = (
                "Limpieza completada correctamente.\n\n"
                f"Archivo: {os.path.basename(resultado)}\n"
                f"Tamaño anterior: {self.tamano_antes / 1024:.1f} KB\n"
                f"Tamaño nuevo: {tamano_despues / 1024:.1f} KB\n"
                f"Ahorro: {ahorrado / 1024:.1f} KB\n\n"
                "¿Deseas abrir la ubicación del archivo?"
            )
            self.ruta_archivo = resultado
            self.tamano_antes = tamano_despues
            self.selector.mostrar(
                resultado, f"{tamano_despues / 1024:.1f} KB · archivo limpio"
            )
            if messagebox.askyesno("Éxito", mensaje):
                self.abrir_resaltar(resultado)
        else:
            self.estado.set("Error de optimización", "error")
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
    app = ttk.Window(themename=ui_theme.TEMAS["dark"])
    ui_theme.configurar_estilos()
    frame = CleanFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
