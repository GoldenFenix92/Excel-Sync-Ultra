import customtkinter as ctk
from tkinter import filedialog, messagebox
import unlock_logic
import os
import subprocess

class UnlockFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.ruta_archivo = ""

        # --- CABECERA ---
        # El color naranja #e67e22 diferencia este módulo del de sincronización
        ctk.CTkLabel(self, text="Módulo de Liberación", 
                     font=("Roboto", 28, "bold"), 
                     text_color=("#d35400", "#e67e22")).pack(pady=(20, 5))
        
        ctk.CTkLabel(self, text="Elimina protecciones de hojas y libros sin pérdida de datos.", 
                     font=("Roboto", 13)).pack(pady=(0, 20))

        # --- TARJETA DE SELECCIÓN ---
        self.f_card = ctk.CTkFrame(self, fg_color=("#f6f8fa", "#161b22"), corner_radius=15)
        self.f_card.pack(pady=10, padx=60, fill="x")

        ctk.CTkLabel(self.f_card, text="Archivo objetivo:", font=("Roboto", 12, "bold")).pack(pady=(15, 5))
        
        self.f_btns = ctk.CTkFrame(self.f_card, fg_color="transparent")
        self.f_btns.pack(pady=10)
        
        self.btn_select = ctk.CTkButton(self.f_btns, 
                                       text="SELECCIONAR EXCEL BLOQUEADO", 
                                       command=self.seleccionar_archivo, 
                                       fg_color="#34495e",
                                       hover_color="#2c3e50",
                                       height=40)
        self.btn_select.pack(side="left", padx=10)
        
        self.btn_clear = ctk.CTkButton(self.f_btns, text="Limpiar", command=self.limpiar_seleccion,
                                      fg_color="#e74c3c", hover_color="#c0392b", height=40, width=80)
        self.btn_clear.pack(side="left", padx=10)

        self.lbl_file = ctk.CTkLabel(self.f_card, text="Ningún archivo seleccionado", 
                                     text_color=("#57606a", "#8b949e"), font=("Roboto", 11, "italic"))
        self.lbl_file.pack(pady=(0, 20))

        # --- BOTÓN DE ACCIÓN PRINCIPAL (REFORZADO) ---
        self.btn_unlock = ctk.CTkButton(self, 
                                       text="QUITAR TODAS LAS PROTECCIONES", 
                                       state="disabled", 
                                       command=self.procesar,
                                       fg_color="#e67e22", 
                                       hover_color="#d35400",
                                       text_color_disabled=("#bdc3c7", "#7f8c8d"),
                                       height=65,       # Altura profesional
                                       width=450,      # Ancho para impacto visual
                                       font=("Roboto", 18, "bold"))
        self.btn_unlock.pack(pady=40)

        # --- SECCIÓN DE NOTAS TÉCNICAS ---
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(pady=10)
        
        info_text = (
            "Conserva macros (VBA) y formatos condicionales.\n"
            "Mantiene tablas dinámicas y gráficos intactos.\n"
            "Soporta .xlsx, .xlsm, .xltx, .xltm\n"
            "Crea un archivo nuevo: 'nombre_LIBERADO.ext'."
        )
        ctk.CTkLabel(info_frame, text=info_text, justify="left", 
                     font=("Roboto", 12), text_color=("#57606a", "#8b949e")).pack()

    def seleccionar_archivo(self):
        """Abre el diálogo para buscar archivos Excel soportados"""
        path = filedialog.askopenfilename(filetypes=[("Excel OpenXML", "*.xlsx *.xlsm *.xltx *.xltm")])
        if path:
            self.ruta_archivo = path
            # Mostrar solo el nombre del archivo para no saturar la UI
            self.lbl_file.configure(text=f"Seleccionado: {os.path.basename(path)}", 
                                     text_color=("#2ecc71", "#2ecc71"))
            self.btn_unlock.configure(state="normal")

    def limpiar_seleccion(self):
        self.ruta_archivo = ""
        self.lbl_file.configure(text="Ningún archivo seleccionado", text_color=("#57606a", "#8b949e"))
        self.btn_unlock.configure(state="disabled")

    def procesar(self):
        """Ejecuta la lógica de limpieza y maneja la respuesta"""
        # Desactivar botón durante el proceso
        self.btn_unlock.configure(state="disabled", text="PROCESANDO...")
        self.update()

        success, result = unlock_logic.quitar_proteccion_excel(self.ruta_archivo)
        
        if success:
            # Notificación con opción de abrir
            respuesta = messagebox.askyesno("¡Éxito!", 
                f"Protecciones eliminadas correctamente.\n\n"
                f"Archivo: {os.path.basename(result)}\n\n"
                "¿Deseas abrir la carpeta y ver el archivo?")
            
            if respuesta:
                self.abrir_y_resaltar(result)
        else:
            messagebox.showerror("Error de Liberación", f"No se pudo procesar:\n{result}")
        
        # Restaurar botón
        self.btn_unlock.configure(state="normal", text="QUITAR TODAS LAS PROTECCIONES")

    def abrir_y_resaltar(self, path):
        """
        Abre el explorador de archivos de Windows y selecciona 
        automáticamente el archivo recién creado.
        """
        path = os.path.normpath(path)
        try:
            if os.name == 'nt': # Windows
                # El comando /select resalta el archivo específico en la carpeta
                subprocess.run(['explorer', '/select,', path])
            else: # Mac o Linux (Abre la carpeta contenedora)
                subprocess.run(['open', os.path.dirname(path)])
        except Exception as e:
            messagebox.showwarning("Aviso", f"No se pudo abrir la carpeta automáticamente:\n{e}")

if __name__ == "__main__":
    # Prueba rápida de la interfaz
    root = ctk.CTk()
    app = UnlockFrame(root)
    app.pack(fill="both", expand=True)
    root.mainloop()