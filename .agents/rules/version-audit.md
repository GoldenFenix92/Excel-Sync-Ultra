# Auditoria Obligatoria y Exclusiva de Versionado (SemVer)

Despues de **cualquier cambio** funcional, arquitectonico, correccion de errores o antes de
compilar/publicar un release, es **obligatorio** ejecutar esta auditoria para garantizar que
la version del proyecto sea coherente y no vuelvan a ocurrir desfases.

## 1. Fuente Unica de Verdad (`package.json` version)

- El campo `version` en `package.json` en la raiz del repositorio es la **unica fuente de
  verdad** para la version de la aplicacion.
- Debe cumplir estrictamente con SemVer canonico:
  - Estable: `MAJOR.MINOR.PATCH` (ejemplo: `3.0.0`, `3.1.3`).
  - Pre-release: `MAJOR.MINOR.PATCH-(alpha|beta|rc)[.N]` (ejemplo: `3.0.0-beta.2`).
- **Prohibido** hardcodear versiones en componentes, utilidades o scripts de build. Todos
  deben leer la version exclusivamente a traves de `package.json`.

## 2. Reglas de Incremento por Tipo de Cambio

| Tipo de cambio | Que incrementar | Ejemplo |
|---|---|---|
| Arquitectonico / de UI | MAJOR | 3.0.0 -> 4.0.0 (migracion a Flet) |
| Funcionalidad nueva | MINOR | 3.0.0 -> 3.1.0 |
| Correccion de bugs | PATCH | 3.0.0 -> 3.0.1 |

## 3. Checklist Final de Versionado

1. Confirmar que `package.json` contiene una cadena SemVer valida y coherente con el alcance.
2. Ejecutar `python -m pytest tests/ -q` y confirmar **0 errores y 0 fallos**.
3. Si se prepara un release:
   - Verificar que el tag de Git coincida exactamente con `v<version>`.
   - Confirmar que `pyinstaller "ExcelSync Ultra.spec"` genere el build de produccion.
4. Si cualquier punto falla o hay desfase entre `package.json`, el build o el tag de Git,
   corregir inmediatamente antes de continuar.
