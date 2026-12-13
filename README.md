# ExcelSync Ultra v3.0

**ExcelSync Ultra** es una suite de escritorio para profesionales que manejan grandes volúmenes de datos en Microsoft Excel. Opera a bajo nivel sobre los libros: rescata información de archivos dañados, elimina protecciones de hojas y libros sin contraseña, reduce el peso de libros "inflados", audita fórmulas y sincroniza datos entre dos libros mediante una llave.

La aplicación está construida con **Python + Flet 1.1.4** y una arquitectura modular UI/lógica: cada módulo expone una interfaz (`*_ui.py`) y su lógica de negocio (`*_logic.py`), sin dependencias cruzadas entre módulos.

## Módulos

| # | Módulo | Color | Entrada | Salida |
|---|--------|-------|---------|--------|
| 01 | Sincronización | `#3498db` | Dos libros `.xlsx` / `.xlsm` | Libro destino actualizado |
| 02 | Liberación | `#e67e22` | Libro protegido `.xlsx` / `.xlsm` / `.xltx` / `.xltm` | `nombre_LIBERADO.ext` |
| 03 | Limpieza | `#2ecc71` | Libro pesado `.xlsx` / `.xlsm` | `nombre_LIMPIO.xlsx` |
| 04 | Reparación | `#e74c3c` | Libro dañado, `.xls` o `.csv` | `nombre_RESCATADO_FORCE.xlsx` · `nombre_CONVERTIDO.xlsx` |
| 05 | Auditoría | `#9b59b6` | Libro `.xlsx` / `.xlsm` (solo lectura) | Reporte en pantalla |

### 01 · Sincronización de datos
- Sincroniza datos estructurados y no estructurados entre dos libros.
- Detecta y resuelve conflictos de edición en tiempo real.
- Muestra barra de progreso contextual y notificaciones emergentes (SnackBar).

### 02 · Liberación de protecciones
- Elimina la protección de hojas y de libro editando el XML interno (`xl/worksheets/*.xml` y `xl/workbook.xml`), sin contraseña.
- Conserva macros (VBA), formatos condicionales, tablas dinámicas, gráficos y estilos originales.
- Nunca modifica el archivo de entrada: genera `nombre_LIBERADO.ext`.
- Formatos admitidos: `.xlsx`, `.xlsm`, `.xltx`, `.xltm`.

### 03 · Limpieza de libros
- Elimina datos redundantes, filas vacías y formatos no utilizados.
- Optimiza el tamaño del archivo sin perder información crítica.
- Genera `nombre_LIMPIO.xlsx` con metadatos actualizados.

### 04 · Reparación de libros
- Repara libros dañados (cabeceras corruptas, celdas vacías, etc.).
- Convierte formatos obsoletos (.xls) a .xlsx.
- Genera dos salidas: `nombre_RESCATADO_FORCE.xlsx` (reparación forzada) y `nombre_CONVERTIDO.xlsx` (conversión de formato).

### 05 · Auditoría de libros
- Analiza fórmulas, validación de datos, cumplimiento de formatos y rendimiento.
- Genera reporte detallado en pantalla y exportable.
- Incluye detección de duplicados, referencias rotas y métricas de uso.

## Capturas de pantalla

A continuación se muestran capturas de la interfaz principal (main_flet.py) para cada uno de los 5 módulos:

- **Módulo Sincronización**: ![Sincronización](docs/screenshots/sincronizacion.png)
- **Módulo Liberación**: ![Liberación](docs/screenshots/liberacion.png)
- **Módulo Limpieza**: ![Limpieza](docs/screenshots/limpieza.png)
- **Módulo Reparación**: ![Reparación](docs/screenshots/reparacion.png)
- **Módulo Auditoría**: ![Auditoría](docs/screenshots/auditoria.png)

> *Nota: Las capturas reales se generarán al ejecutar la aplicación (ver paso 3). Los placeholders anteriores indican dónde se ubicarán.*

## Instrucciones de uso

1. **Ejecución**:
   ```bash
   python main_flet.py
   ```
   La interfaz muestra una barra lateral con los 5 módulos. Seleccione el módulo deseado para comenzar.

2. **Flujo típico**:
   - **Sincronización**: seleccione los dos libros a sincronizar y haga clic en "Iniciar sincronización".
   - **Liberación**: seleccione un libro protegido y haga clic en "Liberar protección".
   - **Limpieza**: seleccione un libro pesado y haga clic en "Limpiar libro".
   - **Reparación**: seleccione un libro dañado y elija el tipo de reparación.
   - **Auditoría**: seleccione un libro y haga clic en "Ejecutar auditoría".

3. **Notificaciones emergentes**:
   - **SnackBar**: mensajes breves de estado (éxito, error, advertencia) que desaparecen automáticamente.
   - **AlertDialog**: diálogos modales para confirmaciones críticas (ej. "¿Seguro que desea liberar la protección?").
   - **Banner**: mensajes persistentes en la parte superior de la ventana para notificaciones importantes.

## Desarrollo

- **Requisitos**: Python 3.9+, Flet 1.1.4, dependencias listadas en `requirements.txt`.
- **Instalación**: `pip install -r requirements.txt`.
- **Tests**: `python -m pytest tests/ -q` (138 passed, 2 skipped).
- **Compilación**: `pyinstaller "ExcelSync Ultra.spec"`.

## Descargas

El ejecutable estable para Windows (`.exe`) se publica en la sección de **Releases** de este repositorio.

## Desarrollador

**Eliel Asarael Velázquez Viramontes**  
*Especialista en Automatización y Optimización de Datos.*