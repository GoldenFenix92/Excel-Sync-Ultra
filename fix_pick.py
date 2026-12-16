src = open('main.py', 'r', encoding='utf-8').read()

old = '        on_click=lambda _: file_picker_inicial.pick_files(\n            allow_multiple=False,\n            allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "xls", "csv"],\n            dialog_title="Seleccionar archivo Excel",\n        ),'

new = '        on_click=lambda e: page.run_task(_pick_inicial, e),'

if old not in src:
    raise SystemExit('OLD NOT FOUND')

src = src.replace(old, new)

old2 = '    btn_seleccionar = ft.FilledButton('
new2 = '''    # Handler async para file_picker_inicial (pick_files es async en Flet 1.1.4)
    async def _pick_inicial(e):
        await file_picker_inicial.pick_files(
            allow_multiple=False,
            allowed_extensions=["xlsx", "xlsm", "xltx", "xltm", "xls", "csv"],
            dialog_title="Seleccionar archivo Excel",
        )

    btn_seleccionar = ft.FilledButton('''

if old2 not in src:
    raise SystemExit('OLD2 NOT FOUND')

src = src.replace(old2, new2)

open('main.py', 'w', encoding='utf-8').write(src)
print('DONE')
