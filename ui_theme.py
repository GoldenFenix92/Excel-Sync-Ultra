"""Sistema de diseño compartido para la interfaz de ExcelSync Ultra.

Centraliza tipografía, espaciado y componentes para que los cinco módulos
mantengan la misma jerarquía visual sin duplicar estilos.
"""

import os
import tkinter as tk
from collections.abc import Callable

import ttkbootstrap as ttk

PALETA = {
    "sync": "#3498db",
    "unlock": "#e67e22",
    "clean": "#2ecc71",
    "repair": "#e74c3c",
    "audit": "#9b59b6",
}

TEXTO = "#c9d1d9"
TENUE = "#8b949e"
EXITO = "#2ecc71"
PELIGRO = "#e74c3c"
AVISO = "#e67e22"

FUENTE = "Roboto"
FUENTE_MONO = "Consolas"


def configurar_estilos() -> None:
    """Registra los estilos tipográficos compartidos de la aplicación."""
    style = ttk.Style()
    fondo = style.lookup("TFrame", "background") or "#222222"

    style.configure("Pagina.TFrame", background=fondo)
    estilo_sidebar = style.lookup("dark.TFrame", "background") or "#2b2b2b"
    style.configure("Sidebar.TFrame", background=estilo_sidebar)
    style.configure(
        "Sidebar.TLabel", background=estilo_sidebar, foreground=TEXTO
    )
    style.configure(
        "SidebarMuted.TLabel", background=estilo_sidebar, foreground=TENUE
    )
    style.configure("H1.TLabel", font=(FUENTE, 22, "bold"))
    style.configure("H2.TLabel", font=(FUENTE, 10, "bold"))
    style.configure("Cuerpo.TLabel", font=(FUENTE, 10))
    style.configure("Tenue.TLabel", font=(FUENTE, 10), foreground=TENUE)
    style.configure("Caption.TLabel", font=(FUENTE, 9), foreground=TENUE)
    style.configure("Card.TLabelframe", padding=16)
    style.configure("Card.TLabelframe.Label", font=(FUENTE, 10, "bold"))
    style.configure("Treeview", rowheight=28)
    style.configure("Treeview.Heading", font=(FUENTE, 9, "bold"))


def crear_encabezado(
    master: object,
    numero: str,
    titulo: str,
    descripcion: str,
    color: str,
) -> ttk.Frame:
    """Crea la cabecera de un módulo con acento, título y descripción."""
    marco = ttk.Frame(master)

    acento = tk.Frame(marco, width=3, background=color)
    acento.pack(side="left", fill="y", padx=(0, 14))

    textos = ttk.Frame(marco)
    textos.pack(side="left", fill="x", expand=True)

    ttk.Label(
        textos,
        text=f"MÓDULO {numero}",
        font=(FUENTE, 8, "bold"),
        foreground=color,
    ).pack(anchor="w")
    ttk.Label(textos, text=titulo, style="H1.TLabel").pack(
        anchor="w", pady=(2, 0)
    )
    ttk.Label(textos, text=descripcion, style="Tenue.TLabel").pack(
        anchor="w", pady=(4, 0)
    )
    return marco


class Tarjeta(ttk.Labelframe):
    """Contenedor con título y cuerpo uniforme para agrupar contenido."""

    def __init__(
        self,
        master: object,
        titulo: str,
        descripcion: str | None = None,
        **kwargs: object,
    ) -> None:
        """Crea una tarjeta con título y, opcionalmente, una descripción."""
        super().__init__(
            master, text=f"  {titulo}  ", style="Card.TLabelframe", **kwargs
        )
        self.cuerpo = ttk.Frame(self)
        self.cuerpo.pack(fill="both", expand=True)
        self.lbl_descripcion: ttk.Label | None = None
        if descripcion:
            self.lbl_descripcion = ttk.Label(
                self.cuerpo,
                text=descripcion,
                style="Tenue.TLabel",
                justify="left",
                wraplength=760,
            )
            self.lbl_descripcion.pack(anchor="w", pady=(0, 10))


