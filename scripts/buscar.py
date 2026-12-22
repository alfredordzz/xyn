"""Corre las búsquedas («buscar») de un programa, o de un archivo de búsquedas pegado a una herramienta.
Uso: python3 scripts/buscar.py programa.xyn
     python3 scripts/buscar.py herramienta.xyn busquedas.xyn   (solo con lo que la herramienta declara en «# pruebas:»)"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn
fuente = open(sys.argv[1]).read(); loc = xyn.idioma_de(sys.argv[1])
if len(sys.argv) > 2:
    fuente = xyn.unir_pruebas(fuente, open(sys.argv[2]).read(), loc)
d, _, _ = xyn.compilar(fuente, loc)
t = time.time()
for texto, cumplen, probadas, primera, completa in xyn.buscar(d):
    modo = 'todas las combinaciones' if completa else 'al azar'
    if primera is None:
        print(f'«{texto}»: ninguna de {probadas} ({modo})')
    else:
        ej = ', '.join(f'{k} = {v}' for k, v in primera.items())
        print(f'«{texto}»: cumplen {cumplen} de {probadas} ({modo}); la primera: {ej}')
print(f'({time.time() - t:.1f} s)')
