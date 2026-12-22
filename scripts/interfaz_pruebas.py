"""Escribe la interfaz de pruebas de una herramienta: las firmas que declara en «# pruebas:» y los tipos
que aparecen en ellas, sin el resto del código. Uso: python3 scripts/interfaz_pruebas.py herramienta.xyn"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prototipo'))
import xyn
fuente = open(sys.argv[1]).read()
loc = xyn.idioma_de(sys.argv[1]); en = loc == 'en'
expuestas = xyn.leer_pruebas(fuente, loc)
if expuestas is None:
    sys.exit('la herramienta no declara «# pruebas:»')
lineas = fuente.split('\n')
d = xyn.P(xyn.tokenizar(fuente, loc)).programa()
fns = {x[1]: x for x in d if x[0] == 'fn'}
tipos = {x[1]: x for x in d if x[0] in ('registro', 'tipo')}
def nombres(t):
    if isinstance(t, tuple):
        for y in t: yield from nombres(y)
    elif isinstance(t, str) and t in tipos:
        yield t
vis, pend = [], []
for x in expuestas:
    pend += list(nombres((fns[x][2], fns[x][3])))
while pend:
    t = pend.pop(0)
    if t in vis: continue
    vis.append(t); x = tipos[t]
    pend += list(nombres(x[2] if x[0] == 'registro' else x[4:]))
def bloque_desde(n):
    out = [lineas[n - 1]]
    for l in lineas[n:]:
        if l.strip() == '' or not l[0] in ' \t|}': break
        out.append(l)
    if out[-1].strip() != '}' and '{' in out[0] and '}' not in ''.join(out):
        pass
    return out
num = next((l for l in lineas[:10] if l.startswith('# ' + xyn.CABECERA[loc]['numeros'])), '')
print('# Test interface\n' if en else '# Interfaz de pruebas\n')
print('The tests are attached at the end of the tool, without its properties. They can only use this.' + (f' The file is `{num[2:]}`.' if num else '') + '\n' if en else 'Las pruebas se pegan al final de la herramienta, sin sus propiedades. Solo pueden usar esto.' + (f' El archivo es `{num[2:]}`.' if num else '') + '\n')
print('```')
for t in vis:
    print('\n'.join(bloque_desde(tipos[t][3] if tipos[t][0] == 'tipo' else tipos[t][-1])))
print()
for x in expuestas:
    n = fns[x][-1]
    k = n - 1
    while k > 0 and lineas[k - 1].startswith('#'):
        k -= 1
    for l in lineas[k:n - 1]:
        print(l)
    for l in lineas[n - 1:]:
        if l.strip() == '=':
            break
        print(l)
    print()
print('```')
