"""Compara el WebAssembly con el intérprete, función por función.

Para cada programa con «# numeros: flotante», traduce lo que se pueda a WebAssembly
(prototipo/xyn_wasm.py) y llama cada función traducida con argumentos al azar en los dos.
Los argumentos pueden ser números, sí o no, registros y casos (al azar, con infinitos, NaN y -0).
Los resultados tienen que ser iguales bit a bit (NaN con NaN, -0 con -0), campo por campo, y donde el
intérprete se detiene (un contrato roto, una recursión sin fin) el WebAssembly también.

Uso: python3 scripts/comparar_wasm.py [programa.xyn ...]   (sin argumentos: el corpus y las herramientas)
"""
import glob, json, math, os, random, subprocess, sys, tempfile, threading

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ); sys.path.insert(0, os.path.join(RAIZ, 'prototipo'))
import compilador as X
import xyn_wasm

VALORES = [math.inf, -math.inf, math.nan, 0.0, -0.0, 1.0, -1.0, 0.5, -0.5, 2.5, -2.5, 3.0, 7.0, 10.0, 0.1, 0.3, 7.25, 100.0, 1e9, -1e-9, 1234.5678]


FL, BO, TX = ('Flotante',), ('Bool',), ('Texto',)
FALTA = X.FALTA
COMPUESTO = (dict, list, X.Ctor, X.Res)
# textos con espacios de sobra, acentos, una letra que da dos en mayúscula y un signo de dos unidades
TEXTOS = ['', ' ', 'a', 'b', 'ab', 'aba', 'Ñandú', 'piñón', ' dos  palabras ', 'straße', '−3 pz', '10', '9', 'z\uffee', 'z\U0001f600', 'ŉ·ΐ']


def ordena(x):
    return isinstance(x, tuple) and (x[:1] == ('comp',) and len(x) > 7 or any(map(ordena, x)))


def numero(rng, chicos=False, sin_nan=False):
    # con `chicos`, nada que pase de 10,000: una función que llega a `rango` haría listas enormes
    pool = [v for v in VALORES if not (chicos and abs(v) > 1e4 and v == v and abs(v) != math.inf)] if chicos else VALORES
    if sin_nan:
        pool = [v for v in pool if v == v and abs(v) != math.inf]
    return rng.choice(pool) if rng.random() < 0.7 else round(rng.uniform(-50, 50), rng.choice([0, 1, 2, 3]))


def texto(rng, propios):
    # a veces uno escrito en el programa, para que casen sus «segun» y sus comparaciones
    r = rng.random()
    if propios and r < 0.5:
        return rng.choice(propios)
    return rng.choice(TEXTOS) if r < 0.9 else rng.choice(TEXTOS) + rng.choice(TEXTOS)


def generar(t, rng, disp, prof=0, chicos=False):
    """Un valor al azar del tipo t, como lo maneja el intérprete (dict para un registro, Ctor para un caso)."""
    if t == FL:
        return numero(rng, chicos, disp.get('#sin_nan'))
    if t == BO:
        return rng.random() < 0.5
    if t == TX:
        return texto(rng, disp.get('#textos', ()))
    if prof > 12:
        raise RecursionError('un tipo sin fondo')
    if t[0] == 'Lista':
        largo = rng.choice([0, 0, 1, 2, 3, 4, 6]) if prof < 3 else rng.choice([0, 1])
        return [generar(t[1], rng, disp, prof + 1, chicos) for _ in range(largo)]
    if t[0] == 'Resultado':
        ok = rng.random() < 0.6
        return X.Res(ok, generar(t[1 if ok else 2], rng, disp, prof + 1, chicos))
    d = disp[t[0]]
    if 'campos' in d:
        return {n: FALTA if falta and rng.random() < 0.3 else generar(nombre_a_tipo(ft), rng, disp, prof + 1, chicos)
                for n, ft, falta in d['campos']}
    ctores = d['ctores']
    if prof >= 3:
        # cada vez más hondo, se prefieren las formas que no traen otros registros o casos
        menos = min(sum(a not in ('#F', '#B', '#T') for a in args) for _, args in ctores)
        ctores = [(c, args) for c, args in ctores if sum(a not in ('#F', '#B', '#T') for a in args) == menos]
    c, args = rng.choice(ctores)
    return X.Ctor(c, [generar(nombre_a_tipo(a), rng, disp, prof + 1, chicos) for a in args])


