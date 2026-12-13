---
name: ui-guidelines
description: Guias de UI para ExcelSync Ultra con Flet 1.1.4 (activo) y ttkbootstrap 2.0 (legado).
trigger: always_on
---

# UI Guidelines - ExcelSync Ultra

## Principio de Integracion

- Cada nuevo modulo o herramienta DEBE integrarse en la navegacion principal.
- Patron obligatorio: `views/<modulo>_view.py` para la UI y `<modulo>_logic.py` para la logica.
- No crear ventanas popup o flujos separados salvo necesidad justificada.

## Stack

- **Activo**: Flet 1.1.4 (`main_flet.py`, `ui_theme_flet.py`, `views/*_view.py`).
- **Legado**: ttkbootstrap 2.0 (`main.py`, `*_ui.py`). No modificar salvo pedido explicito.

## Reglas Flet 1.1.4

- Iconos: `ft.icons.Icons.SYNC` (no `ft.icons.SYNC`).
- Botones: `ft.FilledButton("Texto", ...)`; `text=` no es valido.
- Bordes: `ft.Border.all(...)`; padding: `ft.Padding.symmetric(...)`.
- Colores: `ft.Colors.*`; no usar `SURFACE_VARIANT` ni `OUTLINE_VARIANT`.
- `FilePicker` es un **Service**: crear `file_picker = ft.FilePicker()` al inicio de la
  vista; nunca `page.overlay.append(file_picker)`.
- NavigationRail: `selected_label_text_style` (no `selected_label_style`).

## Paleta por modulo

| Modulo | Color | Uso |
|---|---|---|
| Sync | `#3498db` | titulo, botones y acentos |
| Unlock | `#e67e22` | titulo, botones y acentos |
| Clean | `#2ecc71` | titulo, botones y acentos |
| Repair | `#e74c3c` | titulo, botones y acentos |
| Audit | `#9b59b6` | titulo, botones y acentos |

## Temas

- Oscuro: rail `#2a2a2a`, header `#333333`, texto `#eeeeee`.
- Claro: rail `#f0f0f0`, header `#ffffff`, texto `#222222`.
- El cambio de tema debe actualizar sidebar, header y textos sin reiniciar la app.

## Legado ttkbootstrap

- `bootstyle` por modulo: `primary`, `warning`, `success`, `danger`, `secondary`.
- `ttk.Button`, `ttk.Checkbutton` y `ttk.Radiobutton` **no** aceptan `font=`.
- Usar `font` solo en etiquetas de titulo/subtitulo.

## Checklist visual

- Sidebar muestra los 5 modulos.
- Texto legible en ambos temas.
- Acento del modulo visible.
- Sin emojis decorativos.
