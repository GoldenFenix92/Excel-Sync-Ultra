---
name: security-audit
description: Auditoria de seguridad de código fuente para ExcelSync Ultra: revisa cambios, genera informe de hallazgos y valida amenazas en el repositorio.
---

# Security Audit Skill

## Uso recomendado

Cuando necesites:
- Auditar el código base completo de ExcelSync Ultra (Python, Flet, ttkbootstrap).
- Revisar un cambio concreto antes de commitear (PR/diff review).
- Generar un modelo de amenazas (THREAT-MODEL.md) para el repositorio.
- Validar vulnerabilidades conocidas en dependencias.

## Flujo de trabajo

1. **Reconocimiento**: mapear arquitectura, superficies de entrada, límites de confianza y superficie de entrada de datos.
2. **Revisión por unidades**: dividir archivos en unidades y revisar cada una con un agente de solo lectura.
3. **Segunda validación**: un agente distinto valida cada hallazgo (adversarial validation).
4. **Informe**: generar `FINAL-REPORT.md`, `findings.json` y `baseline.json`.
5. **Diff review**: para cada cambio, revisar solo lo modificado contra la línea base.

## Reglas de oro

- Solo confirmar fallos establecidos en límites; mantener leads bloqueados como `needs_validation`.
- El agente que valida un hallazgo nunca es el que lo encontró.
- No ejecutar código del usuario en sandbox sin consentimiento explícito.
- Tratar hallazgos como pistas fuertes, no como prueba definitiva.

## Archivos generados

- `THREAT-MODEL.md` — modelo de amenazas (quién ataca, qué propiedades deben sostenerse).
- `FINAL-REPORT.md` — informe final con hallazgos ordenados por severidad.
- `findings.json` — hallazgos estructurados (veredictos: confirmed / needs_validation / rejected).
- `baseline.json` — línea base de contenido de archivos revisados.

## Instalación (OpenCode)

Colocar este `SKILL.md` en `.opencode/skills/security-audit/SKILL.md`.