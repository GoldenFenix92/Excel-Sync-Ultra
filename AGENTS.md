# AGENTS.md - ExcelSync Ultra v3.0

## Protocolo de Operacion (Orquestador)
- **Investigacion**: priorizar fuentes ejecutables (config, scripts, tests) sobre prosa.
- **Flujo**: `Analisis -> Pre-Flight -> Planificacion (TODO) -> Implementacion -> Post-Flight -> Commit`.
- **Puertas obligatorias**: ninguna tarea inicia sin pre-flight ni termina sin post-flight
  (`.agents/rules/task-verification.md`).
- **Cambios**: prohibido modificar datos originales; generar siempre archivos de salida nuevos.
- **Comunicacion**: respuestas concisas, directas, en espanol y sin preambulos.
- **Git**: commit por cambio verificado. `push` automatico solo al acumular **5 commits
  locales**; con menos, prohibido sin autorizacion explicita del usuario
  (`.agents/rules/git-workflow.md`).
- **Bucles**: tras **10 intentos fallidos** sobre el mismo problema, detenerse y cambiar de
  modelo entregando el contexto acumulado (`.agents/rules/infinite-loop-prevention.md`).
- **Autodelegacion**: delegar automaticamente al subagente OmniRoute adecuado, **sin pedir
  permiso**. Si falla, re-delegar al siguiente combo de la cadena de failover
  (`.agents/rules/autodelegation.md`).

## Puertas de Verificacion por Tarea

### Pre-Flight (antes de tocar nada)
1. Leer `AGENTS.md` y las reglas de `.agents/rules/`.
2. `git status --short`, `git log --oneline -5` y
   `git rev-list --count origin/main..HEAD`; anotar commits locales pendientes.
3. Confirmar que los archivos a modificar son editables (ver seccion siguiente).
4. Clasificar la tarea y elegir combo/subagente con la matriz de autodelegacion.
5. Escribir un TODO con criterios de exito verificables.
6. Baseline: `python -m pytest tests/ -q` y anotar el resultado inicial.

### Post-Flight (antes de commitear y reportar)
1. `git diff --stat` y `git diff` limitados al alcance aprobado; cero cambios colaterales.
2. `python -m pytest tests/ -q` -> **0 errores y 0 fallos**.
3. `python -m compileall -q <archivos>` o smoke import de lo modificado.
4. Si el cambio es visual o de arranque: `python main_flet.py` inicia sin traceback y se
   confirma la revision visual.
5. Sin emojis decorativos, imports/variables sin usar, secretos ni rutas absolutas personales.
6. Verificar que solo se generaron archivos de salida nuevos (datos originales intactos).
7. Commit convencional en espanol; `push` solo si se alcanzo el umbral de 5 commits.
8. Reporte final: combo/subagente usado, failover aplicado, tests, archivos, hash del commit
   y riesgo residual.

Cualquier fallo en los pasos 1-8 bloquea el commit y obliga a corregir o re-delegar con el
contexto acumulado. Detalle completo: `.agents/rules/task-verification.md`.

## Delegacion a Subagentes OmniRoute
| Tipo de tarea | Subagente (`.opencode/agents/`) | Modelo forzado |
|---|---|---|
| Vision, capturas, diagramas, UI visual | `vision-gratis` | `omniroute-lossy/VisionGratis` |
| Codigo complejo, arquitectura, refactor | `codigo-complejo` | `omniroute/auto/best-coding` |
| Codigo gratuito, parches acotados | `codigo-gratis` | `omniroute-lossy/CodigoGratis` |
| Pruebas, validacion rapida, smoke tests | `pruebas-rapidas` | `omniroute-lossy/PruebasRapidas` |
| Trabajo general gratuito / multimodal | `combo-gratis` | `omniroute-lossy/ComboGratis` |
| Auditoria post-cambio read-only | `revisor-calidad` | `omniroute/auto/coding:reliable` |
| Busqueda masiva (>10 archivos) | `explore` (built-in) | hereda |

