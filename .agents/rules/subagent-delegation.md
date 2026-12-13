---
name: subagent-delegation
description: Criterios para decidir cuando delegar a un subagente, que agente usar y como verificar su resultado antes de integrarlo.
trigger: always_on
---

# Delegacion a Subagentes

## Cuando delegar

| Tipo de tarea | Subagente | Comentario |
|---|---|---|
| Busqueda extrema (>10 archivos, patrones complejos) | `explore` | `thoroughness: "medium"` o `"very thorough"` |
| Codigo complejo / refactor / migracion | `codigo-complejo` | Cadena: `codigo-gratis` -> `pruebas-rapidas` |
| Codigo acotado sin costo | `codigo-gratis` | Cadena: `pruebas-rapidas` -> `combo-gratis` |
| Vision / capturas / diagramas | `vision-gratis` | Cadena: `combo-gratis` |
| Pruebas / validacion rapida | `pruebas-rapidas` | Cadena: `combo-gratis` -> `codigo-gratis` |
| Auditoria post-cambio | `revisor-calidad` | Solo lectura; no edita archivos |
| Tarea larga (>5 min estimados) | `codigo-complejo` | No bloquear: seguir con trabajo no dependiente |

## Cuando NO delegar

- Modificaciones menores de 1-3 archivos.
- Debugs rapidos o consultas directas.
- Tareas que involucren datos sensibles del usuario.
- Preguntas conceptuales o conversacion (respuesta directa del orquestador).

## Protocolo de Delegacion

1. **Objetivo claro**: describir el resultado esperado y los criterios de exito.
2. **Alcance**: listar archivos editables y recordar los protegidos
   (`*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`).
3. **Contexto**: errores exactos, comandos ya ejecutados y enfoques descartados.
4. **Verificacion**: exigir tests y reporte; el orquestador ejecuta el post-flight antes de
   aceptar el resultado.
5. **Dependencias**: si el resultado es critico, esperar antes de continuar; si no, avanzar
   en paralelo con trabajo no dependiente.

## Formato de Reporte Esperado

- Resumen de lo hecho y archivos tocados.
- Comandos ejecutados y resultado de tests.
- Riesgos, pendientes y cualquier desviacion del alcance.
- Si fallo: causa exacta y contexto para el siguiente combo del failover.
