import customtkinter as ctk
from tkinter import filedialog, messagebox
import repair_logic
import os
import subprocess

class RepairFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""

        # --- CABECERA ---
        ctk.CTkLabel(self, text="Recuperación y Reparación", 
                     font=("Roboto", 28, "bold"), text_color="#e74c3c").pack(pady=(20, 5))
        ctk.CTkLabel(self, text="Extrae datos de archivos dañados o convierte formatos antiguos.", 
                     font=("Roboto", 13)).pack(pady=(0, 20))

        # --- PANEL DE SELECCIÓN ---
        self.f_card = ctk.CTkFrame(self, fg_color=("#f9ebea", "#2c1a1a"), corner_radius=15)
        self.f_card.pack(pady=10, padx=60, fill="x")

        self.btn_select = ctk.CTkButton(self.f_card, text="🚑 SELECCIONAR ARCHIVO DAÑADO", 
                                       command=self.seleccionar, fg_color="#c0392b", height=40)
        self.btn_select.pack(pady=20)

        self.lbl_file = ctk.CTkLabel(self.f_card, text="Esperando archivo...", font=("", 11, "italic"))
        self.lbl_file.pack(pady=(0, 15))

        # --- OPCIONES DE RESCATE ---
        self.prog = ctk.CTkProgressBar(self, progress_color="#e74c3c")
        self.prog.pack(fill="x", padx=60, pady=10); self.prog.set(0)

        # Botón Principal de Rescate
        self.btn_rescue = ctk.CTkButton(self, text="🆘 INICIAR EXTRACCIÓN DE DATOS", 
                                       state="disabled", command=self.ejecutar_rescate,
                                       fg_color="#e74c3c", hover_color="#c0392b",
                                       height=65, width=450, font=("Roboto", 18, "bold"))
        self.btn_rescue.pack(pady=20)

        # Botón secundario de conversión
        self.btn_convert = ctk.CTkButton(self, text="🔄 Convertir .xls / .csv a .xlsx", 
                                        command=self.ejecutar_conversion,
                                        fg_color="transparent", border_width=1,
                                        text_color=("black", "white"), height=35)
        self.btn_convert.pack(pady=5)

    def seleccionar(self):
        path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls *.csv *.xlsm")])
        if path:
            self.ruta_archivo = path
            self.lbl_file.configure(text=os.path.basename(path), text_color="#e74c3c")
            self.btn_rescue.configure(state="normal")

    def ejecutar_rescate(self):
        self.btn_rescue.configure(state="disabled", text="RESCATANDO...")
        success, result = repair_logic.rescatar_datos_crudos(self.ruta_archivo, self.prog.set)
        
        if success:
            if messagebox.askyesno("Rescate Exitoso", f"Se han extraído los datos en un nuevo archivo.\n\n¿Abrir ubicación?"):
                self.abrir_resaltar(result)
        else:
            messagebox.showerror("Fallo de Rescate", f"No se pudo recuperar la información:\n{result}")
        
        self.btn_rescue.configure(state="normal", text="🆘 INICIAR EXTRACCIÓN DE DATOS")

    def ejecutar_conversion(self):
        path = filedialog.askopenfilename(filetypes=[("Formatos Antiguos/Planos", "*.xls *.csv")])
        if path:
            success, result = repair_logic.convertir_a_xlsx(path)
            if success:
                messagebox.showinfo("Éxito", "Archivo convertido a .xlsx moderno.")
                self.abrir_resaltar(result)

    def abrir_resaltar(self, path):
        path = os.path.normpath(path)
        if os.name == 'nt': subprocess.run(['explorer', '/select,', path])
        else: subprocess.run(['open', os.path.dirname(path)])