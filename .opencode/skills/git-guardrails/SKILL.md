---
name: git-guardrails
description: Guardianes de Git para ExcelSync Ultra: aplicar flujo de commits, proteger rama main y evitar push automático sin autorización.
---

# Git Guardrails Skill

## Uso recomendado

Cuando necesites:
- Aplicar la regla de commit por cambio verificado.
- Proteger la rama `main` de pushes no autorizados.
- Contar commits locales pendientes (`git rev-list --count origin/main..HEAD`).
- Push automático solo al acumular 5 commits locales.

## Reglas obligatorias

1. **Commit siempre**: después de cada cambio verificado, crear commit con mensaje claro en español.
2. **Push nunca sin autorización**: con menos de 5 commits acumulados, prohibido `git push`, `git push --force` ni publicar tags/ramas.
3. **Push automático a 5**: al acumular 5 commits locales sin publicar, ejecutar `git push` automáticamente.
4. **Sin archivos temporales**: nunca commitear `error.log`, `dist/`, `build/`, `preferences.json` salvo instrucción expresa.
5. **Archivos protegidos**: `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json` son solo lectura.

## Excepciones

- Si el usuario pide commit y push en la misma instrucción, se permite el push solo para ese commit y se reinicia el contador.
- Un push solicitado previamente no autoriza pushes futuros fuera de la regla de 5 commits.