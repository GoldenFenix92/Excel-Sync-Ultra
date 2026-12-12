# Frontend Design Skill

Este skill aplica al desarrollo de interfaces de usuario en ExcelSync Ultra utilizando ttkbootstrap.

## Uso recomendado

Cuando necesites:
- Migrar widgets de customtkinter a ttkbootstrap
- Mantener la coherencia visual por módulo
- Aplicar estilos consistentes con el sistema de `bootstyle`

## Paleta ttkbootstrap por módulo

| Módulo | Color original | bootstyle ttkbootstrap |
|--------|---------------|----------------------|
| Sync | `#3498db` | `primary` |
| Unlock | `#e67e22` | `warning` |
| Clean | `#2ecc71` | `success` |
| Repair | `#e74c3c` | `danger` |
| Audit | `#9b59b6` | `secondary` |

## Práctica

Usa `bootstyle = "primary"` en lugar de `fg_color = "#3498db"` para botones y acentos.