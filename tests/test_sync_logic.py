import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import sync_logic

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
