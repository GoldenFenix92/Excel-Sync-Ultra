# Referencia Técnica — ExcelSync Ultra v3.1.0

Documento de arquitectura y referencia para desarrolladores.  
Úsalo como punto de comparación para mantener el funcionamiento actual y para diagnosticar errores recurrentes en futuros cambios.

---

## 1. Resumen Ejecutivo

ExcelSync Ultra es una suite de escritorio Python construida con **Flet 1.1.4**. Permite a profesionales manipular libros de Excel mediante 5 módulos: Sincronización, Liberación de protecciones, Limpieza extrema, Recuperación y reparación, y Auditoría de fórmulas.

- **Entry point único**: `main.py`
- **Versión SemVer**: `3.1.0` (fuente única de verdad en `package.json`)
- **Arquitectura**: UI (`views/*_view.py`) → Servicios (`services/*_service.py`) → Lógica de negocio (`*_logic.py`, solo lectura)
- **Estado de tests**: 30 passing, 1 fallo preexistente (dato de prueba ausente)

---

## 2. Stack y Dependencias

| Componente | Versión | Rol |
|------------|---------|-----|
| Python | 3.14 | Runtime |
| Flet | 1.1.4 | Framework UI |
| ttkbootstrap | 2.2.8 | UI legacy (referencia, no usado en entrypoint activo) |
| openpyxl | 3.1.5 | Lectura/escritura XLSX |
| xlwings | 0.37.17 | Automatización Excel (sync, detección hojas) |
| pandas | 3.1.2 | Manipulación de datos (sync) |
| psutil | 7.2.2 | Gestión de procesos Excel |
| Pillow | 13.0.0 | Imágenes |
| xlrd | 2.0.2 | Lectura XLS legacy |
| pytest | 9.2.0 | Tests |
| PyInstaller | 6.22.3 | Build de ejecutable |

---

## 3. Arquitectura General

```
ExcelSync Ultra Suite
│
├── main.py                          # Entry point único (Flet 1.1.4)
├── ui_theme_flet.py                 # Tema, colores, EstadoUI, SnackBar/Dialog/Banner
├── styles.json                      # Paleta y bootstyle por módulo
├── preferences.json                 # Preferencia de tema (tema_oscuro)
├── package.json                     # Versión SemVer (fuente única de verdad)
├── requirements.txt                 # Dependencias de Python
├── ExcelSync Ultra.spec             # Configuración PyInstaller
├── logo.ico                         # Icono de la aplicación
│
├── views/                           # Vistas Flet (editables)
│   ├── sync_view.py                 # Sync (2 archivos, mapeo columnas)
│   ├── unlock_view.py               # Liberar protecciones
│   ├── clean_view.py                # Limpieza extrema
│   ├── repair_view.py               # Recuperación y reparación
│   ├── audit_view.py                # Auditoría de fórmulas
│   └── base_view.py                 # Clase base (patrón, no usada actualmente)
│
├── services/                        # Adaptadores Flet → lógica (editables)
│   ├── sync_service.py
│   ├── unlock_service.py
│   ├── clean_service.py
│   ├── repair_service.py
│   └── audit_service.py
│
├── *_logic.py                       # Lógica de negocio (PROTEGIDA, solo lectura)
│   ├── sync_logic.py
│   ├── unlock_logic.py
│   ├── clean_logic.py
│   ├── repair_logic.py
│   └── audit_logic.py
│
├── tests/                           # Pruebas unitarias (30 passing, 1 fallo preexistente)
│   ├── test_alertas_flet.py
│   ├── test_flujo_seleccion_archivo.py
│   └── test_modulos_vistas.py
│
└── tests/data/                      # Datos de prueba (no modificar)
```

---

## 4. Entry Point y Flujo Principal (`main.py`)

### Flujo de navegación

```
[Pantalla inicial: selector de archivo]
        │
        ▼  Usuario selecciona .xlsx/.xlsm/.xltx/.xltm/.xls/.csv
[Diálogo modal: ¿Qué deseas hacer? — 5 módulos]
        │
        ├─ Sync  ──► [Diálogo: Origen (nativa) o Externo (fuente)?]
        │              │
        │              ▼
        │         [Vista Sync: 2 slots de archivo, dropdowns hojas/llaves, mapeo]
        │
        ├─ Unlock ──► [Vista Unlock: archivo precargado, botón Liberar]
        ├─ Clean  ──► [Vista Clean: archivo precargado, botón Limpiar]
        ├─ Repair ──► [Vista Repair: archivo precargado, Rescatar / Convertir]
        └─ Audit  ──► [Vista Audit: archivo precargado, botón Auditar, DataTable]
        │
        └─ [Header: botón Volver] ──► Regresa a pantalla inicial
```

