---
name: git-workflow
description: Regla obligatoria de commits automáticos y push solo con autorización explícita.
trigger: always_on
---

# Flujo Git Obligatorio

## Regla Principal

- **Commit siempre**: después de cada cambio verificado, crear un commit con los
  archivos correspondientes. No dejar trabajo terminado sin commitear.
- **Push nunca sin autorización**: está **prohibido** ejecutar `git push`,
  `git push --force`, ni publicar tags/ramas hasta que el usuario lo pida
  explícitamente en ese momento.

## Procedimiento por Cambio

1. Ejecutar la auditoría de calidad post-cambio (`.agents/rules/post-change-quality-audit.md`).
2. Revisar `git status` y `git diff` para confirmar el alcance real del cambio.
3. Agregar solo los archivos relacionados con el cambio.
4. Crear **un commit por cambio lógico**, con mensaje claro en español.
5. Informar el hash del commit y recordar que queda pendiente de push.

## Excepciones Controladas

- Un `push` solicitado previamente **no** autoriza pushes futuros: la
  autorización debe pedirse de nuevo para cada publicación.
- Si el usuario pide commit y push en la misma instrucción, se permite el push
  únicamente para ese commit.
- Nunca commitear archivos de log, temporales o generados (`error.log`,
  `dist/`, `build/`) salvo instrucción expresa.
