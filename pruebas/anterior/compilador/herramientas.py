"""Herramientas: el preludio con las figuras y las pruebas escritas aparte."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .lexico import ErrorCompilacion, LOCALES, leer_cabecera, tokenizar
from .sintaxis import P

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['PRELUDIO', 'leer_pruebas', 'unir_pruebas']


# ---------------------------------------------------------------- herramientas
PRELUDIO = '''
tipo Figura =
    | Rect(N, N, N, N, Texto)
    | Circulo(N, N, N, Texto)
    | Letrero(N, N, Texto, N, Texto)
    | Linea(N, N, N, N, N, Texto)
    | Etiqueta(N, N, Texto, N, N, Texto)
    | Caja(N, N, N, N, N, Texto)
    | Zona(N, N, N, N, EVENTO)

'''


def leer_pruebas(fuente, locale='es'):
    """La interfaz de pruebas: «# pruebas: f, g, h» en la cabecera de la herramienta. Los nombres salen como en
    el árbol: «update», en inglés, es «actualizar»."""
    r = leer_cabecera(fuente, 'pruebas')
    if r is None:
        return None
    inv = {v: k for k, v in LOCALES[locale].items()}
    return [inv.get(x.strip(), x.strip()) for x in r[0].split(',') if x.strip()]


def sin_propiedades(fuente):
    """El programa sin sus propiedades: lo que queda para pegarle pruebas de otro."""
    out, dentro = [], False
    for l in fuente.split('\n'):
        if l.startswith(tuple(t['propiedad'] + ' ' for t in LOCALES.values())):
            dentro = True; continue
        if dentro and (l.strip() == '' or l[0] in ' \t'):
            continue
        dentro = False; out.append(l)
    return '\n'.join(out)


def unir_pruebas(herramienta, pruebas, locale='es'):
    """Pega pruebas escritas aparte a una herramienta, sin sus propiedades. Las pruebas solo pueden usar
    lo que la herramienta declara en «# pruebas:», y los tipos que aparecen en esas firmas."""
    expuestas = leer_pruebas(herramienta, locale)
    if expuestas is None:
        raise ErrorCompilacion('la herramienta no declara su interfaz de pruebas: falta una línea «# pruebas: f, g» en su cabecera')
    ph = P(tokenizar(herramienta, locale))
    dh = ph.programa()
    # las pruebas conocen las unidades que declara la herramienta
    pp = P(tokenizar(pruebas, locale))
    pp.unidades = set(getattr(ph, 'unidades', set()))
    dp = pp.programa()
    fns = {d[1]: d for d in dh if d[0] == 'fn'}
    consts = {d[1] for d in dh if d[0] == 'const'}
    tipos = {d[1]: d for d in dh if d[0] in ('registro', 'tipo')}
    ctor_de = {c: d[1] for d in dh if d[0] == 'tipo' for c in d[2]}
    for x in expuestas:
        if x not in fns:
            raise ErrorCompilacion(f'«# pruebas:» nombra «{x}», que no es una función de la herramienta')
    # tipos visibles: los de las firmas expuestas, y los de sus campos o datos
    visibles, pendientes = set(), []
    def nombres_tipo(t):
        if isinstance(t, tuple):
            for y in t:
                yield from nombres_tipo(y)
        elif isinstance(t, str) and t in tipos:
            yield t
    for x in expuestas:
        pendientes += list(nombres_tipo((fns[x][2], fns[x][3])))
    while pendientes:
        t = pendientes.pop()
        if t in visibles:
            continue
        visibles.add(t)
        d = tipos[t]
        pendientes += list(nombres_tipo(d[2] if d[0] == 'registro' else d[4:]))
    propias = {d[1] for d in dp if d[0] in ('fn', 'registro', 'tipo', 'const')}
    def revisar(e, linea):
        if not isinstance(e, tuple):
            if isinstance(e, str) and e not in propias:
                if e in tipos and e not in visibles:
                    raise ErrorCompilacion(f'línea {linea} de las pruebas: el tipo «{e}» no está en la interfaz de pruebas de la herramienta')
                if e in ctor_de and ctor_de[e] not in visibles:
                    raise ErrorCompilacion(f'línea {linea} de las pruebas: «{e}» es un caso de {ctor_de[e]}, que no está en la interfaz de pruebas')
            return
        if len(e) >= 2 and e[0] in ('llamada', 'var') and isinstance(e[1], str) and e[1] not in propias:
            if (e[1] in fns and e[1] not in expuestas) or e[1] in consts:
                raise ErrorCompilacion(f'línea {linea} de las pruebas: «{e[1]}» no está en la interfaz de pruebas de la herramienta (# pruebas: {", ".join(expuestas)})')
        for y in e:
            revisar(y, e[-1] if isinstance(e[-1], int) else linea)
    for d in dp:
        revisar(d, d[-1] if isinstance(d[-1], int) else 0)
    return sin_propiedades(herramienta) + '\n\n# ===== pruebas escritas aparte =====\n' + pruebas
