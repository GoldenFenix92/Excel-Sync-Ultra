---
name: code-review
description: Revisión de cambios de código para ExcelSync Ultra: detectar regresiones, validar cumplimiento de reglas y verificar alcance antes de commitear.
---

# Code Review Skill

## Uso recomendado

Cuando necesites:
- Revisar un cambio de código antes de commitear.
- Detectar regresiones en módulos de sincronización, desbloqueo, limpieza, reparación y auditoría.
- Validar que no se toquen archivos protegidos (`*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json`).
- Verificar que los tests pasan (`python -m pytest tests/ -q` → 0 errores, 0 fallos).

## Checklist de revisión

1. **Alcance**: `git diff --stat` limitado a archivos editables (`main_flet.py`, `ui_theme_flet.py`, `views/*.py`, `.agents/*`, `.opencode/*`).
2. **Archivos protegidos**: cero cambios en `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json`.
3. **Tests**: `python -m pytest tests/ -q` debe pasar con 0 errores y 0 fallos.
4. **Sintaxis**: `python -m compileall -q <archivos>` sin errores.
5. **Higiene**: sin emojis decorativos, sin imports/variables sin usar, sin secretos ni rutas personales.
6. **UI**: si el cambio es visual, `python main_flet.py` debe arrancar sin traceback.

## Regla de commit

Un commit por cambio lógico, mensaje claro en español, sin push salvo 5 commits locales acumulados o autorización explícita del usuario.