"""Propiedades que no se prueban a sí mismas (fase 3).

Una propiedad compara lo que hace la herramienta con una referencia. Si en una comparación una función de la
herramienta aparece como ingrediente y otra función de la misma comparación la usa por dentro, un error en ese
ingrediente sale igual en los dos valores y la propiedad pasa con el error adentro. Eso solo vale si el
ingrediente tiene su ancla: una igualdad que fija su valor contra algo escrito a mano.
Comparar una función consigo misma a la vista, con otros datos (deshacer, reiniciar, una orden de más), no cuenta,
y el estado del modelo (lo que arma el mundo inicial o un recorrido) es preparación, no referencia.
Las conversiones ya tienen su ancla obligatoria (XU06)."""

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['analizar_referencias']

COMPARA = {'==', '!=', '<', '<=', '>', '>='}
LITERALES = ('num', 'str', 'bool', 'lista', 'ctor', 'bin', 'neg', 'unario', 'var', 'campo', 'falta', 'nombre')


def _recorrer(e, f):
    if isinstance(e, tuple):
        f(e)
        for x in e:
            _recorrer(x, f)
    elif isinstance(e, list):
        for x in e:
            _recorrer(x, f)


def _llamadas(e):
    s = set()
    _recorrer(e, lambda x: s.add(x[1]) if x and x[0] == 'llamada' and isinstance(x[1], str) else None)
    return s


def _nombres(e):
    s = set()
    _recorrer(e, lambda x: s.add(x[1]) if x and x[0] == 'var' and isinstance(x[1], str) else None)
    return s


def _nombres_patron(pat):
    s = set()
    if isinstance(pat, str):
        s.add(pat)
    _recorrer(pat, lambda x: s.add(x[1]) if x and x[0] in ('var', 'nombre') and isinstance(x[1], str) else None)
    return s


