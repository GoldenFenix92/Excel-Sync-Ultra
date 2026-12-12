---
name: ui-guidelines
description: Rules for building UI components in ExcelSync Ultra.
---

# UI Guidelines for ExcelSync Ultra

Cuando se solicite crear o agregar un nuevo módulo, herramienta o componente a este proyecto, seguir este principio de diseño principal:

**Integración sobre Fragmentación:**

- **Regla Primaria**: Cada nuevo módulo/ herramienta DEBE estar integrada de forma nativa en la navegación principal de la aplicación.
- **Implementación**: El nuevo módulo debe seguir el patrón establecido: `*_ui.py` y `*_logic.py` separados.
- **Excepción**: NO crear ventanas popup o flujos UI separados a menos que sea absolutamente necesario (ej: procesos complejos de migración, logs extensos).

## Sistema de Diseño ttkbootstrap

- **Estilo Base**: `flatly` o `darkly` (tema bootstrap 5.3)
- **Colores por Módulo** (deben mantenerse visualmente):
  - Sync: `primary` (#3498db) → usa `bootstyle="primary"`
  - Unlock: `warning` (#e67e22) → usa `bootstyle="warning"`
  - Clean: `success` (#2ecc71) → usa `bootstyle="success"`
  - Repair: `danger` (#e74c3c) → usa `bootstyle="danger"`
  - Audit: `secondary` (#9b59b6) → usa `bootstyle="secondary"`

## Estructura de Componentes

Cada módulo bajo `src/components/<module>/` debe seguir esta estructura:
- `<module>_ui.py` — Frame principal con widgets ttkbootstrap
- `<module>_logic.py` — Lógica de negocio independiente de UI
- `types.py` — Tipos de datos estrictos (si aplica)