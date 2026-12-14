# Skill: flet-filepicker

## Descripción
Skill para gestionar `FilePicker` de Flet 1.1.4 siguiendo la documentación oficial: https://flet.dev/docs/services/filepicker/

## Patrón obligatorio según docs oficiales

1. **Crear FilePicker una sola vez** (no dentro de cada vista):
   ```python
   file_picker = ft.FilePicker(on_result=handle_result)
   ```

2. **Registrar en page.overlay una sola vez**:
   ```python
   page.overlay.append(file_picker)
   ```

3. **Nunca limpiar/reemplazar page.overlay** al cambiar de vista, ya que esto causa "Unknown control: FilePicker".

4. **Nunca crear nuevos FilePicker dentro de cada vista** al cambiar de módulo, ya que se acumulan duplicados en el overlay.

## Solución para "Unknown control: FilePicker"

El error ocurre cuando:
- Cada vista crea `ft.FilePicker()` y hace `page.overlay.append()` al cambiar de módulo
- Al cambiar de vista, los FilePicker anteriores no se eliminan correctamente
- Se acumulan registros huérfanos en `page.overlay`

**Corrección**: Centralizar los `FilePicker` en `main_flet.py`, crearlos una sola vez, agregarlos al overlay una sola vez, y pasarlos a las vistas como parámetros.

## Archivos editables
- `main_flet.py`
- `views/*_view.py`

## Archivos protegidos
- `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json`