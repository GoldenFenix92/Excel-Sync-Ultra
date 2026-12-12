"""Pruebas de regresion para los modulos de logica."""

import os
import zipfile

import openpyxl

import audit_logic
import clean_logic
import repair_logic
import unlock_logic


def _crear_libro_protegido(ruta: str) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws["A1"] = "dato"
    ws.protection.sheet = True
    ws.protection.password = "x"
    wb.security.workbookPassword = "x"
    wb.security.lockStructure = True
    wb.save(ruta)


def test_quitar_proteccion_excel(tmp_path) -> None:
    ruta = tmp_path / "protegido.xlsx"
    _crear_libro_protegido(str(ruta))

    exito, salida = unlock_logic.quitar_proteccion_excel(str(ruta))

    assert exito is True
    assert os.path.exists(salida)

    wb = openpyxl.load_workbook(salida)
    try:
        assert wb.active.protection.sheet is False
        assert wb.security is None or wb.security.lockStructure is not True
    finally:
        wb.close()


def test_limpiar_excel_extremo_elimina_rango_fantasma(tmp_path) -> None:
    ruta = tmp_path / "pesado.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Datos"
    for fila in range(1, 101):
        ws.cell(row=fila, column=1, value=f"ID_{fila}")
        ws.cell(row=fila, column=2, value="Dato")
    ws.cell(row=1048576, column=16, value="BASURA")
    wb.save(ruta)
    wb.close()

    exito, salida = clean_logic.limpiar_excel_extremo(str(ruta))

    assert exito is True
    wb = openpyxl.load_workbook(salida)
    try:
        assert wb.active.dimensions == "A1:B100"
        assert wb.active["P1048576"].value is None
        assert wb.active["A100"].value == "ID_100"
    finally:
        wb.close()


def test_rescatar_datos_crudos_desde_zip_danado(tmp_path) -> None:
    base = tmp_path / "base.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "DATOS_IMPORTANTES"
    ws.append(["CLIENTE", "SALDO", "ESTADO"])
    ws.append(["Empresa Alfa", 50000, "Vencido"])
    wb.save(base)
    wb.close()

    danado = tmp_path / "danado.xlsx"
    with zipfile.ZipFile(base) as origen, zipfile.ZipFile(danado, "w") as destino:
        for item in origen.infolist():
            data = origen.read(item.filename)
            if item.filename == "xl/workbook.xml":
                data = data.replace(b"<workbook", b"<workbook_CORRUPTO_TOTAL")
            destino.writestr(item, data)

    exito, salida = repair_logic.rescatar_datos_crudos(str(danado))

    assert exito is True
    assert os.path.exists(salida)

    wb = openpyxl.load_workbook(salida)
    try:
        assert "DATOS_IMPORTANTES" in wb.sheetnames
        filas = list(wb["DATOS_IMPORTANTES"].iter_rows(values_only=True))
        assert filas[0] == ("CLIENTE", "SALDO", "ESTADO")
        assert filas[1][0] == "Empresa Alfa"
    finally:
        wb.close()


def test_auditar_formulas_detecta_errores_y_vinculos(tmp_path) -> None:
    ruta = tmp_path / "errores.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Revision"
    ws["A2"] = "=#REF! + 100"
    ws["A3"] = "=#VALUE! + 1"
    ws["A6"] = "='C:\\x\\[Contabilidad_2020.xlsx]Hoja1'!$A$1"
    wb.save(ruta)
    wb.close()

    exito, errores, vinculos = audit_logic.auditar_formulas(str(ruta))

    assert exito is True
    celdas_error = {error["celda"] for error in errores}
    assert celdas_error == {"A2", "A3"}
    assert [vinculo["celda"] for vinculo in vinculos] == ["A6"]
