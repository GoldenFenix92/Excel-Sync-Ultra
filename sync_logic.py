import xlwings as xw
import pandas as pd
import unicodedata
import os
import shutil
import tempfile
import time
import psutil
import logging

logging.basicConfig(filename="error.log", level=logging.ERROR, 
                    format="%(asctime)s - %(levelname)s - %(message)s")

def normalizar_para_match(texto):
    """Normaliza el CONTENIDO de las celdas para comparar personas."""
    if not texto or pd.isna(texto): return ""
    texto = str(texto).upper().strip()
    texto = "".join(c for c in unicodedata.normalize('NFD', texto) 
                  if unicodedata.category(c) != 'Mn')
    # Ordenamos palabras para que 'Juan Perez' == 'Perez Juan'
    palabras = sorted([p for p in texto.split() if p])
    return " ".join(palabras)

def matar_excel_por_pid(pid):
    try:
        proc = psutil.Process(pid)
        proc.kill()
    except Exception as e:
        logging.error(f"Error al matar proceso {pid}: {e}")

def crear_copia_temporal(ruta_original):
    try:
        ext = os.path.splitext(ruta_original)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            ruta_temp = tmp.name
        shutil.copy2(ruta_original, ruta_temp)
        return ruta_temp
    except Exception as e:
        logging.error(f"Error creando copia temporal de {ruta_original}: {e}")
        return None

def obtener_hojas(ruta_archivo):
    tmp_path = crear_copia_temporal(ruta_archivo)
    if not tmp_path: return []
    try:
        with xw.App(visible=False, add_book=False) as app:
            wb = app.books.open(tmp_path, read_only=True)
            nombres = [sheet.name for sheet in wb.sheets]
            wb.close()
            return nombres
    except: return []
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try: os.remove(tmp_path)
            except: pass

def detectar_tabla_inteligente(ruta_archivo, pestaña):
    tmp_path = crear_copia_temporal(ruta_archivo)
    if not tmp_path: return [], 0
    try:
        with xw.App(visible=False, add_book=False) as app:
            wb = app.books.open(tmp_path, read_only=True)
            sheet = wb.sheets[pestaña]
            muestreo = sheet.range("A1:Z30").value 
            fila_headers = 0
            max_cols = 0
            for i, fila in enumerate(muestreo):
                cols = [c for c in fila if c and str(c).strip() != ""]
                if len(cols) > max_cols:
                    max_cols = len(cols)
                    fila_headers = i
            headers = [str(h).strip() for h in muestreo[fila_headers] if h]
            wb.close()
            return headers, fila_headers
    except: return [], 0
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try: os.remove(tmp_path)
            except: pass

