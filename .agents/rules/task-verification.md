---
name: task-verification
description: Puertas de verificacion obligatorias antes de iniciar y despues de concluir cada tarea (pre-flight y post-flight) en ExcelSync Ultra.
trigger: always_on
---

# Verificacion Estricta por Tarea (Pre-Flight / Post-Flight)

Ninguna tarea se inicia sin completar el pre-flight ni se reporta como terminada sin
aprobar el post-flight. Si una puerta falla, la tarea se detiene o se re-delega; no se
commitea.

## Pre-Flight (antes de tocar nada)

1. **Contexto**: leer `AGENTS.md` y todas las reglas de `.agents/rules/`.
2. **Estado Git**:
   - `git status --short`
   - `git log --oneline -5`
   - `git rev-list --count origin/main..HEAD`
   - Registrar commits locales pendientes: el push automatico solo aplica al llegar a 5.
3. **Alcance**: listar los archivos que se van a modificar y confirmar que son editables
   (`main_flet.py`, `ui_theme_flet.py`, `views/*.py`, `.agents/*`, `.opencode/*`, docs).
   Los protegidos son intocables: `*_logic.py`, `main.py`, `ui_theme.py`,
   `services/*_service.py`, `styles.json` y los datos de entrada del usuario.
4. **Clasificacion**: decidir si la tarea se delega (ver `autodelegation.md`) y que
   combo/subagente corresponde.
5. **Plan**: escribir un TODO con criterios de exito verificables.
6. **Baseline**: ejecutar `python -m pytest tests/ -q` y anotar el resultado inicial. Si el
   baseline ya falla, no se atribuye la falla al cambio nuevo.
7. **Datos**: confirmar que se trabaja sobre copias; prohibido modificar archivos de entrada.

## Post-Flight (antes de commitear y reportar)

1. **Diff**: `git diff --stat` y `git diff` limitados al alcance aprobado. Cero cambios
   colaterales, temporales o en archivos protegidos.
2. **Tests**: `python -m pytest tests/ -q` -> **0 errores, 0 fallos**.
3. **Sintaxis/imports**: `python -m compileall -q <archivos>` o smoke import de lo modificado.
4. **UI**: si el cambio es visual o de arranque, `python main_flet.py` debe iniciar sin
   traceback y la revision visual debe confirmarse.
5. **Build**: `pyinstaller "ExcelSync Ultra.spec"` solo cuando el usuario lo pida o sea un
   release; si se ejecuta, debe terminar sin errores.
6. **Higiene**: sin emojis decorativos, sin imports/variables sin usar, sin secretos ni rutas
   absolutas personales en el codigo.
7. **Datos**: verificar que solo se generaron archivos de salida nuevos.
8. **Commit**: aplicar `git-workflow.md` (un commit por cambio verificado, mensaje
   convencional, sin push salvo 5 commits acumulados o autorizacion).
9. **Reporte**: combo/subagente usado, failover aplicado, tests, archivos, hash del commit y
   riesgo residual.

Cualquier fallo en los pasos 1-8 bloquea el commit y obliga a corregir o a re-delegar con el
contexto acumulado.