### Datos técnicos de `main.py`

| Parámetro | Valor |
|-----------|-------|
| Ventana | `680×700`, `min 380×480`, resizable, icono `logo.ico` |
| Centrado | `page.run_task(_centrar_ventana)` al iniciar |
| Tema | Oscuro/claro leído de `preferences.json` (`tema_oscuro`) |
| FilePickers | 7 instancias creadas una sola vez al inicio |
| Diálogo módulos | `ft.AlertDialog` modal, tamaño adaptativo al resize |
| API de diálogos | `page.show_dialog(dlg)` con `open=True` |
| API de progreso | `page.run_thread()` para lógica, `page.run_task()` para async |
| Resize | `page.on_resize` adapta diálogo y llama a `on_resize` de la vista activa |

### FilePickers creados (una sola vez)

1. `file_picker_inicial` — pantalla inicial
2. `sync_nativa` — archivo origen nativo (Sync)
3. `sync_externa` — archivo fuente externa (Sync)
4. `unlock` — archivo a liberar
5. `clean` — archivo a limpiar
6. `repair` — archivo a reparar/convertir
7. `audit` — archivo a auditar

**Regla crítica**: ninguno se agrega a `page.overlay`. Son Services que se auto-registran al instanciarse.

### Estado compartido

```python
archivo_inicial: dict = {}   # {"ruta": str, "nombre": str}
modulo_seleccionado: dict = {}   # {"modulo": str}
loading_pickers: set[str] = set()  # claves de pickers en carga
dialogo_modulos_activo: dict = {"dlg": None, "contenedor": None}
```

---

## 5. Vistas de Módulos

Todas siguen el contrato:
```python
def crear_<modulo>_view(
    page: ft.Page,
    estado: EstadoUI,
    on_archivo_seleccionado=None,
    file_pickers=None,
    archivo_inicial: dict | None = None,
    loading_pickers: set[str] | None = None,
) -> ft.Control:
```

### Sync (`sync_view.py`) — Complejo, dos archivos

**FilePickers**: `sync_nativa`, `sync_externa`

**Diálogo Origen/Externo**: al recibir `archivo_inicial`, pregunta si el archivo es origen (nativa) o externo (fuente).

**Controles clave**:
- `hoja_nativa_dropdown`, `hoja_externa_dropdown` — selección de hoja
- `col_llave_nativa_dropdown`, `col_llave_externa_dropdown` — columna clave
- `mapeo_rows` — filas dinámicas `Col externa → Col nativa`
- `progreso` — `ft.ProgressBar`
- `txt_estado` — mensaje de estado

**Flujo Sync**:
1. Seleccionar archivo nativo y/o externo
2. Cargar hojas vía `sync_service.obtener_hojas(ruta)`
3. Cargar columnas vía `sync_service.detectar_tabla_inteligente(ruta, hoja)`
4. Auto-llenar mapeo por normalización de nombres (`sync_service.normalizar_para_match`)
5. Clic "Sincronizar" → valida rutas, hojas, columnas clave → construye mapeo `{col_nativa: col_externa}`
6. Ejecutar en `page.run_thread(_ejecutar)` → `sync_service.procesar_actualizacion_adaptado(...)`
7. Resultado: mensaje de éxito con conteo de actualizaciones y registros nuevos

**Salida**: libro nativo actualizado in-place (se guarda sobre el original). Hoja opcional `Nuevos_Sincronizados` con registros nuevos.

### Unlock, Clean, Repair, Audit — Estructura idéntica

Cada uno tiene un solo FilePicker y una tarjeta de archivo (`archivo_card`) que se muestra si hay `archivo_inicial`.

| Modulo | Color | Botón principal | Servicio | Sufijo salida |
|--------|-------|----------------|----------|---------------|
| unlock | `#e67e22` | "Liberar protecciones" | `quitar_proteccion_excel` | `_LIBERADO.ext` |
| clean | `#2ecc71` | "Limpiar" | `limpiar_excel_extremo` | `_LIMPIO.xlsx` |
| repair | `#e74c3c` | "Rescatar datos" / "Convertir moderno" | `recuperar_datos_forense` / `convertir_a_moderno` | `_RESCATADO_FORCE.xlsx` / `_CONVERTIDO.xlsx` |
| audit | `#9b59b6` | "Auditar" | `auditar_formulas` | Reporte en pantalla (DataTable) |

