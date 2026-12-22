"""Etapa 4, unidades de medida y fechas."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext
from fractions import Fraction

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .lexico import Linea, Pos

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['MARCAS', 'MARCAS_COMO', 'analizar_enteras', 'analizar_unidades', 'enteras_de', 'u_norm', 'u_texto', 'NOMBRES_LARGOS']


# ---------------------------------------------------------------- unidades
def u_norm(arriba, abajo=()):
    exp = {}
    for x in arriba:
        exp[x] = exp.get(x, 0) + 1
    for x in abajo:
        exp[x] = exp.get(x, 0) - 1
    return tuple(sorted((k, v) for k, v in exp.items() if v))

def u_mul(a, b, signo=1):
    exp = dict(a)
    for k, v in b:
        exp[k] = exp.get(k, 0) + signo * v
    return tuple(sorted((k, v) for k, v in exp.items() if v))

FECHA = (('fecha', 1),)
# cómo se escriben en un texto las unidades de siempre: «690 horas» junto a un número en minutos no compila
# (en los tres idiomas: en el árbol la unidad «days» de un programa en inglés es «dias»)
NOMBRES_LARGOS = {'h': ('hora', 'horas', 'hr', 'hrs', 'hour', 'hours', 'stunde', 'stunden'),
                  'min': ('minuto', 'minutos', 'minute', 'minutes', 'minuten'),
                  's': ('segundo', 'segundos', 'seg', 'second', 'seconds', 'sekunde', 'sekunden'),
                  'pz': ('pieza', 'piezas'), 'pcs': ('piece', 'pieces'), 'dias': ('dia', 'dias', 'day', 'days', 'tag', 'tage'),
                  'kg': ('kilo', 'kilos', 'kilogramo', 'kilogramos', 'kilogram', 'kilograms', 'kilogramm'),
                  'ud': ('unidad', 'unidades')}
DIAS = (('dias', 1),)

def en_u(u):
    """«en pz», o «sin unidad» para un número puro: para que los mensajes se lean bien."""
    return 'sin unidad' if u == () else 'en ' + u_texto(u)

def u_texto(u):
    if u is None or u == 'LIT':
        return 'sin unidad conocida'
    if u == ():
        return 'sin unidad'
    arriba = '·'.join(k if v == 1 else f'{k}^{v}' for k, v in u if v > 0) or '1'
    abajo = '·'.join(k if v == -1 else f'{k}^{-v}' for k, v in u if v < 0)
    return arriba + ('/' + abajo if abajo else '')

# efectos que no tocan el exterior pero se declaran: quién dice que contó y quién regresa el día
MARCAS_COMO = {'medido': 'cuenta', 'regreso': 'regresa'}
MARCAS = set(MARCAS_COMO.values()) | {'recalcula'}   # recalcular una estimación que vence: renovar un dato supuesto

def recorrer(x):
    # todos los nodos de un árbol, para buscar dónde se usa algo
    if isinstance(x, tuple):
        yield x
        for y in x:
            yield from recorrer(y)
    elif isinstance(x, list):
        for y in x:
            yield from recorrer(y)

def donde(e, n=None):
    """El renglón de una expresión con las columnas que ocupa: desde lo primero hasta lo último que se escribió
    en ese renglón. Sirve para marcar en el error la expresión, no solo el primer nombre."""
    marcas = []
    def junta(x):
        if isinstance(x, Linea) and x.desde is not None:
            marcas.append((int(x), x.desde, x.hasta))
        elif isinstance(x, Pos):
            marcas.append((x.linea, x.desde, x.hasta))
        elif isinstance(x, (tuple, list)):
            for y in x:
                junta(y)
    junta(e)
    if n is None:
        n = next((m[0] for m in marcas), e[-1] if isinstance(e, tuple) and e and isinstance(e[-1], int) else 0)
    en = [m for m in marcas if m[0] == int(n)]
    if not en:
        return n
    return Linea(int(n), min(m[1] for m in en), max(m[2] for m in en))

def analizar_unidades(decl, reg_de, solo_pruebas=frozenset(), resueltas=None):
    """Revisa que no se sumen, comparen ni guarden números de unidades distintas (piezas con días, por ejemplo).
    Un número sin unidad declarada no se revisa: las unidades se pueden ir poniendo de a poco."""
    # la unidad del tiempo: «dias», o la de las vigencias («vale 2 h desde contado»); fecha menos fecha da esa unidad
    tiempo = next((d[1] for d in decl if d[0] == 'tiempo'), None)
    DIAS = ((tiempo, 1),) if tiempo else (('dias', 1),)
    errores = []
    literales = []   # «entrega: 1» sin unidad: se reportan al final, después de los errores de fondo
    PROPIEDAD = '<propiedad>'
    actual = [None]  # la función que se revisa: el código solo de pruebas no tiene que escribir unidades en sus datos
    resueltas = {} if resueltas is None else resueltas
    ucampos = {(d[1], cn): u for d in decl if d[0] == 'unidad_campos' for cn, u in d[2]}
    uctor = {(c, i): u for d in decl if d[0] == 'unidad_ctor' for c, i, u in d[2]}
    ufn = {d[1]: (dict(d[2]), d[3]) for d in decl if d[0] == 'unidad_fn'}
    uconst = {d[1]: d[2] for d in decl if d[0] == 'unidad_const'}
    if not (ucampos or uctor or ufn or uconst or any(d[0] == 'conversion' for d in decl)):
        return []
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    convs = {}
    for d in decl:
        if d[0] == 'conversion':
            _, nueva, f, base_u, _ = d
            for (o, dd), g in list(convs.items()):
                if o == base_u and dd != nueva:
                    convs[(nueva, dd)] = f * g; convs[(dd, nueva)] = 1 / (f * g)
            convs[(nueva, base_u)] = f; convs[(base_u, nueva)] = 1 / f
    unidades_decl = {u for d in decl if d[0] == 'unidades' for u in d[1]}
    consts_expr = {d[1]: d[3] for d in decl if d[0] == 'const'}
    # una conversión fija entre dos unidades que el programa ya relaciona con un dato por material
    # (piezas por tarima, piezas por motor) es un dato del material disfrazado de unidad
    for d in decl:
        if d[0] == 'conversion':
            _, nueva, f, base_u, n_c = d
            # también por una cadena: «juego = 1 pz» y «motores = 1 juego» relacionan motores con piezas
            otras = {base_u} | {o for (o, dd) in convs if dd == nueva} | {dd for (o, dd) in convs if o == nueva}
            par = {tuple(sorted(((x, 1), (y, -1)))) for x in otras | {nueva} for y in otras | {nueva} if x != y}
            dato = next((cn for (r, cn), u in ucampos.items() if u in par), None)
            if dato:
                usos = sorted({x[3] for x in recorrer(decl) if x[:1] == ('convierte',) and nueva in (x[2], x[4] if len(x) > 4 else None)})
                errores.append((n_c, f'«unidad {nueva} = {f:g} {base_u}» fija cuántas {base_u} van en cada {nueva}, y el campo «{dato}» '
                                     f'dice que eso cambia con cada material: usa el dato, no una conversión'
                                     + (f'; la conversión se usa en {"la línea" if len(usos) == 1 else "las líneas"} {", ".join(map(str, usos))}' if usos else '')))
    ctores_figura = {c for d in decl if d[0] == 'tipo' and d[1] == 'Figura' for c in d[2]}
    vig = {}
    for d in decl:
        if d[0] == 'vigencia':
            for cn, _, fecha, _ in d[2]:
                vig[(d[1], cn)] = fecha
    vistos_err = set()
    def err(n, msg):
        if (n, msg) not in vistos_err:
            vistos_err.add((n, msg)); errores.append((n, msg))
    def conocida(u):
        return isinstance(u, tuple)
    def juntar(a, b, n, que):
        if conocida(a) and conocida(b) and a != b:
            if a == () or b == ():
                otra = u_texto(b if a == () else a)
                err(n, f'{que} un número sin unidad con {otra}: ponle unidad al número (por ejemplo, «7 {otra}»), '
                       f'o, si es una posición o una proporción, divide lo que está en {otra} entre una cantidad de la misma unidad')
            else:
                err(n, f'{que} {u_texto(a)} con {u_texto(b)}: las unidades no coinciden')
            return a
        if conocida(a):
            return a
        if conocida(b):
            return b
        return 'LIT' if a == 'LIT' and b == 'LIT' else None
    def dim(u):
        return () if u == 'LIT' else u
    def mul(a, b, signo):
        if a == 'LIT' and b == 'LIT':
            return 'LIT'      # una cuenta de números escritos sigue siendo un número escrito: 7 * 5
        a, b = dim(a), dim(b)
        if a is None or b is None:
            return None
        return u_mul(a, b, signo)
    def linea(e):
        return e[-1] if isinstance(e[-1], int) else 0
    def ligar_pat(env, pat, u):
        if not isinstance(pat, tuple) or not pat:
            return
        if pat[0] == 'nombre':
            if pat[1] != '_':
                env[pat[1]] = u
        elif pat[0] == 'ctor':
            for i, sp in enumerate(pat[2]):
                ligar_pat(env, sp, uctor.get((pat[1], i)))
        elif pat[0] == 'plista':
            for sp in pat[1]:
                ligar_pat(env, sp, u)
            if len(pat) > 2 and isinstance(pat[2], str) and pat[2] != '_':
                env[pat[2]] = u
        elif pat[0] == 'alt':
            for q in pat[1]:
                ligar_pat(env, q, u)
    resumen = {}
    memo_u, pila_u = {}, []
    NUMERICOS = (('Flotante',), ('Decimal',), ('Entero',))
    def u_param(nombre, pn, t):
        # en una función que declara alguna unidad, un parámetro numérico sin unidad es un número puro:
        # no recibe fechas ni piezas sin decirlo
        du = ufn.get(nombre, ({}, None))
        if pn in du[0]:
            return du[0][pn]
        if (du[0] or du[1] is not None) and unidades_decl and t in NUMERICOS and nombre not in solo_pruebas:
            return ()
        return None
    def valor_lit(x):
        # el valor de una cuenta hecha solo con números escritos (y constantes que lo son), o None
        if not isinstance(x, tuple) or not x:
            return None
        if x[0] == 'num':
            return float(x[1])
        if x[0] == 'neg':
            v = valor_lit(x[1]); return None if v is None else -v
        if x[0] == 'como':
            return valor_lit(x[1])
        if x[0] == 'var' and x[1] in consts_expr:
            return valor_lit(consts_expr[x[1]])
        if x[0] == 'bin' and x[1] in ('+', '-', '*', '/'):
            a, b = valor_lit(x[2]), valor_lit(x[3])
            if a is None or b is None or (x[1] == '/' and b == 0):
                return None
            return {'+': a + b, '-': a - b, '*': a * b, '/': a / b if b else 0}[x[1]]
        return None
    def texto_lit(x, dentro=False):
        # la cuenta tal como se escribió: «0 + 1», no su valor
        if isinstance(x, tuple) and x[:1] == ('num',):
            return x[1] + (' ' + u_texto(x[2]) if len(x) > 2 and x[2] else '')
        if isinstance(x, tuple) and x[:1] == ('neg',):
            return '-' + texto_lit(x[1], True)
        if isinstance(x, tuple) and x[:1] == ('como',):
            return texto_lit(x[1], dentro) + ' como ' + x[2]
        if isinstance(x, tuple) and x[:1] == ('var',):
            return x[1]
        if isinstance(x, tuple) and x[:1] == ('bin',) and x[1] in ('+', '-', '*', '/'):
            t = f'{texto_lit(x[2], True)} {x[1]} {texto_lit(x[3], True)}'
            return f'({t})' if dentro else t
        return 'un número escrito'
    def con_unidad(x, esperado):
        # cómo se escribe con su unidad: el valor de la cuenta, con la unidad que se espera
        v = valor_lit(x)
        return f'{v:g} {u_texto(esperado)}' if v is not None else f'... {u_texto(esperado)}'
    def sin_unidad_escrito(x, u, esperado):
        # una cuenta hecha solo con números escritos, sin unidad, donde va una cantidad con unidad
        # (no el cero, no una fecha, no en propiedades ni en código de pruebas): «0 + 1» también cuenta
        return (conocida(esperado) and esperado not in ((), FECHA) and u == 'LIT' and valor_lit(x) != 0
                and actual[0] not in solo_pruebas and actual[0] != PROPIEDAD)
    def uno_con_unidad(x, u):
        # un uno con unidad, escrito o en una cuenta de números escritos: «1 pz/motores», «2 pz/motores / 2».
        # Una constante con nombre de una sola unidad, como UN_DIA, sí se vale: cuenta días o los quita, a la vista
        if not (isinstance(u, tuple) and u != () and valor_lit(x) == 1 and actual[0] not in solo_pruebas and actual[0] != PROPIEDAD):
            return False
        return not (isinstance(x, tuple) and x[:1] == ('var',) and len(u) == 1 and u[0][1] == 1)
    def sugerir(u, esperado):
        # si hay una conversión declarada entre las dos unidades, el mensaje la dice
        if (isinstance(u, tuple) and isinstance(esperado, tuple) and len(u) == 1 == len(esperado)
                and u[0][1] == 1 == esperado[0][1] and (u[0][0], esperado[0][0]) in convs):
            return f': escribe «... como {esperado[0][0]}»'
        # «da h·rin/s y promete rin»: sobra un h y falta un s; si h se convierte a s, ahí está el arreglo
        if isinstance(u, tuple) and isinstance(esperado, tuple) and u != () and esperado != ():
            resto = u_mul(u, esperado, -1)
            if len(resto) == 2 and sorted(v for _, v in resto) == [-1, 1]:
                sobra = next(k for k, v in resto if v == 1); falta = next(k for k, v in resto if v == -1)
                if (sobra, falta) in convs:
                    return (f': hay un número en {sobra} donde va uno en {falta}; conviértelo con «como {falta}» '
                            f'(un factor escrito a mano, como {convs[(sobra, falta)]:g}, no cambia la unidad)')
        return ''
    def uni(e, env):
        if not isinstance(e, tuple) or not e:
            return None
        k = e[0]
        if not isinstance(k, str):
            for x in e:
                uni(x, env)
            return None
        if k == 'num':
            return e[2] if len(e) > 2 else 'LIT'
        if k == 'convierte':
            u = uni(e[1], env); destino = e[2]; desde = e[4] if len(e) > 4 else None
            if u == FECHA:
                err(donde(e, e[3]), f'«como {destino}» sobre una fecha: una fecha es un día del calendario y no se convierte; '
                          f'convierte los días entre dos fechas')
                return ((destino, 1),)
            if conocida(u) and len(u) == 1 and u[0][1] == 1 and (u[0][0], destino) in convs:
                if desde and u[0][0] != desde:
                    err(donde(e, e[3]), f'«como {destino} desde {desde}» recibe un número en {u[0][0]}: quita el «desde», porque el número ya dice su unidad')
                resueltas[id(e)] = (convs[(u[0][0], destino)], u[0][0])
                return ((destino, 1),)
            if not conocida(u) or u == ():
                if desde:
                    # un número sin unidad: se lee en la unidad que dice «desde» (o la única que llega aquí) y queda en destino
                    resueltas[id(e)] = (convs[(desde, destino)], desde)
                    return ((destino, 1),)
                err(donde(e, e[3]), f'«como {destino}» no sabe de qué unidad convierte: el número no tiene unidad conocida; escribe «como {destino} desde ...»')
                return ((destino, 1),)
            if u == ((destino, 1),):
                err(donde(e, e[3]), f'«como {destino}» sobre un número que ya está en {destino}: quita el «como»')
            else:
                llegan = sorted(o for (o, d) in convs if d == destino)
                err(donde(e, e[3]), f'«como {destino}» recibe un número en {u_texto(u)}, y a {destino} solo se convierte desde {", ".join(llegan)}')
            return ((destino, 1),)
        if k in ('str', 'bool'):
            return None
        if k == 'var':
            return env.get(e[1])
        if k == 'campo':
            uni(e[1], env)
            return ucampos.get((reg_de.get(id(e)), e[2]))
        if k == 'neg':
            return uni(e[1], env)
        if k == 'como':
            return uni(e[1], env)
        if k == 'bin' and e[1] == '++':
            # «texto(x) ++ " pz"»: la unidad escrita junto a un número tiene que ser la suya
            izq, der = e[2], e[3]
            while isinstance(izq, tuple) and izq[:2] == ('bin', '++'):
                izq = izq[3]
            while isinstance(der, tuple) and der[:2] == ('bin', '++'):
                der = der[2]
            if (isinstance(izq, tuple) and izq[:2] == ('llamada', 'texto') and len(izq[2]) == 1
                    and isinstance(der, tuple) and der[:1] == ('str',)):
                palabras = der[1].split()
                escrita = palabras[0] if palabras and der[1][:1] == ' ' else None
                if escrita is not None:
                    llana = escrita.lower().translate(str.maketrans('áéíóú', 'aeiou')).strip('.,;:')
                    escrita = next((u for u in unidades_decl if llana in (u, u + 's', u + 'es') or u in (llana + 's', llana + 'es')
                                    or llana in NOMBRES_LARGOS.get(u, ())), escrita)
                if escrita in unidades_decl:
                    u = uni(izq[2][0], env)
                    if conocida(u) and u != () and u != ((escrita, 1),):
                        err(donde(e, e[4]), f'el texto pone «{escrita}» junto a un número {en_u(u)}: escribe la unidad que es')
            return juntar(uni(e[2], env), uni(e[3], env), e[4], 'une una lista de')
        if k == 'bin':
            op, a, b = e[1], uni(e[2], env), uni(e[3], env)
            if op in ('+', '-') and (a == FECHA or b == FECHA):
                # una fecha más días es una fecha; fecha menos fecha son días; dos fechas no se suman
                durac = lambda x: x in (DIAS, 'LIT', None)
                if op == '+' and a == FECHA and b == FECHA:
                    err(donde(e, e[4]), f'suma dos fechas: a una fecha se le suman {u_texto(DIAS)}, no otra fecha')
                    return FECHA
                if op == '-' and a == FECHA and b == FECHA:
                    return DIAS
                if (a == FECHA and durac(b)) or (op == '+' and b == FECHA and durac(a)):
                    return FECHA
                if op == '-' and b == FECHA:
                    if a == () or not conocida(a):
                        err(donde(e, e[4]), f'resta una fecha a un número sin unidad: si ese número es un momento, como la hora del modelo o la de un conteo, márcalo «Flotante fecha»; '
                                            f'si es una cantidad de tiempo, márcala «Flotante {u_texto(DIAS)}»')
                    else:
                        err(donde(e, e[4]), f'resta una fecha a {u_texto(a)}: se restan fechas entre sí, o {u_texto(DIAS)} a una fecha')
                    return None
                otro = b if a == FECHA else a
                err(donde(e, e[4]), f'{"suma" if op == "+" else "resta"} una fecha con {u_texto(otro)}: a una fecha solo se le suman o restan {u_texto(DIAS)}')
                return FECHA
            if op in ('+', '-'):
                return juntar(a, b, e[4], 'suma' if op == '+' else 'resta')
            if op in ('<', '>', '<=', '>=', '==', '!='):
                juntar(a, b, e[4], 'compara')
                return None
            if op in ('*', '/') and (a == FECHA or b == FECHA):
                err(donde(e, e[4]), f'{"multiplica" if op == "*" else "divide"} una fecha: una fecha no se escala; usa los días entre dos fechas')
                return None
            for x, ux in ((e[2], a), (e[3], b)) if op in ('*', '/') else ():
                if uno_con_unidad(x, ux):
                    # «* 1 pz/motores»: no cambia el número, solo le pega una unidad; esconde lo que hacía falta
                    err(donde(x, e[4]), f'«{op} {texto_lit(x) if x[:1] == ("num",) else "(" + u_texto(ux) + " que vale 1)"}» no cambia el número, solo le cambia la unidad: '
                              f'si es una conversión, usa «como»; si depende del material, multiplica por el dato que lo dice '
                              f'(por ejemplo, las piezas por motor de cada parte)')
            if op == '*':
                return mul(a, b, 1)
            if op == '/':
                return mul(a, b, -1)
            return None
        if k == 'si':
            uni(e[1], env)
            return juntar(uni(e[2], env), uni(e[3], env), e[4], 'una rama da')
        if k == 'vigencia_segun':
            _, obj, campo, hoy, (nv, cv), (nd, cd), n = e
            uni(obj, env)
            reg = reg_de.get(id(obj)) if isinstance(obj, tuple) and obj[:1] == ('campo',) else None
            uc = None
            for (r, c), u in ucampos.items():
                if c == campo and (reg is None or r == reg):
                    uc = u
            fecha = next((f for (r, c), f in vig.items() if c == campo), None)
            uf = next((u for (r, c), u in ucampos.items() if c == fecha), None) if fecha else None
            uh = uni(hoy, env)
            if conocida(uh) and conocida(uf) and uh != uf:
                err(n, f'«al» abre «{campo}» con algo ' + ('sin unidad' if uh == () else f'en {u_texto(uh)}') + ', y la fecha de ese dato es ' + ('una fecha' if uf == FECHA else en_u(uf)) + ': «al» lleva el reloj del modelo, que es una fecha'
                       + (f'; márcalo «Flotante fecha reloj»' if uh in ((), DIAS) else ''))
            else:
                juntar(uh, uf, n, '«al» compara la fecha')
            env1 = dict(env); env1[nv[0]] = uc
            env2 = dict(env); env2[nd[0]] = uc
            if len(nd) > 1:
                env2[nd[1]] = DIAS if uf == FECHA else uf     # cuántos días tiene: una duración, no una fecha
            return juntar(uni(cv, env1), uni(cd, env2), n, 'una rama da')
        if k == 'bloque':
            env2 = dict(env); u = None
            for st in e[1]:
                if st and st[0] == 'asigna':
                    env2[st[1]] = uni(st[2], env2)
                else:
                    u = uni(st, env2)
            return u
        if k in ('rec', 'con'):
            if k == 'con':
                uni(e[1], env)
            reg = e[1] if k == 'rec' else reg_de.get(id(e))
            for cn, ce in e[2]:
                u = uni(ce, env)
                esperado = ucampos.get((reg, cn))
                if sin_unidad_escrito(ce, u, esperado) and reg not in ('Figura',):
                    # «entrega: 1»: un número escrito para un campo con unidad lleva su unidad, para que se vea si son días o semanas
                    t = texto_lit(ce)
                    literales.append((donde(ce, linea(e)), f'«{cn}: {t}» se mide {en_u(esperado)}: escribe la unidad junto al número, «{cn}: {con_unidad(ce, esperado)}»'
                                  + (f', o conviértelo si está en otra' if any(d == u_texto(esperado) for (o, d) in convs) else '')))
                if conocida(esperado) and conocida(u) and esperado != u:
                    err(donde(e, linea(e)), f'«{cn}» se mide {en_u(esperado)} y recibe {u_texto(u)}{sugerir(u, esperado)}')
            return None
        if k == 'llamada':
            nombre, args = e[1], e[2]
            us = [uni(a, env) for a in args]
            if nombre in ('min', 'max', 'acotar'):
                u = None
                for x in us:
                    u = juntar(u, x, e[-1], f'«{nombre}» junta')
                return u
            if nombre in ('abs', 'techo', 'piso', 'redondear', 'suma', 'primero', 'ultimo', 'menor_de', 'mayor_de'):
                return us[0] if us else None
            if nombre in fns:
                params = fns[nombre][2]
                decl_u = ufn.get(nombre, ({}, None))
                for (pn, pt), u, a in zip(params, us, args):
                    esperado = u_param(nombre, pn, pt)
                    if sin_unidad_escrito(a, u, esperado):
                        literales.append((donde(a, e[-1]), f'«{nombre}» recibe «{texto_lit(a)}» para «{pn}», que se mide {en_u(esperado)}: '
                                                 f'escribe la unidad junto al número, «{con_unidad(a, esperado)}»'))
                    if esperado is None and uno_con_unidad(a, u):
                        err(donde(e, e[-1]), f'«{nombre}» recibe un uno con unidad ({u_texto(u)}) para «{pn}», que no tiene unidad: '
                                   f'no cambia el número, solo le cambia la unidad a lo que se multiplique con él')
                    if conocida(esperado) and conocida(u) and esperado != u:
                        if esperado == ():
                            err(donde(e, e[-1]), f'«{nombre}» espera «{pn}» sin unidad, un número puro, y recibe {u_texto(u)}. Revisa primero lo que le pasas: '
                                       + ('si espera un día de la semana o un número de día, calcúlalo de la fecha (por ejemplo, restándole la fecha de origen); '
                                          if u == FECHA else 'si espera una proporción, divide entre una cantidad de la misma unidad; ')
                                       + f'solo si «{pn}» de verdad es {"una fecha" if u == FECHA else "una cantidad"}, márcalo «Flotante {u_texto(u)}» en la función')
                        else:
                            err(donde(e, e[-1]), f'«{nombre}» espera «{pn}» {en_u(esperado)} y recibe {u_texto(u)}{sugerir(u, esperado)}')
                if decl_u[1] is not None:
                    return decl_u[1]
                if not decl_u[0] and nombre not in solo_pruebas and any(conocida(u) for u in us) and len(pila_u) < 12 and nombre not in pila_u:
                    # una función sin unidades no lava las de quien la llama: se revisa con las unidades que recibe
                    clave = (nombre, tuple(us))
                    if clave not in memo_u:
                        pila_u.append(nombre)
                        env2 = dict(base); env2.update({pn: u for (pn, _), u in zip(params, us)})
                        memo_u[clave] = uni(fns[nombre][7], env2)
                        pila_u.pop()
                    return memo_u[clave]
                return resumen.get(nombre)
            # una figura se dibuja en la pantalla: sus posiciones y tamaños no se miden en piezas ni en días
            if nombre in ctores_figura:
                for i, u in enumerate(us):
                    if conocida(u) and u != ():
                        err(donde(e, e[-1]), f'«{nombre}» recibe un número {en_u(u)}: una posición o un tamaño en pantalla no tiene unidad; '
                                   f'divide entre una cantidad de la misma unidad (por ejemplo, la capacidad) para sacar una proporción')
                return None
            # constructor de un caso
            for i, u in enumerate(us):
                esperado = uctor.get((nombre, i))
                if sin_unidad_escrito(args[i], u, esperado):
                    literales.append((donde(args[i], e[-1]), f'el dato {i + 1} de «{nombre}», «{texto_lit(args[i])}», se mide {en_u(esperado)}: '
                                             f'escribe la unidad junto al número, «{con_unidad(args[i], esperado)}»'))
                if conocida(esperado) and conocida(u) and esperado != u:
                    err(donde(e, e[-1]), f'el dato {i + 1} de «{nombre}» se mide {en_u(esperado)} y recibe {u_texto(u)}')
            return None
        if k == 'lista':
            u = None
            for x in e[1]:
                u = juntar(u, uni(x, env), linea(e), 'una lista junta')
            return u
        if k == 'comp':
            cuerpo, var, fuente, filtro = e[1], e[2], e[3], e[5]
            env2 = dict(env); env2[var] = uni(fuente, env)
            if len(e) > 6 and isinstance(e[6], str):
                env2[e[6]] = None
            if filtro:
                uni(filtro, env2)
            return uni(cuerpo, env2)
        if k == 'acum':
            estado, inicio, cuerpo, var, fuente = e[1:6]
            env2 = dict(env); env2[var] = uni(fuente, env); env2[estado] = uni(inicio, env)
            return juntar(env2[estado], uni(cuerpo, env2), e[-1], 'una acumulación junta')
        if k == 'pcomp':
            primero, pat, fuente, filtro = e[1:5]
            env2 = dict(env); ligar_pat(env2, pat, uni(fuente, env))
            if filtro:
                uni(filtro, env2)
            return uni(primero, env2)
        if k == 'par':
            primero, var, fuente, pos, fuente2, filtro = e[1:7]
            env2 = dict(env); env2[var] = uni(fuente, env)
            if isinstance(pos, str):
                env2[pos] = None
            if filtro:
                uni(filtro, env2)
            return uni(primero, env2)
        if k == 'segun':
            us = uni(e[1], env); u = None; ramas = []
            for caso in e[2]:
                if isinstance(caso[0], tuple) and caso[0][:1] == ('lit',):
                    # «1 dias -> ...» sobre una fecha: el caso escrito se compara con lo que se revisa
                    juntar(us, uni(caso[0][1], env), e[-1], 'el caso compara')
                env2 = dict(env); ligar_pat(env2, caso[0], us)
                for x in caso[1:]:
                    if isinstance(x, tuple):
                        ux = uni(x, env2); ramas.append(ux)
                        u = juntar(u, ux, e[-1], 'una rama da')
            # si todas las ramas son números escritos, el «segun» también lo es: una tabla de datos sin unidad
            return 'LIT' if ramas and all(r == 'LIT' for r in ramas) else u
        for x in e[1:]:
            if isinstance(x, tuple):
                uni(x, env)
        return None
    base = dict(uconst)
    # en un programa con unidades, una constante numérica sin unidad no tiene unidad (anchos, posiciones, proporciones)
    for d in decl:
        if d[0] == 'const' and d[1] not in base and d[2] in (('Flotante',), ('Decimal',), ('Entero',)) and unidades_decl:
            base[d[1]] = ()
    base_pruebas = {k: v for k, v in base.items() if k in uconst}
    def env_de(f):
        env = dict(base_pruebas if f[1] in solo_pruebas else base)
        env.update({pn: u_param(f[1], pn, pt) for pn, pt in f[2]})
        return env
    # resúmenes de las funciones sin unidad declarada en su resultado
    guardado = list(errores)
    for _ in range(3):
        for n, f in fns.items():
            actual[0] = n
            resumen[n] = uni(f[7], env_de(f))
    errores[:] = guardado; vistos_err.clear(); memo_u.clear()
    # primero la declaración de la vigencia: si está mal, ahí está el error, no en cada «al» que la abre
    # «vale N dias desde fecha»: N se mide en días y la fecha también, si hay unidad «dias»
    if tiempo or any(d[0] == 'unidades' and 'dias' in d[1] for d in decl):
        dias = DIAS
        for d in decl:
            if d[0] == 'vigencia':
                for cn, n_dias, fecha, n in d[2]:
                    u = uni(n_dias, dict(base))
                    if conocida(u) and u != dias:
                        err(n, f'«vale ...» de «{cn}» se mide {en_u(u)}: la vigencia se cuenta {en_u(DIAS)}')
                    uf = ucampos.get((d[1], fecha))
                    if uf == DIAS:
                        err(n, f'«{fecha}», desde donde se cuenta la vigencia de «{cn}», es una duración ({u_texto(DIAS)}): '
                               f'la vigencia se cuenta desde una fecha, el día en que se contó o se calculó el dato')
                    elif conocida(uf) and uf != FECHA:
                        err(n, f'«{fecha}», la fecha de «{cn}», se mide {en_u(uf)}: márcala «Flotante fecha»')
    for n, f in fns.items():
        actual[0] = n
        u = uni(f[7], env_de(f))
        esperado = ufn.get(n, ({}, None))[1]
        if sin_unidad_escrito(f[7][1][-1] if f[7][:1] == ('bloque',) else f[7], u, esperado):
            literales.append((f[-1], f'«{n}» promete un resultado {en_u(esperado)} y devuelve un número escrito sin unidad: '
                                     f'escribe la unidad junto al número'))
        if conocida(esperado) and conocida(u) and esperado != u:
            # el error va donde se calcula el resultado, no en la firma: ahí está lo que hay que cambiar
            final = f[7][1][-1] if f[7][:1] == ('bloque',) and f[7][1] else f[7]
            lugar = donde(final)
            err(lugar if isinstance(lugar, Linea) and lugar.desde is not None else f[-1],
                f'«{n}» promete un resultado {en_u(esperado)} y da {u_texto(u)}{sugerir(u, esperado)}')
    actual[0] = PROPIEDAD
    # el cuerpo de las propiedades también se revisa: un error de unidades en una prueba la debilita sin avisar
    for d in decl:
        if d[0] in ('propiedad', 'busqueda'):
            env_p = dict(base_pruebas)
            for vn, tv in d[2]:
                if isinstance(tv, tuple) and tv[:1] == ('Rango',):
                    # «h: Flotante entre 0 h y 10 h»: la variable se mide en la unidad de sus límites
                    ul = juntar(uni(tv[2], env_p), uni(tv[3], env_p), d[-1], 'los límites de «entre» juntan')
                    if conocida(ul):
                        env_p[vn] = ul
            uni(d[3], env_p)
    for d in decl:
        if d[0] == 'const' and d[1] in uconst:
            u = uni(d[3], base)
            if conocida(u) and u != uconst[d[1]]:
                err(d[-1], f'la constante «{d[1]}» se mide {en_u(uconst[d[1]])} y vale {u_texto(u)}')
    # cada conversión se compara con el hecho escrito a mano en una propiedad fija: el compilador no sabe si el factor es el bueno
    if any(d[0] == 'propiedad' for d in decl):
        vistas = set()
        def junta_conv(x):
            if isinstance(x, tuple):
                if x[:1] == ('convierte',):
                    vistas.add(x[2])
                    if len(x) > 4 and x[4]:
                        vistas.add(x[4])
                    if isinstance(x[1], tuple) and x[1][:1] == ('num',) and len(x[1]) > 2 and x[1][2]:
                        vistas.update(k for k, _ in x[1][2])
                for y in x:
                    junta_conv(y)
            elif isinstance(x, list):
                for y in x:
                    junta_conv(y)
        # solo cuenta una igualdad entre una conversión de un número escrito y otro número escrito:
        # «(1 mm como µm) == 1000 µm». Una conversión que solo aparece en los datos de una propiedad no prueba el factor
        def numero(x):
            return isinstance(x, tuple) and (x[:1] == ('num',) or (x[:1] == ('neg',) and numero(x[1])))
        def busca_hechos(x):
            if isinstance(x, tuple) and x:
                pares = []
                if x[0] == 'bin' and x[1] == '==':
                    pares.append((x[2], x[3]))
                if x[0] == 'llamada' and x[1] == 'casi_igual' and len(x[2]) == 2:
                    pares.append(tuple(x[2]))
                for a, b in pares:
                    for c, v in ((a, b), (b, a)):
                        if isinstance(c, tuple) and c[:1] == ('convierte',) and numero(c[1]) and numero(v):
                            junta_conv(c)
                for y in x:
                    busca_hechos(y)
            elif isinstance(x, list):
                for y in x:
                    busca_hechos(y)
        for d in decl:
            if d[0] == 'propiedad' and not d[2]:
                busca_hechos(d[3])
        for d in decl:
            if d[0] == 'conversion' and d[1] not in vistas:
                literales.append((d[-1], f'«unidad {d[1]} = {d[2]:g} {d[3]}» no tiene una propiedad que la compare con el hecho escrito a mano: '
                                         f'agrega una propiedad fija, por ejemplo «(1 {d[1]} como {d[3]}) == {d[2]:g} {d[3]}»'))
    for n, msg in literales:
        err(n, msg)
    return errores


# ---------------------------------------------------------------- lo que se cuenta de uno en uno
def enteras_de(decl):
    """Dónde va un número entero: los campos y los datos de un caso que se miden en una unidad «entera»."""
    us = {u for d in decl if d[0] == 'enteras' for u in d[1]}
    es = lambda u: u is not None and len(u) == 1 and u[0][1] == 1 and u[0][0] in us
    campos = {(d[1], cn) for d in decl if d[0] == 'unidad_campos' for cn, u in d[2] if es(u)}
    datos = {(c, i) for d in decl if d[0] == 'unidad_ctor' for c, i, u in d[2] if es(u)}
    return us, es, campos, datos


def analizar_enteras(decl, reg_de, solo_pruebas=frozenset()):
    """Con «unidad pz entera», a donde van piezas solo llega un número que no puede traer decimales. No basta con que
    no los traiga hoy: una división se redondea a la vista, porque alguien tiene que decidir hacia dónde."""
    us, es, campos, datos = enteras_de(decl)
    if not us:
        return []
    if not any(d[0] == 'anfitrion' for d in decl):
        solo_pruebas = frozenset()       # sin pantalla, las propiedades son lo único que llama a las funciones
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    ucampos = {(d[1], cn): u for d in decl if d[0] == 'unidad_campos' for cn, u in d[2]}
    ufn = {d[1]: (dict(d[2]), d[3]) for d in decl if d[0] == 'unidad_fn'}
    uconst = {d[1]: d[2] for d in decl if d[0] == 'unidad_const'}
    consts = {d[1]: d[3] for d in decl if d[0] == 'const'}
    todos = {(r, c) for d in decl if d[0] == 'registro' for r, c in [(d[1], x[0]) for x in d[2]]}
    factor = {}
    for d in decl:
        if d[0] == 'conversion':
            for (o, dd), g in list(factor.items()):
                if o == d[3]:
                    factor[(d[1], dd)] = d[2] * g
            factor[(d[1], d[3])] = d[2]
    SI = (True, '')                      # (no puede traer decimales, por qué sí podría)
    errores, vistos, memo, pila = [], set(), {}, []
    def y(*rs):
        return next((r for r in rs if not r[0]), SI)
    def err(e, n, que, u, r):
        n = donde(e, n) if isinstance(e, tuple) else n
        m = (f'{que} se cuenta de uno en uno, en {u_texto(u)}, y recibe {r[1]}: di hacia dónde se redondea, '
             f'con «techo(...)» o «piso(...)», o guárdalo en un campo de otra unidad')
        if (int(n), que) not in vistos:
            vistos.add((int(n), que)); errores.append((n, m))
    def ligar(env, pat, r):
        if not isinstance(pat, tuple) or not pat:
            return
        if pat[0] == 'nombre':
            env[pat[1]] = r
        elif pat[0] == 'ctor':
            for i, sp in enumerate(pat[2]):
                declarado = any((pat[1], i) == k for d in decl if d[0] == 'unidad_ctor' for k in [(c, j) for c, j, _ in d[2]])
                propio = pat[1] in {c for d in decl if d[0] == 'tipo' for c in d[2]}
                ligar(env, sp, SI if (pat[1], i) in datos else (False, f'el dato {i + 1} de «{pat[1]}», que puede traer decimales') if propio or declarado else r)
        elif pat[0] == 'plista':
            for sp in pat[1]:
                ligar(env, sp, r)
            if len(pat) > 2 and isinstance(pat[2], str):
                env[pat[2]] = r
        elif pat[0] == 'alt':
            for q in pat[1]:
                ligar(env, q, r)
        else:
            # «ok(x)», «error(x)» y cualquier otra forma de abrir un valor: lo de adentro es como lo de afuera
            for q in pat[1:]:
                ligar(env, q, r)
    def linea(e):
        return e[-1] if isinstance(e[-1], int) else 0
    def renglon(e):
        # el primer renglón que toca una expresión, para señalarla a ella y no a la línea «fn»
        if isinstance(e, Pos):
            return Linea(e.linea, e.desde, e.hasta)
        if isinstance(e, int) and not isinstance(e, bool):
            return e if int(e) > 0 else None
        rs = [r for r in map(renglon, e) if r] if isinstance(e, (tuple, list)) else []
        return min(rs, key=int, default=None)
    def ent(e, env):
        if not isinstance(e, tuple) or not e:
            return SI
        k = e[0]
        if not isinstance(k, str):
            return y(*[ent(x, env) for x in e])
        if k == 'num':
            # con todas sus cifras: como flotante, 10000000000000000.5 ya perdió su mitad
            return SI if Fraction(str(e[1])).denominator == 1 else (False, f'{e[1]}, que trae decimales')
        if k in ('str', 'bool'):
            return SI
        if k == 'var':
            if e[1] in env:
                return env[e[1]]
            if e[1] in consts and e[1] not in pila:
                if es(uconst.get(e[1])):
                    return SI
                pila.append(e[1]); r = ent(consts[e[1]], {}); pila.pop()
                return r if r[0] else (False, f'«{e[1]}», que trae decimales')
            return (False, f'«{e[1]}», que puede traer decimales')
        if k == 'campo':
            ent(e[1], env)
            reg = reg_de.get(id(e))
            donde_esta = {(r, c) for r, c in todos if c == e[2]} if reg is None else {(reg, e[2])}
            if donde_esta <= campos:
                return SI
            if donde_esta & set(ucampos):
                return (False, f'«.{e[2]}», que puede traer decimales')
            return (False, f'«.{e[2]}», un campo sin unidad, que puede traer decimales (si es lo mismo que se cuenta, ponle la unidad al campo)')
        if k in ('neg', 'como', 'prueba'):
            return ent(e[1], env)
        if k == 'convierte':
            r = ent(e[1], env); destino = e[2]
            fs = [f for (o, d), f in factor.items() if d == destino and (len(e) < 5 or not e[4] or o == e[4])]
            return r if fs and all(f == int(f) for f in fs) else (False, f'una conversión a {destino}, que puede dar una fracción')
        if k == 'bin':
            a, b = ent(e[2], env), ent(e[3], env)
            if e[1] == '/':
                return (False, 'una división, que puede dar una fracción')
            return y(a, b) if e[1] in ('+', '-', '*', '++', '%') else SI
        if k == 'si':
            ent(e[1], env)
            return y(ent(e[2], env), ent(e[3], env))
        if k == 'vigencia_segun':
            _, obj, campo, hoy, (nv, cv), (nd, cd), n = e
            ent(obj, env)
            r = SI if {(rr, c) for rr, c in todos if c == campo} <= campos else (False, f'«.{campo}», que puede traer decimales')
            env1 = dict(env); env1[nv[0]] = r
            env2 = dict(env); env2[nd[0]] = r
            if len(nd) > 1:
                env2[nd[1]] = (False, f'«{nd[1]}», que puede traer decimales')
            return y(ent(cv, env1), ent(cd, env2))
        if k == 'bloque':
            env2, r = dict(env), SI
            for st in e[1]:
                if st and st[0] == 'asigna':
                    env2[st[1]] = ent(st[2], env2)
                else:
                    r = ent(st, env2)
            return r
        if k in ('rec', 'con'):
            if k == 'con':
                ent(e[1], env)
            reg = e[1] if k == 'rec' else reg_de.get(id(e))
            for cn, ce in e[2]:
                r = ent(ce, env)
                if not r[0] and (reg, cn) in campos:
                    err(ce, linea(e), f'«{cn}»', ucampos[(reg, cn)], r)
            return SI
        if k == 'llamada':
            nombre, args = e[1], e[2]
            rs = [ent(a, env) for a in args]
            if nombre in fns:
                du, ures = ufn.get(nombre, ({}, None))
                env2 = {}
                for (pn, pt), a, r in zip(fns[nombre][2], args, rs):
                    if es(du.get(pn)):
                        if not r[0]:
                            err(a, e[-1], f'«{pn}» de «{nombre}»', du[pn], r)
                        r = SI
                    env2[pn] = r
                if not es(ures):
                    return llamar(nombre, env2)
                r = llamar(nombre, env2) if any(not r[0] for r in env2.values()) else SI
                if not r[0] and llamar(nombre, {pn: SI for pn in env2})[0]:
                    # el cuerpo solo estaría bien con números enteros, y aquí recibe uno que quizá no lo es
                    err(e, e[-1], f'el resultado de «{nombre}»', ures, r)
                return SI
            if nombre in ('techo', 'piso', 'largo', 'rango'):
                return SI
            if nombre == 'redondear' and len(args) == 2:
                # con decimales negativos o partidos la cuenta deja basura: solo cuentan los escritos y enteros
                d = Fraction(str(args[1][1])) if args[1][:1] == ('num',) else None
                return SI if d == 0 else rs[0] if d is not None and d > 0 and d.denominator == 1 and rs[0][0] else (False, 'un número redondeado a decimales')
            if nombre == 'raiz':
                return (False, 'una raíz, que puede dar una fracción')
            if nombre in ('primeros', 'ultimos'):
                return rs[0]
            for i, r in enumerate(rs):
                if (nombre, i) in datos and not r[0]:
                    u = next(u for d in decl if d[0] == 'unidad_ctor' for c, j, u in d[2] if (c, j) == (nombre, i))
                    err(args[i], e[-1], f'el dato {i + 1} de «{nombre}»', u, r)
            return SI if any(d[0] == 'tipo' and nombre in d[2] for d in decl) else y(*rs)
        if k == 'comp':
            env2 = dict(env); env2[e[2]] = ent(e[3], env)
            if len(e) > 6 and isinstance(e[6], str):
                env2[e[6]] = SI
            if e[5]:
                ent(e[5], env2)
            return ent(e[1], env2)
        if k == 'acum':
            estado, inicio, cuerpo, var, fuente = e[1:6]
            r0 = ent(inicio, env)
            env2 = dict(env); env2[var] = ent(fuente, env); env2[estado] = r0
            return y(r0, ent(cuerpo, env2))
        if k == 'pcomp':
            env2 = dict(env); ligar(env2, e[2], ent(e[3], env))
            if e[4]:
                ent(e[4], env2)
            return ent(e[1], env2)
        if k == 'par':
            primero, var, fuente, pos, fuente2, filtro = e[1:7]
            env2 = dict(env); env2[var] = ent(fuente, env)
            if isinstance(pos, str):
                env2[pos] = ent(fuente2, env) if isinstance(fuente2, tuple) else SI
            if filtro:
                ent(filtro, env2)
            return ent(primero, env2)
        if k == 'segun':
            r, rs = ent(e[1], env), []
            for caso in e[2]:
                env2 = dict(env); ligar(env2, caso[0], r)
                rs += [ent(x, env2) for x in caso[1:] if isinstance(x, tuple)]
            return y(*rs)
        return y(*[ent(x, env) for x in e[1:] if isinstance(x, tuple)])
    def llamar(nombre, env):
        # una función que no dice en qué unidad van sus números se revisa con lo que recibe en cada llamada
        clave = (nombre, tuple(sorted(env.items())))
        if clave not in memo:
            memo[clave] = SI             # si se llama a sí misma, se supone que cumple y se revisa el resto
            memo[clave] = ent(fns[nombre][7], env)
        return memo[clave]
    for n, f in fns.items():
        if n in solo_pruebas:
            continue
        du, ures = ufn.get(n, ({}, None))
        r = ent(f[7], {pn: SI for pn, _ in f[2]})
        if es(ures) and not r[0]:
            final = f[7][1][-1] if f[7][:1] == ('bloque',) and f[7][1] else f[7]
            err(final, renglon(final) or f[-1], f'el resultado de «{n}»', ures, r)
    for d in decl:
        if d[0] == 'const' and es(uconst.get(d[1])):
            r = ent(d[3], {})
            if not r[0]:
                err(d[3], d[-1], f'la constante «{d[1]}»', uconst[d[1]], r)
    return errores
