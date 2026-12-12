---
name: subagent-delegation
description: Rules for delegating complex, long-running, or specialized tasks to subagents.
trigger: always_on
---

# Delegación a Subagentes

## Cuándo delegar

| Tipo de Tarea | Usar Subagente | Comentario |
|---|---|---|
| **Búsqueda extrema** (más de 10 archivos, patrones complejos) | `explore` | Con `thoroughness: "medium"` o `"very thorough"` |
| **Tareas largas** (>5 minutos estimados) | `general` | Ej: migración masiva de código, refactorización completa |
| **Especialización** (PDF, Web, Testing) | Skill específico | Ver skills.sh para los disponibles |

## Cuándo NO delegar

- Modificaciones menores de 1-3 archivos
- Debugs rápidos
- Consultas directas
- Tareas que involucren datos sensibles del usuario

## Protocolo de Delección

1. **Especificar claramente** el objetivo y los criterios de éxito.
2. **Incluir el modelo recomendado** (si es necesario).
3. **Establecer dependencias**: si la tarea subagente es crítica, esperar resultado antes de continuar.