class SelectorArchivo(Tarjeta):
    """Tarjeta de selección de archivo con nombre, tamaño y acciones."""

    def __init__(
        self,
        master: object,
        titulo: str,
        descripcion: str,
        texto_boton: str,
        color: str,
        comando: Callable[[], None],
        comando_quitar: Callable[[], None],
    ) -> None:
        """Construye el selector reutilizable para un único archivo."""
        super().__init__(master, titulo, descripcion)
        self.color = color

        fila = ttk.Frame(self.cuerpo)
        fila.pack(fill="x")

        self.lbl_archivo = ttk.Label(
            fila,
            text="Sin archivo seleccionado",
            style="Cuerpo.TLabel",
            anchor="w",
        )
        self.lbl_archivo.pack(side="left", fill="x", expand=True)

        self.btn_quitar = ttk.Button(
            fila,
            text="Quitar",
            command=comando_quitar,
            bootstyle=f"{color}-link",
            state="disabled",
        )
        self.btn_quitar.pack(side="right", padx=(10, 0))

        self.btn_elegir = ttk.Button(
            fila,
            text=texto_boton,
            command=comando,
            bootstyle=f"{color}-outline",
            padding=(14, 8),
        )
        self.btn_elegir.pack(side="right")

        self.lbl_meta = ttk.Label(self.cuerpo, text="", style="Caption.TLabel")
        self.lbl_meta.pack(anchor="w", pady=(8, 0))

    def mostrar(self, ruta: str, meta: str = "") -> None:
        """Muestra el archivo elegido y bloquea el botón de selección."""
        self.lbl_archivo.configure(
            text=os.path.basename(ruta), foreground=TEXTO
        )
        self.lbl_meta.configure(text=meta)
        self.btn_elegir.configure(state="disabled")
        self.btn_quitar.configure(state="normal")

    def limpiar(self) -> None:
        """Restaura el selector a su estado inicial."""
        self.lbl_archivo.configure(
            text="Sin archivo seleccionado", foreground=TENUE
        )
        self.lbl_meta.configure(text="")
        self.btn_elegir.configure(state="normal")
        self.btn_quitar.configure(state="disabled")


class BarraEstado(ttk.Frame):
    """Barra inferior con indicador de estado y mensaje contextual."""

    def __init__(self, master: object, color: str) -> None:
        """Crea la barra de estado con el color de acento del módulo."""
        super().__init__(master, padding=(0, 6, 0, 0))
        self.color = color
        self.var = ttk.StringVar(value="Listo")

        self.punto = tk.Frame(
            self,
            width=8,
            height=8,
            background=TENUE,
            highlightthickness=0,
            bd=0,
        )
        self.punto.pack_propagate(False)
        self.punto.pack(side="left", padx=(0, 8), pady=(6, 0))

        ttk.Label(self, textvariable=self.var, style="Caption.TLabel").pack(
            side="left"
        )
        self.configure(style="Pagina.TFrame")
        self.punto.configure(background=TENUE)

    def set(self, texto: str, tono: str = "muted") -> None:
        """Actualiza el mensaje y el color del indicador de estado."""
        colores = {
            "ok": EXITO,
            "error": PELIGRO,
            "busy": self.color,
            "warn": AVISO,
            "muted": TENUE,
        }
        self.var.set(texto)
        self.punto.configure(background=colores.get(tono, TENUE))


class AreaReporte(ttk.Frame):
    """Área de texto monoespaciada con desplazamiento integrado al tema."""

    def __init__(self, master: object, altura: int = 12) -> None:
        """Crea el área de reporte y su barra de desplazamiento."""
        super().__init__(master)
        self.texto = tk.Text(
            self,
            wrap="word",
            height=altura,
            font=(FUENTE_MONO, 10),
            relief="flat",
            borderwidth=0,
            padx=14,
            pady=12,
        )
        self.texto.configure(
            background="#2d2d2d",
            foreground=TEXTO,
            insertbackground=TEXTO,
            selectbackground="#3d4451",
        )
        self.barra = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.texto.yview,
            bootstyle="secondary",
        )
        self.texto.configure(yscrollcommand=self.barra.set)
        self.texto.pack(side="left", fill="both", expand=True)
        self.barra.pack(side="right", fill="y")

    def delete(self, *args: object) -> None:
        """Elimina texto del área de reporte."""
        self.texto.delete(*args)

    def insert(self, *args: object) -> None:
        """Inserta texto en el área de reporte."""
        self.texto.insert(*args)

    def get(self, *args: object) -> str:
        """Devuelve el contenido del área de reporte."""
        return self.texto.get(*args)

    def see(self, *args: object) -> None:
        """Desplaza la vista hasta la posición indicada."""
        self.texto.see(*args)


def crear_area_reporte(
    master: object, altura: int = 12
) -> AreaReporte:
    """Crea el área de texto monoespaciada para reportes de auditoría."""
    return AreaReporte(master, altura)


def separador(master: object) -> ttk.Separator:
    """Devuelve un separador horizontal discreto."""
    return ttk.Separator(master, orient="horizontal")
