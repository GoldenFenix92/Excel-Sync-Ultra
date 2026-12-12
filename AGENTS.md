# AGENTS.md - ExcelSync Ultra v3.0

## Protocolo de Operacion (Orquestador)
- **Investigacion**: Priorizar fuentes ejecutables (config, scripts) sobre prosa.
- **Flujo de Trabajo**: `Analisis -> Planificacion (TODO) -> Implementacion -> Verificacion`.
- **Cambios**: Prohibido modificar datos originales; generar siempre archivos de salida.
- **Verificacion**: Validar cambios mediante la UI y `generador_test.py`.
- **Comunicacion**: Respuestas concisas, directas y sin preambulos innecesarios.
- **Git**: Commitear cada cambio verificado. Hacer `push` automático al acumular
  **5 commits locales**; con menos de 5, **nunca** hacer `push` sin autorización
  explícita del usuario (ver `.agents/rules/git-workflow.md`).
- **Bucles**: Tras **10 intentos fallidos** sobre el mismo problema, detenerse y
  cambiar de modelo entregando el contexto acumulado (ver
  `.agents/rules/infinite-loop-prevention.md`).
- **Autodelegación**: Delegar automáticamente al subagente OmniRoute adecuado
  según el tipo de tarea, **sin pedir permiso al usuario**. Si ese subagente
  falla, re-delegar al siguiente combo de la cadena de failover para optimizar
  el tiempo (ver `.agents/rules/autodelegation.md`).

## Core Architecture
- **Type**: Desktop Application (Python + `ttkbootstrap`).
- **Pattern**: Modular UI/Logic split. Each feature has a `*_ui.py` (interface) and a `*_logic.py` (business logic).
- **Entrypoint**: `main.py` (central hub).
- **Modules**:
    - `sync`: Data synchronization/normalization (`sync_ui.py`, `sync_logic.py`).
    - `unlock`: XML-based sheet/workbook protection removal (`unlock_ui.py`, `unlock_logic.py`).
    - `clean`: File weight optimization/ghost range removal (`clean_ui.py`, `clean_logic.py`).
    - `repair`: Forensic data extraction from corrupt `.xlsx` (`repair_ui.py`, `repair_logic.py`).
    - `audit`: Formula error and broken link detection (`audit_ui.py`, `audit_logic.py`).

## Developer Commands
- **Run App**: `python main.py`
- **Installation**: `pip install -r requirements.txt`
- **Test**: `python -m pytest tests/`
- **Build**: `pyinstaller "ExcelSync Ultra.spec"`

## Key Conventions
- **File Safety**: The system always generates a new file for output to avoid altering original user data.
- **UI Style**: Uses `ttkbootstrap` with theme `darkly` and module-specific bootstyles:
    - Sync: `primary` (#3498db) | Unlock: `warning` (#e67e22) | Clean: `success` (#2ecc71) | Repair: `danger` (#e74c3c) | Audit: `secondary` (#9b59b6).
- **Color Palette** (defined in `styles.json`):
    ```json
    {
      "sync": "#3498db",
      "unlock": "#e67e22", 
      "clean": "#2ecc71",
      "repair": "#e74c3c",
      "audit": "#9b59b6"
    }
    ```
- **Builds**: Uses PyInstaller (`ExcelSync Ultra.spec`). Binaries are located in `dist/`.

## Migracion ttkbootstrap
- **Ver**: `.agents/rules/` para reglas obligatorias de calidad post-cambio.
- **Skills**: `.agents/skills/frontend-design/` y `brand-guidelines/` para migracion de UI.
- **Reglas de widgets**:
    - `ttk.Label` y `scrolledtext.ScrolledText` aceptan `font=(...)`.
    - `ttk.Button`, `ttk.Checkbutton` y `ttk.Radiobutton` **NO** aceptan `font=`
      (`TclError: unknown option "-font"`). Para tamaños de fuente usar
      `ttk.Style().configure(...)` o dejar que `bootstyle` controle el estilo.
    - Usar `font` solo en etiquetas de titulo/subtitulo.
- **Recursos empaquetados**: `styles.json` y `logo.ico` se incluyen via
  `datas` en `ExcelSync Ultra.spec`; `main.py` los resuelve con
  `resource_path()` (compatible con `_MEIPASS`).
- **Salida del build**: `dist/ExcelSync Ultra/ExcelSync Ultra.exe` (onedir).

## Verification
- Ejecutar `python -m pytest tests/` antes de cada commit (suite automatizada).
- `tests/test_logic_modules.py` valida los módulos de lógica con archivos temporales.
- `tests/test_logic_contracts.py` valida que las UI solo llamen funciones de lógica existentes.
- Use `generador_test.py` para crear datos de prueba manuales.
- Verificación manual de la UI requerida para cambios visuales.