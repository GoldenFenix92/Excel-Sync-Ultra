---
name: diagnosing-bugs
description: Diagnóstico de errores concretos en ExcelSync Ultra: localizar causa raíz, reproducir fallo y proponer corrección sin romper funcionalidad existente.
---

# Diagnosing Bugs Skill

## Uso recomendado

Cuando necesites:
- Depurar un error concreto en la app Flet o legacy ttkbootstrap.
- Reproducir un fallo reportado por el usuario.
- Corregir un bug sin introducir regresiones.
- Investigar tracebacks, excepciones o comportamiento inesperado en views o lógica de negocio.

## Flujo de diagnóstico

1. **Reproducir**: ejecutar el escenario que dispara el error y capturar el traceback exacto.
2. **Aislar**: reducir al mínimo los pasos y archivos involucrados.
3. **Causa raíz**: identificar la línea o lógica defectuosa (no solo el síntoma).
4. **Corregir**: aplicar parche mínimo y verificable.
5. **Verificar**: ejecutar `python -m pytest tests/ -q` y confirmar 0 fallos.
6. **Regresiones**: confirmar que el arranque de `python main_flet.py` y la UI del módulo afectado siguen funcionando.

## Archivos protegidos (no modificar)

`*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json` y datos de entrada del usuario. Si el bug está en un archivo protegido, reportarlo y no editarlo.