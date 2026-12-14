---
name: subagent-delegation
description: Cuando delegar y cuando NO delegar tareas a subagentes en paralelo.
---

# Regla de Delegación a Subagentes

## Principio
Delegar en **paralelo** a subagentes especializados cada vez que una tarea toque **dos o más áreas distintas** del proyecto (UI, lógica, pruebas, build, seguridad). El orquestador ejecuta directamente cuando la tarea es acotada a un solo ámbito.

## Los 5 subagentes disponibles

| Subagente | Modelo sugerido | Especialidad | Áreas clave |
|-----------|-----------------|--------------|-------------|
| `ui-specialist` | `omniroute/auto/best-coding` | Frontend Flet 1.1.4 | `main_flet.py`, `ui_theme_flet.py`, `views/*_view.py`, NavigationRail, temas claro/oscuro, paleta por módulo, `FilePicker` como Service |
| `logic-specialist` | `omniroute/auto/best-coding` | Lógica de negocio / Excel | `*_logic.py` (solo lectura), `services/*_service.py` (adaptadores), sync, unlock, clean, repair, audit |
| `test-specialist` | `omniroute-lossy/PruebasRapidas` | Testing y QA | `tests/` (73 pruebas), `pytest`, smoke imports, `compileall`, regresiones, `generador_test.py` |
| `build-specialist` | `omniroute/auto/coding:reliable` | Build y packaging | `pyinstaller "ExcelSync Ultra.spec"`, `dist/`, versionado SemVer (`package.json`), tags de release |
| `security-auditor` | `omniroute/auto/coding:reliable` | Seguridad y auditoría | `security-audit` skill, `post-change-quality-audit`, escaneo de secrets, rutas absolutas, `opencode.jsonc` |

## Protocolo de delegación

1. El orquestador identifica las áreas afectadas por la tarea.
2. Si afecta ≥2 áreas, lanza los subagentes correspondientes **en paralelo**, cada uno con:
   - Objetivo concreto
   - Archivos afectados (solo editables: `main_flet.py`, `ui_theme_flet.py`, `views/*.py`, `.agents/**`, `.opencode/**`, docs)
   - Reglas aplicables de `.agents/rules/`
   - Criterios de éxito verificables
3. Cada subagente responde con su avance; el orquestador integra y verifica.
4. **Failover**: si un subagente falla, pasar al siguiente combo de la cadena con el contexto acumulado. Máximo 3 re-delegaciones; luego escalar al usuario.
5. **Autodelegación desactivada por defecto**: el orquestador decide cuándo activar delegación; no hay autocreación de tareas recursivas.

## Puertas obligatorias al delegar
- Cada subagente respeta `task-verification.md` (pre-flight y post-flight).
- Ningún subagente modifica archivos protegidos: `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`, `styles.json`.
- Cero commits sin aprobación del orquestador; push solo con 5 commits locales acumulados o autorización explícita.

## Cuándo NO delegar
- Preguntas conceptuales o de chat: responder directamente.
- Tareas acotadas a un solo archivo o área: ejecutar directamente.
- Manejo de secretos o API keys: nunca delegar; gestionar por variables de entorno fuera del repositorio.
