"""Pruebas de funciones auxiliares y rutas de error de los 5 módulos."""

import os

import openpyxl
import pandas as pd
import pytest

import audit_logic
import clean_logic
import repair_logic
import sync_logic
import unlock_logic


# ---------------------------------------------------------------------------
# clean_logic
# ---------------------------------------------------------------------------


def test_limite_bloque_sin_valores() -> None:
    assert clean_logic._limite_bloque([]) == 0


def test_limite_bloque_corta_en_hueco_grande() -> None:
    assert clean_logic._limite_bloque([1, 2, 3, 1000], gap=500) == 3


def test_limite_bloque_ordena_y_deduplica() -> None:
    assert clean_logic._limite_bloque([5, 1, 3, 3, 2], gap=500) == 5


def test_limite_bloque_respeta_gap_personalizado() -> None:
    assert clean_logic._limite_bloque([1, 5, 9, 40], gap=10) == 9


def test_celdas_con_datos_ignora_vacias_y_espacios(tmp_path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws["A1"] = "valor"
    ws["B2"] = "   "
    ws["C3"] = 0
    try:
        coordenadas = clean_logic._celdas_con_datos(ws)
    finally:
        wb.close()

    assert (1, 1) in coordenadas
    assert (3, 3) in coordenadas
    assert (2, 2) not in coordenadas


def test_limpiar_archivo_inexistente() -> None:
    exito, mensaje = clean_logic.limpiar_excel_extremo("no_existe.xlsx")
    assert exito is False
    assert "no existe" in mensaje.lower()


def test_limpiar_reporta_progreso_hasta_uno(tmp_path) -> None:
    ruta = tmp_path / "progreso.xlsx"
    wb = openpyxl.Workbook()
    wb.active["A1"] = "dato"
    wb.save(ruta)
    wb.close()

    avances: list[float] = []
    exito, _ = clean_logic.limpiar_excel_extremo(
        str(ruta), progreso_callback=avances.append
    )

    assert exito is True
    assert avances[-1] == pytest.approx(1.0)
    assert all(0.0 <= valor <= 1.0 for valor in avances)


class _HojaFalsa:
    def __init__(self) -> None:
        self.title = None
        self.llamadas: list[tuple[int, int, object]] = []

    def cell(self, row: int, column: int, value: object = None) -> object:
        self.llamadas.append((row, column, value))
        return object()


class _LibroFalso:
    def __init__(self) -> None:
        self.active = _HojaFalsa()
        self.guardado = False

    def save(self, ruta: str) -> None:
        self.guardado = True


def test_generar_archivo_basura_contrato(tmp_path, monkeypatch) -> None:
    libro = _LibroFalso()
    monkeypatch.setattr(clean_logic.openpyxl, "Workbook", lambda: libro)
    monkeypatch.chdir(tmp_path)

    ruta = clean_logic.generar_archivo_basura("basura.xlsx")

    assert os.path.isabs(ruta)
    assert ruta.endswith("basura.xlsx")
    assert libro.active.title == "DatosPesados"
    assert libro.guardado is True
    assert len(libro.active.llamadas) == 50000 * 9 + 1
    assert (100000, 20, " ") in libro.active.llamadas


# ---------------------------------------------------------------------------
# repair_logic
# ---------------------------------------------------------------------------


def test_nombres_hojas_sin_workbook_xml(tmp_path) -> None:
    assert repair_logic._nombres_hojas(str(tmp_path)) == []


def test_nombres_hojas_lee_orden_y_desescapa_entidades(tmp_path) -> None:
    xl = tmp_path / "xl"
    xl.mkdir()
    (xl / "workbook.xml").write_text(
        '<workbook><sheets>'
        '<sheet name="Primera" sheetId="1"/>'
        '<sheet name="Ventas &amp; Compras" sheetId="2"/>'
        "</sheets></workbook>",
        encoding="utf-8",
    )

    assert repair_logic._nombres_hojas(str(tmp_path)) == [
        "Primera",
        "Ventas & Compras",
    ]


def test_decodificar_celda_shared_string() -> None:
    assert (
        repair_logic._decodificar_celda('t="s"', "<v>1</v>", ["cero", "uno"]) == "uno"
    )


def test_decodificar_celda_shared_string_fuera_de_rango() -> None:
    assert repair_logic._decodificar_celda('t="s"', "<v>9</v>", ["cero"]) == "9"


def test_decodificar_celda_shared_string_no_numerico() -> None:
    assert repair_logic._decodificar_celda('t="s"', "<v>x</v>", ["cero"]) == "x"


def test_decodificar_celda_numerica() -> None:
    assert repair_logic._decodificar_celda("", "<v>42</v>", []) == "42"


def test_decodificar_celda_inline_y_str() -> None:
    assert (
        repair_logic._decodificar_celda('t="inlineStr"', "<is><t>Hola</t></is>", [])
        == "Hola"
    )
    assert repair_logic._decodificar_celda('t="str"', "<v>Modo</v>", []) == "Modo"


def test_decodificar_celda_vacia() -> None:
    assert repair_logic._decodificar_celda("", "", []) == ""


def test_decodificar_celda_desescapa_entidades() -> None:
    assert (
        repair_logic._decodificar_celda('t="s"', "<v>0</v>", ["Tom &amp; Jerry"])
        == "Tom & Jerry"
    )
    assert (
        repair_logic._decodificar_celda(
            't="inlineStr"', "<is><t>A &lt; B</t></is>", []
        )
        == "A < B"
    )


def test_hoja_a_dataframe_reconstruye_grid() -> None:
    xml = (
        '<sheetData>'
        '<c r="A1" t="s"><v>0</v></c>'
        '<c r="C1" t="s"><v>1</v></c>'
        '<c r="B3"><v>7</v></c>'
        "</sheetData>"
    )
    df = repair_logic._hoja_a_dataframe(xml, ["Cliente", "Saldo"])

    assert df.shape == (3, 3)
    assert df.iloc[0, 0] == "Cliente"
    assert df.iloc[0, 2] == "Saldo"
    assert df.iloc[2, 1] == "7"
    assert df.iloc[1, 0] == ""


def test_hoja_a_dataframe_sin_celdas() -> None:
    assert repair_logic._hoja_a_dataframe("<sheetData></sheetData>", []).empty


def test_hoja_a_dataframe_ignora_filas_superiores_al_limite() -> None:
    """Celdas en filas > MAX_FILAS_RESCATE no inflan el DataFrame."""
    xml = (
        '<sheetData>'
        '<c r="A1"><v>dato</v></c>'
        '<c r="A200000"><v>fuera</v></c>'
        "</sheetData>"
    )
    # Usar un límite menor para testear el comportamiento
    df = repair_logic._hoja_a_dataframe(xml, [], max_filas=500)

    # La celda en A200000 se ignora, solo A1 queda
    # El DataFrame debe ser pequeño porque solo hay una celda
    assert df.shape[1] == 1  # Una columna solo
    assert df.iloc[0, 0] == "dato"


def test_convertir_csv_a_xlsx(tmp_path) -> None:
    ruta = tmp_path / "datos.csv"
    ruta.write_text("nombre,edad\nAna,30\nLuis,25\n", encoding="utf-8")

    exito, salida = repair_logic.convertir_a_xlsx(str(ruta))

    assert exito is True
    assert salida.endswith("_CONVERTIDO.xlsx")
    df = pd.read_excel(salida)
    assert list(df.columns) == ["nombre", "edad"]
    assert len(df) == 2
    os.remove(salida)


def test_convertir_xlsx_a_xlsx(tmp_path) -> None:
    ruta = tmp_path / "origen.xlsx"
    wb = openpyxl.Workbook()
    wb.active.append(["A", "B"])
    wb.active.append([1, 2])
    wb.save(ruta)
    wb.close()

    exito, salida = repair_logic.convertir_a_xlsx(str(ruta))

    assert exito is True
    df = pd.read_excel(salida)
    assert list(df.columns) == ["A", "B"]
    assert df.iloc[0].tolist() == [1, 2]
    os.remove(salida)


def test_convertir_archivo_inexistente() -> None:
    exito, mensaje = repair_logic.convertir_a_xlsx("no_existe.csv")
    assert exito is False
    assert "no existe" in mensaje.lower()


def test_convertir_extension_no_soportada(tmp_path) -> None:
    ruta = tmp_path / "notas.txt"
    ruta.write_text("hola", encoding="utf-8")

    exito, mensaje = repair_logic.convertir_a_xlsx(str(ruta))

    assert exito is False
    assert "no soportad" in mensaje.lower()


# ---------------------------------------------------------------------------
# unlock_logic
# ---------------------------------------------------------------------------


def test_quitar_proteccion_archivo_inexistente() -> None:
    exito, mensaje = unlock_logic.quitar_proteccion_excel("no_existe.xlsx")
    assert exito is False
    assert "no existe" in mensaje.lower()


def test_quitar_proteccion_archivo_no_zip(tmp_path) -> None:
    ruta = tmp_path / "falso.xlsx"
    ruta.write_text("no soy un zip", encoding="utf-8")

    exito, mensaje = unlock_logic.quitar_proteccion_excel(str(ruta))

    assert exito is False
    assert mensaje


def test_quitar_proteccion_libro_sin_proteccion(tmp_path) -> None:
    ruta = tmp_path / "limpio.xlsx"
    wb = openpyxl.Workbook()
    wb.active["A1"] = "dato"
    wb.save(ruta)
    wb.close()

    exito, salida = unlock_logic.quitar_proteccion_excel(str(ruta))

    assert exito is True
    assert os.path.exists(salida)
    wb = openpyxl.load_workbook(salida)
    try:
        assert wb.active["A1"].value == "dato"
    finally:
        wb.close()


def test_patron_hoja_autocerrada_y_con_contenido() -> None:
    xml = (
        '<worksheet><sheetProtection algorithmName="SHA-512" hashValue="x"/>'
        "<sheetProtection>contenido</sheetProtection>"
        '<sheetPr name="no-tocar"/></worksheet>'
    )
    limpio = unlock_logic.PATRON_HOJA.sub("", xml)
    assert "sheetProtection" not in limpio
    assert 'sheetPr name="no-tocar"' in limpio


def test_patron_libro_autocerrado_y_con_contenido() -> None:
    xml = (
        '<workbook><workbookProtection lockStructure="1"/>'
        "<workbookProtection>contenido</workbookProtection>"
        "</workbook>"
    )
    limpio = unlock_logic.PATRON_LIBRO.sub("", xml)
    assert "workbookProtection" not in limpio


# ---------------------------------------------------------------------------
# audit_logic
# ---------------------------------------------------------------------------


def test_auditar_archivo_inexistente() -> None:
    exito, resultado, vinculos = audit_logic.auditar_formulas("no_existe.xlsx")
    assert exito is False
    assert "no existe" in resultado.lower()
    assert vinculos == []


def test_auditar_libro_corrupto(tmp_path) -> None:
    ruta = tmp_path / "corrupto.xlsx"
    ruta.write_text("basura", encoding="utf-8")

    exito, resultado, vinculos = audit_logic.auditar_formulas(str(ruta))

    assert exito is False
    assert "Error en auditoría" in resultado
    assert vinculos == []


def test_auditar_libro_limpio_y_progreso(tmp_path) -> None:
    ruta = tmp_path / "limpio.xlsx"
    wb = openpyxl.Workbook()
    wb.active["A1"] = "=1+1"
    wb.save(ruta)
    wb.close()

    avances: list[float] = []
    exito, errores, vinculos = audit_logic.auditar_formulas(
        str(ruta), progreso_callback=avances.append
    )

    assert exito is True
    assert errores == []
    assert vinculos == []
    assert avances[-1] == pytest.approx(1.0)


def test_auditar_detecta_todos_los_codigos() -> None:
    assert "#REF!" in audit_logic.ERRORES_EXCEL
    assert "#N/A" in audit_logic.ERRORES_EXCEL
    assert len(audit_logic.ERRORES_EXCEL) == 7


def test_auditar_multiples_hojas(tmp_path) -> None:
    ruta = tmp_path / "multi.xlsx"
    wb = openpyxl.Workbook()
    wb.active.title = "Uno"
    wb.active["B2"] = "=#DIV/0!"
    otra = wb.create_sheet("Dos")
    otra["C3"] = "='[libro.xlsx]Hoja'!A1"
    wb.save(ruta)
    wb.close()

    exito, errores, vinculos = audit_logic.auditar_formulas(str(ruta))

    assert exito is True
    assert {(e["hoja"], e["celda"]) for e in errores} == {("Uno", "B2")}
    assert {(v["hoja"], v["celda"]) for v in vinculos} == {("Dos", "C3")}


# ---------------------------------------------------------------------------
# sync_logic
# ---------------------------------------------------------------------------


def test_crear_copia_temporal_conserva_extension_y_contenido(tmp_path) -> None:
    origen = tmp_path / "origen.xlsx"
    origen.write_bytes(b"contenido de prueba")

    copia = sync_logic.crear_copia_temporal(str(origen))

    assert copia is not None
    assert os.path.splitext(copia)[1] == ".xlsx"
    try:
        with open(copia, "rb") as archivo:
            assert archivo.read() == b"contenido de prueba"
    finally:
        os.remove(copia)


def test_crear_copia_temporal_archivo_inexistente() -> None:
    assert sync_logic.crear_copia_temporal("no_existe.xlsx") is None


def test_matar_excel_por_pid_none() -> None:
    sync_logic.matar_excel_por_pid(None)


def test_matar_excel_por_pid_invalido() -> None:
    sync_logic.matar_excel_por_pid(999_999_999)


def test_detectar_headers_muestreo_vacio() -> None:
    assert sync_logic._detectar_headers([]) == ([], 0)


def test_detectar_headers_elige_fila_mas_poblada() -> None:
    muestreo = [
        (None, None, None),
        ("Titulo", None, None),
        ("ID", "Nombre", "Ciudad"),
        (1, "Ana", "CDMX"),
    ]

    headers, indice = sync_logic._detectar_headers(muestreo)

    assert indice == 2
    assert headers == ["ID", "Nombre", "Ciudad"]


def test_detectar_headers_rellena_columnas_sin_nombre() -> None:
    muestreo = [("A", None, "C")]

    headers, indice = sync_logic._detectar_headers(muestreo)

    assert indice == 0
    assert headers == ["A", "Columna_2", "C"]


def test_detectar_headers_todas_vacias() -> None:
    assert sync_logic._detectar_headers([(None, None)]) == ([], 0)


def test_normalizar_mapeo_ignora_vacios_y_listas() -> None:
    assert sync_logic._normalizar_mapeo(
        {
            "Nombre": ("Nombre", "extra"),
            "Vacio": (),
            "": "Origen",
            "SinOrigen": None,
        }
    ) == {"Nombre": "Nombre"}


class _RangoFalso:
    def __init__(self, valor: object) -> None:
        self.valor = valor
        self.opciones: dict | None = None

    def offset(self, *args: object, **kwargs: object) -> "_RangoFalso":
        return self

    def options(self, *args: object, **kwargs: object) -> "_RangoFalso":
        self.opciones = kwargs
        return self

    @property
    def value(self) -> object:
        return self.valor


class _HojaSyncFalsa:
    def __init__(self, valor: object) -> None:
        self.used_range = _RangoFalso(valor)


def test_leer_dataframe_valor_none() -> None:
    df = sync_logic._leer_dataframe(_HojaSyncFalsa(None), 0, ["A", "B"])
    assert list(df.columns) == ["A", "B"]
    assert df.empty


def test_leer_dataframe_series() -> None:
    hoja = _HojaSyncFalsa(pd.Series([1, 2], name="x"))
    df = sync_logic._leer_dataframe(hoja, 1, ["Valor"])
    assert list(df.columns) == ["Valor"]
    assert df["Valor"].tolist() == [1, 2]


def test_leer_dataframe_asigna_headers_si_coinciden() -> None:
    hoja = _HojaSyncFalsa(pd.DataFrame([[1, 2], [3, 4]], columns=[0, 1]))
    df = sync_logic._leer_dataframe(hoja, 0, ["A", "B"])
    assert list(df.columns) == ["A", "B"]
    assert df.iloc[1, 1] == 4


def test_leer_dataframe_no_asigna_headers_si_difieren() -> None:
    hoja = _HojaSyncFalsa(pd.DataFrame([[1, 2]], columns=[0, 1]))
    df = sync_logic._leer_dataframe(hoja, 0, ["SoloUna"])
    assert list(df.columns) == [0, 1]


def test_procesar_actualizacion_sin_temporales(monkeypatch) -> None:
    monkeypatch.setattr(sync_logic, "crear_copia_temporal", lambda _ruta: None)

    resultado = sync_logic.procesar_actualizacion(
        "a.xlsx",
        "Hoja",
        "b.xlsx",
        "Hoja",
        "ID",
        "ID",
        {},
        lambda _valor: None,
    )

    assert resultado.startswith("Error")
    assert "temporales" in resultado


def test_obtener_hojas_sin_copia_temporal(monkeypatch) -> None:
    monkeypatch.setattr(sync_logic, "crear_copia_temporal", lambda _ruta: None)
    assert sync_logic.obtener_hojas("no_existe.xlsx") == []


def test_detectar_tabla_sin_copia_temporal(monkeypatch) -> None:
    monkeypatch.setattr(sync_logic, "crear_copia_temporal", lambda _ruta: None)
    assert sync_logic.detectar_tabla_inteligente("no_existe.xlsx", "Hoja") == ([], 0)


def test_abrir_archivo_final_llama_startfile(tmp_path, monkeypatch) -> None:
    ruta = tmp_path / "final.xlsx"
    ruta.write_text("x", encoding="utf-8")
    abiertos: list[str] = []
    monkeypatch.setattr(sync_logic.os, "startfile", abiertos.append, raising=False)

    sync_logic.abrir_archivo_final(str(ruta))

    assert abiertos == [str(ruta)]


def test_abrir_archivo_final_ignora_inexistente(tmp_path, monkeypatch) -> None:
    abiertos: list[str] = []
    monkeypatch.setattr(sync_logic.os, "startfile", abiertos.append, raising=False)

    sync_logic.abrir_archivo_final(str(tmp_path / "no_existe.xlsx"))

    assert abiertos == []
