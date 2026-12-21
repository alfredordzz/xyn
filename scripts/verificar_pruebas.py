"""Revisa pruebas escritas aparte contra una herramienta: solo pueden usar lo que la herramienta declara
en «# pruebas:». Uso: python3 scripts/verificar_pruebas.py <herramienta.xyn> <pruebas.xyn>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn, verificar_js
herr, pruebas = sys.argv[1], sys.argv[2]
try:
    fuente = xyn.unir_pruebas(open(herr).read(), open(pruebas).read())
    d, _, rev = xyn.compilar(fuente)
except Exception as e:
    msg = str(e).split('\n')[0]
    if 'fuente' in dir():
        # el archivo pegado lleva la herramienta antes: las líneas de más abajo son de las pruebas
        import re
        inicio = fuente.split('\n').index('# ===== pruebas escritas aparte =====') + 1
        def linea(m):
            n = int(m.group(1))
            return f'línea {n - inicio} de las pruebas' if n > inicio else f'línea {n} de la herramienta'
        msg = re.sub(r'línea (\d+)(?! de las pruebas)', linea, msg)
    print('NO COMPILA:', msg); sys.exit(1)
print(f'compila: {len(rev)} funciones revisadas')
out, s, _ = verificar_js.revisar(fuente)
fallan = [o for o in out if o[1] is not None]
for texto, f, acuerdo in fallan:
    print(f'FALLA «{texto}»')
    for k, v in f.items():
        print(f'    {k} = {v}')
print(f'{len(out) - len(fallan)} de {len(out)} propiedades pasan ({s:.1f} s)')
