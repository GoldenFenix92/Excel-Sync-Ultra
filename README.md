# ExcelSync Ultra v3.0

**ExcelSync Ultra** es una suite de escritorio para profesionales que manejan
grandes volúmenes de datos en Microsoft Excel. Opera a bajo nivel sobre los
libros: rescata información de archivos dañados, elimina protecciones de hojas
y libros sin contraseña, reduce el peso de libros "inflados", audita fórmulas y
sincroniza datos entre dos libros mediante una llave.

La aplicación está construida con **Python + ttkbootstrap** y una arquitectura
modular UI/lógica: cada módulo expone una interfaz (`*_ui.py`) y su lógica de
negocio (`*_logic.py`), sin dependencias cruzadas entre módulos.

## Módulos

| # | Módulo | Color | Entrada | Salida |
|---|--------|-------|---------|--------|
| 01 | Sincronización | `#3498db` | Dos libros `.xlsx` / `.xlsm` | Libro destino actualizado |
| 02 | Liberación | `#e67e22` | Libro protegido `.xlsx` / `.xlsm` / `.xltx` / `.xltm` | `nombre_LIBERADO.ext` |
| 03 | Limpieza | `#2ecc71` | Libro pesado `.xlsx` / `.xlsm` | `nombre_LIMPIO.xlsx` |
| 04 | Reparación | `#e74c3c` | Libro dañado, `.xls` o `.csv` | `nombre_RESCATADO_FORCE.xlsx` · `nombre_CONVERTIDO.xlsx` |
| 05 | Auditoría | `#9b59b6` | Libro `.xlsx` / `.xlsm` (solo lectura) | Reporte en pantalla |

### 01 · Sincronización de datos

- Detecta encabezados automáticamente con un algoritmo de muestreo
  (`detectar_tabla_inteligente`), incluso si la tabla no inicia en `A1`.
- Normaliza llaves y encabezados (mayúsculas, acentos, espacios, guiones) para
  cruzar datos de forma tolerante.
- Sugiere la columna llave (`ID`, `clave`, `código`, `RFC`, `matrícula`,
  `folio`) y el mapeo automático columna a columna.
- Permite ajustar manualmente el mapeo en una lista desplazable.
- **Fase 1:** actualiza las filas existentes cuyas llaves coinciden; las celdas
  modificadas se resaltan en amarillo (`#FFFF99`).
- **Fase 2:** agrega los registros del origen que no existen en el destino en
  la hoja `Nuevos_Sincronizados`, resaltados en azul (`#CCE5FF`) y acumulados
  en ejecuciones posteriores.
- Trabaja con `xlwings` sobre copias temporales; el libro **origen** solo se
  lee. Al finalizar, el libro **destino** seleccionado se guarda con los
  cambios (se recomienda respaldarlo antes de sincronizar).
- Reporta cuántas filas se actualizaron y cuántos registros nuevos se
  acumularon.

### 02 · Liberación de protecciones

- Elimina la protección de hojas y de libro editando el XML interno
  (`xl/worksheets/*.xml` y `xl/workbook.xml`), sin contraseña.
- Conserva macros (VBA), formatos condicionales, tablas dinámicas, gráficos y
  estilos originales.
- Nunca modifica el archivo de entrada: genera `nombre_LIBERADO.ext`.
- Formatos admitidos: `.xlsx`, `.xlsm`, `.xltx`, `.xltm`.

### 03 · Limpieza extrema

- Recalcula el rango usado real de cada hoja y elimina rangos "fantasma"
  (celdas con formato o contenido residual lejos de los datos).
- Reduce drásticamente el peso de libros inflados sin tocar los datos visibles.
- Genera `nombre_LIMPIO.xlsx`; el original se conserva intacto.
- Incluye un **generador de archivo de prueba** pesado
  (`PRUEBA_PESADA.xlsx`) para validar el módulo sin usar archivos reales.
- Muestra progreso en tiempo real y el ahorro de tamaño al finalizar.

### 04 · Recuperación y reparación

- **Rescate forense:** abre el `.xlsx` dañado como archivo ZIP y extrae el XML
  de cada hoja directamente, reconstruyendo los datos en un libro nuevo
  (`nombre_RESCATADO_FORCE.xlsx`), incluso si Excel no puede abrirlo.
- **Conversión:** moderniza formatos antiguos o planos (`.xls`, `.csv`) a
  `.xlsx` (`nombre_CONVERTIDO.xlsx`).
- Lista los archivos generados con nombre, estado y tamaño.
- El archivo dañado nunca se modifica.

### 05 · Auditoría de fórmulas

- Análisis de **solo lectura** del libro.
- Detecta errores de cálculo: `#REF!`, `#VALUE!`, `#DIV/0!`, `#NAME?`,
  `#N/A`, `#NUM!`, `#NULL!`.
- Detecta vínculos externos rotos en fórmulas.
- Filtros activables para cada categoría del reporte.
- Genera un diagnóstico con hoja, celda y fórmula/valor, y un resumen de
  hallazgos en la barra de estado.

## Interfaz y sistema de diseño

Toda la aplicación comparte un sistema visual centralizado en `ui_theme.py`:

- Tema `ttkbootstrap` **`darkly`** con la paleta por módulo definida en
  `styles.json`.
- Jerarquía tipográfica: `H1` (título de módulo), `H2` (sección), `Cuerpo`,
  `Tenue` y `Caption`.
- Componentes reutilizables:
  - `crear_encabezado`: eyebrow "MÓDULO NN", título y descripción con acento
    de color.
  - `Tarjeta`: contenedor `Labelframe` con título y cuerpo uniforme.
  - `SelectorArchivo`: tarjeta de archivo con nombre, tamaño y acciones.
  - `BarraEstado`: indicador inferior con estados `ok`, `busy`, `warn`,
    `error` y `muted`.
  - `AreaReporte`: área monoespaciada con desplazamiento integrado al tema.
