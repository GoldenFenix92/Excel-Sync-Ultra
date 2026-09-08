import customtkinter as ctk
from tkinter import filedialog, messagebox
import sync_logic
import threading

class SyncFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.ruta_ext = ""; self.ruta_nat = ""
        self.h_ext = []; self.h_nat = []
        self.mapeo_widgets = []

        # --- CABECERA ---
        ctk.CTkLabel(self, text="Módulo de Sincronización", font=("Roboto", 26, "bold")).pack(pady=(10, 5))
        ctk.CTkLabel(self, text="Sincroniza datos entre Excels de forma inteligente", font=("Roboto", 12)).pack(pady=(0, 10))
        
        # --- SELECCIÓN DE ARCHIVOS ---
        f_files = ctk.CTkFrame(self)
        f_files.pack(pady=10, padx=20, fill="x")
        
        self.btn_ext = ctk.CTkButton(f_files, text="1. Origen (Archivo Nuevo)", command=lambda: self.cargar("ext"), fg_color="#34495e")
        self.btn_ext.grid(row=0, column=0, padx=10, pady=10)
        self.combo_ext = ctk.CTkComboBox(f_files, width=380); self.combo_ext.grid(row=0, column=1)
        self.btn_clear_ext = ctk.CTkButton(f_files, text="Limpiar", command=lambda: self.limpiar_seleccion("ext"), fg_color="#e74c3c", hover_color="#c0392b", width=60)
        self.btn_clear_ext.grid(row=0, column=2, padx=10)
        
        self.btn_nat = ctk.CTkButton(f_files, text="2. Destino (Archivo Local)", command=lambda: self.cargar("nat"), fg_color="#34495e")
        self.btn_nat.grid(row=1, column=0, padx=10, pady=10)
        self.combo_nat = ctk.CTkComboBox(f_files, width=380); self.combo_nat.grid(row=1, column=1)
        self.btn_clear_nat = ctk.CTkButton(f_files, text="Limpiar", command=lambda: self.limpiar_seleccion("nat"), fg_color="#e74c3c", hover_color="#c0392b", width=60)
        self.btn_clear_nat.grid(row=1, column=2, padx=10)

        self.prog_scan = ctk.CTkProgressBar(self, progress_color="#3498db")
        self.prog_scan.pack(fill="x", padx=40, pady=10); self.prog_scan.set(0)
        
        self.btn_scan = ctk.CTkButton(self, text="ANALIZAR TABLAS", command=self.iniciar_escaneo, fg_color="#2980b9", text_color_disabled=("#bdc3c7", "#7f8c8d"), font=("Roboto", 14, "bold"))
        self.btn_scan.pack(pady=5)

        # Área de Mapeo
        self.scroll = ctk.CTkScrollableFrame(self, label_text="Configuración de Mapeo y Llaves", height=320)
        self.scroll.pack(fill="both", expand=True, padx=20, pady=10)

        # --- SECCIÓN DE EJECUCIÓN (BOTÓN REFORZADO) ---
        self.prog_run = ctk.CTkProgressBar(self, progress_color="#2ecc71", height=12)
        self.prog_run.pack(fill="x", padx=60, pady=(10, 5))
        self.prog_run.set(0)

        self.btn_run = ctk.CTkButton(self, 
                                     text="INICIAR PROCESO DE ACTUALIZACIÓN", 
                                     state="disabled", 
                                     command=self.ejecutar, 
                                     fg_color="#27ae60",
                                     hover_color="#219150",
                                     text_color_disabled=("#bdc3c7", "#7f8c8d"),
                                     height=65,      # Altura profesional
                                     width=450,     # Ancho destacado
                                     font=("Roboto", 18, "bold"))
        self.btn_run.pack(pady=20)


    def cargar(self, tipo):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx *.xlsm *.xlsb")])
        if path:
            sheets = sync_logic.obtener_hojas(path)
            if tipo == "ext":
                self.ruta_ext = path
                self.combo_ext.configure(values=sheets); self.combo_ext.set(sheets[0])
            else:
                self.ruta_nat = path
                self.combo_nat.configure(values=sheets); self.combo_nat.set(sheets[0])

    def limpiar_seleccion(self, tipo):
        if tipo == "ext":
            self.ruta_ext = ""
            self.combo_ext.configure(values=[]); self.combo_ext.set("")
        else:
            self.ruta_nat = ""
            self.combo_nat.configure(values=[]); self.combo_nat.set("")
        
        # Limpiar área de mapeo
        for w in self.scroll.winfo_children(): w.destroy()
        self.mapeo_widgets = []
        self.btn_run.configure(state="disabled")
        self.prog_scan.set(0)

    def iniciar_escaneo(self):
        if not self.ruta_ext or not self.ruta_nat: return
        self.prog_scan.set(0.1)
        threading.Thread(target=self.tarea_analisis, daemon=True).start()

    def tarea_analisis(self):
        self.h_ext, _ = sync_logic.detectar_tabla_inteligente(self.ruta_ext, self.combo_ext.get())
        self.h_nat, _ = sync_logic.detectar_tabla_inteligente(self.ruta_nat, self.combo_nat.get())
        self.after(0, self.prog_scan.set, 1.0)
        self.after(0, self.dibujar_mapeo)

    def dibujar_mapeo(self):
        for w in self.scroll.winfo_children(): w.destroy()
        self.mapeo_widgets = []
        f_keys = ctk.CTkFrame(self.scroll, fg_color=("#f6f8fa", "#161b22"))
        f_keys.pack(fill="x", pady=5, padx=5)
        ctk.CTkLabel(f_keys, text="Columna Llave (Identificador Único)", font=("", 12, "bold")).pack(pady=5)
        f_k1 = ctk.CTkFrame(f_keys, fg_color="transparent"); f_k1.pack(fill="x")
        ctk.CTkLabel(f_k1, text="Llave Origen:").pack(side="left", padx=20)
        self.key_ext_ui = ctk.CTkComboBox(f_k1, values=self.h_ext, width=200); self.key_ext_ui.pack(side="right", padx=20, pady=5)
        f_k2 = ctk.CTkFrame(f_keys, fg_color="transparent"); f_k2.pack(fill="x")
        ctk.CTkLabel(f_k2, text="Llave Destino:").pack(side="left", padx=20)
        self.key_nat_ui = ctk.CTkComboBox(f_k2, values=self.h_nat, width=200); self.key_nat_ui.pack(side="right", padx=20, pady=5)

        for c_nat in self.h_nat:
            f = ctk.CTkFrame(self.scroll); f.pack(fill="x", pady=2, padx=5)
            norm_nat = sync_logic.normalizar_para_match(c_nat)
            match = next((h for h in self.h_ext if sync_logic.normalizar_para_match(h) == norm_nat), None)
            var = ctk.BooleanVar(value=True if match else False)
            ctk.CTkCheckBox(f, text="", variable=var, width=20).pack(side="left", padx=5)
            ctk.CTkLabel(f, text=c_nat, width=180, anchor="w", text_color=("#2e86c1", "#2ecc71") if match else None).pack(side="left")
            combo = ctk.CTkComboBox(f, values=self.h_ext, width=180); combo.pack(side="right", padx=5)
            if match: combo.set(match)
            self.mapeo_widgets.append({'check': var, 'dest': c_nat, 'combo_orig': combo})
        self.btn_run.configure(state="normal")

    def ejecutar(self):
        mapeo = {m['dest']: m['combo_orig'].get() for m in self.mapeo_widgets if m['check'].get()}
        self.btn_run.configure(state="disabled")
        threading.Thread(target=self.tarea_actualizar, args=(mapeo, self.key_nat_ui.get(), self.key_ext_ui.get()), daemon=True).start()

    def tarea_actualizar(self, mapeo, k_nat, k_ext):
        def update_prog(val):
            self.after(0, self.prog_run.set, val)
        res = sync_logic.procesar_actualizacion(self.ruta_nat, self.combo_nat.get(), self.ruta_ext, self.combo_ext.get(), k_nat, k_ext, mapeo, update_prog)
        self.after(0, lambda: self.finalizar(res))

    def finalizar(self, msg):
        messagebox.showinfo("Resultado", msg)
        sync_logic.abrir_archivo_final(self.ruta_nat)
        self.btn_run.configure(state="normal")