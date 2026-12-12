# ExcelSync Ultra v3.0

**ExcelSync Ultra** es una solución integral de escritorio diseñada para profesionales que manejan grandes volúmenes de datos en Microsoft Excel. A diferencia de las herramientas convencionales, esta suite opera a bajo nivel, permitiendo el rescate de archivos dañados, la eliminación de protecciones de hojas sin contraseña y la reducción drástica del peso de libros "inflados".

## Características principales
* **Sincronización:** Algoritmos de normalización para cruce de datos masivos.
* **Liberación XML:** Eliminación de protecciones de hoja/libro sin necesidad de contraseñas.
* **Limpieza Extrema:** Optimización de archivos eliminando rangos "fantasma" y basura binaria.
* **Rescate Forense:** Extracción de datos crudos de archivos `.xlsx` corruptos.
* **Auditoría:** Localización instantánea de vínculos rotos y errores de fórmula.

## Stack
Python + `ttkbootstrap` (tema `darkly`), `openpyxl`, `pandas` y `xlwings`.

## Instalación para desarrolladores
1. Clonar el repositorio.
2. Instalar dependencias: `pip install -r requirements.txt`.
3. Ejecutar: `python main.py`.
4. Pruebas: `python -m pytest tests/`.

## Build
```
pyinstaller "ExcelSync Ultra.spec"
```
Salida: `dist/ExcelSync Ultra/ExcelSync Ultra.exe`.

## Descargas
Para usuarios finales, el ejecutable estable para Windows (.exe) se encuentra disponible en la sección de **Releases** de este repositorio.

## Desarrollador
**Eliel Asarael Velázquez Viramontes** *Especialista en Automatización y Optimización de Datos.*