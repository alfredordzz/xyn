"""Rayuela: el mismo programa en dos órdenes de lectura, sin cambiar una línea.
- uso: el anfitrión y la pantalla primero, después lo que llaman, en el orden en que se llama.
- auditoría: los tipos y cada regla seguida de las propiedades que la revisan.
Uso: python3 experimentos/fase2/rayuela/dos_lecturas.py herramienta.xyn salida_prefijo"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from barajar import bloques, firma

def nombre(b):
    l = next(x for x in b if x.strip() and not x.startswith('#'))
    m = re.match(r'(fn|tipo|constante|propiedad|buscar)\s+("[^"]*"|\w+)', l)
    return (m.group(1), m.group(2)) if m else ('anfitrion', 'anfitrion')

def llamadas(b):
    return set(re.findall(r'\b(\w+)\(', '\n'.join(b)))

if __name__ == '__main__':
    src = open(sys.argv[1]).read(); pref = sys.argv[2]
    cab, bl = bloques(src)
    info = [(nombre(b), b) for b in bl]
    fns = {n: b for (k, n), b in info if k == 'fn'}
    tipos = [b for (k, _), b in info if k in ('tipo', 'constante')]
    props = [b for (k, _), b in info if k in ('propiedad', 'buscar')]
    anf = [b for (k, _), b in info if k == 'anfitrion']
    # uso: recorrido en profundidad desde el anfitrión
    orden, vistos = [], set()
    def visitar(n):
        if n in vistos or n not in fns: return
        vistos.add(n); orden.append(n)
        for m in sorted(llamadas(fns[n]) & set(fns), key=lambda x: '\n'.join(fns[n]).index(x + '(')):
            visitar(m)
    for raiz in ['mundo_inicial', 'actualizar', 'dibujar']:
        visitar(raiz)
    for n in fns:
        visitar(n)
    uso = anf + [fns[n] for n in orden] + tipos + props
    # auditoría: tipos; cada función en el orden de uso, y tras ella las propiedades cuya última llamada propia es ella
    pos = {n: i for i, n in enumerate(orden)}
    tras = {}
    for p in props:
        propias = [n for n in llamadas(p) if n in pos]
        clave = max(propias, key=lambda n: pos[n]) if propias else None
        tras.setdefault(clave, []).append(p)
    aud = tipos + anf + tras.get(None, [])
    for n in orden:
        aud += [fns[n]] + tras.get(n, [])
    for etiqueta, bs in (('uso', uso), ('auditoria', aud)):
        texto = '\n'.join(cab + [l for x in bs for l in (x if x[-1].strip() == '' else x + [''])])
        open(f'{pref}_{etiqueta}.xyn', 'w').write(texto)
        print(etiqueta, 'mismo programa:', firma(texto) == firma(src), '· líneas:', texto.count('\n'))
