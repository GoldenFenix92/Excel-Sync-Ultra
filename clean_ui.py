import customtkinter as ctk
from tkinter import filedialog, messagebox
import clean_logic
import os
import subprocess

class CleanFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.ruta_archivo = ""

        ctk.CTkLabel(self, text="Limpieza Extrema", font=("Roboto", 28, "bold"), text_color="#2ecc71").pack(pady=(20, 5))
        ctk.CTkLabel(self, text="Reduce el peso y elimina basura invisible de tus archivos.", font=("Roboto", 13)).pack(pady=(0, 20))

        # Botón para generar archivo de prueba
        ctk.CTkButton(self, text="Generar archivo de prueba pesado", 
                     command=self.crear_prueba, fg_color="transparent", 
                     border_width=1, text_color="gray").pack(pady=5)

        self.f_card = ctk.CTkFrame(self, fg_color=("#f6f8fa", "#161b22"), corner_radius=15)
        self.f_card.pack(pady=20, padx=60, fill="x")

        self.f_btns = ctk.CTkFrame(self.f_card, fg_color="transparent")
        self.f_btns.pack(pady=20)
        self.btn_select = ctk.CTkButton(self.f_btns, text="SELECCIONAR ARCHIVO LENTO", 
                                       command=self.seleccionar, fg_color="#34495e", height=40)
        self.btn_select.pack(side="left", padx=10)
        self.btn_clear = ctk.CTkButton(self.f_btns, text="Limpiar", command=self.limpiar_seleccion,
                                      fg_color="#e74c3c", hover_color="#c0392b", height=40, width=80)
        self.btn_clear.pack(side="left", padx=10)

        self.lbl_file = ctk.CTkLabel(self.f_card, text="Esperando archivo...", font=("", 11, "italic"))
        self.lbl_file.pack(pady=(0, 15))

        self.prog = ctk.CTkProgressBar(self, progress_color="#2ecc71")
        self.prog.pack(fill="x", padx=60, pady=10)
        self.prog.set(0)

        self.btn_clean = ctk.CTkButton(self, text="INICIAR OPTIMIZACIÓN", 
                                      state="disabled", command=self.ejecutar,
                                      fg_color="#27ae60", text_color_disabled=("#bdc3c7", "#7f8c8d"),
                                      height=65, width=450, 
                                      font=("Roboto", 18, "bold"))
        self.btn_clean.pack(pady=30)

    def seleccionar(self):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if path:
            self.ruta_archivo = path
            self.lbl_file.configure(text=os.path.basename(path), text_color=("#2ecc71", "#2ecc71"))
            self.btn_clean.configure(state="normal")

    def limpiar_seleccion(self):
        self.ruta_archivo = ""
        self.lbl_file.configure(text="Esperando archivo...", text_color=("#57606a", "#8b949e"))
        self.btn_clean.configure(state="disabled")

    def crear_prueba(self):
        path = clean_logic.generar_archivo_basura()
        messagebox.showinfo("Prueba Creada", f"Se ha creado un archivo pesado en:\n{path}\n\nÚsalo para probar la limpieza.")
        self.ruta_archivo = path
        self.lbl_file.configure(text=os.path.basename(path))
        self.btn_clean.configure(state="normal")

    def ejecutar(self):
        self.btn_clean.configure(state="disabled", text="OPTIMIZANDO...")
        success, result = clean_logic.limpiar_excel_extremo(self.ruta_archivo, self.prog.set)
        
        if success:
            if messagebox.askyesno("Éxito", f"¡Limpieza completada!\nArchivo: {os.path.basename(result)}\n\n¿Abrir ubicación?"):
                self.abrir_resaltar(result)
        else:
            messagebox.showerror("Error", f"No se pudo limpiar:\n{result}")
        
        self.btn_clean.configure(state="normal", text="INICIAR OPTIMIZACIÓN")

    def abrir_resaltar(self, path):
        path = os.path.normpath(path)
        if os.name == 'nt': subprocess.run(['explorer', '/select,', path])
        else: subprocess.run(['open', os.path.dirname(path)])