def copia(v, rng, cambiar):
    """Una copia nueva de v (otros registros y casos, los mismos números); con `cambiar`, un dato distinto."""
    hojas = []
    def contar(x):
        if isinstance(x, list):
            for y in x:
                contar(y)
        elif isinstance(x, X.Res):
            contar(x.valor)
        elif isinstance(x, dict):
            for y in x.values():
                contar(y)
        elif isinstance(x, X.Ctor):
            for y in x.args:
                contar(y)
        else:
            hojas.append(x)
    contar(v)
    blanco = rng.randrange(len(hojas)) if cambiar and hojas else -1
    cuenta = [0]
    def copiar(x):
        if isinstance(x, list):
            return [copiar(y) for y in x]
        if isinstance(x, X.Res):
            return X.Res(x.ok, copiar(x.valor))
        if isinstance(x, dict):
            return {k: copiar(y) for k, y in x.items()}
        if isinstance(x, X.Ctor):
            return X.Ctor(x.nombre, [copiar(y) for y in x.args])
        i = cuenta[0]; cuenta[0] += 1
        if i != blanco:
            return x
        if isinstance(x, bool):
            return not x
        if isinstance(x, str):
            return x + 'x'
        return rng.choice([y for y in VALORES if not igual(x, codificar(y))])
    return copiar(v)


def argumentos(tipos, rng, disp, chicos=False):
    """Argumentos al azar; si dos son del mismo registro o caso, a veces el segundo es el mismo valor,
    una copia, o una copia con un dato cambiado: así se pone a prueba la igualdad."""
    args = []
    for t in tipos:
        previos = [a for a, ta in zip(args, tipos) if ta == t]
        if t not in (FL, BO) and previos and rng.random() < 0.5:
            v = rng.choice(previos)
            args.append(rng.choice([lambda: v, lambda: copia(v, rng, False), lambda: copia(v, rng, True)])())
        else:
            args.append(generar(t, rng, disp, chicos=chicos))
    return args


def nombre_a_tipo(n):
    if isinstance(n, list):
        return ({'L': 'Lista', 'R': 'Resultado'}[n[0]],) + tuple(map(nombre_a_tipo, n[1:]))
    return {'#F': FL, '#B': BO, '#T': TX}.get(n, (n,))


tipo_a_nombre = xyn_wasm.nombre_de


def codificar(v):
    if v is FALTA:
        return {'$falta': True}
    if isinstance(v, str):
        return {'t': v}
    if isinstance(v, X.Res):
        return {'ok': v.ok, 'v': codificar(v.valor)}
    if isinstance(v, bool):
        return v
    if isinstance(v, dict):
        return {k: codificar(x) for k, x in v.items()}
    if isinstance(v, list):
        return [codificar(x) for x in v]
    if isinstance(v, X.Ctor):
        return {'c': v.nombre, 'a': [codificar(x) for x in v.args]}
    if isinstance(v, float) and math.isnan(v):
        return 'NaN'
    if v == math.inf:
        return 'Infinity'
    if v == -math.inf:
        return '-Infinity'
    if v == 0 and math.copysign(1, v) < 0:
        return '-0'
    return v


def igual(a, o):
    """El valor del intérprete `a` contra el que leyó el WebAssembly, ya codificado `o`: igual bit a bit."""
    if a is FALTA or isinstance(a, str):
        return o == codificar(a)
    if isinstance(a, X.Res):
        return isinstance(o, dict) and o.get('ok') is a.ok and igual(a.valor, o['v'])
    if isinstance(a, bool):
        return o is a
    if isinstance(a, dict):
        return isinstance(o, dict) and set(a) == set(o) and all(igual(a[k], o[k]) for k in a)
    if isinstance(a, list):
        return isinstance(o, list) and len(a) == len(o) and all(map(igual, a, o))
    if isinstance(a, X.Ctor):
        return (isinstance(o, dict) and o.get('c') == a.nombre and len(o['a']) == len(a.args)
                and all(igual(x, y) for x, y in zip(a.args, o['a'])))
    if isinstance(a, (int, float)):
        b = leer(o)
        if isinstance(b, bool) or not isinstance(b, (int, float)):
            return False
        a, b = float(a), float(b)
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        return a == b and math.copysign(1, a) == math.copysign(1, b)
    return False


def leer(v):
    return {'NaN': math.nan, 'Infinity': math.inf, '-Infinity': -math.inf, '-0': -0.0}.get(v, v) if isinstance(v, str) else v


def comparar(ruta, casos=30, semilla=2026):
    # en un hilo con pila grande: una función recursiva de Xyn usa muchos niveles de Python por cada llamada
    antes = sys.getrecursionlimit(), threading.stack_size(512 * 1024 * 1024)
    sys.setrecursionlimit(60000)
    sale = []
    def corre():
        try:
            sale.append(_comparar(ruta, casos, semilla))
        except BaseException as e:
            sale.append(e)
    h = threading.Thread(target=corre)
    h.start(); h.join()
    sys.setrecursionlimit(antes[0]); threading.stack_size(antes[1])
    if isinstance(sale[0], BaseException):
        raise sale[0]
    return sale[0]


