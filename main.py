import ttkbootstrap as ttk
import os
import sys
import json

# Importación de módulos de interfaz
import sync_ui, unlock_ui, clean_ui, repair_ui, audit_ui

# Ruta de recursos compatible con PyInstaller (onedir/onefile)
def resource_path(nombre: str) -> str:
    """Devuelve la ruta absoluta de un recurso empaquetado o local."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, nombre)

# Cargar configuración de estilos
def load_styles() -> dict:
    """Carga styles.json o devuelve la configuración por defecto."""
    try:
        with open(resource_path("styles.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "version": "3.0.0",
            "theme": "darkly",
            "bootstyle": {
                "sync": "primary",
                "unlock": "warning",
                "clean": "success",
                "repair": "danger",
                "audit": "secondary"
            },
            "colors": {}
        }

STYLES = load_styles()

class ExcelUltraApp(ttk.Window):
    """Ventana principal de ExcelSync Ultra."""

    def __init__(self) -> None:
        """Inicializa la ventana, la navegación y los módulos."""
        # Inicializar con tema ttkbootstrap
        super().__init__(themename=STYLES.get("theme", "darkly"))
        
        self.title(f"ExcelSync Ultra Suite v{STYLES['version']}")
        self.geometry("1250x850")
        self.minsize(1100, 720)

        try:
            self.iconbitmap(resource_path("logo.ico"))
        except Exception:
            pass

        # Configuración de redimensionamiento
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # --- SIDEBAR ---
        self.sidebar = ttk.Frame(self, width=260)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo/Title
        ttk.Label(
            self.sidebar, 
            text="EXCEL ULTRA",
            font=("Roboto", 24, "bold"),
            foreground="#c9d1d9"
        ).pack(pady=(30, 40))
        
        # --- BOTONES DE NAVEGACIÓN ---
        self.btn_var = ttk.StringVar(value="sync")
        self.btns = {}
        
        modulos = [
            ("sync", "Sincronización", "primary"),
            ("unlock", "Liberación", "warning"),
            ("clean", "Limpieza", "success"),
            ("repair", "Reparación", "danger"),
            ("audit", "Auditoría", "secondary"),
        ]
        
        self.nav_frame = ttk.Frame(self.sidebar)
        self.nav_frame.pack(fill="both", expand=True, padx=20)
        
        for name, text, bootstyle in modulos:
            btn = ttk.Radiobutton(
                self.nav_frame,
                text=text,
                variable=self.btn_var,
                value=name,
                command=lambda n=name: self.cambiar_pagina(n),
                bootstyle=bootstyle
            )
            btn.pack(fill="x", pady=5, padx=10)
            self.btns[name] = btn
        
        # --- CONTENEDOR PRINCIPAL ---
        self.contenedor = ttk.Frame(self)
        self.contenedor.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.contenedor.grid_columnconfigure(0, weight=1)
        self.contenedor.grid_rowconfigure(0, weight=1)
        
        # --- CARGA DE PÁGINA INICIAL ---
        self.paginas = {}
        self.cargar_paginas()
        self.cambiar_pagina("sync")
        
        # Manejo de cierre
        self.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def cargar_paginas(self) -> None:
        """Crea todas las páginas una sola vez para conservar su estado."""
        self.paginas = {
            "sync": sync_ui.SyncFrame(self.contenedor),
            "unlock": unlock_ui.UnlockFrame(self.contenedor),
            "clean": clean_ui.CleanFrame(self.contenedor),
            "repair": repair_ui.RepairFrame(self.contenedor),
            "audit": audit_ui.AuditFrame(self.contenedor),
        }
        for pagina in self.paginas.values():
            pagina.pack(fill="both", expand=True)
            pagina.pack_forget()

    def cambiar_pagina(self, nombre: str) -> None:
        """Muestra la página seleccionada sin recrearla."""
        for pagina in self.paginas.values():
            pagina.pack_forget()
        self.paginas[nombre].pack(fill="both", expand=True)
        self.btn_var.set(nombre)
    
    def on_close(self) -> None:
        """Manejo de cierre seguro"""
        self.destroy()

if __name__ == "__main__":
    app = ExcelUltraApp()
    app.mainloop()