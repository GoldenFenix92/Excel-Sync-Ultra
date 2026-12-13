---
name: brand-guidelines
description: Aplica la identidad visual de ExcelSync Ultra (paleta por modulo, tipografia y consistencia de fondos) en Flet o ttkbootstrap.
---

# Brand Guidelines - ExcelSync Ultra

## Principios

1. **Paleta por modulo**: cada modulo conserva su color caracteristico.
2. **Tipografia**: Roboto como fuente principal cuando aplique.
3. **Consistencia**: fondos secundarios `#1a1a1a` (oscuro) y `#f6f8fa` (claro).

## Paleta

| Modulo | Hex | bootstyle legado |
|---|---|---|
| Sync | `#3498db` | `primary` |
| Unlock | `#e67e22` | `warning` |
| Clean | `#2ecc71` | `success` |
| Repair | `#e74c3c` | `danger` |
| Audit | `#9b59b6` | `secondary` |

## Implementacion

- Flet: usar los hex de la paleta en titulos, botones y acentos; leer el tema activo para
  texto y fondos.
- ttkbootstrap (legado): usar `bootstyle="<perfil>"` en lugar de hardcodear colores.
- No introducir colores fuera de la paleta sin justificarlo.