def _comparar(ruta, casos, semilla):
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
    wat, hechas, fuera, disp = xyn_wasm.traducir(decl, it, disposicion=True)
    if not hechas:
        return {'traducidas': 0, 'fuera': len(fuera), 'llamadas': 0, 'difieren': [], 'motivos': fuera}
    rng = random.Random(semilla)
    propios = set()
    def textos_de(x):
        if isinstance(x, tuple):
            if len(x) == 2 and x[0] == 'str':
                propios.add(x[1])
            for y in x:
                textos_de(y)
    textos_de(tuple(d for d in decl if d[0] in ('fn', 'const')))
    disp['#textos'] = sorted(propios)
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    llama = {}
    for n, f in fns.items():
        usa = set()
        def junta(x):
            if isinstance(x, tuple):
                if x[:1] == ('llamada',):
                    usa.add(x[1])
                for y in x:
                    junta(y)
        junta(f[5:8])
        llama[n] = usa
    def llega(n, cumple, vistos=None):
        vistos = set() if vistos is None else vistos
        vistos.add(n)
        return cumple(n) or any(llega(m, cumple, vistos) for m in llama[n] if m in fns and m not in vistos)
    def llega_a_rango(n):
        return llega(n, lambda m: 'rango' in llama[m])
    llamadas, esperado = [], []
    for n in hechas:
        tipos = [t for _, t in fns[n][2]]
        disp['#sin_nan'] = llega(n, lambda m: ordena(fns[m][5:8]))
        for _ in range(casos if tipos else 1):
            try:
                args = argumentos(tipos, rng, disp, chicos=llega_a_rango(n))
            except RecursionError:
                break
            # el mismo registro o caso dos veces viaja como la misma dirección, no como dos copias
            cod = [next(({'$mismo': i} for i in range(j) if args[i] is a and isinstance(a, COMPUESTO)), None)
                   or codificar(a) for j, a in enumerate(args)]
            try:
                r = ('v', it.llamar(n, list(args)))
            except RecursionError:
                r = ('hondo', None)
            except X.XynError:
                r = ('para', None)         # un contrato roto, o una lista que no cabe
            except Exception as e:
                r = ('interno', repr(e))   # un error del intérprete mismo: siempre es una diferencia
            llamadas.append([n, cod, [tipo_a_nombre(t) for t in tipos], tipo_a_nombre(fns[n][3])])
            esperado.append((n, args, r))
    with tempfile.NamedTemporaryFile('w', suffix='.wat', delete=False) as f:
        f.write(wat)
    p = subprocess.run(['node', os.path.join(RAIZ, 'wasm', 'correr.js'), f.name],
                       input=json.dumps({'tipos': disp, 'llamadas': llamadas}), capture_output=True, text=True)
    os.unlink(f.name)
    if p.returncode != 0:
        return {'traducidas': len(hechas), 'fuera': len(fuera), 'llamadas': len(llamadas),
                'difieren': [('ensamblar', p.stderr[-400:])], 'motivos': fuera}
    obtenido = json.loads(p.stdout)
    difieren, sin_comparar = [], 0
    for (n, args, r), o in zip(esperado, obtenido):
        if r[0] == 'hondo' and 'v' in o:
            # Python se quedó sin pila y WebAssembly no: no hay con qué comparar
            sin_comparar += 1
            continue
        if r[0] == 'interno':
            ok = False
        elif r[0] != 'v':
            ok = 'para' in o
        else:
            ok = 'v' in o and igual(r[1], o['v'])
        if not ok:
            difieren.append((n, args, r, o))
    return {'traducidas': len(hechas), 'fuera': len(fuera), 'llamadas': len(llamadas) - sin_comparar, 'difieren': difieren, 'hondas': sin_comparar,
            'motivos': fuera}


if __name__ == '__main__':
    rutas = sys.argv[1:] or sorted(glob.glob(os.path.join(RAIZ, 'corpus', '*.xyn')) + glob.glob(os.path.join(RAIZ, 'herramientas', '*.xyn')))
    tot = {'programas': 0, 'traducidas': 0, 'fuera': 0, 'llamadas': 0, 'difieren': 0, 'hondas': 0}
    motivos = {}
    for r in rutas:
        res = comparar(r)
        if res is None:
            continue
        tot['programas'] += 1
        for k in ('traducidas', 'fuera', 'llamadas'):
            tot[k] += res[k]
        tot['difieren'] += len(res['difieren'])
        tot['hondas'] += res.get('hondas', 0)
        for m in res.get('motivos', {}).values():
            clave = m.split('«')[0].strip()
            motivos[clave] = motivos.get(clave, 0) + 1
        for d in res['difieren'][:3]:
            print('DIFIERE', os.path.basename(r), d)
    print(f"programas: {tot['programas']}; funciones traducidas: {tot['traducidas']}; fuera: {tot['fuera']}; "
          f"llamadas comparadas: {tot['llamadas']}; difieren: {tot['difieren']}"
          + (f"; sin comparar porque Python se quedó sin pila: {tot['hondas']}" if tot['hondas'] else ''))
    for m, c in sorted(motivos.items(), key=lambda x: -x[1])[:8]:
        print(f'  fuera por «{m}»: {c}')
