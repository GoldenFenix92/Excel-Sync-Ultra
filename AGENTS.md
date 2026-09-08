# AGENTS.md - ExcelSync Ultra v2.0

## 🛡️ Protocolo de Operación (Orquestador)
- **Investigación**: Priorizar fuentes ejecutables (config, scripts) sobre prosa.
- **Flujo de Trabajo**: `Análisis -> Planificación (TODO) -> Implementación -> Verificación`.
- **Cambios**: Prohibido modificar datos originales; generar siempre archivos de salida.
- **Verificación**: Validar cambios mediante la UI y `generador_test.py`.
- **Comunicación**: Respuestas concisas, directas y sin preámbulos innecesarios.

## Core Architecture
- **Type**: Desktop Application (Python + `customtkinter`).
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
- **Installation**: `pip install -r requirements.txt` (Note: `requirements.txt` is missing from root, check `.venv` if needed).

## Key Conventions
- **File Safety**: The system always generates a new file for output to avoid altering original user data.
- **UI Style**: Uses `customtkinter` with a specific color palette for modules:
    - Sync: `#3498db` | Unlock: `#e67e22` | Clean: `#2ecc71` | Repair: `#e74c3c` | Audit: `#9b59b6`.
- **Builds**: Uses PyInstaller (`ExcelSync Ultra.spec`). Binaries are located in `dist/`.

## Verification
- No formal test suite found. Use `generador_test.py` for creating test data.
- Manual verification is required via the UI for most logic changes.

- **Type**: Desktop Application (Python + `customtkinter`).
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
- **Installation**: `pip install -r requirements.txt` (Note: `requirements.txt` is missing from root, check `.venv` if needed).

## Key Conventions
- **File Safety**: The system always generates a new file for output to avoid altering original user data.
- **UI Style**: Uses `customtkinter` with a specific color palette for modules:
    - Sync: `#3498db` | Unlock: `#e67e22` | Clean: `#2ecc71` | Repair: `#e74c3c` | Audit: `#9b59b6`.
- **Builds**: Uses PyInstaller (`ExcelSync Ultra.spec`). Binaries are located in `dist/`.

## Verification
- No formal test suite found. Use `generador_test.py` for creating test data.
- Manual verification is required via the UI for most logic changes.
