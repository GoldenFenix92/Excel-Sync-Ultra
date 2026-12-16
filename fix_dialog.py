src = open('main.py', 'r', encoding='utf-8').read()

old = '''def _on_archivo_inicial_seleccionado(e: ft.FilePickerResultEvent):
        if e.files and e.files[0].path:
            archivo_inicial["ruta"] = e.files[0].path
            archivo_inicial["nombre"] = e.files[0].name
            _mostrar_dialogo_modulos()
        page.update()'''

new = '''def _on_archivo_inicial_seleccionado(e: ft.FilePickerResultEvent):
        try:
            if e.files and e.files[0].path:
                archivo_inicial["ruta"] = e.files[0].path
                archivo_inicial["nombre"] = e.files[0].name
                print("[DEBUG] Archivo seleccionado: " + archivo_inicial["nombre"])
                _mostrar_dialogo_modulos()
            else:
                print("[DEBUG] No se selecciono archivo (cancelado)")
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print("[ERROR _on_archivo_inicial_seleccionado] " + str(ex))
        page.update()'''

if old not in src:
    raise SystemExit('OLD NOT FOUND')

src = src.replace(old, new)
open('main.py', 'w', encoding='utf-8').write(src)
print('DONE')
