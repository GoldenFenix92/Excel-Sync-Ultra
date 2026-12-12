"""Interfaz del módulo de auditoría de fórmulas."""

import os
import threading
from tkinter import filedialog, messagebox

import ttkbootstrap as ttk

import audit_logic
import ui_theme


class AuditFrame(ttk.Frame):
    """Frame principal para auditar fórmulas y vínculos externos."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de auditoría."""
        super().__init__(master, **kwargs)
        self.bandeja = ui_theme.BandejaUI(self)
        self.ruta_archivo = ""
        self.prog_var = ttk.DoubleVar(value=0)
        color = ui_theme.PALETA["audit"]

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.cuerpo = ttk.Frame(self, padding=(36, 28))
        self.cuerpo.grid(row=0, column=0, sticky="nsew")

        ui_theme.crear_encabezado(
            self.cuerpo,
            "05",
            "Auditoría de fórmulas",
            "Detecta errores de cálculo y vínculos externos rotos.",
            color,
        ).pack(fill="x", pady=(0, 20))

        self.selector = ui_theme.SelectorArchivo(
            self.cuerpo,
            "1 · Libro a analizar",
            "La auditoría es de solo lectura: no modifica el archivo.",
            "Seleccionar libro",
            "secondary",
            self.seleccionar,
            self.limpiar,
        )
        self.selector.pack(fill="x")

        tarjeta_filtros = ui_theme.Tarjeta(
            self.cuerpo,
            "2 · Categorías",
            "Activa o desactiva los tipos de hallazgos del reporte.",
        )
        tarjeta_filtros.pack(fill="x", pady=12)

        filtros = ttk.Frame(tarjeta_filtros.cuerpo)
        filtros.pack(fill="x")

        self.var_ref = ttk.BooleanVar(value=True)
        ttk.Checkbutton(
            filtros,
            text="Errores #REF!",
            variable=self.var_ref,
            bootstyle="secondary",
            padding=(2, 2),
        ).pack(side="left", padx=(0, 8))

        self.var_value = ttk.BooleanVar(value=True)
        ttk.Checkbutton(
            filtros,
            text="Errores #VALUE!",
            variable=self.var_value,
            bootstyle="secondary",
            padding=(2, 2),
        ).pack(side="left", padx=(0, 8))

        self.var_external = ttk.BooleanVar(value=True)
        ttk.Checkbutton(
            filtros,
            text="Vínculos externos",
            variable=self.var_external,
            bootstyle="secondary",
            padding=(2, 2),
        ).pack(side="left")

        tarjeta_reporte = ui_theme.Tarjeta(
            self.cuerpo, "3 · Diagnóstico"
        )
        tarjeta_reporte.pack(fill="both", expand=True)

        barra_acciones = ttk.Frame(tarjeta_reporte.cuerpo)
        barra_acciones.pack(fill="x", pady=(0, 10))

        self.btn_run = ttk.Button(
            barra_acciones,
            text="Generar diagnóstico",
            command=self.ejecutar,
            bootstyle="secondary",
            state="disabled",
            padding=(18, 10),
        )
        self.btn_run.pack(side="left")

        self.bar = ttk.Progressbar(
            barra_acciones,
            variable=self.prog_var,
            maximum=1.0,
            bootstyle="secondary",
        )

        self.txt_reporte = ui_theme.crear_area_reporte(
            tarjeta_reporte.cuerpo, altura=12
        )
        self.txt_reporte.pack(fill="both", expand=True)

        self.estado = ui_theme.BarraEstado(self, color)
        self.estado.grid(row=1, column=0, sticky="ew", padx=36, pady=(0, 14))
        self.status_var = self.estado.var

    def seleccionar(self) -> None:
        """Selecciona el libro a auditar."""
        ruta = filedialog.askopenfilename(
            filetypes=[
                ("Excel OpenXML", "*.xlsx *.xlsm"),
                ("Todos los archivos", "*.*"),
            ]
        )
        if not ruta:
            return

        self.ruta_archivo = ruta
        try:
            tamano = os.path.getsize(ruta) / 1024
            meta = f"{tamano:.1f} KB · listo para auditar"
        except OSError:
            meta = "Listo para auditar"

        self.selector.mostrar(ruta, meta)
        self.btn_run.configure(state="normal")
        self.txt_reporte.delete("1.0", "end")
        self.estado.set("Archivo listo para auditar", "ok")

    def limpiar(self) -> None:
        """Limpia la selección y el reporte."""
        self.ruta_archivo = ""
        self.selector.limpiar()
        self.btn_run.configure(state="disabled")
        self.prog_var.set(0)
        self.txt_reporte.delete("1.0", "end")
        self.estado.set("Listo", "muted")

    def _mostrar_barra(self, visible: bool) -> None:
        """Muestra u oculta la barra de progreso según la actividad."""
        if visible:
            self.bar.pack(side="left", fill="x", expand=True, padx=(14, 0))
        else:
            self.bar.pack_forget()

    def ejecutar(self) -> None:
        """Ejecuta la auditoría en un hilo separado."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo."
            )
            return

        ruta = self.ruta_archivo
        self.btn_run.configure(state="disabled", text="Auditando...")
        self.prog_var.set(0)
        self.txt_reporte.delete("1.0", "end")
        self.txt_reporte.insert("end", "Escaneando archivo...\n")
        self.estado.set("Auditoría en progreso...", "busy")
        self._mostrar_barra(True)

        hilo = threading.Thread(
            target=self._tarea_auditoria, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_auditoria(self, ruta: str) -> None:
        """Ejecuta la auditoría en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.bandeja.enviar(self.prog_var.set, float(valor))

        try:
            exito, errores, vinculos = audit_logic.auditar_formulas(
                ruta, actualizar_progreso
            )
        except Exception as error:
            exito, errores, vinculos = False, str(error), []

        self.bandeja.enviar(self._fin_auditoria, exito, errores, vinculos)

    def _fin_auditoria(
        self,
        exito: bool,
        errores: list[dict] | str,
        vinculos: list[dict],
    ) -> None:
        """Muestra el reporte de auditoría."""
        self.btn_run.configure(state="normal", text="Generar diagnóstico")
        self.prog_var.set(1.0)
        self._mostrar_barra(False)

        if not exito:
            self.estado.set("Error de auditoría", "error")
            messagebox.showerror("Error", f"No se pudo auditar:\n{errores}")
            self.txt_reporte.insert("end", f"Error: {errores}\n")
            return

        errores_visibles = []
        for error in errores:
            valor = str(error.get("valor", ""))
            if "#REF!" in valor and not self.var_ref.get():
                continue
            if "#VALUE!" in valor and not self.var_value.get():
                continue
            errores_visibles.append(error)

        vinculos_visibles = vinculos if self.var_external.get() else []

        resumen = (
            f"AUDITORÍA FINALIZADA: {os.path.basename(self.ruta_archivo)}\n"
            + "=" * 60
            + "\n\n"
        )
        resumen += f"ERRORES DE CÁLCULO ({len(errores_visibles)}):\n"
        if not errores_visibles:
            resumen += "   - No se detectaron errores en las categorías seleccionadas.\n"
        for error in errores_visibles:
            resumen += (
                f"   - [{error['hoja']}] Celda {error['celda']}: "
                f"{error['valor']}\n"
            )

        resumen += f"\nVÍNCULOS EXTERNOS ({len(vinculos_visibles)}):\n"
        if not vinculos_visibles:
            resumen += "   - No se detectaron vínculos externos.\n"
        for vinculo in vinculos_visibles:
            resumen += (
                f"   - [{vinculo['hoja']}] Celda {vinculo['celda']}: "
                f"{vinculo['formula']}\n"
            )

        self.txt_reporte.delete("1.0", "end")
        self.txt_reporte.insert("end", resumen)
        self.estado.set(
            f"Auditoría completada · {len(errores_visibles)} errores, "
            f"{len(vinculos_visibles)} vínculos",
            "ok",
        )


if __name__ == "__main__":
    app = ttk.Window(themename=ui_theme.TEMAS["dark"])
    ui_theme.configurar_estilos()
    frame = AuditFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
