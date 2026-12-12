---
name: post-change-quality-audit
description: Mandatory post-change quality audit after every modification in ExcelSync Ultra.
trigger: always_on
---

# Auditoría Obligatoria de Calidad Post-Cambio

Después de realizar **cualquier cambio** de código, interfaz, configuración o componentes, es **obligatorio** ejecutar una auditoría de calidad antes de reportar la tarea como terminada o realizar un commit.

## Checklist de Auditoría Post-Cambio

1. **Suite Completa de Pruebas Automatizadas**:
   - Ejecutar `python -m pytest tests/` y confirmar **0 errores y 0 fallos**.
   - Si el cambio introduce lógica nueva o corrige un bug, agregar o actualizar pruebas unitarias.

2. **Compilación del Executuable**:
   - Ejecutar `pyinstaller ExcelSync Ultra.spec` y confirmar **0 errores de compilación**.
   - Verificar que el binario generado en `dist/` funcione correctamente.

3. **Higiene y Seguridad del Código**:
   - Cero emojis decorativos en código/UI.
   - Cero variables o imports no usados.
   - Todas las funciones tienen `type hints` y `docstrings`.

4. **Verificación de Migración ttkbootstrap**:
   - Confirmar que el archivo `package.json` tenga la versión adecuada (MAJOR incrementado por cambio arquitectónico).
   - Verificar que los colores de la paleta por módulo se mantengan visualmente consistentes.

## Regla de Reparación Inmediata (Ciclo Cerrado)

- Si **cualquier** verificación de la auditoría falla, muestra advertencias inesperadas o presenta un comportamiento incorrecto:
  1. **NO** declarar la tarea completada ni avanzar al commit.
  2. Diagnosticar la causa raíz del problema.
  3. Volver al código para repararlo completamente.
  4. Repetir la auditoría de calidad desde el paso 1 hasta confirmar que **todo** funcione correctamente.