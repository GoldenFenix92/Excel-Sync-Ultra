# Auditoría Obligatoria y Exclusiva de Versionado (SemVer)

Después de **cualquier cambio** funcional, arquitectónico, corrección de errores o antes de compilar/publicar un release, es **obligatorio** ejecutar esta auditoría de versionado para garantizar que la versión del proyecto sea siempre coherente y nunca vuelvan a ocurrir desfases, bucles de actualización o numeraciones arbitrarias.

## 1. Fuente Única de Verdad (`package.json` version)

- El campo `version` en `package.json` en la raíz del repositorio es la **única fuente de verdad** para la versión de la aplicación.
- Debe cumplir estrictamente con SemVer canónico:
  - Estable: `MAJOR.MINOR.PATCH` (ejemplo: `3.0.0`, `3.1.3`)
  - Pre-release: `MAJOR.MINOR.PATCH-(alpha|beta|rc)[.N]` (ejemplo: `3.0.0-beta`, `3.0.0-beta.2`, `3.1.0-rc.1`)
- **Prohibido** hardcodear versiones en componentes, utilidades o scripts de build. Todos deben leer la versión exclusivamente a través de `package.json`.

## 2. Reglas de Incremento de Versión por Tipo de Cambio

Antes de cerrar un cambio o preparar un release, evalúa el alcance de los cambios desde el último tag/release:

| Tipo de cambio | Qué incrementar | Ejemplo |
|---|---|---|
| **Arquitectónico / de UI** | MAJOR | 3.0.0 → 4.0.0 (migración a ttkbootstrap) |
| **Funcionalidad nueva** | MINOR | 3.0.0 → 3.1.0 |
| **Corrección de bugs** | PATCH | 3.0.0 → 3.0.1 |

## 3. Checklist Final de Versionado

1. Confirmar que `package.json` contiene una cadena SemVer válida y coherente con el alcance de los cambios.
2. Ejecutar `python -m pytest tests/` y `pyinstaller ExcelSync Ultra.spec` y confirmar **0 errores y 0 fallos**.
3. Si se prepara un release:
   - Verificar que el tag de Git coincida exactamente con `v<version>` (ejemplo: `v3.0.0`).
   - Confirmar que el build de producción se genere correctamente.
4. Si cualquier punto falla o hay desfase entre `package.json`, el build o el tag de Git, corregir inmediatamente antes de continuar.