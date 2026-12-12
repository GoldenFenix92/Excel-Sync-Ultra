"""Sincronización de datos entre libros de Excel."""

import logging
import os
import shutil
import tempfile
import time
import unicodedata
from collections.abc import Callable

import pandas as pd
import psutil
import xlwings as xw

logging.basicConfig(
    filename="error.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


def normalizar_para_match(texto: object) -> str:
    """Normaliza el contenido de una celda para comparar registros."""
    if not texto or pd.isna(texto):
        return ""
    texto = str(texto).upper().strip()
    texto = "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )
    palabras = sorted([palabra for palabra in texto.split() if palabra])
    return " ".join(palabras)


def matar_excel_por_pid(pid: int | None) -> None:
    """Finaliza un proceso de Excel por PID, ignorando errores."""
    if not pid:
        return
    try:
        psutil.Process(pid).kill()
    except Exception as error:
        logging.error("Error al matar proceso %s: %s", pid, error)


def crear_copia_temporal(ruta_original: str) -> str | None:
    """Crea una copia temporal conservando la extensión original."""
    try:
        extension = os.path.splitext(ruta_original)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as tmp:
            ruta_temp = tmp.name
        shutil.copy2(ruta_original, ruta_temp)
        return ruta_temp
    except Exception as error:
        logging.error("Error creando copia temporal de %s: %s", ruta_original, error)
        return None


def obtener_hojas(ruta_archivo: str) -> list[str]:
    """Devuelve los nombres de hojas del libro."""
    try:
        import openpyxl

        wb = openpyxl.load_workbook(ruta_archivo, read_only=True, data_only=True)
        nombres = list(wb.sheetnames)
        wb.close()
        return nombres
    except Exception:
        pass

    tmp_path = crear_copia_temporal(ruta_archivo)
    if not tmp_path:
        return []
    try:
        with xw.App(visible=False, add_book=False) as app:
            wb = app.books.open(tmp_path, read_only=True)
            nombres = [sheet.name for sheet in wb.sheets]
            wb.close()
            return nombres
    except Exception as error:
        logging.error("Error obteniendo hojas de %s: %s", ruta_archivo, error)
        return []
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _detectar_headers(muestreo: list[tuple]) -> tuple[list[str], int]:
    """Detecta la fila de encabezados con más celdas ocupadas."""
    if not muestreo:
        return [], 0

    fila_headers = 0
    max_columnas = -1
    for indice, fila in enumerate(muestreo):
        if fila is None:
            continue
        columnas = [
            celda
            for celda in fila
            if celda is not None and str(celda).strip() != ""
        ]
        if len(columnas) > max_columnas:
            max_columnas = len(columnas)
            fila_headers = indice

    fila = muestreo[fila_headers] or ()
    ultima_columna = -1
    for indice, valor in enumerate(fila):
        if valor is not None and str(valor).strip() != "":
            ultima_columna = indice

    if ultima_columna < 0:
        return [], fila_headers

    headers = [
        str(valor).strip()
        if valor is not None and str(valor).strip() != ""
        else f"Columna_{indice + 1}"
        for indice, valor in enumerate(fila[: ultima_columna + 1])
    ]
    return headers, fila_headers


def detectar_tabla_inteligente(
    ruta_archivo: str,
    pestana: str,
) -> tuple[list[str], int]:
    """Detecta encabezados y fila de inicio de la tabla indicada."""
    try:
        import openpyxl

        wb = openpyxl.load_workbook(ruta_archivo, read_only=True, data_only=True)
        ws = wb[pestana]
        muestreo = list(
            ws.iter_rows(min_row=1, max_row=30, max_col=52, values_only=True)
        )
        wb.close()
        if muestreo:
            return _detectar_headers(muestreo)
    except Exception:
        pass

    tmp_path = crear_copia_temporal(ruta_archivo)
    if not tmp_path:
        return [], 0
    try:
        with xw.App(visible=False, add_book=False) as app:
            wb = app.books.open(tmp_path, read_only=True)
            sheet = wb.sheets[pestana]
            muestreo = sheet.range("A1:AZ30").value or []
            headers, fila_headers = _detectar_headers(muestreo)
            wb.close()
            return headers, fila_headers
    except Exception as error:
        logging.error(
            "Error detectando tabla en %s/%s: %s", ruta_archivo, pestana, error
        )
        return [], 0
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _normalizar_mapeo(mapeo: dict) -> dict[str, str]:
    """Normaliza el diccionario de mapeo a {destino: origen}."""
    mapeo_limpio: dict[str, str] = {}
    for destino, origen in mapeo.items():
        if isinstance(origen, (tuple, list)):
            origen = origen[0] if origen else ""
        if destino and origen:
            mapeo_limpio[str(destino)] = str(origen)
    return mapeo_limpio


def _leer_dataframe(
    sheet: object,
    indice_headers: int,
    headers: list[str],
) -> pd.DataFrame:
    """Lee una hoja como DataFrame alineando sus columnas detectadas."""
    valor = (
        sheet.used_range.offset(indice_headers, 0)
        .options(pd.DataFrame, index=False)
        .value
    )
    if valor is None:
        return pd.DataFrame(columns=headers)
    if isinstance(valor, pd.Series):
        valor = valor.to_frame()
    dataframe = valor.fillna("")
    if headers and len(dataframe.columns) == len(headers):
        dataframe.columns = headers
    return dataframe


def procesar_actualizacion(
    ruta_nat: str,
    hoja_nat: str,
    ruta_ext: str,
    hoja_ext: str,
    col_llave_nat: str,
    col_llave_ext: str,
    mapeo: dict,
    progreso_cb: Callable[[float], None],
) -> str:
    """Actualiza el libro destino con datos del origen."""
    tmp_nat = crear_copia_temporal(ruta_nat)
    tmp_ext = crear_copia_temporal(ruta_ext)
    color_update = (255, 255, 153)
    color_new = (204, 229, 255)

    if not tmp_nat or not tmp_ext:
        return "Error: No se pudieron preparar los archivos temporales."

    mapeo = _normalizar_mapeo(mapeo)
    app = None
    app_pid = None

    try:
        app = xw.App(visible=False, add_book=False)
        app_pid = app.pid
        app.display_alerts = False

        wb_nat = app.books.open(tmp_nat)
        sh_nat = wb_nat.sheets[hoja_nat]
        wb_ext = app.books.open(tmp_ext, read_only=True)
        sh_ext = wb_ext.sheets[hoja_ext]

        headers_nat, idx_nat = detectar_tabla_inteligente(ruta_nat, hoja_nat)
        headers_ext, idx_ext = detectar_tabla_inteligente(ruta_ext, hoja_ext)

        df_nat = _leer_dataframe(sh_nat, idx_nat, headers_nat)
        df_ext = _leer_dataframe(sh_ext, idx_ext, headers_ext)

        if col_llave_nat not in df_nat.columns:
            return (
                f"Error: la columna llave destino '{col_llave_nat}' no existe.\n"
                f"Columnas detectadas: {list(df_nat.columns)}"
            )
        if col_llave_ext not in df_ext.columns:
            return (
                f"Error: la columna llave origen '{col_llave_ext}' no existe.\n"
                f"Columnas detectadas: {list(df_ext.columns)}"
            )

        columnas_invalidas = [
            destino
            for destino in mapeo
            if destino not in df_nat.columns
        ] + [
            origen
            for origen in mapeo.values()
            if origen not in df_ext.columns
        ]
        if columnas_invalidas:
            return (
                "Error: columnas de mapeo no encontradas:\n"
                + ", ".join(sorted(set(columnas_invalidas)))
            )

        # Limpiar colores previos del rango de datos
        ultima_fila_nat = sh_nat.range("A" + str(sh_nat.cells.last_cell.row)).end("up").row
        if ultima_fila_nat > (idx_nat + 1):
            sh_nat.range(f"{idx_nat + 2}:{ultima_fila_nat}").color = None

        llaves_en_destino = {
            normalizar_para_match(valor)
            for valor in df_nat[col_llave_nat].astype(str)
            if normalizar_para_match(valor) != ""
        }

        # Índice de filas del origen por llave normalizada
        indice_origen: dict[str, int] = {}
        for indice, valor in df_ext[col_llave_ext].items():
            clave = normalizar_para_match(valor)
            if clave and clave not in indice_origen:
                indice_origen[clave] = indice

        fila_excel_inicio = sh_nat.used_range.row + idx_nat + 1
        col_excel_inicio = sh_nat.used_range.column
        count_actualizados = 0
        total_filas = max(len(df_nat), 1)

        # --- FASE 1: ACTUALIZAR EXISTENTES ---
        for posicion, (_, fila) in enumerate(df_nat.iterrows()):
            if str(fila[col_llave_nat]).strip() == "":
                continue

            clave_destino = normalizar_para_match(fila[col_llave_nat])
            indice_match = indice_origen.get(clave_destino)
            if indice_match is None:
                continue

            fila_origen = df_ext.loc[indice_match]
            for col_destino, col_origen in mapeo.items():
                nuevo_valor = fila_origen[col_origen]
                if str(nuevo_valor).strip() != str(fila[col_destino]).strip():
                    columna = list(df_nat.columns).index(col_destino)
                    celda = sh_nat.range(
                        posicion + fila_excel_inicio,
                        columna + col_excel_inicio,
                    )
                    celda.value = nuevo_valor
                    celda.color = color_update
                    count_actualizados += 1

            if posicion % 10 == 0:
                progreso_cb((posicion + 1) / (total_filas + 5) * 0.4)

        # --- FASE 2: AÑADIR NUEVOS ---
        df_ext_limpio = df_ext[
            df_ext[col_llave_ext].astype(str).str.strip() != ""
        ].copy()
        mascara_nuevos = df_ext_limpio[col_llave_ext].apply(
            lambda valor: normalizar_para_match(valor) not in llaves_en_destino
        )
        df_nuevos = df_ext_limpio[mascara_nuevos]

        count_nuevos = 0
        if not df_nuevos.empty:
            nombre_hoja = "Nuevos_Sincronizados"
            if nombre_hoja not in [hoja.name for hoja in wb_nat.sheets]:
                ws_new = wb_nat.sheets.add(nombre_hoja, after=sh_nat)
                ws_new.range("A1").value = headers_nat
                ws_new.range("1:1").font.bold = True
                ws_new.range("1:1").color = (200, 200, 200)
                fila_anclaje = 2
            else:
                ws_new = wb_nat.sheets[nombre_hoja]
                ultima_celda = ws_new.api.Cells(
                    ws_new.api.Rows.Count, 1
                ).End(-4162)
                fila_anclaje = max(ultima_celda.Row + 1, 2)

            filas_nuevas = []
            for _, fila_origen in df_nuevos.iterrows():
                fila_mapa = {columna: "" for columna in headers_nat}
                for col_destino, col_origen in mapeo.items():
                    if col_origen in df_ext_limpio.columns:
                        fila_mapa[col_destino] = fila_origen[col_origen]
                fila_mapa[col_llave_nat] = fila_origen[col_llave_ext]
                filas_nuevas.append(fila_mapa)

            if filas_nuevas:
                df_final = (
                    pd.DataFrame(filas_nuevas)
                    .reindex(columns=headers_nat)
                    .fillna("")
                )
                ws_new.range(f"A{fila_anclaje}").options(
                    index=False, header=False
                ).value = df_final
                ws_new.range(
                    f"{fila_anclaje}:{fila_anclaje + len(df_final) - 1}"
                ).color = color_new
                count_nuevos = len(df_final)

        progreso_cb(1.0)
        wb_nat.save()
        wb_nat.close()
        wb_ext.close()
        app.quit()
        time.sleep(0.5)
        matar_excel_por_pid(app_pid)
        shutil.copy2(tmp_nat, ruta_nat)

        return (
            "Proceso Exitoso:\n"
            f"- {count_actualizados} Actualizaciones\n"
            f"- {count_nuevos} Registros nuevos acumulados."
        )

    except Exception as error:
        logging.error("Error Crítico en procesar_actualizacion: %s", error)
        if app is not None:
            try:
                app.quit()
            except Exception:
                pass
            matar_excel_por_pid(app_pid)
        return f"Error Crítico: {str(error)}"

    finally:
        for ruta in [tmp_nat, tmp_ext]:
            if ruta and os.path.exists(ruta):
                try:
                    os.remove(ruta)
                except OSError:
                    pass


def abrir_archivo_final(ruta: str) -> None:
    """Abre el archivo en la aplicación predeterminada del sistema."""
    if os.path.exists(ruta):
        os.startfile(ruta)
