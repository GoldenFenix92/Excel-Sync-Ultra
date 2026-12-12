"""Sistema de diseño compartido para la interfaz de ExcelSync Ultra.

Centraliza tipografía, espaciado y componentes para que los cinco módulos
mantengan la misma jerarquía visual sin duplicar estilos. Soporta temas
claro y oscuro con conmutador dinámico, respetando siempre la paleta de
marca por módulo definida en styles.json.
"""

import logging
import os
import queue
import tkinter as tk
from collections.abc import Callable

import ttkbootstrap as ttk

LOG = logging.getLogger(__name__)

PALETA = {
    "sync": "#3498db",
    "unlock": "#e67e22",
    "clean": "#2ecc71",
    "repair": "#e74c3c",
    "audit": "#9b59b6",
}

EXITO = "#2ecc71"
PELIGRO = "#e74c3c"
AVISO = "#e67e22"

FUENTE = "Roboto"
FUENTE_MONO = "Consolas"

TEMAS = {
    "dark": "minty-dark",
    "light": "minty-light",
}

TEMA_ACTUAL = "minty-dark"

COLORES = {
    "minty-dark": {
        "texto": "#c9d1d9",
        "tenue": "#8b949e",
        "sidebar": "#2b2b2b",
        "reporte_bg": "#2d2d2d",
        "reporte_texto": "#c9d1d9",
        "reporte_insert": "#c9d1d9",
        "reporte_sel": "#3d4451",
    },
    "bootstrap-light": {
        "texto": "#2c3e50",
        "tenue": "#6c757d",
        "sidebar": "#f8f9fa",
        "reporte_bg": "#ffffff",
        "reporte_texto": "#2c3e50",
        "reporte_insert": "#2c3e50",
        "reporte_sel": "#e2e8ea",
    },
}


def _colores(tema: str) -> dict:
    return COLORES.get(tema, COLORES["minty-dark"])


class BandejaUI:
    """Cola thread-safe para ejecutar callbacks en el hilo de Tk.

    Tkinter exige que ``after`` y el resto de llamadas a Tcl se hagan desde
    el hilo principal. Los hilos de trabajo entregan aquí sus callbacks y
    esta bandeja los ejecuta mediante ``after`` programado en el hilo dueño
    del widget.
    """

    def __init__(self, widget: tk.Misc, intervalo_ms: int = 40) -> None:
        self._widget = widget
        self._intervalo_ms = intervalo_ms
        self._cola: queue.Queue = queue.Queue()
        self._activa = True
        self._programar()

    def _programar(self) -> None:
        if not self._activa:
            return
        try:
            self._widget.after(self._intervalo_ms, self._procesar)
        except tk.TclError:
            self._activa = False

    def _procesar(self) -> None:
        if not self._activa:
            return
        try:
            while True:
                callback, args, kwargs = self._cola.get_nowait()
                callback(*args, **kwargs)
        except queue.Empty:
            pass
        except Exception as error:  # pragma: no cover - salvaguarda
            LOG.exception("Error ejecutando callback de UI: %s", error)
        finally:
            self._programar()

    def enviar(self, callback: Callable, *args: object, **kwargs: object) -> None:
        """Encola un callback para que se ejecute en el hilo de Tk."""
        self._cola.put((callback, args, kwargs))

    def detener(self) -> None:
        """Detiene el sondeo periódico de la cola."""
        self._activa = False


def configurar_estilos(tema: str = "darkly") -> None:
    style = ttk.Style()
    style.theme_use(tema)

    c = _colores(tema)
    fondo = style.lookup("TFrame", "background") or c["sidebar"]

    style.configure("Pagina.TFrame", background=fondo)
    style.configure("Sidebar.TFrame", background=c["sidebar"])
    style.configure(
        "Sidebar.TLabel", background=c["sidebar"], foreground=c["texto"]
    )
    style.configure(
        "SidebarMuted.TLabel",
        background=c["sidebar"],
        foreground=c["tenue"],
    )
    style.configure("H1.TLabel", font=(FUENTE, 22, "bold"))
    style.configure("H2.TLabel", font=(FUENTE, 10, "bold"))
    style.configure("Cuerpo.TLabel", font=(FUENTE, 10), foreground=c["texto"])
    style.configure("Tenue.TLabel", font=(FUENTE, 10), foreground=c["tenue"])
    style.configure("Caption.TLabel", font=(FUENTE, 9), foreground=c["tenue"])
    style.configure("Card.TLabelframe", padding=16)
    style.configure(
        "Card.TLabelframe.Label",
        font=(FUENTE, 10, "bold"),
        foreground=c["texto"],
    )
    style.configure("Treeview", rowheight=28)
    style.configure("Treeview.Heading", font=(FUENTE, 9, "bold"))


