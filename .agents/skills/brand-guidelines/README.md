# Brand Guidelines Skill

Este skill aplica al establecimiento de una identidad visual consistente en ExcelSync Ultra.

## Principios aplicables

1. **Paleta por módulo**: Cada módulo tiene un color tema característico que debe mantenerse visualmente.
2. **Tipografía**: Roboto como fuente principal (ya existe en código).
3. **Consistencia**: Todos los frames secundarios usan el color `#1a1a1a` (dark) o `#f6f8fa` (light) como fondo secundario.

## Implementación en ttkbootstrap

```python
# En lugar de hardcodear colores:
frame = ttkbootstrap.Frame(self, bootstyle="dark")

# Para acentos por módulo:
btn = ttkbootstrap.Button(self, text="Sincronizar", bootstyle="primary")  # Sync module
```