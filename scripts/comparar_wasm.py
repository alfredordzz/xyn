"""Compara el WebAssembly con el intérprete, función por función.

Para cada programa con «# numeros: flotante», traduce lo que se pueda a WebAssembly
(prototipo/xyn_wasm.py) y llama cada función traducida con argumentos al azar en los dos.
Los resultados tienen que ser iguales bit a bit (NaN con NaN, -0 con -0), y donde el
intérprete se detiene (un contrato roto, una recursión sin fin) el WebAssembly también.

Uso: python3 scripts/comparar_wasm.py [programa.xyn ...]   (sin argumentos: el corpus y las herramientas)
"""
import glob, json, math, os, random, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ); sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import compilador as X
import xyn_wasm

VALORES = [math.inf, -math.inf, math.nan, 0.0, -0.0, 1.0, -1.0, 0.5, -0.5, 2.5, -2.5, 3.0, 7.0, 10.0, 0.1, 0.3, 7.25, 100.0, 1e9, -1e-9, 1234.5678]


def codificar(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, float) and math.isnan(v):
        return 'NaN'
    if v == math.inf:
        return 'Infinity'
    if v == -math.inf:
        return '-Infinity'
    if v == 0 and math.copysign(1, v) < 0:
        return '-0'
    return v


def igual(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return bool(a) == bool(b)
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        return a == b and math.copysign(1, a) == math.copysign(1, b)
    return a == b


def leer(v):
    return {'NaN': math.nan, 'Infinity': math.inf, '-Infinity': -math.inf, '-0': -0.0}.get(v, v) if isinstance(v, str) else v


def comparar(ruta, casos=30, semilla=2026):
    fuente = open(ruta).read()
    if not X.leer_numeros(fuente) == 'flotante':
        return None
    try:
        decl = X.compilar(fuente, 'de' if ruta.endswith('_de.xyn') else 'es')[0]
    except Exception:
        return None
    try:
        it = X.Interprete(decl, [])
    except Exception:
        return None
    wat, hechas, fuera = xyn_wasm.traducir(decl, it)
    if not hechas:
        return {'traducidas': 0, 'fuera': len(fuera), 'llamadas': 0, 'difieren': []}
    rng = random.Random(semilla)
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    llamadas, esperado = [], []
    for n in hechas:
        tipos = [t for _, t in fns[n][2]]
        for _ in range(casos if tipos else 1):
            args = [rng.random() < 0.5 if t == ('Bool',) else (rng.choice(VALORES) if rng.random() < 0.7 else round(rng.uniform(-50, 50), rng.choice([0, 1, 2, 3])))
                    for t in tipos]
            try:
                r = it.llamar(n, list(args))
                r = ('v', float(r) if not isinstance(r, bool) else r)
            except (Exception, RecursionError):
                r = ('para', None)
            llamadas.append([n, [codificar(a) for a in args], [isinstance(a, bool) for a in args]])
            esperado.append((n, args, r, fns[n][3] == ('Bool',)))
    with tempfile.NamedTemporaryFile('w', suffix='.wat', delete=False) as f:
        f.write(wat)
    p = subprocess.run(['node', os.path.join(RAIZ, 'wasm', 'correr.js'), f.name], input=json.dumps(llamadas),
                       capture_output=True, text=True)
    os.unlink(f.name)
    if p.returncode != 0:
        return {'traducidas': len(hechas), 'fuera': len(fuera), 'llamadas': len(llamadas), 'difieren': [('ensamblar', p.stderr[-400:])]}
    obtenido = json.loads(p.stdout)
    difieren = []
    for (n, args, r, es_bool), o in zip(esperado, obtenido):
        if r[0] == 'para':
            ok = 'para' in o
        else:
            ok = 'v' in o and igual(r[1], bool(o['v']) if es_bool else float(leer(o['v'])))
        if not ok:
            difieren.append((n, args, r, o))
    return {'traducidas': len(hechas), 'fuera': len(fuera), 'llamadas': len(llamadas), 'difieren': difieren,
            'motivos': fuera}


if __name__ == '__main__':
    rutas = sys.argv[1:] or sorted(glob.glob(os.path.join(RAIZ, 'corpus', '*.xyn')) + glob.glob(os.path.join(RAIZ, 'herramientas', '*.xyn')))
    tot = {'programas': 0, 'traducidas': 0, 'fuera': 0, 'llamadas': 0, 'difieren': 0}
    motivos = {}
    for r in rutas:
        res = comparar(r)
        if res is None:
            continue
        tot['programas'] += 1
        for k in ('traducidas', 'fuera', 'llamadas'):
            tot[k] += res[k]
        tot['difieren'] += len(res['difieren'])
        for m in res.get('motivos', {}).values():
            clave = m.split('«')[0].strip()
            motivos[clave] = motivos.get(clave, 0) + 1
        for d in res['difieren'][:3]:
            print('DIFIERE', os.path.basename(r), d)
    print(f"programas: {tot['programas']}; funciones traducidas: {tot['traducidas']}; fuera: {tot['fuera']}; "
          f"llamadas comparadas: {tot['llamadas']}; difieren: {tot['difieren']}")
    for m, c in sorted(motivos.items(), key=lambda x: -x[1])[:8]:
        print(f'  fuera por «{m}»: {c}')
