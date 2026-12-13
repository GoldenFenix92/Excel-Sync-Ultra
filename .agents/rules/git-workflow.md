---
name: git-workflow
description: Regla obligatoria de commits automaticos y push automatico cada 5 commits acumulados.
trigger: always_on
---

# Flujo Git Obligatorio

## Regla Principal

- **Commit siempre**: despues de cada cambio verificado, crear un commit con los archivos
  correspondientes. No dejar trabajo terminado sin commitear.
- **Push automatico cada 5 commits**: al acumular **5 commits locales** sin publicar, se
  debe ejecutar `git push` automaticamente. Esta es la unica excepcion a la prohibicion de
  publicar sin autorizacion.
- **Push nunca sin autorizacion (fuera de la regla de 5)**: con menos de 5 commits
  acumulados, esta **prohibido** ejecutar `git push`, `git push --force`, ni publicar
  tags/ramas hasta que el usuario lo pida explicitamente en ese momento.

## Procedimiento por Cambio

1. Ejecutar el post-flight de `.agents/rules/task-verification.md` y la auditoria de
   `.agents/rules/post-change-quality-audit.md`.
2. Revisar `git status` y `git diff` para confirmar el alcance real del cambio.
3. Agregar solo los archivos relacionados con el cambio.
4. Crear **un commit por cambio logico**, con mensaje claro en espanol.
5. Contar los commits locales pendientes:
   `git rev-list --count '@{u}..HEAD'` (o `origin/main..HEAD` si no hay upstream).
6. Si el contador llega a **5 o mas**, ejecutar `git push` y confirmar que la rama quedo
   sincronizada.
7. Informar el hash del commit, el numero acumulado y si se realizo push.

## Regla de Conteo del Push Automatico

- El contador se reinicia a **0** despues de cada `push` exitoso.
- Se cuentan solo commits locales aun no publicados; los commits ya presentes en el remoto
  no cuentan.
- Si el `push` falla (red, credenciales, rechazo del remoto), **no** se reinicia el contador:
  se informa el error y se reintenta en la siguiente verificacion, sin forzar `--force`.
- Si el usuario pide un `push` manual antes de llegar a 5, el contador tambien se reinicia.

## Excepciones Controladas

- Un `push` solicitado previamente **no** autoriza pushes futuros fuera de la regla de 5.
- Si el usuario pide commit y push en la misma instruccion, se permite el push unicamente
  para ese commit y se reinicia el contador.
- Nunca commitear archivos de log, temporales o generados (`error.log`, `dist/`, `build/`)
  salvo instruccion expresa.