def analizar_referencias(decl):
    """Da la lista de avisos (línea, mensaje): propiedades cuya referencia comparte un ingrediente sin ancla."""
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    constantes = {d[1] for d in decl if d[0] == 'const'} | {c for d in decl if d[0] == 'tipo' for c in d[2]}
    an = [d for d in decl if d[0] == 'anfitrion']
    if not an:
        return []
    raices = {v for a in an for k, v in a[1] if isinstance(v, str) and v in fns}
    inicio = [v for a in an for k, v in a[1] if k == 'inicio' and v in fns]
    mundo = fns[inicio[0]][3] if inicio else None
    herr, pila = set(), list(raices)
    while pila:
        f = pila.pop()
        if f in herr:
            continue
        herr.add(f)
        pila += [g for g in _llamadas(fns[f][7]) if g in fns]

    def es_tabla(f):
        # una tabla escrita: un «segun» cuyos casos son valores escritos, sin llamar a nada
        c = fns[f][7]
        while isinstance(c, tuple) and c[:1] == ('bloque',) and len(c[1]) == 1:
            c = c[1][0]
        return isinstance(c, tuple) and c[:1] == ('segun',) and not _llamadas(c)
    # lo que arma datos no es un cálculo que se pueda equivocar igual: el mundo inicial, una tabla sin
    # parámetros (aunque se arme con otra función) o una tabla escrita con un «segun»
    # una lista generada con «rango» (los días del plan) es una cuenta, no una tabla
    datos = {f for f in herr if (not fns[f][2] and 'rango' not in _llamadas(fns[f][7])) or es_tabla(f)}
    # lo que arma o cambia el modelo (actualizar, avanzar, un evento) es lo probado: se mira por dentro, pero
    # nunca es ingrediente de una referencia
    transiciones = {f for f in herr if fns[f][3] in (mundo, ('Lista', mundo))}
    memo_dentro = {}
    def dentro(f):
        if f in memo_dentro:
            return memo_dentro[f]
        s, pila = set(), [g for g in _llamadas(fns[f][7]) if g in herr and g not in datos]
        while pila:
            g = pila.pop()
            if g in s:
                continue
            s.add(g)
            pila += [h for h in _llamadas(fns[g][7]) if h in herr and h not in datos]
        memo_dentro[f] = s
        return s

    def es_estado(e, env, vistos=()):
        # el modelo armado: el mundo inicial, un recorrido o una copia con cambios; es preparación
        if not isinstance(e, tuple) or not e:
            return False
        if e[0] == 'llamada' and e[1] in fns:
            return fns[e[1]][3] in (mundo, ('Lista', mundo))
        if e[0] == 'con':
            # una copia del modelo con cambios es estado, salvo que escriba valores calculados
            campos = e[2] if len(e) > 2 else ()
            return es_estado(e[1], env, vistos) and not [g for g in _llamadas(campos) if g in herr and g not in datos]
        if e[0] == 'var' and e[1] in env and e[1] not in vistos:
            return es_estado(env[e[1]], env, vistos + (e[1],))
        return False

    def entorno(cuerpo, base=None):
        env = dict(base or {})
        def ver(x):
            if not x:
                return
            if x[0] == 'asigna' and isinstance(x[1], str):
                env[x[1]] = x[2]
            elif x[0] == 'comp' and len(x) > 3 and isinstance(x[2], str):
                env.setdefault(x[2], x[3])
            elif x[0] == 'par':
                env.setdefault(x[2], x[3])
                if isinstance(x[4], str) and isinstance(x[5], tuple):
                    env.setdefault(x[4], x[5])
            elif x[0] == 'pcomp':
                for v in _nombres_patron(x[2]):
                    env.setdefault(v, x[3])
            elif x[0] == 'acum' and isinstance(x[4], str):
                env.setdefault(x[4], x[5])
            elif x[0] == 'segun':
                for caso in x[2]:
                    for v in _nombres_patron(caso[0]):
                        env.setdefault(v, x[1])
        _recorrer(cuerpo, ver)
        return env

    def ingredientes(e, env):
        # funciones de la herramienta que una expresión usa, a la vista o desde una función de prueba;
        # las que llegan por el estado del modelo (un recorrido, el mundo después de un evento) son lo probado,
        # no ingredientes de la referencia
        ref, estado, pila, vistos = {}, set(), [('e', e, None, False)], set()
        while pila:
            k, x, via, de_estado = pila.pop()
            clave = (k, id(x) if k == 'e' else x, de_estado)
            if clave in vistos:
                continue
            vistos.add(clave)
            if k == 'e':
                for v in _nombres(x):
                    if v in env:
                        pila.append(('e', env[v], via, de_estado or es_estado(env[v], env)))
                pila += [('f', g, via, de_estado) for g in _llamadas(x) if g in fns]
            elif x in herr:
                if x not in datos:
                    if de_estado or x in transiciones:
                        estado.add(x)
                    else:
                        ref.setdefault(x, via)
            else:
                pila.append(('e', fns[x][7], via or x, de_estado))
        return ref, estado

    escritas = {f for f in fns if f not in herr and es_tabla(f)}
    def en_valor(e):
        # las funciones cuyo valor entra en lo comparado; no cuentan las que dan la lista que se recorre
        out = set()
        def ver(x):
            if isinstance(x, (list, tuple)) and x and not isinstance(x[0], str):
                for y in x:
                    ver(y)
                return
            if not isinstance(x, tuple) or not x:
                return
            if x[0] == 'llamada' and isinstance(x[1], str):
                out.add(x[1])
            if x[0] == 'comp':
                ver(x[1]); return
            if x[0] in ('pcomp', 'par'):
                ver(x[1]); return
            for y in x[1:]:
                ver(y)
        ver(e)
        return out
    def lee_modelo(f):
        return any(t == mundo for _, t in fns[f][2])
    def a_mano(e, env, vistos=()):
        # escrito a mano: números, textos, constantes, cuentas y casos con eso; de llamadas, solo las tablas
        # escritas de las pruebas (con cualquier clave) y las que toman una parte de una lista escrita
        if isinstance(e, (list, tuple)) and e and not isinstance(e[0], str):
            return all(a_mano(x, env, vistos) for x in e)
        if not isinstance(e, tuple) or not e:
            return True
        k = e[0]
        if k == 'llamada':
            if e[1] in escritas:
                return True
            if e[1] in ('primeros', 'ultimos'):
                return a_mano(e[2][0], env, vistos) if e[2] else True
            return False
        if k == 'var':
            if e[1] in constantes:
                return True
            return e[1] in env and e[1] not in vistos and a_mano(env[e[1]], env, vistos + (e[1],))
        if k == 'comp':
            return a_mano(e[1], env, vistos)
        return all(a_mano(x, env, vistos) for x in e[1:] if isinstance(x, (tuple, list)))

    def directas(e, env, vistos=()):
        # las funciones cuyo valor es, tal cual, el valor comparado: f(x), [f(x) para ...], [f(a), f(b)]
        if not isinstance(e, tuple) or not e:
            return set()
        if e[0] == 'llamada' and e[1] in fns:
            if e[1] in herr:
                return {e[1]}
            c = fns[e[1]][7]
            if not [g for g in _llamadas(c) if g in herr]:
                # una función de prueba que solo desarma su argumento (o_proy(estado(m, x))) deja pasar el valor
                s = [directas(a, env, vistos) for a in e[2]]
                s = set().union(*s) if s else set()
                if s:
                    return s
            return directas(c[1][-1] if c[:1] == ('bloque',) and c[1] else c, entorno(c), vistos)
        if e[0] == 'comp':
            return directas(e[1], env, vistos)
        if e[0] == 'lista':
            s = [directas(x, env, vistos) for x in e[1]]
            return set().union(*s) if s and all(s) else set()
        if e[0] == 'var' and e[1] in env and e[1] not in vistos:
            return directas(env[e[1]], env, vistos + (e[1],))
        if e[0] == 'campo':
            return directas(e[1], env, vistos)
        if e[0] == 'bin' and e[1] == '++':
            a, b = directas(e[2], env, vistos), directas(e[3], env, vistos)
            return a | b if a and b else set()
        return set()

    def comparaciones(cuerpo, env, out, bajo_o=False, vistos_fns=()):
        # las comparaciones de una propiedad y de las funciones de prueba que llama
        if isinstance(cuerpo, list):
            for x in cuerpo:
                comparaciones(x, env, out, bajo_o, vistos_fns)
            return
        if not isinstance(cuerpo, tuple) or not cuerpo:
            return
        k = cuerpo[0]
        if not isinstance(k, str):
            for x in cuerpo:
                comparaciones(x, env, out, bajo_o, vistos_fns)
            return
        if k == 'bin' and cuerpo[1] in COMPARA:
            out.append((cuerpo[2], cuerpo[3], cuerpo[1] == '==' and not bajo_o, env))
        if k == 'llamada' and cuerpo[1] == 'casi_igual' and len(cuerpo[2]) == 2:
            out.append((cuerpo[2][0], cuerpo[2][1], not bajo_o, env))
        if k == 'llamada' and cuerpo[1] in fns and cuerpo[1] not in herr and cuerpo[1] not in vistos_fns:
            c = fns[cuerpo[1]][7]
            comparaciones(c, entorno(c), out, bajo_o, vistos_fns + (cuerpo[1],))
        o = bajo_o or (k == 'bin' and cuerpo[1] == 'o') or k in ('no', 'si')
        for x in cuerpo[1:]:
            comparaciones(x, env, out, o, vistos_fns)

    props = [d for d in decl if d[0] == 'propiedad']
    todas = {}
    anclas = set()
    for p in props:
        env = entorno(p[3])
        out = []
        comparaciones(p[3], env, out)
        todas[id(p)] = out
        for a, b, igual, envc in out:
            if not igual:
                continue
            if a_mano(b, envc):
                anclas |= directas(a, envc)
            if a_mano(a, envc):
                anclas |= directas(b, envc)
    avisos = []
    for p in props:
        sin_ancla = {}
        for a, b, _, envc in todas[id(p)]:
            (A, EA), (B, EB) = ingredientes(a, envc), ingredientes(b, envc)
            valor_de = {id(A): en_valor(a), id(B): en_valor(b)}
            for (P, EP), (Q, EQ) in (((A, EA), (B, EB)), ((B, EB), (A, EA))):
                for g, via in P.items():
                    # la misma función a la vista en los dos lados, con otros datos, es lo que se prueba
                    if g in anclas or g in Q:
                        continue
                    # a la vista, una función que lee el modelo es lo que se observa; una cuenta que no lo lee
                    # (seguridad_de(p), tabla_pron(p, d)) o cualquier cosa escondida en una función de prueba
                    # es ingrediente de la referencia
                    if via is None and lee_modelo(g) and g in valor_de[id(P)]:
                        continue
                    # del otro lado, lo calculado o el estado que la usa por dentro; del mismo lado,
                    # solo otro valor calculado a la vista con el que se combina
                    por = sorted({h for h in set(Q) | EQ if g in dentro(h)} | {h for h in P if h != g and g in dentro(h)})
                    if por:
                        sin_ancla.setdefault(g, (por, via))
        for g, (por, via) in sorted(sin_ancla.items()):
            camino = ' y '.join(f'«{f}»' for f in por[:2])
            donde = f' (a través de «{via}»)' if via else ''
            avisos.append((p[-1], f'la propiedad «{p[1]}» compara con «{g}»{donde}, y {camino} también la usa por dentro: '
                                  f'si «{g}» se equivoca, los dos lados se equivocan igual y la propiedad pasa. '
                                  f'Escribe una propiedad que fije el valor de «{g}» con valores escritos a mano, o una referencia que no la use'))
    return avisos
