"""Interfaz del módulo de auditoría de fórmulas."""

import os
import threading
from tkinter import filedialog, messagebox, scrolledtext

import ttkbootstrap as ttk

import audit_logic


class AuditFrame(ttk.Frame):
    """Frame principal para auditar fórmulas y vínculos externos."""

    def __init__(self, master: object, **kwargs: object) -> None:
        """Inicializa la interfaz de auditoría."""
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""
        self.prog_var = ttk.DoubleVar(value=0)

        # --- CABECERA ---
        ttk.Label(
            self,
            text="Auditoría de Fórmulas",
            font=("Roboto", 28, "bold"),
            foreground="#9b59b6",
        ).pack(pady=(20, 5))
        ttk.Label(
            self,
            text="Detecta celdas con #REF!, #VALUE! y conexiones externas rotas.",
            font=("Roboto", 13),
        ).pack(pady=(0, 20))

        # --- SELECCIÓN ---
        self.f_card = ttk.LabelFrame(self, text="Libro a analizar", padding=15)
        self.f_card.pack(pady=10, padx=60, fill="x")

        self.lbl_path = ttk.Label(self.f_card, text="Sin archivo seleccionado")
        self.lbl_path.pack(pady=(0, 10))

        self.f_btns = ttk.Frame(self.f_card)
        self.f_btns.pack(pady=5)

        self.btn_select = ttk.Button(
            self.f_btns,
            text="SELECCIONAR LIBRO PARA ANALIZAR",
            command=self.seleccionar,
            bootstyle="secondary",
        )
        self.btn_select.pack(side="left", padx=10)

        self.btn_clear = ttk.Button(
            self.f_btns,
            text="Limpiar",
            command=self.limpiar,
            bootstyle="danger-link",
        )
        self.btn_clear.pack(side="left", padx=10)

        # --- TIPOS DE ERROR ---
        self.f_check = ttk.LabelFrame(
            self, text="Tipos de errores a detectar", padding=15
        )
        self.f_check.pack(pady=10, padx=30, fill="x")

        self.var_ref = ttk.BooleanVar(value=True)
        ttk.Checkbutton(
            self.f_check,
            text="Detectar #REF!",
            variable=self.var_ref,
            bootstyle="secondary-round-toggle",
        ).pack(side="left", padx=(0, 20))

        self.var_value = ttk.BooleanVar(value=True)
        ttk.Checkbutton(
            self.f_check,
            text="Detectar #VALUE!",
            variable=self.var_value,
            bootstyle="secondary-round-toggle",
        ).pack(side="left", padx=(0, 20))

        self.var_external = ttk.BooleanVar(value=True)
        ttk.Checkbutton(
            self.f_check,
            text="Detectar enlaces externos rotos",
            variable=self.var_external,
            bootstyle="secondary-round-toggle",
        ).pack(side="left")

        # --- PROGRESO Y ACCIÓN ---
        self.bar = ttk.Progressbar(
            self,
            variable=self.prog_var,
            maximum=1.0,
            bootstyle="secondary-striped",
            length=480,
        )
        self.bar.pack(pady=15)

        self.btn_run = ttk.Button(
            self,
            text="GENERAR DIAGNÓSTICO",
            command=self.ejecutar,
            bootstyle="secondary",
            state="disabled",
            width=300,
        )
        self.btn_run.pack(pady=5)

        # --- ÁREA DE REPORTE ---
        ttk.Label(
            self,
            text="Reporte de auditoría:",
            font=("Roboto", 12, "bold"),
        ).pack(anchor="w", padx=30, pady=(10, 5))

        self.txt_reporte = scrolledtext.ScrolledText(
            self,
            wrap="word",
            height=14,
            font=("Consolas", 10),
        )
        self.txt_reporte.pack(fill="both", expand=True, padx=30, pady=(0, 10))
        self.txt_reporte.configure(background="#2d2d2d", foreground="#c9d1d9")

        self.status_var = ttk.StringVar(value="Listo")
        ttk.Label(
            self,
            textvariable=self.status_var,
            bootstyle="secondary",
        ).pack(side="bottom", pady=5)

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
        self.lbl_path.configure(
            text=os.path.basename(ruta), foreground="#9b59b6"
        )
        self.btn_select.configure(state="disabled")
        self.btn_run.configure(state="normal")
        self.txt_reporte.delete("1.0", "end")
        self.status_var.set("Archivo listo para auditar")

    def limpiar(self) -> None:
        """Limpia la selección y el reporte."""
        self.ruta_archivo = ""
        self.lbl_path.configure(text="Sin archivo seleccionado", foreground="#8b949e")
        self.btn_select.configure(state="normal")
        self.btn_run.configure(state="disabled")
        self.prog_var.set(0)
        self.txt_reporte.delete("1.0", "end")
        self.status_var.set("Listo")

    def ejecutar(self) -> None:
        """Ejecuta la auditoría en un hilo separado."""
        if not self.ruta_archivo:
            messagebox.showwarning(
                "Advertencia", "Debe seleccionar un archivo."
            )
            return

        ruta = self.ruta_archivo
        self.btn_run.configure(state="disabled", text="AUDITANDO...")
        self.btn_select.configure(state="disabled")
        self.prog_var.set(0)
        self.txt_reporte.delete("1.0", "end")
        self.txt_reporte.insert("end", "Escaneando archivo...\n")
        self.status_var.set("Auditoría en progreso...")

        hilo = threading.Thread(
            target=self._tarea_auditoria, args=(ruta,), daemon=True
        )
        hilo.start()

    def _tarea_auditoria(self, ruta: str) -> None:
        """Ejecuta la auditoría en segundo plano."""
        def actualizar_progreso(valor: float) -> None:
            """Refleja el avance del proceso en la barra."""
            self.after(0, self.prog_var.set, float(valor))

        try:
            exito, errores, vinculos = audit_logic.auditar_formulas(
                ruta, actualizar_progreso
            )
        except Exception as error:
            exito, errores, vinculos = False, str(error), []

        self.after(0, self._fin_auditoria, exito, errores, vinculos)

    def _fin_auditoria(
        self,
        exito: bool,
        errores: list[dict] | str,
        vinculos: list[dict],
    ) -> None:
        """Muestra el reporte de auditoría."""
        self.btn_run.configure(state="normal", text="GENERAR DIAGNÓSTICO")
        self.prog_var.set(1.0)

        if not exito:
            self.status_var.set("Error")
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
        self.status_var.set("Auditoría completada")


if __name__ == "__main__":
    app = ttk.Window(themename="darkly")
    frame = AuditFrame(app)
    frame.pack(fill="both", expand=True)
    app.mainloop()