- Sidebar con marca, etiqueta de sección, navegación por módulo y resaltado del
  módulo activo en su color.
- Acciones jerarquizadas: primaria sólida, secundaria tipo enlace; las barras
  de progreso aparecen solo durante el proceso y desaparecen al terminar.
- Las páginas se crean una sola vez al iniciar y se conservan al navegar, para
  no perder selecciones, mapeos ni reportes.

## Arquitectura del proyecto

```text
ExcelSync Ultra/
├── main.py                  # Ventana principal, sidebar y navegación
├── ui_theme.py              # Sistema de diseño compartido
├── sync_ui.py               # UI de sincronización
├── sync_logic.py            # Detección de tablas, mapeo y actualización
├── unlock_ui.py             # UI de liberación
├── unlock_logic.py          # Eliminación XML de protecciones
├── clean_ui.py              # UI de limpieza
├── clean_logic.py           # Optimización de rangos fantasma
├── repair_ui.py             # UI de recuperación
├── repair_logic.py          # Rescate XML y conversión de formatos
├── audit_ui.py              # UI de auditoría
├── audit_logic.py           # Errores de fórmula y vínculos externos
├── styles.json              # Versión, tema y paleta por módulo
├── logo.ico                 # Icono de la aplicación
├── generador_test.py        # Datos de prueba manuales
├── ExcelSync Ultra.spec     # Configuración de PyInstaller (onedir)
├── requirements.txt
├── tests/
│   ├── test_logic_modules.py     # Lógica de los 5 módulos con archivos reales
│   ├── test_logic_contracts.py   # La UI solo llama funciones de lógica existentes
│   ├── test_sync_logic.py        # Normalización, detección de tablas y hojas
│   └── test_ui_widgets.py        # Reglas de widgets y navegación
└── .agents/
    ├── rules/               # Reglas obligatorias de desarrollo
    └── skills/              # Criterios de diseño frontend y marca
```

## Requisitos

- Windows 10/11.
- Python 3.10+ (probado con 3.14).
- Microsoft Excel instalado (necesario para la sincronización con `xlwings`).

Dependencias (`requirements.txt`):

```text
ttkbootstrap>=1.10.0
Pillow>=10.0.0
xlwings
pandas
psutil
openpyxl
pytest
```

## Instalación y uso

```powershell
git clone <repositorio>
cd Excel-Sync-Ultra
pip install -r requirements.txt
python main.py
```

Pasos generales:

1. Elige un módulo en la barra lateral.
2. Selecciona el archivo con el botón del módulo.
3. (Sincronización) analiza las tablas, ajusta llaves y mapeo.
4. Ejecuta la acción principal y revisa el estado inferior.
5. Al finalizar, abre la ubicación del archivo generado.

## Pruebas

La suite automatizada valida lógica, contratos UI/lógica y reglas de widgets:

```powershell
python -m pytest tests/
```

Cobertura actual: **19 pruebas aprobadas**.

- `test_logic_modules.py`: liberación de protecciones, limpieza de rangos
  fantasma, rescate desde un ZIP dañado y auditoría de errores/vínculos.
- `test_logic_contracts.py`: verifica que cada UI solo invoque funciones de
  lógica que realmente existen.
- `test_sync_logic.py`: obtención de hojas, detección de encabezados,
  normalización de llaves y de mapeos.
- `test_ui_widgets.py`: prohíbe `font=` en `ttk.Button`/`Checkbutton`/
  `Radiobutton`, valida que los `command` no exijan argumentos y comprueba la
  navegación entre páginas.

Para pruebas manuales con datos reales:

```powershell
python generador_test.py
```

## Build

```powershell
python -m PyInstaller --noconfirm --clean "ExcelSync Ultra.spec"
```

Salida (onedir): `dist/ExcelSync Ultra/ExcelSync Ultra.exe`.

`styles.json` y `logo.ico` se empaquetan como datos y se resuelven con
`resource_path()` (compatible con `_MEIPASS`).

## Garantías y reglas de desarrollo

- **Seguridad de archivos:** liberación, limpieza, reparación y auditoría nunca
  alteran el archivo original; siempre generan un archivo nuevo. La
  sincronización actualiza el libro destino seleccionado (se recomienda
  respaldarlo antes).
- **Un cambio, una verificación:** ejecutar `python -m pytest tests/` y
  comprobar la UI antes de cada commit.
- **Git:** commit por cambio verificado; `push` automático solo al acumular
  **5 commits locales** (`.agents/rules/git-workflow.md`).
- **Bucles:** tras **10 intentos fallidos** sobre el mismo problema, detenerse y
  cambiar de modelo entregando el contexto
  (`.agents/rules/infinite-loop-prevention.md`).
- **Widgets:** `ttk.Button`, `ttk.Checkbutton` y `ttk.Radiobutton` no aceptan
  `font=` (`TclError`); los tamaños de fuente se controlan por estilo.
- **Navegación:** `Radiobutton`/`Button` invocan su `command` sin argumentos;
  usar valores por defecto en los `lambda`.

## Estado del proyecto

- Migración completa a `ttkbootstrap` verificada en los cinco módulos.
- Rediseño visual profesional y minimalista con sistema de diseño compartido,
  jerarquía de tarjetas y barras de progreso contextuales.
- Lógica de los cinco módulos reconectada y cubierta por pruebas.
- Build de PyInstaller generado y verificado.

## Descargas

El ejecutable estable para Windows (`.exe`) se publica en la sección de
**Releases** de este repositorio.

## Desarrollador

**Eliel Asarael Velázquez Viramontes**
*Especialista en Automatización y Optimización de Datos.*