**Patrón común**:
- Botón con `bgcolor=color_modulo`, `color=texto_contraste`
- Ejecución en `page.run_thread(_ejecutar)`
- Barra de progreso visible durante la operación
- SnackBar al finalizar (`estado.mostrar_mensaje`)

### `base_view.py`

Clase `BaseView` definida como patrón de reutilización (no usada actualmente por las vistas). Proporciona:
- `crear_file_picker(nombre)`, `configurar_file_picker(...)`
- `crear_progress_bar()`, `crear_boton_accion()`, `crear_encabezado()`, `crear_tarjeta()`, `crear_selector_archivo()`
- `ejecutar_en_hilo()`, `iniciar_progreso()`, `finalizar_progreso()`, `error_progreso()`
- Método template `construir_vista()` (NotImplementedError)

---

## 6. Servicios y Adaptadores

Cada servicio envuelve la lógica de negocio (`*_logic.py`) y adapta callbacks de progreso a Flet mediante `page.run_thread`.

| Servicio | Funciones expuestas | Lógica subyacente (solo lectura) |
|----------|---------------------|----------------------------------|
| `sync_service.py` | `obtener_hojas`, `detectar_tabla_inteligente`, `normalizar_para_match`, `abrir_archivo_final`, `procesar_actualizacion_adaptado` | `sync_logic.py` |
| `unlock_service.py` | `quitar_proteccion_excel` | `unlock_logic.py` |
| `clean_service.py` | `limpiar_excel_extremo` | `clean_logic.py` |
| `repair_service.py` | `recuperar_datos_forense`, `convertir_a_moderno` | `repair_logic.py` |
| `audit_service.py` | `auditar_formulas` | `audit_logic.py` |

### Patrón de progreso en servicios

```python
def _hacer_callback_progreso(page, progreso_control=None):
    def callback(valor):
        def _actualizar():
            if progreso_control is not None:
                progreso_control.value = max(0.0, min(1.0, float(valor)))
            page.update()
        page.run_thread(_actualizar)
    return callback
```

---

## 7. Lógica de Negocio (Solo Lectura)

Los archivos `*_logic.py` son **intocables**. Los servicios solo delegan en ellos.

### `sync_logic.py` — Sincronización

- `normalizar_para_match(texto)`: normaliza cadenas (uppercase, quita acentos vía NFD, ordena palabras)
- `obtener_hojas(ruta)`: openpyxl primero, fallback xlwings
- `detectar_tabla_inteligente(ruta, pestana)`: detecta fila de encabezados por muestreo (primeras 30 filas)
- `procesar_actualizacion(...)`:
  - Fase 1: actualiza filas existentes del destino que coinciden con llave del origen
  - Fase 2: agrega registros nuevos en hoja `Nuevos_Sincronizados`
  - Colorea celdas actualizadas (amarillo claro) y nuevas (azul claro)
  - Usa xlwings en segundo plano (`visible=False`), mata procesos Excel al finalizar
  - Guarda sobre el archivo nativo original (`shutil.copy2(tmp_nat, ruta_nat)`)

### Otros `*_logic.py` (solo lectura, firmas conocidas)

- `unlock_logic.quitar_proteccion_excel(ruta)` → `(exito, ruta_salida)`
- `clean_logic.limpiar_excel_extremo(ruta, progreso_callback)` → `(exito, ruta_salida)`
- `repair_logic.rescatar_datos_crudos(ruta, progreso_callback)` → `(exito, ruta_salida)`
- `repair_logic.convertir_a_xlsx(ruta)` → `(exito, ruta_salida)`
- `audit_logic.auditar_formulas(ruta, progreso_callback)` → `(exito, errores, vinculos)`

---

## 8. Sistema de Tema y `EstadoUI` (`ui_theme_flet.py`)

### Colores por módulo

