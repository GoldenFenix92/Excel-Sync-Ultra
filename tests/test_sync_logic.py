import pytest
import os
import sys

import openpyxl

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import sync_logic


def test_obtener_hojas_y_detectar_encabezados(tmp_path):
    ruta = tmp_path / "libro.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Datos"
    ws.append(["ID", "Nombre", "Ciudad"])
    ws.append([1, "Juan", "CDMX"])
    wb.create_sheet("Otra")
    wb.save(ruta)
    wb.close()

    assert sync_logic.obtener_hojas(str(ruta)) == ["Datos", "Otra"]
    headers, indice = sync_logic.detectar_tabla_inteligente(str(ruta), "Datos")
    assert headers == ["ID", "Nombre", "Ciudad"]
    assert indice == 0


def test_normalizar_mapeo_acepta_tuplas():
    assert sync_logic._normalizar_mapeo(
        {"Nombre": ("Nombre", "resultado")}
    ) == {"Nombre": "Nombre"}


def test_normalizar_para_match():
    # Prueba mayúsculas y minúsculas
    assert sync_logic.normalizar_para_match("Juan perez") == "JUAN PEREZ"
    
    # Prueba tildes
    assert sync_logic.normalizar_para_match("María José") == "JOSE MARIA"
    
    # Prueba orden de palabras (la función de normalización ordena alfabéticamente)
    assert sync_logic.normalizar_para_match("Perez Juan") == "JUAN PEREZ"
    
    # Prueba espacios extra
    assert sync_logic.normalizar_para_match("  juan   perez ") == "JUAN PEREZ"
    
    # Prueba valores nulos
    assert sync_logic.normalizar_para_match(None) == ""
