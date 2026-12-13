---
name: frontend-design
description: Guia para modificar la UI de ExcelSync Ultra con Flet 1.1.4 (y legado ttkbootstrap) manteniendo la paleta por modulo y la legibilidad en tema claro/oscuro.
---

# Frontend Design - ExcelSync Ultra

## Stack

- **Activo**: Flet 1.1.4 (`main_flet.py`, `ui_theme_flet.py`, `views/*_view.py`).
- **Legado**: ttkbootstrap 2.0 (`main.py`, `*_ui.py`).

## Reglas Flet 1.1.4

- Iconos: `ft.icons.Icons.SYNC` (no `ft.icons.SYNC`).
- Botones: `ft.FilledButton("Texto", ...)`; `text=` no es valido.
- Bordes: `ft.Border.all(...)`; padding: `ft.Padding.symmetric(...)`.
- Colores: `ft.Colors.*`; no usar `SURFACE_VARIANT` ni `OUTLINE_VARIANT`.
- `FilePicker` es un Service: `file_picker = ft.FilePicker()` al inicio de la vista.
  Nunca `page.overlay.append(file_picker)`.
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
- El toggle debe actualizar sidebar, header y textos sin reiniciar la app.

## Checklist visual

- Sidebar muestra los 5 modulos.
- Texto legible en ambos temas.
- Acento del modulo visible.
- Sin emojis decorativos.
