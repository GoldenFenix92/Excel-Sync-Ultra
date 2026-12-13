---
name: post-change-quality-audit
description: Auditoria obligatoria de calidad despues de cada cambio; complementa las puertas pre/post tarea.
trigger: always_on
---

# Auditoria Obligatoria de Calidad Post-Cambio

Despues de **cualquier cambio** de codigo, interfaz, configuracion o componentes, es
**obligatorio** ejecutar esta auditoria antes de reportar la tarea como terminada o de
realizar un commit. Se aplica junto con `.agents/rules/task-verification.md`.

## Checklist de Auditoria Post-Cambio

1. **Suite completa de pruebas**:
   - `python -m pytest tests/ -q` -> **0 errores y 0 fallos**.
   - Si el cambio introduce logica nueva o corrige un bug, agregar o actualizar pruebas.

2. **Sintaxis e imports**:
   - `python -m compileall -q <archivos modificados>` o smoke import.
   - Ningun archivo modificado debe romper el arranque.

3. **UI / arranque**:
   - Si el cambio es visual o de entrypoint, `python main_flet.py` debe iniciar sin traceback.
   - Verificacion visual: sidebar con los 5 modulos, texto legible en tema claro y oscuro,
     acento del modulo correcto.

4. **Compilacion del ejecutable** (solo release o pedido explicito):
   - `pyinstaller "ExcelSync Ultra.spec"` -> **0 errores**.
   - Verificar que el binario en `dist/` funcione.

5. **Higiene y seguridad del codigo**:
   - Cero emojis decorativos en codigo/UI.
   - Cero variables o imports sin usar.
   - Type hints y docstrings en funciones nuevas.
   - Sin secretos, API keys ni rutas absolutas personales.

6. **Integridad de datos**:
   - Ningun archivo original del usuario fue modificado.
   - Solo se generaron archivos de salida nuevos.

7. **Alcance Git**:
   - `git diff --stat` limitado a los archivos editables.
   - Cero cambios en `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`.

8. **Commit y reporte**:
   - Commit convencional en espanol con el alcance real.
   - Reporte: combo/subagente, failover, tests, archivos, hash y riesgo residual.

Si cualquier punto falla, **no se commitea**: se corrige o se re-delega con el contexto
acumulado.
