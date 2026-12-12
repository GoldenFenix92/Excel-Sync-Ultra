---
name: infinite-loop-prevention
description: Prevent infinite loops, recursion, and async operations without clear termination conditions.
trigger: always_on
---

# Prevención de Bucles Infinitos

## Checklist de Seguridad

1. **Hilos (threading) y Callbacks `after()`**:
   - Verificar que todos los `threading.Thread()` tengan condiciones de parada claras.
   - En `after()` callbacks: incluir flag de control `stop_flag` o `is_running`.
   - Usar `after_cancel()` cuando sea necesario.

2. **Recursión**:
   - Todas las funciones recursivas deben tener condición de parada explícita.
   - Limite máximo de llamadas con `sys.setrecursionlimit()` (solo si es crítico).

3. **Operaciones Async**:
   - Cada `async` operation debe tener timeout explícito.
   - Usar `asyncio.wait_for()` con timeout razonable.

## Patrón recomendado para hilos en UI ttkbootstrap

```python
def iniciar_hilo(self):
    if self.hilo_activo:
        return
    self.stop_flag = threading.Event()
    self.hilo_activo = True
    hilo = threading.Thread(target=self.ejecutar, args=(self.stop_flag,), daemon=True)
    hilo.start()

def detener_hilo(self):
    self.stop_flag.set()
    self.hilo_activo = False
```

## Regla de Cambio de Modelo tras 10 Intentos

Un **bucle** es un ciclo donde el agente repite acciones sin avanzar: el mismo
error, el mismo parche revertido, la misma prueba fallando por la misma causa o
iteraciones de edición/verificación que no cambian el resultado.

1. **Contador de intentos**: contar cada intento fallido sobre el mismo problema
   (diagnóstico, corrección o verificación).
2. **Límite duro**: al llegar a **10 intentos fallidos**, detener los reintentos.
   No ejecutar un intento 11 con el mismo enfoque.
3. **Cambio de modelo obligatorio**: informar al usuario que se alcanzó el límite
   y continuar con **otro modelo** (el que el usuario indique o el siguiente
   disponible), entregando el contexto acumulado: objetivo, archivos tocados,
   comandos ejecutados, errores exactos y enfoques ya descartados.
4. **Registro**: dejar constancia en el reporte del intento en que se detectó el
   bucle, la causa raíz sospechada y el modelo al que se cambió.
5. **Prohibido**: seguir iterando en silencio, repetir comandos idénticos o
   presentar como avance un cambio que no altera el resultado.
