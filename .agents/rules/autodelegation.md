---
name: autodelegation
description: Regla de autodelegación inteligente a subagentes OmniRoute según el tipo de tarea, con failover automático a otro combo si el subagente falla.
trigger: always_on
---

# Autodelegación a Subagentes OmniRoute

## Regla Principal

El agente **delega automáticamente** sin pedir permiso al usuario. Ante una
tarea delegable, se elige el subagente más adecuado de la flota, se lanza y se
continúa con trabajo no dependiente. Solo se vuelve al usuario cuando la flota
se agota o la tarea requiere una decisión humana.

**Nunca** se espera en silencio: mientras el subagente trabaja, el orquestador
avanza en lo que no dependa del resultado.

## Flota de Subagentes (Catálogo)

Todos los subagentes son de tipo `general` salvo que se indique `explore`.
El campo `model` fuerza el combo real; si ese ID falla, lanzar el subagente sin
`model` (heredará el modelo de sesión) y dejar constancia en el reporte.

| Combo | Tipo | `model` (forzar combo) | Especialidad | Session ID actual |
|---|---|---|---|---|
| `ComboGratis` | general | `omniroute-lossy/ComboGratis` | Visión, gratuito, multimodal | `ses_d94a0c561ffeZv7O0MfshT2Lgt` |
| `CodigoGratis` | general | `omniroute-lossy/CodigoGratis` | Código gratuito (groq/nvidia) | `ses_d94a0c561ffdoDDSmSAXik5oET` |
| `ComboGF` | general | `omniroute-lossy/ComboGF` | Multi-proveedor general | `ses_d94a0c560ffdh691yGzNcG3BXW` |
| `PruebasRapidas` | general | `omniroute-lossy/PruebasRapidas` | Testing, verificación ligera | `ses_d94a0c558ffdJLVEr03P1c9FpX` |
| `VisionGratis` | general | `omniroute-lossy/VisionGratis` | Análisis visual, diagramas | `ses_d94a0c556ffdodHZ38rd5z3dK0` |
| `auto` | general | `omniroute/auto` | Auto-selección de modelo | `ses_d94a0c54fffekqn4EoSa3TOfQe` |
| `auto/best-coding` | general | `omniroute/auto/best-coding` | Código complejo, refactor | `ses_d94a0c54effeEstS6htCZ4WjKO` |
| `auto/best-fast` | general | `omniroute/auto/best-fast` | Baja latencia | `ses_d94a0c54dffeakYpTpPmA1xHHL` |
| `auto/best-free` | general | `omniroute/auto/best-free` | Gratuito | `ses_d94a0c54cffeQw0Oo00gVKxMQ0` |
| `auto/chat` | general | `omniroute/auto/chat` | Conversacional | `ses_d94a0c54bffeTgctadaHg4CioE` |
| `auto/coding` | general | `omniroute/auto/coding` | Programación general | `ses_d94a0c54affeSzivBQ0PqNbJy9` |
| `auto/coding:free` | general | `omniroute/auto/coding` + nota free | Código sin costo | `ses_d94a0c548ffegPF5gHNKUhgmML` |
| `auto/coding:reliable` | general | `omniroute/auto/coding` + nota reliable | Código confiable | `ses_d94a0c538ffe5vVQ4y1ulWbzg6` |
| `auto/thrifty` | general | `omniroute/auto/thrifty` | Económico, eficiente | `ses_d94a0c537ffeLScToIbAx3lXJS` |

**Nota sobre Session IDs:** los IDs de la tabla solo son válidos en la sesión
actual. Al iniciar una sesión nueva, los subagentes se recrean bajo demanda
(ver "Procedimiento de Lanzamiento") y la tabla se ignora.

## Matriz de Decisión (Tarea -> Primer candidato)

| Tipo de tarea | Delegar a | Cadena de failover |
|---|---|---|
| Búsqueda masiva (>10 archivos, patrones complejos) | `explore` (very thorough) | `ComboGF` -> `auto/best-coding` |
| Código complejo / arquitectura / refactor grande | `auto/best-coding` | `CodigoGratis` -> `ComboGF` -> `auto/coding` |
| Debugging de errores concretos | `auto/coding:reliable` | `CodigoGratis` -> `auto/coding` |
| Visión, capturas de pantalla, diagramas, UI visual | `VisionGratis` | `ComboGratis` |
| Pruebas, testing, validación rápida | `PruebasRapidas` | `auto/best-fast` -> `auto/thrifty` |
| Migración masiva o tarea larga (>5 min) | `auto/coding` | `ComboGF` -> `CodigoGratis` |
| Pregunta conceptual / chat | **No delegar** (respuesta directa) | — |
| Tarea económica / ligera | `auto/thrifty` | `auto/best-free` -> `CodigoGratis` |

## Procedimiento de Lanzamiento

1. Clasificar la tarea con la matriz de decisión.
2. Si existe Session ID vigente para el combo elegido, reenviar la tarea con
   `subagent({ agent, sessionID, description, prompt })`.
3. Si no existe, crear el subagente:
   `subagent({ agent: "general", description: "<combo> - <tarea>", prompt: "<contexto del combo + instrucción>", model: "<model del catálogo>" })`.
4. Si el `model` falla (ID desconocido, combo no disponible), reintentar una vez
   **sin** `model` y registrar la incidencia.
5. Continuar con trabajo no dependiente mientras el subagente corre.

## Failover Automático (Re-delegación)

Se considera que un subagente **tuvo problemas con la tarea** cuando:

- Reporta error, timeout, límite de tasa agotado o falta de capacidad.
- Devuelve un resultado vacío, inválido o que no cumple los criterios de éxito.
- Indica explícitamente que no puede completarla.

Ante cualquiera de esos casos:

1. **No insistir** con el mismo subagente ni repetir el prompt idéntico.
2. Avanzar al **siguiente combo** de la cadena de failover según el tipo de tarea.
3. Entregar al nuevo subagente el contexto acumulado: objetivo, archivos
   tocados, error exacto y enfoques ya descartados.
4. Registrar en el reporte: combo que falló, motivo, combo de reemplazo.
5. Máximo **3 re-delegaciones** por tarea. Al agotarlas, aplicar
   `.agents/rules/infinite-loop-prevention.md` y escalar al usuario con el
   contexto completo en lugar de seguir iterando.

## Integración con Otras Reglas

- **Commits**: si el subagente modificó archivos, aplicar
  `.agents/rules/git-workflow.md` (commit por cambio verificado).
- **Bucles**: el failover se detiene a los 3 intentos; la regla de 10 intentos
  por problema sigue vigente en `infinite-loop-prevention.md`.
- **Calidad**: cambios en código Python pasan por
  `post-change-quality-audit.md` y `python -m pytest tests/` antes de commitear.