| Modulo | Color hex | Texto boton (contraste WCAG AA) | Bootstyle (ttkbootstrap) |
|--------|-----------|---------------------------------|--------------------------|
| sync | `#3498db` | `#111111` | `primary` |
| unlock | `#e67e22` | `#111111` | `warning` |
| clean | `#2ecc71` | `#111111` | `success` |
| repair | `#e74c3c` | `#111111` | `danger` |
| audit | `#9b59b6` | `#ffffff` | `secondary` |

### Colores de tema

| | Oscuro | Claro |
|---|--------|-------|
| Texto principal | `#c9d1d9` | `#1f2328` |
| Texto tenue | `#8b949e` | `#6e7681` |
| Fondo / Header | `#2a2a2a` / `#333333` | `#f0f0f0` / `#ffffff` |

### `EstadoUI(page)`

- `mostrar_mensaje(mensaje, tipo, duracion=4000)` → SnackBar via `page.show_dialog()`. Colores: exito=`#2ecc71`, advertencia=`#e67e22`, error=`#e74c3c`, info=`#3498db`.
- `mostrar_dialogo_info(titulo, mensaje, texto_boton)` → AlertDialog con 1 botón.
- `mostrar_dialogo_confirmacion(...)` → AlertDialog con Cancelar/Aceptar.
- `mostrar_banner(...)` → Banner persistente. Devuelve el banner para ocultarlo después.
- `ocultar_banner()`
- `leer_preferencia(clave, default)` / `guardar_preferencia(clave, valor)` → persistencia en `preferences.json` junto al ejecutable (o script en dev).

### `resource_path(nombre)`

Compatible con PyInstaller `_MEIPASS`. Usado para localizar `styles.json` en builds empaquetados.

### `configurar_tema(page, modo_oscuro, modulo_activo)`

Establece `page.theme_mode` y `page.theme` con `color_scheme_seed` basado en el color del módulo activo.

---

## 9. Patrones Críticos de Flet 1.1.4 (Reglas de Oro)

Estas reglas evitan los errores más recurrentes del proyecto. **No las violar.**

### 9.1 FilePicker como Service

```
✅ CORRECTO:
file_picker = ft.FilePicker()  # Se auto-registra en page._services
file_picker.on_result = handler
await file_picker.pick_files(...)  # dentro de page.run_task o async def

❌ PROHIBIDO:
page.overlay.append(file_picker)   # Causa "Unknown control: FilePicker"
                                    # y TimeoutException en pick_files
```

### 9.2 `pick_files` es async

```python
# ✅ Correcto
async def _pick(e):
    files = await picker.pick_files(...)

btn.on_click = lambda e: page.run_task(_pick, e)

# ❌ Incorrecto
btn.on_click = lambda _: picker.pick_files(...)  # No await, falla silenciosamente
```

### 9.3 Diálogos en Flet 1.1.4

```python
# ✅ Correcto (API oficial de Flet 1.x)
page.show_dialog(dlg)
dlg.open = True
page.update()

# ❌ No existe en Flet 1.1.4
page.open(dlg)

# ❌ No usar para diálogos modales
page.overlay.append(dlg)
```

### 9.4 Registro de FilePickers

Crear todos los `ft.FilePicker()` al inicio de `main()` y llamar `page.update()` inmediatamente después para forzar el registro como Services antes de cualquier uso.

### 9.5 Controles Flet

| Control | Uso correcto |
|---------|-------------|
| Iconos | `ft.icons.Icons.<NOMBRE>` (no `ft.icons.<NOMBRE>`) |
| Botones principales | `ft.FilledButton("Texto", ...)` (no `text=`) |
| Bordes | `ft.Border.all(...)` |
| Padding | `ft.Padding.symmetric(...)` |
| Colores | `ft.Colors.*` |
| Prohibidos | `SURFACE_VARIANT`, `OUTLINE_VARIANT` |
| NavigationRail | `selected_label_text_style` (no `selected_label_style`) |
| ttk.Button/Checkbutton/Radiobutton | No aceptan `font=` (solo legado) |

---

## 10. Configuración y Build

### `package.json` (fuente única de verdad)

```json
{
  "name": "excel-sync-ultra",
  "version": "3.1.0",
  "main": "main.py",
  "scripts": {
    "start": "python main.py",
    "test": "python -m pytest tests/",
    "build": "pyinstaller \"ExcelSync Ultra.spec\"",
    "clean": "python clean_logic.py"
  }
}
```

### `requirements.txt`

