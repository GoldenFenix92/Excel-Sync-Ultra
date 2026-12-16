# AGENTS.md - ExcelSync Ultra v3.1.0

Suite de escritorio Python + Flet 1.1.4 para manipular libros Excel (sync, unlock, clean, repair, audit).

## Estado real del repositorio (verificar antes de asumir)

- **Entrypoint activo**: `main.py` (Flet 1.1.4). No existe `main_flet.py`. `README.md` y el AGENTS.md previo están desactualizados al decir lo contrario.
- `ExcelSync Ultra.spec` apunta a `main.py`.
- **Módulos**: `sync`, `unlock`, `clean`, `repair`, `audit`. Cada uno tiene `views/<modulo>_view.py` con `crear_<modulo_ view(...)` y `*_logic.py` (intocable).
- **Servicios**: `services/<modulo>_service.py` (adaptadores; no modificar).
- **Versión fuente de verdad**: `package.json` (SemVer). Prohibido hardcodear versiones.

## Comandos de desarrollo

| Acción | Comando |
|--------|---------|
| Ejecutar UI | `python main.py` |
| Tests | `python -m pytest tests/ -q` |
| Compilar | `pyinstaller "ExcelSync Ultra.spec"` |
| Instalar deps | `pip install -r requirements.txt` |
| Sintaxis | `python -m compileall -q <archivo>` |

Nota: `tests/` tiene 30 passing y 1 fallo preexistente (`tests/data/sync_test_destino.xlsx` no existe en el repo; es un dato de prueba ausente, no atribuir a cambios nuevos).

## Qué NO tocar (archivos protegidos)

- `*_logic.py`
- `services/*_service.py`
- `styles.json`
- `main.py` (salvo autorización explícita del usuario; es el entrypoint único)
- Datos originales del usuario y archivos de entrada

## Reglas críticas de Flet 1.1.4 (evitan errores recurrentes)

1. **FilePicker es un Service**: `ft.FilePicker()` se auto-registra al instanciarse. **Nunca** `page.overlay.append(file_picker)` → causa `Unknown control: FilePicker` y `TimeoutException` en `pick_files`.
2. **`page.open(dialog)` NO existe** en Flet 1.1.4. Usar la API tradicional:
   ```python
   page.dialog = dlg_modulos
   dlg_modulos.open = True
   page.update()
   ```
3. **`pick_files` es async**: envolver siempre en `page.run_task(_handler, e)`.
4. **Registrar FilePickers antes de usarlos**: llamar `page.update()` justo después de crear todos los `ft.FilePicker()` para forzar el registro como Services.
5. Iconos: `ft.icons.Icons.<NOMBRE>` (no `ft.icons.<NOMBRE>`).
6. Botones: `ft.FilledButton("Texto", ...)` (no `text=`).
7. Colores: `ft.Colors.*`. No usar `SURFACE_VARIANT` ni `OUTLINE_VARIANT`.
8. NavigationRail: `selected_label_text_style` (no `selected_label_style`).
9. No emojis decorativos, sin imports/variables sin usar, sin rutas absolutas personales.
10. `ttk.Button`/`ttk.Checkbutton`/`ttk.Radiobutton` no aceptan `font=` (solo legado).

## Paleta por módulo

- sync `#3498db`, unlock `#e67e22`, clean `#2ecc71`, repair `#e74c3c`, audit `#9b59b6`.

## Flujo git obligatorio (`.agents/rules/git-workflow.md`)

- Commit por cambio lógico, mensaje en español.
- Push automático solo al acumular **5 commits locales** sin publicar. Menos de 5: prohibido push sin autorización explícita.
- Nunca commitear `error.log`, `dist/`, `build/`.
- Contador se reinicia tras push exitoso.

## Puertas por tarea (`.agents/rules/task-verification.md`)

1. Pre-flight: leer AGENTS.md + reglas; `git status --short`, `git log --oneline -5`, `git rev-list --count origin/main..HEAD`; baseline `pytest`.
2. Post-flight: `git diff --stat` (cero cambios colaterales); `pytest` -> 0 errores, 0 fallos; `compileall`; si es visual/arranque, `python main.py` sin traceback; commit convencional en español.
3. Si algo falla, no se commitea: corregir o re-delegar con contexto acumulado.

## Auditoría de versión (`.agents/rules/version-audit.md`)

Después de cualquier cambio funcional o antes de release:
1. `package.json` version válida SemVer y coherente con el alcance.
2. `pytest` -> 0 errores, 0 fallos.
3. Si es release: tag Git `v<version>` coincide con `package.json`; `pyinstaller` build OK.
4. Desfase entre version, build o tag -> corregir antes de continuar.
