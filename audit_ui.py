import customtkinter as ctk
from tkinter import filedialog, messagebox
import audit_logic
import os

class AuditFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""

        # --- CABECERA ---
        ctk.CTkLabel(self, text="Auditoría de Fórmulas", 
                     font=("Roboto", 28, "bold"), text_color="#9b59b6").pack(pady=(20, 5))
        ctk.CTkLabel(self, text="Detecta celdas con #REF!, #VALUE! y conexiones externas rotas.", 
                     font=("Roboto", 13)).pack(pady=(0, 20))

        # --- SELECCIÓN ---
        self.f_card = ctk.CTkFrame(self, fg_color=("#f6f8fa", "#161b22"), corner_radius=15)
        self.f_card.pack(pady=10, padx=60, fill="x")

        self.f_btns = ctk.CTkFrame(self.f_card, fg_color="transparent")
        self.f_btns.pack(pady=20)
        self.btn_select = ctk.CTkButton(self.f_btns, text="SELECCIONAR LIBRO PARA ANALIZAR", 
                                       command=self.seleccionar, fg_color="#8e44ad", height=40)
        self.btn_select.pack(side="left", padx=10)
        self.btn_clear = ctk.CTkButton(self.f_btns, text="Limpiar", command=self.limpiar_seleccion,
                                      fg_color="#e74c3c", hover_color="#c0392b", height=40, width=80)
        self.btn_clear.pack(side="left", padx=10)

        self.lbl_file = ctk.CTkLabel(self.f_card, text="Ningún archivo cargado", font=("", 11, "italic"))
        self.lbl_file.pack(pady=(0, 15))

        # --- PROGRESO Y ACCIÓN ---
        self.prog = ctk.CTkProgressBar(self, progress_color="#9b59b6")
        self.prog.pack(fill="x", padx=60, pady=10)
        self.prog.set(0)

        self.btn_run = ctk.CTkButton(self, text="GENERAR DIAGNÓSTICO", 
                                    state="disabled", command=self.ejecutar,
                                    fg_color="#9b59b6", hover_color="#8e44ad", text_color_disabled=("#bdc3c7", "#7f8c8d"),
                                    height=60, width=400, font=("Roboto", 16, "bold"))
        self.btn_run.pack(pady=20)

        # --- ÁREA DE REPORTE ---
        self.txt_reporte = ctk.CTkTextbox(self, font=("Consolas", 12), corner_radius=10)
        self.txt_reporte.pack(pady=10, padx=40, fill="both", expand=True)

    def seleccionar(self):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx *.xlsm")])
        if path:
            self.ruta_archivo = path
            self.lbl_file.configure(text=os.path.basename(path), text_color="#9b59b6")
            self.btn_run.configure(state="normal")
            self.txt_reporte.delete("1.0", "end")

    def limpiar_seleccion(self):
        self.ruta_archivo = ""
        self.lbl_file.configure(text="Ningún archivo cargado", text_color=("#57606a", "#8b949e"))
        self.btn_run.configure(state="disabled")
        self.txt_reporte.delete("1.0", "end")

    def ejecutar(self):
        self.txt_reporte.delete("1.0", "end")
        self.txt_reporte.insert("end", "Iniciando auditoría profunda...\n\n")
        self.btn_run.configure(state="disabled")
        
        success, errores, vinculos = audit_logic.auditar_formulas(self.ruta_archivo, self.prog.set)
        
        if success:
            resumen = f"AUDITORÍA FINALIZADA: {os.path.basename(self.ruta_archivo)}\n"
            resumen += "="*50 + "\n\n"
            
            # Sección de Errores
            resumen += f"ERRORES DE CÁLCULO ({len(errores)}):\n"
            if not errores:
                resumen += "   - No se detectaron errores (#REF, #VALUE, etc.)\n"
            for e in errores:
                resumen += f"   • [{e['hoja']}] Celda {e['celda']}: {e['valor']}\n"
            
            # Sección de Vínculos
            resumen += f"\nVÍNCULOS EXTERNOS ({len(vinculos)}):\n"
            if not vinculos:
                resumen += "   - El libro no depende de archivos externos.\n"
            for v in vinculos:
                resumen += f"   • [{v['hoja']}] Celda {v['celda']}: {v['formula']}\n"
            
            self.txt_reporte.insert("end", resumen)
        else:
            messagebox.showerror("Error", f"No se pudo auditar:\n{errores}")
        
        self.btn_run.configure(state="normal")