Cadenas de failover y reglas: `.agents/rules/autodelegation.md`.
Catalogo de combos y modelos: `.agents/rules/omniroute-combos.md`.

## Core Architecture
- **Tipo**: aplicacion de escritorio Python. UI nueva en **Flet 1.1.4**; UI legado en
  `ttkbootstrap 2.0`.
- **Entrypoint activo**: `main_flet.py` (NavigationRail con 5 modulos, toggle claro/oscuro).
- **Entrypoint legacy**: `main.py` (ttkbootstrap).
- **Patron**: UI/logica separadas. La logica de negocio (`*_logic.py`) es intocable.
- **Vistas Flet**: `views/<modulo>_view.py` (`crear_<modulo>_view`).
- **Servicios**: `services/<modulo>_service.py` (adaptadores; no modificar).
- **Modulos**: `sync`, `unlock`, `clean`, `repair`, `audit`.

## Archivos Editables vs Protegidos
**Editables**
- `main_flet.py`, `ui_theme_flet.py`, `views/*.py`
- `.agents/**`, `.opencode/**`, `AGENTS.md`, `opencode.jsonc`, documentacion

**Protegidos (solo lectura)**
- `*_logic.py`, `main.py`, `ui_theme.py`, `services/*_service.py`
- `styles.json`, archivos de entrada del usuario y datos originales

## Developer Commands
- Ejecutar UI Flet: `python main_flet.py`
- Ejecutar UI legacy: `python main.py`
- Tests: `python -m pytest tests/ -q`
- Build: `pyinstaller "ExcelSync Ultra.spec"`
- Datos de prueba: `python generador_test.py`

## Convenciones UI (Flet 1.1.4)
- Iconos: `ft.icons.Icons.<NOMBRE>` (no `ft.icons.<NOMBRE>`).
- Botones: `ft.FilledButton("Texto", ...)`; `text=` no es valido.
- Bordes: `ft.Border.all(...)`; padding: `ft.Padding.symmetric(...)`.
- Colores: `ft.Colors.*`; no usar `SURFACE_VARIANT` ni `OUTLINE_VARIANT`.
- `FilePicker` es un **Service**: `file_picker = ft.FilePicker()` al inicio de la vista.
  Nunca `page.overlay.append(file_picker)`.
- NavigationRail: `selected_label_text_style` (no `selected_label_style`).
- Colores por modulo: sync `#3498db`, unlock `#e67e22`, clean `#2ecc71`,
  repair `#e74c3c`, audit `#9b59b6`.
- Tema oscuro: rail `#2a2a2a`, header `#333333`, texto `#eeeeee`.
  Tema claro: rail `#f0f0f0`, header `#ffffff`, texto `#222222`.
- Legado ttkbootstrap: usar `bootstyle` por modulo; `ttk.Button` no acepta `font=`.

## Skills (OpenCode)
Descubiertos desde `.opencode/skills/<id>/SKILL.md`:
- `frontend-design` - UI Flet/ttkbootstrap.
- `brand-guidelines` - identidad visual y paleta.
- `pdf` - extraccion, union, division, OCR de PDFs.
- `security-audit` - auditoria de seguridad del repositorio.
- `code-review` - revision de cambios antes de commitear.
- `diagnosing-bugs` - diagnostico de errores concretos.
- `setup-pre-commit` - hooks de pre-commit.
- `git-guardrails` - flujo de commits y proteccion de rama main.

## OmniRoute
- Proxy local: `http://localhost:20128/v1`; provider `@opencode/ai/providers/openai-compatible`.
- Combos reales: `ComboGratis`, `CodigoGratis`, `PruebasRapidas`, `VisionGratis`.
- Forzar combo: `omniroute-lossy/<combo>`; auto-seleccion: `omniroute/auto/*`.
- Pool actual: `nvidia`, `groq`, `openrouter` (modelos `:free`).
- El flag `--combo` del CLI envia un parametro que NVIDIA rechaza; usar `-m <combo>`.
- Catalogo detallado y modelos: `.agents/rules/omniroute-combos.md`.
