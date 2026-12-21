"""Revisa pruebas escritas aparte contra una herramienta: solo pueden usar lo que la herramienta declara
en «# pruebas:». Uso: python3 scripts/verificar_pruebas.py <herramienta.xyn> <pruebas.xyn>"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn, verificar_js
herr, pruebas = sys.argv[1], sys.argv[2]
try:
    loc = xyn.idioma_de(herr)
    if xyn.idioma_de(pruebas) != loc:
        sys.exit(f'la herramienta está en {xyn.NOMBRE_IDIOMA[loc]} y las pruebas en {xyn.NOMBRE_IDIOMA[xyn.idioma_de(pruebas)]}: usa el mismo idioma en las dos')
    fuente = xyn.unir_pruebas(open(herr).read(), open(pruebas).read(), loc)
    d, _, rev = xyn.compilar(fuente, loc)
except Exception as e:
    msg = str(e).split('\n')[0]
    if 'fuente' in dir():
        # el archivo pegado lleva la herramienta antes: las líneas de más abajo son de las pruebas
        inicio = fuente.split('\n').index('# ===== pruebas escritas aparte =====') + 1
        def linea(m):
            n = int(m.group(1))
            return f'línea {n - inicio} de las pruebas' if n > inicio else f'línea {n} de la herramienta'
        msg = re.sub(r'línea (\d+)(?! de las pruebas)', linea, msg)
    if loc == 'en':
        m = re.match(r'línea (\d+) de (las pruebas|la herramienta): (.*)', msg) if 'fuente' in dir() else None
        msg = (f'line {m.group(1)} of the {"tests" if "pruebas" in m.group(2) else "tool"}: {xyn.traducir_mensaje(m.group(3), loc)}'
               if m else xyn.traducir_mensaje(msg, loc))
    print('DOES NOT COMPILE:' if loc == 'en' else 'NO COMPILA:', msg); sys.exit(1)
en = loc == 'en'
print(f'compiles: {len(rev)} functions checked' if en else f'compila: {len(rev)} funciones revisadas')
out, s, _ = verificar_js.revisar(fuente, locale=loc)
fallan = [o for o in out if o[1] is not None]
for texto, f, acuerdo in fallan:
    print(f'{"FAILS" if en else "FALLA"} «{texto}»')
    for k, v in f.items():
        print(f'    {xyn.traducir_valor(str(k), loc)} = {xyn.traducir_valor(str(v), loc)}')
print(f'{len(out) - len(fallan)} of {len(out)} properties pass ({s:.1f} s)' if en else f'{len(out) - len(fallan)} de {len(out)} propiedades pasan ({s:.1f} s)')
