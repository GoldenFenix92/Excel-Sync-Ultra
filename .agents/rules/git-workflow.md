---
name: git-workflow
description: Regla obligatoria de commits automáticos y push automático cada 5 commits acumulados.
trigger: always_on
---

# Flujo Git Obligatorio

## Regla Principal

- **Commit siempre**: después de cada cambio verificado, crear un commit con los
  archivos correspondientes. No dejar trabajo terminado sin commitear.
- **Push automático cada 5 commits**: al acumular **5 commits locales** sin
  publicar, se debe ejecutar `git push` automáticamente. Esta regla es la única
  excepción a la prohibición de publicar sin autorización.
- **Push nunca sin autorización (fuera de la regla de 5)**: con menos de 5
  commits acumulados, está **prohibido** ejecutar `git push`,
  `git push --force`, ni publicar tags/ramas hasta que el usuario lo pida
  explícitamente en ese momento.

## Procedimiento por Cambio

1. Ejecutar la auditoría de calidad post-cambio (`.agents/rules/post-change-quality-audit.md`).
2. Revisar `git status` y `git diff` para confirmar el alcance real del cambio.
3. Agregar solo los archivos relacionados con el cambio.
4. Crear **un commit por cambio lógico**, con mensaje claro en español.
5. Contar los commits locales pendientes de publicar:
   `git rev-list --count '@{u}..HEAD'` (o `origin/main..HEAD` si no hay upstream).
6. Si el contador llega a **5 o más**, ejecutar `git push` y confirmar que la
   rama quedó sincronizada.
7. Informar el hash del commit, el número acumulado y si se realizó push.

## Regla de Conteo del Push Automático

- El contador se reinicia a **0** después de cada `push` exitoso.
- Se cuentan solo commits locales aún no publicados; los commits ya presentes en
  el remoto no cuentan.
- Si el `push` falla (red, credenciales, rechazo del remoto), **no** se reinicia
  el contador: se informa el error y se reintenta en la siguiente verificación,
  sin forzar `--force`.
- Si el usuario pide un `push` manual antes de llegar a 5, el contador también
  se reinicia.

## Excepciones Controladas

- Un `push` solicitado previamente **no** autoriza pushes futuros fuera de la
  regla de 5 commits.
- Si el usuario pide commit y push en la misma instrucción, se permite el push
  únicamente para ese commit y se reinicia el contador.
- Nunca commitear archivos de log, temporales o generados (`error.log`,
  `dist/`, `build/`) salvo instrucción expresa.
