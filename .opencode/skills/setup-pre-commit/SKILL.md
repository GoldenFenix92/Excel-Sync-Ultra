---
name: setup-pre-commit
description: Configurar hooks de pre-commit para ExcelSync Ultra: ejecutar tests, lint y verificaciones antes de cada commit automáticamente.
---

# Setup Pre-commit Skill

## Uso recomendado

Cuando necesites:
- Instalar y configurar un sistema de pre-commit para el proyecto.
- Ejecutar automáticamente `python -m pytest tests/ -q` antes de cada commit.
- Verificar sintaxis Python y evitar commits con archivos rotos.
- Bloquear commits que toquen archivos protegidos.

## Hooks sugeridos

| Hook | Comando | Propósito |
|------|---------|-----------|
| tests | `python -m pytest tests/ -q` | 0 errores, 0 fallos |
| compileall | `python -m compileall -q <archivos>` | Sintaxis válida |
| diff | `git diff --stat` | Alcance limitado a archivos editables |
| protected | revisar `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json` | Bloquear ediciones |

## Regla de push

Con menos de 5 commits locales acumulados, está prohibido ejecutar `git push` sin autorización explícita del usuario. Push automático solo al llegar a 5 commits.