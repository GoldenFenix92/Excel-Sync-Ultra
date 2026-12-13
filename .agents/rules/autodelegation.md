---
name: autodelegation
description: Regla de autodelegacion inteligente a subagentes OmniRoute segun el tipo de tarea, con failover automatico a otro combo si el subagente falla.
trigger: always_on
---

# Autodelegacion a Subagentes OmniRoute

## Regla Principal

El agente **delega automaticamente** sin pedir permiso al usuario. Ante una tarea
delegable, elige el subagente mas adecuado de la flota, lo lanza y continua con trabajo no
dependiente. Solo se vuelve al usuario cuando la flota se agota o la tarea requiere una
decision humana.

**Nunca** se espera en silencio: mientras el subagente trabaja, el orquestador avanza en lo
que no dependa del resultado.

## Flota de Subagentes

Los subagentes viven en `.opencode/agents/` y ya tienen el `model` fijado. Se invocan por
su ID, sin pasar `model` salvo que se quiera forzar otro combo.

## Mapeo 1:1 Combo <-> Subagente

Cada combo tiene su subagente dedicado. El `model` de cada subagente fuerza el uso de su respectivo combo de OmniRoute, sin delegar a otro modelo salvo failover.

| Combo | Subagente | `model` forzado | Especialidad |
|---|---|---|---|
| `ComboGratis` | `combo-gratis` | `omniroute-lossy/ComboGratis` | Vision, general, multimodal, gratuito |
| `CodigoGratis` | `codigo-gratis` | `omniroute-lossy/CodigoGratis` | Codigo gratuito (nvidia/groq/openrouter) |
| `PruebasRapidas` | `pruebas-rapidas` | `omniroute-lossy/PruebasRapidas` | Testing, verificacion ligera, smoke tests |
| `VisionGratis` | `vision-gratis` | `omniroute-lossy/VisionGratis` | Analisis visual, capturas, diagramas |

Subagentes de apoyo (no son combos propios):
| Subagente | `model` forzado | Especialidad |
|---|---|---|
| `codigo-complejo` | `omniroute/auto/best-coding` | Codigo complejo, arquitectura, refactor grande |
| `revisor-calidad` | `omniroute/auto/coding:reliable` | Auditoria post-cambio read-only |
| `explore` (built-in) | hereda el modelo de sesion | Busqueda masiva de archivos/patrones |

`ComboGF` ya no existe en la instancia actual; no usarlo en cadenas de failover.

## Matriz de Decision (Tarea -> Combo / Subagente respectivo)

La delegacion se hace siempre al subagente de su combo respectivo. El orden de failover sigue la cadena indicada.

| Tipo de tarea | Combo / Subagente principal | Cadena de failover |
|---|---|---|
| Busqueda masiva (>10 archivos, patrones complejos) | `explore` (sesion actual) | `CodigoGratis` (`codigo-gratis`) -> `ComboGratis` (`combo-gratis`) |
| Codigo complejo / arquitectura / refactor grande | `CodigoGratis` (`codigo-gratis`) | `PruebasRapidas` (`pruebas-rapidas`) -> `ComboGratis` (`combo-gratis`) |
| Debugging de errores concretos | `CodigoGratis` (`codigo-gratis`) | `PruebasRapidas` (`pruebas-rapidas`) |
| Vision, capturas, diagramas, UI visual | `VisionGratis` (`vision-gratis`) | `ComboGratis` (`combo-gratis`) |
| Pruebas, testing, validacion rapida | `PruebasRapidas` (`pruebas-rapidas`) | `ComboGratis` (`combo-gratis`) -> `CodigoGratis` (`codigo-gratis`) |
| Migracion masiva o tarea larga (>5 min) | `CodigoGratis` (`codigo-gratis`) | `PruebasRapidas` (`pruebas-rapidas`) -> `ComboGratis` (`combo-gratis`) |
| Auditoria post-cambio (solo lectura) | `revisor-calidad` (read-only) | `PruebasRapidas` (`pruebas-rapidas`) |
| Pregunta conceptual / chat | **No delegar** (respuesta directa del orquestador) | - |
| Tarea economica / ligera | `PruebasRapidas` (`pruebas-rapidas`) | `ComboGratis` (`combo-gratis`) -> `CodigoGratis` (`codigo-gratis`) |

Regla de delegacion: **una tarea = un combo**. Nunca se mezcla dos combos en una misma ejecucion salvo que el failover lo exija.

## Procedimiento de Lanzamiento

1. Clasificar la tarea con la matriz de decision.
2. Verificar el pre-flight de `task-verification.md` (git, alcance, baseline).
3. Crear el subagente:
   `subagent({ agent: "<id>", description: "<id> - <tarea>", prompt: "<contexto + criterios de exito>" })`.
4. Incluir en el prompt: objetivo, archivos permitidos, archivos protegidos, criterios de
   exito y formato de reporte.
5. Continuar con trabajo no dependiente mientras el subagente corre.
6. Al recibir el resultado, aplicar el post-flight antes de commitear.

## Failover Automatico (Re-delegacion)

Se considera que un subagente **tuvo problemas con la tarea** cuando:

- Reporta error, timeout, limite de tasa agotado o falta de capacidad.
- Devuelve un resultado vacio, invalido o que no cumple los criterios de exito.
- Indica explicitamente que no puede completarla.

Ante cualquiera de esos casos:

1. **No insistir** con el mismo subagente ni repetir el prompt identico.
2. Avanzar al **siguiente combo** de la cadena de failover segun el tipo de tarea.
3. Entregar al nuevo subagente el contexto acumulado: objetivo, archivos tocados, error
   exacto y enfoques ya descartados.
4. Registrar en el reporte: combo que fallo, motivo y combo de reemplazo.
5. Maximo **3 re-delegaciones** por tarea. Al agotarlas, aplicar
   `infinite-loop-prevention.md` y escalar al usuario con el contexto completo.

## Integracion con Otras Reglas

- **Commits**: si el subagente modifico archivos, aplicar `git-workflow.md`.
- **Bucles**: el failover se detiene a los 3 intentos; la regla de 10 intentos por problema
  sigue vigente en `infinite-loop-prevention.md`.
- **Calidad**: todo cambio pasa por `task-verification.md` y
  `post-change-quality-audit.md` antes de commitear.
