import ttkbootstrap as ttk
import os
import sys
import json
from functools import partial

# Importación de módulos de interfaz
import sync_ui, unlock_ui, clean_ui, repair_ui, audit_ui
import ui_theme
from ui_theme import TEMAS, cambiar_tema, obtener_tema, es_tema_claro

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
        self.minsize(1100, 720)

        # Centrar la ventana en la pantalla antes de mostrarla
        ancho_ventana = 1250
        alto_ventana = 850
        x = (self.winfo_screenwidth() // 2) - (ancho_ventana // 2)
        y = (self.winfo_screenheight() // 2) - (alto_ventana // 2)
        self.geometry(f"{ancho_ventana}x{alto_ventana}+{x}+{y}")

        try:
            self.iconbitmap(resource_path("logo.ico"))
        except Exception:
            pass

        ui_theme.configurar_estilos(obtener_tema())

        # Configuración de redimensionamiento
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar = ttk.Frame(
            self, width=248, style="Sidebar.TFrame"
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        marca = ttk.Frame(self.sidebar, padding=(24, 26, 24, 18))
        marca.pack(fill="x")
        ttk.Label(
            marca,
            text="ExcelSync",
            font=("Roboto", 19, "bold"),
            style="Sidebar.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            marca,
            text="U L T R A   S U I T E",
            font=("Roboto", 8, "bold"),
            style="SidebarMuted.TLabel"
        ).pack(anchor="w", pady=(4, 0))

        ttk.Separator(self.sidebar, orient="horizontal").pack(
            fill="x", padx=24, pady=(0, 18)
        )

        ttk.Label(
            self.sidebar,
            text="MÓDULOS",
            font=("Roboto", 8, "bold"),
            style="SidebarMuted.TLabel"
        ).pack(anchor="w", padx=24, pady=(0, 8))

        # --- BOTONES DE NAVEGACIÓN ---
        self.btn_var = ttk.StringVar(value="sync")
        self.btns = {}

        modulos = [
            ("sync", "01   Sincronización", "primary"),
            ("unlock", "02   Liberación", "warning"),
            ("clean", "03   Limpieza", "success"),
            ("repair", "04   Reparación", "danger"),
            ("audit", "05   Auditoría", "secondary"),
        ]
        self._colores_nav = {
            nombre: estilo for nombre, _, estilo in modulos
        }

        self.nav_frame = ttk.Frame(
            self.sidebar, padding=(16, 0, 16, 0), style="Sidebar.TFrame"
        )
        self.nav_frame.pack(fill="x")

        for name, text, bootstyle in modulos:
            btn = ttk.Button(
                self.nav_frame,
                text=text,
                command=lambda n=name: self.cambiar_pagina(n),
                bootstyle=f"{bootstyle}-outline",
                padding=(12, 10),
            )
            btn.pack(fill="x", pady=2)
            self.btns[name] = btn
            self._setup_hover(btn, bootstyle)

        # --- PIE DEL SIDEBAR ---
        pie = ttk.Frame(
            self.sidebar, padding=(24, 16), style="Sidebar.TFrame"
        )
        pie.pack(side="bottom", fill="x")
        ttk.Separator(pie, orient="horizontal").pack(fill="x", pady=(0, 12))
        ttk.Label(
            pie,
            text=f"Versión {STYLES['version']}",
            font=("Roboto", 8),
            style="SidebarMuted.TLabel"
        ).pack(anchor="w")

        ttk.Separator(pie, orient="horizontal").pack(
            fill="x", pady=(12, 0)
        )
        tema_frame = ttk.Frame(pie)
        tema_frame.pack(fill="x", pady=(6, 0))
        self.var_tema = ttk.StringVar(value="Claro" if es_tema_claro() else "Oscuro")
        self.btn_tema = ttk.Button(
            tema_frame,
            textvariable=self.var_tema,
            command=self._toggle_tema,
            bootstyle="secondary-outline",
            padding=(6, 5),
        )
        self.btn_tema.pack(fill="x")

        # --- CONTENEDOR PRINCIPAL ---
        self.contenedor = ttk.Frame(self, style="Pagina.TFrame")
        self.contenedor.grid(row=0, column=1, sticky="nsew")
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

        for clave, boton in self.btns.items():
            estilo = self._colores_nav[clave] if clave == nombre else "secondary"
            boton.configure(bootstyle=f"{estilo}-outline")

    def _setup_hover(self, boton: ttk.Button, bootstyle: str) -> None:
        """Agrega efecto hover personalizado a los botones del menú."""
        estilo_normal = f"{bootstyle}-outline"
        estilo_hover = f"{bootstyle}-solid"

        def al_entrar(_event=None) -> None:
            boton.configure(bootstyle=estilo_hover)

        def al_salir(_event=None) -> None:
            boton.configure(bootstyle=estilo_normal)

        boton.bind("<Enter>", al_entrar)
        boton.bind("<Leave>", al_salir)

    def _toggle_tema(self) -> None:
        """Alterna entre tema claro y oscuro y actualiza la interfaz."""
        nuevo = TEMAS["light"] if es_tema_claro() else TEMAS["dark"]
        cambiar_tema(nuevo)
        self.var_tema.set("Claro" if es_tema_claro() else "Oscuro")
        for pagina in self.paginas.values():
            pagina.update_idletasks()
        reporte = getattr(self.paginas["audit"], "txt_reporte", None)
        if reporte is not None:
            reporte.aplicar_tema()

    def on_close(self) -> None:
        """Manejo de cierre seguro"""
        self.destroy()

if __name__ == "__main__":
    app = ExcelUltraApp()
    app.mainloop()