```
flet>=1.1.4
ttkbootstrap>=2.2.8
Pillow>=13.0.0
xlwings>=0.37.17
pandas>=3.1.2
xlrd>=2.0.2
psutil>=7.2.2
openpyxl>=3.1.5
pytest>=9.2.0
```

### `ExcelSync Ultra.spec`

- Entry: `['main.py']`
- Datos empaquetados: `styles.json`, `logo.ico`
- `console=False`, `upx=True`, `debug=False`
- Nombre del exe: `ExcelSync Ultra`

### `styles.json`

Paleta y bootstyle por módulo (duplicada en `ui_theme_flet.py`).

### `preferences.json`

```json
{"tema_oscuro": false}
```

Preferencia de tema guardada localmente junto al ejecutable.

---

## 11. Tests y Estado Actual

| Archivo de prueba | Qué valida |
|-------------------|------------|
| `test_alertas_flet.py` | SnackBar (tipos info/error/exito), AlertDialog info/confirmación, Banner |
| `test_flujo_seleccion_archivo.py` | Flujo archivo → diálogo módulos → vista, cancelar, elegir módulo, sync Origen/Externo, vistas precargan archivo, sin mojibake, ventana centrada, resize |
| `test_modulos_vistas.py` | Clean (archivo limpio, error), Audit (mapea errores y vínculos), Repair (rescate, conversión CSV, error), Sync (hojas, columnas, mapeo automático, mapeo manual) |

**Estado actual**: 30 passing, 1 fallo preexistente:
- `test_sync_view_carga_hojas_columnas_y_direccion_mapeo` falla porque falta `tests/data/sync_test_destino.xlsx` en el repositorio. **No atribuir este fallo a cambios nuevos.**

### Comando de tests

```bash
python -m pytest tests/ -q
```

---

## 12. Reglas de Mantenimiento y Versionado

### SemVer (`package.json` es la fuente única de verdad)

| Tipo de cambio | Qué incrementar | Ejemplo |
|----------------|-----------------|---------|
| Arquitectónico / de UI | MAJOR | 3.0.0 → 4.0.0 |
| Funcionalidad nueva | MINOR | 3.0.0 → 3.1.0 |
| Corrección de bugs | PATCH | 3.0.0 → 3.0.1 |

**Prohibido**: hardcodear versiones en componentes, utilidades o scripts de build. Leer exclusivamente de `package.json`.

### Antes de un release

1. Confirmar que `package.json` tiene SemVer válido y coherente con el alcance.
2. `python -m pytest tests/ -q` → 0 errores, 0 fallos.
3. Tag de Git `v<version>` coincide exactamente con `package.json`.
4. `pyinstaller "ExcelSync Ultra.spec"` genera el build de producción.
5. Si hay desfase entre versión, build o tag, corregir inmediatamente.

### Flujo Git (`.agents/rules/git-workflow.md`)

- Commit por cambio lógico, mensaje en español.
- Push automático solo al acumular **5 commits locales** sin publicar.
- Menos de 5 commits: prohibido push sin autorización explícita del usuario.
- Nunca commitear `error.log`, `dist/`, `build/`.
- Contador se reinicia tras push exitoso.

### Puertas por tarea (`.agents/rules/task-verification.md`)

1. Pre-flight: leer AGENTS.md + reglas; `git status --short`, `git log --oneline -5`, `git rev-list --count origin/main..HEAD`; baseline `pytest`.
2. Post-flight: `git diff --stat` (cero cambios colaterales); `pytest` → 0 errores, 0 fallos; `compileall`; si es visual/arranque, `python main.py` sin traceback; commit convencional en español.
3. Si algo falla, no se commitea: corregir o re-delegar con contexto acumulado.

---

## 13. Archivos Editables vs Protegidos

### Editables (pueden modificarse)

- `main.py` (salvo autorización explícita del usuario; es el entrypoint único)
- `ui_theme_flet.py`
- `views/*.py`
- `services/*_service.py`
- `.agents/**`, `.opencode/**`, `AGENTS.md`, `opencode.jsonc`, documentación
- `package.json`, `requirements.txt`, `ExcelSync Ultra.spec`

### Protegidos (SOLO LECTURA, no tocar)

- `*_logic.py` (`sync_logic.py`, `unlock_logic.py`, `clean_logic.py`, `repair_logic.py`, `audit_logic.py`)
- `styles.json`
- `services/*_service.py` (son adaptadores, pero se consideran protegidos según opencode.jsonc)
- Datos originales del usuario y archivos de entrada

