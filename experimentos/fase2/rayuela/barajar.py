"""Rayuela: ¿un programa de Xyn se puede leer en cualquier orden? Baraja las declaraciones de cada programa
(funciones, tipos, constantes, propiedades, anfitrión, cada una con sus comentarios de arriba) y revisa que
siga compilando y que su árbol sea el mismo, salvo el orden y los números de línea.
Uso: python3 experimentos/fase2/rayuela/barajar.py [veces]"""
import glob, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
sys.path.insert(0, os.path.join(RAIZ, 'prototipo')); import xyn

def bloques(src):
    lineas = src.split('\n'); cab = []
    i = 0
    while i < len(lineas) and (lineas[i].startswith('#') or not lineas[i].strip()):
        cab.append(lineas[i]); i += 1
    # los comentarios del principio que no son cabecera se quedan con la primera declaración
    while cab and cab[-1].startswith('#') and not any(k in cab[-1] for k in ('registro:', 'numeros:', 'pruebas:')) and i < len(lineas):
        i -= 1; cab.pop()
    out, actual = [], []
    for l in lineas[i:]:
        nueva = l and not l[0].isspace() and not l.startswith('#') and not l.startswith(('=', '|', '}', ']', ')'))
        if nueva and any(x.strip() and not x.startswith('#') for x in actual):
            # los comentarios pegados arriba de la nueva declaración se van con ella
            k = len(actual)
            while k > 0 and actual[k - 1].startswith('#'):
                k -= 1
            out.append(actual[:k]); actual = actual[k:]
        actual.append(l)
    if actual:
        out.append(actual)
    return cab, out

def sin_lineas(e):
    if isinstance(e, tuple):
        return tuple(sin_lineas(x) for x in e if not isinstance(x, int) or isinstance(x, bool))
    return e

def firma(src):
    d, _, _ = xyn.compilar(src)
    return sorted(repr(sin_lineas(x)) for x in d)

if __name__ == '__main__':
    veces = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    rng = random.Random(7)
    archivos = sorted(glob.glob(os.path.join(RAIZ, 'herramientas', '*.xyn')) + glob.glob(os.path.join(RAIZ, 'experimentos', 'piloto', 'programas', '*.xyn')) + glob.glob(os.path.join(RAIZ, 'corpus', '*.xyn')))
    probados = iguales = 0; fallas = {}
    for f in archivos:
        src = open(f).read()
        try:
            base = firma(src)
        except Exception:
            continue
        probados += 1
        cab, bl = bloques(src)
        ok = True
        for _ in range(veces):
            b = bl[:]; rng.shuffle(b)
            nuevo = '\n'.join(cab + [l for x in b for l in (x if x[-1].strip() == '' else x + [''])])
            try:
                if firma(nuevo) != base:
                    ok = False; fallas[os.path.basename(f)] = 'árbol distinto'; break
            except Exception as e:
                ok = False; fallas[os.path.basename(f)] = str(e).split('\n')[0][:150]; break
        iguales += ok
    print(f'programas: {probados}; iguales en {veces} órdenes al azar: {iguales}; distintos: {len(fallas)}')
    motivos = {}
    for k, v in fallas.items():
        motivos.setdefault(v.split(':')[-1].strip()[:70], []).append(k)
    for m, fs in sorted(motivos.items(), key=lambda x: -len(x[1]))[:12]:
        print(f'  {len(fs)} · {m} · p. ej. {fs[0]}')
