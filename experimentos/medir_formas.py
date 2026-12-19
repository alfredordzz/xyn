"""Compara varios programas de Xyn que implementan la misma especificación (piloto de punto de reorden).

Uso: python3 experimentos/medir_formas.py carpeta1/modulo.xyn carpeta2/modulo.xyn ...
Para cada función pedida por la especificación cuenta cuántas formas distintas hay: dos funciones tienen
la misma forma si sus árboles son iguales después de quitar los números de línea, renombrar sus nombres
locales en orden de aparición y llamar AUX a cualquier función auxiliar propia. Además compara cada
programa contra la referencia en Python con los datos de la especificación y con 300 juegos al azar."""
import os, sys, random
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'prototipo')); sys.path.insert(0, os.path.join(AQUI, 'piloto'))
import xyn, referencia as R

PEDIDAS = ['posicion', 'reorden', 'cobertura', 'estado_de', 'cantidad_a_pedir', 'revision', 'resumen']
COMPRENSIONES = ('comp', 'par', 'acum', 'pcomp')


def nodos(e):
    if isinstance(e, tuple):
        yield e
        for x in e:
            yield from nodos(x)


def forma(fn, propias, solo_cuerpo=False):
    _, nombre, params, ret, *resto = fn
    arbol = resto[-1] if solo_cuerpo else (params, ret) + tuple(resto)
    locales = [p[0] for p in params]
    for n in nodos(arbol):
        if n and n[0] in ('asigna', 'var') and isinstance(n[1], str) and n[1] not in locales:
            locales.append(n[1])
    canon = {x: f'v{i}' for i, x in enumerate(locales)}
    def norm(e):
        if isinstance(e, tuple):
            if e and e[0] == 'llamada' and e[1] in propias and e[1] not in PEDIDAS:
                e = ('llamada', 'AUX') + e[2:]
            return tuple(norm(x) for x in e if not isinstance(x, int) or isinstance(x, bool))
        if isinstance(e, str):
            return canon.get(e, e)
        return e
    return repr(norm(arbol))


def nucleo(fn, propias):
    """Solo el cuerpo: sin contratos, con los nombres intermedios sustituidos por su expresión."""
    cuerpo = fn[7]
    def sustituir(e, env):
        if isinstance(e, tuple):
            if e and e[0] == 'var' and e[1] in env:
                return env[e[1]]
            if e and e[0] == 'bloque':
                env2 = dict(env); otras = []
                for st in e[1]:
                    if st and st[0] == 'asigna' and isinstance(st[1], str):
                        env2[st[1]] = sustituir(st[2], env2)
                    else:
                        otras.append(sustituir(st, env2))
                return otras[0] if len(otras) == 1 else ('bloque', tuple(otras))
            return tuple(sustituir(x, env) for x in e)
        return e
    return forma(fn[:7] + (sustituir(cuerpo, {}),), propias, solo_cuerpo=True)


def material(d):
    return {k: d[k] for k in R.CAMPOS}


def comparar(it, ms):
    dif = 0
    for m in ms:
        x = material(m)
        if abs(it.llamar('posicion', [x]) - R.posicion(m)) > 1e-6: dif += 1
        if abs(it.llamar('reorden', [x]) - R.reorden(m)) > 1e-6: dif += 1
        if abs(it.llamar('cobertura', [x]) - R.cobertura(m)) > 1e-6: dif += 1
        if it.llamar('estado_de', [x]) != R.estado(m): dif += 1
        if abs(it.llamar('cantidad_a_pedir', [x]) - R.cantidad(m)) > 1e-6: dif += 1
    filas = it.llamar('revision', [[material(m) for m in ms]])
    ref = R.revision(ms)
    if [f['clave'] for f in filas] != [f['clave'] for f in ref]: dif += 1
    rs, rr = it.llamar('resumen', [[material(m) for m in ms]]), R.resumen(ms)
    if any(abs(rs[k] - rr[k]) > 1e-6 for k in rr): dif += 1
    return dif


def al_azar(rng):
    ms = []
    for k in range(rng.randint(1, 8)):
        ms.append(dict(clave=f'X-{rng.randint(1, 99):02d}', descripcion='x', inventario=float(rng.choice([0, 5, 40, 120, 900])),
                       transito=float(rng.choice([0, 0, 30, 200])), demanda=float(rng.choice([0, 1, 3, 8, 40])),
                       entrega=float(rng.randint(1, 20)), seguridad=float(rng.randint(0, 10)), lote=float(rng.choice([1, 4, 10, 50])),
                       precio=float(rng.choice([0.6, 12.5, 92, 310]))))
    return ms


if __name__ == '__main__':
    rutas = sys.argv[1:]
    formas = {f: {} for f in PEDIDAS}
    nucleos = {f: {} for f in PEDIDAS}
    for r in rutas:
        nombre = os.path.basename(r)[:-4] if os.path.basename(r) != 'modulo.xyn' else os.path.basename(os.path.dirname(os.path.dirname(r)))
        fuente = open(r).read()
        d, _, _ = xyn.compilar(fuente)
        propias = {x[1] for x in d if x[0] == 'fn'}
        modulo = xyn.P(xyn.tokenizar(fuente, 'es')).programa()
        fns = {x[1]: x for x in modulo if x[0] == 'fn'}
        for f in PEDIDAS:
            formas[f].setdefault(forma(fns[f], propias), []).append(nombre)
            nucleos[f].setdefault(nucleo(fns[f], propias), []).append(nombre)
        kinds = {n[0] for x in modulo if x[0] == 'fn' for n in nodos(x) if n and isinstance(n[0], str)}
        it = xyn.Interprete(d, [])
        rng = random.Random(11)
        dif = comparar(it, R.leer()) + sum(comparar(it, al_azar(rng)) > 0 for _ in range(300))
        lineas = len([l for l in fuente.split('\n') if l.strip() and not l.strip().startswith('#')])
        print(f'{nombre}: {lineas} líneas, {len(fns)} funciones, {sum(1 for x in modulo if x[0] == "propiedad")} propiedades, '
              f'diferencias con la referencia: {dif} · usa segun: {"segun" in kinds} · recorridos: {bool(kinds & set(COMPRENSIONES))} · si: {"si" in kinds}')
    print()
    for titulo, tabla in (('Formas completas (con contratos y nombres intermedios)', formas), ('Formas del núcleo (solo el cálculo)', nucleos)):
        print(titulo)
        for f in PEDIDAS:
            grupos = sorted(tabla[f].values(), key=len, reverse=True)
            print(f'  {f}: {len(grupos)} · ' + ' | '.join(','.join(g) for g in grupos))