def crear_encabezado(
    master: object,
    numero: str,
    titulo: str,
    descripcion: str,
    color: str,
) -> ttk.Frame:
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
    def __init__(
        self,
        master: object,
        titulo: str,
        descripcion: str | None = None,
        **kwargs: object,
    ) -> None:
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
        c = _colores(TEMA_ACTUAL)
        self.lbl_archivo.configure(
            text=os.path.basename(ruta), foreground=c["texto"]
        )
        self.lbl_meta.configure(text=meta)
        self.btn_elegir.configure(state="disabled")
        self.btn_quitar.configure(state="normal")

    def limpiar(self) -> None:
        c = _colores(TEMA_ACTUAL)
        self.lbl_archivo.configure(
            text="Sin archivo seleccionado", foreground=c["tenue"]
        )
        self.lbl_meta.configure(text="")
        self.btn_elegir.configure(state="normal")
        self.btn_quitar.configure(state="disabled")


class BarraEstado(ttk.Frame):
    def __init__(self, master: object, color: str) -> None:
        super().__init__(master, padding=(0, 6, 0, 0))
        self.color = color
        self.var = ttk.StringVar(value="Listo")

        c = _colores(TEMA_ACTUAL)
        self.punto = tk.Frame(
            self,
            width=8,
            height=8,
            background=c["tenue"],
            highlightthickness=0,
            bd=0,
        )
        self.punto.pack_propagate(False)
        self.punto.pack(side="left", padx=(0, 8), pady=(6, 0))

        ttk.Label(self, textvariable=self.var, style="Caption.TLabel").pack(
            side="left"
        )
        self.configure(style="Pagina.TFrame")

    def set(self, texto: str, tono: str = "muted") -> None:
        colores_tono = {
            "ok": EXITO,
            "error": PELIGRO,
            "busy": self.color,
            "warn": AVISO,
            "muted": _colores(TEMA_ACTUAL)["tenue"],
        }
        self.var.set(texto)
        self.punto.configure(background=colores_tono.get(tono, _colores(TEMA_ACTUAL)["tenue"]))


class AreaReporte(ttk.Frame):
    def __init__(self, master: object, altura: int = 12) -> None:
        super().__init__(master)
        c = _colores(TEMA_ACTUAL)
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
            background=c["reporte_bg"],
            foreground=c["reporte_texto"],
            insertbackground=c["reporte_insert"],
            selectbackground=c["reporte_sel"],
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
        self.texto.delete(*args)

    def insert(self, *args: object) -> None:
        self.texto.insert(*args)

    def get(self, *args: object) -> str:
        return self.texto.get(*args)

    def see(self, *args: object) -> None:
        self.texto.see(*args)

    def aplicar_tema(self) -> None:
        """Refleja los colores del tema activo en el área de reporte."""
        c = _colores(TEMA_ACTUAL)
        self.texto.configure(
            background=c["reporte_bg"],
            foreground=c["reporte_texto"],
            insertbackground=c["reporte_insert"],
            selectbackground=c["reporte_sel"],
        )


def crear_area_reporte(master: object, altura: int = 12) -> AreaReporte:
    return AreaReporte(master, altura)


def cambiar_tema(nuevo_tema: str) -> None:
    """Cambia el tema visual de toda la aplicación y guarda la selección."""
    global TEMA_ACTUAL
    if nuevo_tema not in TEMAS.values():
        raise ValueError(f"Tema no soportado: {nuevo_tema}")
    TEMA_ACTUAL = nuevo_tema
    configurar_estilos(nuevo_tema)


def obtener_tema() -> str:
    """Devuelve el tema activo actual."""
    return TEMA_ACTUAL


def es_tema_claro() -> bool:
    """Indica si el tema activo es claro."""
    return TEMA_ACTUAL == TEMAS["light"]


def separador(master: object) -> ttk.Separator:
    return ttk.Separator(master, orient="horizontal")