def procesar_actualizacion(ruta_nat, hoja_nat, ruta_ext, hoja_ext, col_llave_nat, col_llave_ext, mapeo, progreso_cb):
    tmp_nat = crear_copia_temporal(ruta_nat)
    tmp_ext = crear_copia_temporal(ruta_ext)
    color_update = (255, 255, 153) # Amarillo
    color_new = (204, 229, 255)    # Azul
    
    if not tmp_nat or not tmp_ext:
        return "Error: No se pudieron preparar los archivos temporales."

    app = None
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

        # Carga de datos
        df_nat = sh_nat.used_range.offset(idx_nat, 0).options(pd.DataFrame, index=False).value.fillna("")
        df_ext = sh_ext.used_range.offset(idx_ext, 0).options(pd.DataFrame, index=False).value.fillna("")

        # Limpiar colores previos
        ultima_fila_nat = sh_nat.range('A' + str(sh_nat.cells.last_cell.row)).end('up').row
        if ultima_fila_nat > (idx_nat + 1):
            sh_nat.range(f"{idx_nat+2}:{ultima_fila_nat}").color = None

        # IMPORTANTE: Generar llaves de comparación sin afectar los encabezados del DataFrame
        llaves_en_destino = set(df_nat[col_llave_nat].astype(str).apply(normalizar_para_match))
        
        fila_excel_inicio = sh_nat.used_range.row + idx_nat + 1
        col_excel_inicio = sh_nat.used_range.column
        count_actualizados = 0

        # --- FASE 1: ACTUALIZAR EXISTENTES ---
        for i, fila in df_nat.iterrows():
            if str(fila[col_llave_nat]).strip() == "": continue
            id_dest_norm = normalizar_para_match(fila[col_llave_nat])
            
            # Buscar coincidencia en origen usando normalización en el contenido
            match = df_ext[df_ext[col_llave_ext].astype(str).apply(normalizar_para_match) == id_dest_norm]
            
            if not match.empty:
                for c_dest, c_orig in mapeo.items():
                    if c_dest in df_nat.columns and c_orig in df_ext.columns:
                        nuevo_val = match.iloc[0][c_orig]
                        if str(nuevo_val).strip() != str(fila[c_dest]).strip():
                            c_idx = list(df_nat.columns).index(c_dest)
                            celda = sh_nat.range(i + fila_excel_inicio, c_idx + col_excel_inicio)
                            celda.value = nuevo_val
                            celda.color = color_update
                            count_actualizados += 1
            if i % 10 == 0: progreso_cb((i + 1) / (len(df_nat) + 5) * 0.4)

        # --- FASE 2: AÑADIR NUEVOS (DE ORIGEN A DESTINO) ---
        # Filtramos filas vacías reales en origen
        df_ext_clean = df_ext[df_ext[col_llave_ext].astype(str).str.strip() != ""].copy()
        
        # Identificamos quién no está en destino usando la normalización
        def es_nuevo(val):
            return normalizar_para_match(val) not in llaves_en_destino
        
        df_nuevos_data = df_ext_clean[df_ext_clean[col_llave_ext].apply(es_nuevo)].copy()
        
        count_nuevos = 0
        if not df_nuevos_data.empty:
            nombre_hoja = "Nuevos_Sincronizados"
            if nombre_hoja not in [s.name for s in wb_nat.sheets]:
                ws_new = wb_nat.sheets.add(nombre_hoja, after=sh_nat)
                ws_new.range("A1").value = headers_nat
                ws_new.range("1:1").font.bold = True
                ws_new.range("1:1").color = (200, 200, 200)
                fila_anclaje = 2
            else:
                ws_new = wb_nat.sheets[nombre_hoja]
                # Buscar última fila real
                last_cell = ws_new.api.Cells(ws_new.api.Rows.Count, 1).End(-4162)
                fila_anclaje = last_cell.Row + 1
                if fila_anclaje <= 1: fila_anclaje = 2

            filas_nuevas = []
            for _, r_orig in df_nuevos_data.iterrows():
                row_map = {c: "" for c in headers_nat}
                for c_dest, c_orig in mapeo.items():
                    if c_orig in df_ext_clean.columns: row_map[c_dest] = r_orig[c_orig]
                row_map[col_llave_nat] = r_orig[col_llave_ext]
                filas_nuevas.append(row_map)
            
            if filas_nuevas:
                df_final_new = pd.DataFrame(filas_nuevas).reindex(columns=headers_nat).fillna("")
                ws_new.range(f"A{fila_anclaje}").options(index=False, header=False).value = df_final_new
                ws_new.range(f"{fila_anclaje}:{fila_anclaje + len(df_final_new) - 1}").color = color_new
                count_nuevos = len(df_final_new)

        progreso_cb(1.0)
        wb_nat.save()
        wb_nat.close()
        wb_ext.close()
        app.quit()
        time.sleep(0.5)
        matar_excel_por_pid(app_pid)
        shutil.copy2(tmp_nat, ruta_nat)
        
        return f"Proceso Exitoso:\n- {count_actualizados} Actualizaciones\n- {count_nuevos} Registros nuevos acumulados."

    except Exception as e:
        logging.error(f"Error Crítico en procesar_actualizacion: {str(e)}")
        if app:
            try: app.quit()
            except: pass
            matar_excel_por_pid(app_pid)
        return f"Error Crítico: {str(e)}"
    finally:
        for f in [tmp_nat, tmp_ext]:
            if f and os.path.exists(f):
                try: os.remove(f)
                except: pass

def abrir_archivo_final(ruta):
    if os.path.exists(ruta):
        os.startfile(ruta)