> Nota: `opencode.jsonc` deniega edición de `*_logic.py`, `*main.py`, `*ui_theme.py`, `*services/*_service.py`, `*styles.json`. `main.py` fue autorizado explícitamente por el usuario en la sesión actual.

---

## 14. Comandos de Desarrollo

| Acción | Comando |
|--------|---------|
| Ejecutar UI | `python main.py` |
| Tests | `python -m pytest tests/ -q` |
| Compilar | `pyinstaller "ExcelSync Ultra.spec"` |
| Instalar deps | `pip install -r requirements.txt` |
| Sintaxis | `python -m compileall -q <archivo>` |

---

## 15. Referencia Rápida: Errores Conocidos y Soluciones

| Error | Causa | Solución |
|-------|-------|----------|
| `Unknown control: FilePicker` | `page.overlay.append(file_picker)` | Eliminar el `append`. El FilePicker se auto-registra al instanciarse. |
| `TimeoutException after 0:00:10: pick_files` | FilePicker no registrado como Service antes de usarse | Crear todos los FilePickers al inicio, llamar `page.update()` después, envolver `pick_files` en `page.run_task`. |
| `handler must be a coroutine function` | `pick_files` es async pero se llama sin await | Envolver en `async def` + `page.run_task(handler, e)`. |
| `page.open(dialog)` no existe | API no disponible en Flet 1.1.4 | Usar `page.show_dialog(dlg)` con `open=True` y `page.update()`. |
| `ft.alignment.center` no existe | Constante inexistente en Flet 1.1.4 | Usar `horizontal_alignment=ft.CrossAxisAlignment.CENTER` en Column + Containers expand. |
| `ft.Colors.ON_SURFACE_VARIANT` no cambia con el tema | Color fijo, no reactivo al toggle | Definir constantes por modo (ej. `COLOR_TEXTO_VAR`) y actualizar en `_aplicar_tema()`. |
| Fallo `sync_test_destino.xlsx` | Dato de prueba ausente en el repo | No es un error de código; es un archivo de prueba faltante. |

---

## 16. Flujo de Datos End-to-End (ejemplo Sync)

```
1. Usuario clic "Seleccionar archivo Excel"
   └─► page.run_task(_pick_inicial, e)
        └─► await file_picker_inicial.pick_files(...)
             └─► archivo_inicial = {"ruta": "...", "nombre": "..."}
                  └─► _mostrar_dialogo_modulos()
                       └─► page.show_dialog(dlg_modulos)

2. Usuario elige módulo (ej. Sync)
   └─► _navegar_a_modulo("sync")
        └─► contenedor_inicial.visible = False
        └─► contenedor_modulo.visible = True
        └─► _refrescar_vista_modulo() → crear_sync_view(archivo_inicial=..., loading_pickers=...)

3. En Sync:
   └─► _mostrar_dialogo_origen_externo(archivo_inicial)
        └─► Usuario elige ORIGEN o EXTERNO
             └─► ruta_nativa / ruta_externa se fijan
                  └─► _cargar_hojas(es_nativa)
                       └─► sync_service.obtener_hojas(ruta) → openpyxl / xlwings
                        └─► Dropdowns se llenan
                         └─► _autollenar_mapeo_si_vacio() → mapeo automático

4. Usuario clic "Sincronizar"
   └─► Valida rutas, hojas, columnas clave
        └─► Construye mapeo {col_nativa: col_externa}
             └─► page.run_thread(_ejecutar)
                  └─► sync_service.procesar_actualizacion_adaptado(...)
                       └─► sync_logic.procesar_actualizacion(...) (xlwings)
                        └─► Progreso via callback → page.run_thread
                         └─► Resultado: mensaje de éxito/error
```

---

## 17. Cómo Usar Este Documento

- **Mantenimiento**: antes de tocar cualquier archivo, verificar que no esté en la lista de protegidos.
- **Errores recurrentes**: consultar la sección 15 antes de diagnosticar desde cero.
- **Cambios de versión**: actualizar `package.json` y seguir la checklist de la sección 12.
- **Nuevos módulos**: seguir el contrato de `crear_<modulo>_view` y crear el adaptador en `services/`.
- **Build**: ejecutar `pyinstaller "ExcelSync Ultra.spec"` y verificar que el exe arranca.

---

Fin de la referencia técnica.
