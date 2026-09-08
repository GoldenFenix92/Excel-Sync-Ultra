import customtkinter as ctk
from tkinter import messagebox
import os
import sys
import json

# Importación de módulos de interfaz
import sync_ui, unlock_ui, clean_ui, repair_ui, audit_ui

class ExcelUltraApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- CONFIGURACIÓN DE VENTANA ---
        self.title("ExcelSync Ultra Suite v2.0")
        self.geometry("1250x850")
        ctk.set_appearance_mode("dark")
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR (Paleta Plateado Metalizado en modo Light) ---
        # Color Light: #e5e7eb (Plateado) | Color Dark: #1a1a1a (Gris Profundo)
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=("#f6f8fa", "#161b22"))
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="EXCEL ULTRA", 
                     font=("Roboto", 24, "bold"),
                     text_color=("#24292f", "#c9d1d9")).pack(pady=(30, 40))

        # --- BOTONES DE NAVEGACIÓN ---
        self.btns = {}
        modulos = [
            ("Sincronización", "sync"), 
            ("Liberación", "unlock"), 
            ("Limpieza", "clean"), 
            ("Recuperación", "repair"), 
            ("Auditoría", "audit")
        ]
        
        for texto, id_mod in modulos:
            btn = ctk.CTkButton(self.sidebar, text=texto, anchor="w", 
                                fg_color="transparent",
                                text_color=("#24292f", "#c9d1d9"), 
                                height=45,
                                font=("Roboto", 14),
                                command=lambda m=id_mod: self.cambiar_modulo(m))
            btn.pack(pady=5, padx=15, fill="x")
            self.btns[id_mod] = btn

        # --- SECCIÓN INFERIOR DEL SIDEBAR (Manual, Créditos y Tema) ---
        self.footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.footer.pack(side="bottom", pady=20, padx=20, fill="x")

        # Botón Manual de Usuario
        self.btn_manual = ctk.CTkButton(self.footer, text="Manual de Usuario", 
                                       fg_color=("#9ca3af", "#34495e"), 
                                       hover_color=("#4b5563", "#2c3e50"),
                                       text_color="white",
                                       height=35,
                                       font=("Roboto", 13, "bold"),
                                       command=self.ver_manual)
        self.btn_manual.pack(pady=(0, 15), fill="x")

        # Botón Créditos
        self.btn_creditos = ctk.CTkButton(self.footer, text="Créditos del Desarrollador", 
                                         fg_color="transparent", 
                                         text_color=("#4b5563", "#bdc3c7"), 
                                         command=self.ver_creditos)
        self.btn_creditos.pack(pady=(0, 10))

        # Botón Cambio de Tema
        self.btn_tema = ctk.CTkButton(self.footer, text="Cambiar Tema", 
                                     command=self.toggle_tema,
                                     fg_color=("#d0d7de", "#30363d"),
                                     text_color=("#24292f", "#c9d1d9"),
                                     height=32)
        self.btn_tema.pack(fill="x")

        # --- CONTENEDOR PRINCIPAL ---
        # Corregido: Usamos sólidos en ambos para evitar el ValueError de transparencia
        self.contenedor = ctk.CTkFrame(self, fg_color=("#ffffff", "#0d1117"))
        self.contenedor.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        self.cambiar_modulo("sync")

    def toggle_tema(self):
        nuevo_modo = "light" if ctk.get_appearance_mode() == "Dark" else "dark"
        ctk.set_appearance_mode(nuevo_modo)

    def ver_manual(self):
        texto_manual = (
            "GUÍA RÁPIDA DE EXCELSYNC ULTRA\n"
            "----------------------------------\n\n"
            "1. SINCRONIZACIÓN:\n"
            "   Cruza datos entre dos libros. Selecciona 'Origen' (datos nuevos) y "
            "'Destino' (tu plantilla) para actualizar automáticamente.\n\n"
            "2. LIBERACIÓN:\n"
            "   Elimina protecciones de hojas y libros mediante modificación directa "
            "del XML. Genera un nuevo archivo editable sin pedir contraseña.\n\n"
            "3. LIMPIEZA EXTREMA:\n"
            "   Reduce drásticamente el peso de archivos 'inflados' eliminando rangos "
            "fantasmas, filas vacías invisibles y objetos ocultos.\n\n"
            "4. RECUPERACIÓN FORENSE:\n"
            "   Extrae datos crudos directamente de la estructura interna del archivo. "
            "Úsalo cuando Excel te dé error de archivo corrupto y no abra.\n\n"
            "5. AUDITORÍA:\n"
            "   Analiza fórmulas en busca de errores (#REF!, #VALUE!) y detecta "
            "vínculos a archivos externos que podrían estar rotos.\n\n"
            "NOTA: El sistema siempre genera un archivo nuevo para no alterar el original."
        )
        messagebox.showinfo("Manual de Usuario v2.0", texto_manual)

    def ver_creditos(self):
        messagebox.showinfo("Acerca del Desarrollador", 
            "ExcelSync Ultra Suite v2.0\n"
            "----------------------------\n"
            "Desarrollado por:\n"
            "Eliel Asarael Velázquez Viramontes\n\n"
            "PROPÓSITO GENERAL DE LA SUITE:\n\n"
            "ExcelSync Ultra es una herramienta avanzada de mantenimiento y manipulación de "
            "archivos Excel (.xlsx, .xlsm) diseñada para profesionales del manejo de datos. "
            "Su objetivo principal es resolver los problemas críticos que la aplicación de "
            "Excel no puede manejar nativamente, utilizando técnicas de bajo nivel como la "
            "modificación directa de XML, la extracción forense de datos y algoritmos de "
            "normalización.\n\n"
            "Proporciona una solución integral para la sincronización segura, la eliminación "
            "de bloqueos de hojas, la optimización extrema del peso del archivo, la "
            "recuperación de datos de archivos corruptos y la auditoría de fórmulas rojas, "
            "todo centralizado en una interfaz moderna y eficiente."
        )

    def cambiar_modulo(self, nombre):
        # Limpiar contenedor actual
        for w in self.contenedor.winfo_children(): 
            w.destroy()
            
        try:
            with open("styles.json", "r", encoding="utf-8") as f:
                colores = json.load(f).get("theme", {})
        except FileNotFoundError:
            colores = {
                "sync": "#3498db", "unlock": "#e67e22", 
                "clean": "#2ecc71", "repair": "#e74c3c", 
                "audit": "#9b59b6"
            }
        
        # Resetear estilos de botones (Estilo metalizado para no seleccionados)
        for k, b in self.btns.items(): 
            b.configure(fg_color="transparent", text_color=("#24292f", "#c9d1d9"))
            
        # Resaltar botón activo
        self.btns[nombre].configure(fg_color=colores[nombre], text_color="white")
        
        # Mapeo de clases de interfaz
        frames = {
            "sync": sync_ui.SyncFrame, 
            "unlock": unlock_ui.UnlockFrame, 
            "clean": clean_ui.CleanFrame, 
            "repair": repair_ui.RepairFrame, 
            "audit": audit_ui.AuditFrame
        }
        
        frame = frames[nombre](self.contenedor)
        frame.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = ExcelUltraApp()
    app.mainloop()