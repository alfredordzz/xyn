"""Etapa 5, de dónde viene cada número y qué datos vencen."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .lexico import ErrorCompilacion

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['ORIGENES', 'analizar_origenes', 'desarmar_vigencia', 'vigencias_de']


ORIGENES = ('medido', 'reportado', 'supuesto', 'vencido')
NIVEL = {o: i for i, o in enumerate(ORIGENES)}


def nombres_patron(p):
    if not isinstance(p, tuple) or not p:
        return []
    if p[0] == 'nombre':
        return [p[1]]
    out = []
    for x in p[1:]:
        if isinstance(x, tuple):
            if x and isinstance(x[0], str) and x[0] in ('nombre', 'ctor', 'ctorx', 'plista', 'alt', 'lit'):
                out += nombres_patron(x)
            else:
                for y in x:
                    out += nombres_patron(y)
        elif isinstance(x, str) and p[0] == 'plista':
            out.append(x)
    return out


def analizar_origenes(decl, vig, reg_de=None):
    """El origen de cada número: medido < reportado < supuesto < vencido. Un cálculo toma el más débil de lo que usa.
    Un campo marcado dice el origen de lo que se lee y es el máximo de lo que se escribe; un parámetro o un resultado
    marcados son el máximo que aceptan. Lo que se lee con «aunque vencido» o en la rama Vencido es vencido.
    Da la lista de errores (línea, mensaje)."""
    reg_de = reg_de or {}
    por_reg = {}
    for d in decl:
        if d[0] == 'origen_campos':
            for c, o in d[2]:
                por_reg[(d[1], c)] = NIVEL[o]
    def marca_campo(reg, c):
        # el origen de un campo es el de su registro; si no se sabe el registro, el menos firme de los que se llaman así
        if reg is not None:
            return por_reg.get((reg, c))
        vs = [v for (r, cc), v in por_reg.items() if cc == c]
        return max(vs) if vs else None
    relojes = {c for d in decl if d[0] == 'reloj_campos' for c in d[2]}
    # las constantes que hacen de «hoy» en «al HOY»: poner esa fecha en un cambio es poner la de hoy
    hoy_consts = set()
    def junta_hoy(x):
        if isinstance(x, tuple):
            if x[:1] == ('vigencia_segun',) and isinstance(x[3], tuple) and x[3][:1] == ('var',):
                hoy_consts.add(x[3][1])
            for y in x:
                junta_hoy(y)
        elif isinstance(x, list):
            for y in x:
                junta_hoy(y)
    junta_hoy(decl)
    def texto_corto(x):
        if isinstance(x, tuple) and x[:1] == ('campo',):
            return texto_corto(x[1]) + '.' + x[2]
        if isinstance(x, tuple) and x[:1] == ('var',):
            return x[1]
        return '...'
    relojes_al = set()      # registros cuyo reloj abre conteos con «al x.hoy»
    lecturas_vencidas = {}  # línea -> cómo se lee ahí un dato vencido
    def juntar_al(e):
        if isinstance(e, tuple):
            if e and e[0] == 'vigencia_segun':
                if isinstance(e[3], tuple) and e[3][:1] == ('campo',) and reg_de.get(id(e[3])):
                    relojes_al.add(reg_de[id(e[3])])
                lecturas_vencidas[e[-1]] = f'el caso Vencido de «segun ... .{e[2]} al»'
            elif e and e[0] == 'campo' and len(e) > 4 and e[4] == 'libre':
                lecturas_vencidas[e[3]] = f'«.{e[2]} aunque vencido»'
            for x in e:
                juntar_al(x)
    juntar_al(tuple(d for d in decl if d[0] not in ('propiedad', 'busqueda')))
    def de_donde(o, solo_lugar=False, campos=None):
        # para un error con un dato vencido: dónde se leyó vencido, y por qué marcar no lo arregla
        lineas = sorted(int(x[1:]) for x in o[1] if x.startswith('!'))
        lugares = [(l, lecturas_vencidas[l]) for l in lineas if l in lecturas_vencidas]
        if campos is not None:
            lugares = [x for x in lugares if any('.' + c in x[1] or c in x[1].split() for c in campos)]
        lugares = [x for x in lugares if 'aunque' in x[1]] or lugares
        donde = (' (sale ' + ' y '.join(('del ' + d[3:] if d.startswith('el ') else 'de ' + d) + f', línea {l}' for l, d in lugares[:2]) + ')') if lugares else ''
        if solo_lugar:
            return donde
        return (f'{donde}. Si este cálculo no debe usar el dato vencido, ábrelo con «segun ... al» y usa solo la rama Vigente; '
                f'marcar «vencido» el campo, el parámetro o el resultado declara viejo todo lo que salga de ahí, '
                f'y en una herramienta hay que decir de qué dato: «vencido por ...»')
    def valor_const(x):
        if x[:1] == ('num',):
            return float(x[1])
        if x[:1] == ('neg',) and x[1][:1] == ('num',):
            return -float(x[1][1])
        return None
    consts = {d[1]: valor_const(d[3]) for d in decl if d[0] == 'const'}
    ctor_marcas = {}
    for d in decl:
        if d[0] == 'origen_ctor':
            for ctor, i, o in d[2]:
                ctor_marcas.setdefault(ctor, {})[i] = NIVEL[o]
    def ligar_patron(env2, pat, oe):
        # los datos marcados de un caso toman su marca; los demás nombres, el origen del valor
        if isinstance(pat, tuple) and pat and pat[0] == 'ctor' and pat[1] in ctor_marcas:
            for i, sp in enumerate(pat[2]):
                if i in ctor_marcas[pat[1]] and isinstance(sp, tuple) and sp[:1] == ('nombre',):
                    if sp[1] != '_':
                        env2[sp[1]] = (ctor_marcas[pat[1]][i], frozenset())
                else:
                    ligar_patron(env2, sp, oe)
            return
        for x in nombres_patron(pat):
            if isinstance(x, str) and x != '_':
                env2[x] = oe
    regresos = set()    # «x.hoy como regreso» escritos en un reloj
    solo_pruebas = [False]
    def resolver(x):
        vistos = set()
        while isinstance(x, tuple) and x[:1] == ('var',) and x[1] in ligados[-1] and x[1] not in vistos:
            vistos.add(x[1]); x = ligados[-1][x[1]]
        return x if isinstance(x, tuple) else ()
    # registros cuyo reloj solo se escribe copiando el reloj de otro registro: fotos de verdad
    fabricados = set()
    def juntar_fotos(e):
        if isinstance(e, tuple):
            if e and e[0] in ('rec', 'con') and len(e) > 2 and isinstance(e[2], tuple):
                r = e[1] if e[0] == 'rec' else reg_de.get(id(e))
                for par in e[2]:
                    if isinstance(par, tuple) and len(par) == 2 and par[0] in relojes:
                        v = par[1]
                        if not (isinstance(v, tuple) and v[:1] in (('campo',), ('como',)) and (v[:1] == ('como',) or reg_de.get(id(v)) != r)):
                            fabricados.add(r)
            for x in e:
                juntar_fotos(x)
    juntar_fotos(tuple(d for d in decl if d[0] not in ('propiedad', 'busqueda')))
    ligados = [{}]      # nombres intermedios del bloque actual: «nuevo = m.hoy + 1» y luego «hoy: nuevo»
    def mismo_reloj(ce, cn, reg):
        # x.hoy sirve si x es del mismo tipo que el registro, o si el reloj de ese registro no abre conteos;
        # copiar el reloj de otro tipo (una foto) a uno que abre conteos es regresar el día: «f.hoy como regreso»
        if ce[:1] != ('campo',) or ce[2] != cn:
            return False
        src = reg_de.get(id(ce))
        return src is None or reg is None or src == reg or reg not in relojes_al
    def reloj_valido(ce, cn, nuevo, reg=None, vistos=()):
        # un reloj solo avanza: x.hoy, x.hoy + n con n >= 0, o una constante o número en un registro nuevo
        if ce[:1] == ('var',) and ce[1] in ligados[-1] and ce[1] not in vistos:
            return reloj_valido(ligados[-1][ce[1]], cn, nuevo, reg, vistos + (ce[1],))
        if ce[:1] == ('como',) and ce[2] == 'regreso':
            x = resolver(ce[1])
            src = reg_de.get(id(x)) if x[:1] == ('campo',) else None
            return x[:1] == ('campo',) and x[2] == cn and src is not None and src != reg and src not in fabricados
        if nuevo and (ce[:1] == ('num',) or (ce[:1] == ('var',) and ce[1] in consts and (consts[ce[1]] is None or consts[ce[1]] >= 0))):
            return True
        if mismo_reloj(ce, cn, reg):
            return True
        if ce[:1] == ('bin',) and ce[1] == '+' and mismo_reloj(ce[2], cn, reg):
            d = ce[3]
            return (d[:1] == ('num',) and float(d[1]) >= 0) or (d[:1] == ('var',) and d[1] in consts and consts[d[1]] is not None and consts[d[1]] >= 0)
        return False
    fns = {d[1]: d for d in decl if d[0] == 'fn'}
    marcas = {d[1]: (dict(d[2]), d[3]) for d in decl if d[0] == 'origen_fn'}
    # «vencido por estandar»: función -> parámetro ('' el resultado) -> campos vencidos de los que puede venir
    por = {d[1]: {pn: frozenset(cs) for pn, cs in d[2]} for d in decl if d[0] == 'vencido_por'}
    errores_por = []
    herramienta = any(d[0] == 'anfitrion' for d in decl)
    for d in decl:
        if d[0] == 'vencido_por':
            mf = marcas.get(d[1], ({}, None))
            for pn, cs in d[2]:
                if (mf[1] if pn == '' else mf[0].get(pn)) != 'vencido':
                    errores_por.append((d[-1], f'«por» sigue a «vencido»: «{d[1]}» lo usa en ' + ('su resultado' if pn == '' else f'«{pn}»')))
                for c in cs:
                    if c not in vig and NIVEL['vencido'] not in [v for (r, cc), v in por_reg.items() if cc == c]:
                        errores_por.append((d[-1], f'«vencido por {c}» en «{d[1]}»: «{c}» no es un campo con vigencia ni un campo marcado «vencido»; '
                                                   f'nombra el campo cuyo dato puede llegar vencido' +
                                                   (f' ({", ".join(sorted(vig))})' if vig else '')))
    def etiquetas_por(cs):
        return frozenset('~' + c for c in cs)
    def de_que(o):
        # los campos vencidos de los que sale un valor; «@*» es un vencido que no dice de dónde
        return {x[1:] for x in o[1] if x.startswith('~')}
    def revisar_por(cs, o, quien):
        if o[0] != NIVEL['vencido']:
            return None
        extra = de_que(o) - set(cs)
        if not extra:
            return None
        cuales = ' y '.join('un parámetro marcado «vencido» sin «por»' if x == '*' else f'«{x}»' for x in sorted(extra))
        return (f'{quien} solo puede venir vencido por {" o ".join(sorted(cs))}, y le llega un dato vencido de {cuales}' + de_donde(o, solo_lugar=True, campos=extra - {'*'})
                + f'. Ábrelo con «segun ... al» y usa la rama Vigente; ampliar la marca a «vencido por {" o ".join(sorted(set(cs) | extra - {"*"}))}» solo si este cálculo de verdad debe usar ese dato viejo, con una propiedad que lo diga')
    registros = {d[1] for d in decl if d[0] == 'registro'}
    tipo_campo = {(d[1], c): t for d in decl if d[0] == 'registro' for c, t in d[2]}
    def fluye(t):
        # un registro no lleva origen propio (sus campos sí); un número, un texto o una lista de ellos, sí
        return not (t and (t[0] in registros or (t[0] == 'Lista' and len(t) > 1 and t[1] and t[1][0] in registros)))
    # resumen de cada función: (nivel propio, parámetros cuyo origen pasa al resultado)
    resumen = {n: (0, frozenset()) for n in fns}
    limites = {n: {} for n in fns}      # función -> parámetro -> el origen más débil que acepta, por lo que hace con él
    actual = [None]
    ev = next((dict(d[1]).get('evento') for d in decl if d[0] == 'anfitrion'), None)
    ev = ev[0] if isinstance(ev, (tuple, list)) else ev
    # los números de cada evento, por posición
    eventos = {c: {i for i, t in enumerate(ts) if tuple(t) == ('Flotante',)} for d in decl if d[0] == 'tipo' and d[1] == ev and len(d) > 4 for c, ts in zip(d[2], d[4])}
    # un dato que vence no se renueva dándole la vuelta por un parámetro o por otro registro:
    # renueva: función -> (parámetro, campo): le pone fecha nueva a ese campo con lo que recibe ahí
    # guarda: función -> (parámetro, registro y campo): lo guarda en un campo sin vigencia
    # lleva: (registro, campo) sin vigencia -> de qué campos que vencen salió lo que guarda
    renueva, guarda, lleva = {n: set() for n in fns}, {n: set() for n in fns}, {}
    def sigue(o, f, cual, dato):
        for x in o[1]:
            pn = x.lstrip('&')
            if f is not None and pn in {p for p, _ in fns[f][2]}:
                cual[f].add((pn, dato))
    def numero_suelto(t):
        return bool(t) and (t[0] in ('Flotante', 'Entero') or (t[0] == 'Lista' and len(t) > 1 and numero_suelto(t[1])))
    def anotar_limite(oc, tope):
        f = actual[0]
        if f is None:
            return
        for x in oc[1]:
            if not x.startswith('@') and x in {pn for pn, _ in fns[f][2]}:
                if tope < limites[f].get(x, NIVEL['vencido']):
                    limites[f][x] = tope
    errores = []
    def unir(*os):
        return (max([o[0] for o in os] + [0]), frozenset().union(*[o[1] for o in os]))
    def origen(e, env, revisar):
        if not isinstance(e, tuple) or not e:
            return (0, frozenset())
        k = e[0]
        if not isinstance(k, str):
            return unir(*[origen(x, env, revisar) for x in e if isinstance(x, tuple)])
        if k in ('num', 'str', 'bool'):
            return (0, frozenset())
        if k == 'var':
            return env.get(e[1], (0, frozenset()))
        if k == 'campo':
            base = 0
            if len(e) > 4 and e[4] == 'libre' and e[2] in vig:
                return (NIVEL['vencido'], frozenset(['@' + e[2], '~' + e[2], '!' + str(e[3])]))
            base = marca_campo(reg_de.get(id(e)), e[2]) or 0
            # un campo marcado «vencido» guarda datos viejos: lo que sale de ahí dice de qué campo viene
            return (base, (frozenset(['~' + e[2]]) if base == NIVEL['vencido'] else frozenset()) | frozenset(lleva.get((reg_de.get(id(e)), e[2]), ())))
        if k == 'como':
            o = origen(e[1], env, revisar)
            if e[2] == 'regreso':
                if revisar and id(e) not in regresos:
                    errores.append((e[3], '«como regreso» solo sirve para escribir un reloj con el de un día guardado (Deshacer): «hoy: f.hoy como regreso»'))
                return o
            if revisar and o[0] == NIVEL['vencido']:
                errores.append((e[3], f'«como {e[2]}» no puede tomar un dato vencido: un dato vencido no se vuelve firme por decirlo, hay que recalcularlo'))
            elif revisar and e[2] == 'medido' and o[0] == NIVEL['supuesto'] and not solo_pruebas[0]:
                # contar es medir algo de fuera: una estimación no se cuenta, se recalcula (y eso es el efecto «recalcula»)
                errores.append((e[3], f'«como medido» toma una estimación (supuesto): una estimación no se cuenta, se recalcula. '
                                      f'Guárdala en un campo «supuesto» sin «como medido»; contar es medir algo de fuera, como lo que llegó o lo que hay en el anaquel'))
            elif revisar and e[2] == 'medido' and o[0] == NIVEL['reportado'] and not solo_pruebas[0]:
                # lo que alguien dijo no se vuelve contado por escribirlo: contar da un número propio
                errores.append((e[3], '«como medido» toma un dato reportado: que alguien diga cuánto hay no es contarlo. Guarda en un campo aparte lo que la persona cuenta '
                                      'y escribe «como medido» sobre ese; el reportado sirve para comparar'))
            if not revisar and e[2] == 'medido' and actual[0] is not None:
                anotar_limite(o, NIVEL['medido'])
            return (NIVEL[e[2]], frozenset(x if x.startswith(('@', '&')) else '&' + x for x in o[1] if not x.startswith(('!', '~', '#'))))
        if k == 'vigencia_segun':
            _, obj, campo, hoy, (nv, cv), (nd, cd), n = e
            if isinstance(hoy, tuple) and hoy[:2] == ('bin', '+'):
                hoy = hoy[2]
            if revisar and isinstance(hoy, tuple) and hoy[:1] == ('campo',) and isinstance(hoy[1], tuple) and hoy[1][:1] == ('var',) and resolver(hoy[1])[:1] == ('rec',):
                errores.append((n, f'«al» lee el reloj de «{hoy[1][1]}», un registro armado aquí: lee el reloj del modelo que llega como parámetro'))
            marca = frozenset(['@' + campo])
            env1 = dict(env); env1[nv[0]] = (marca_campo(vig[campo][0] if campo in vig else None, campo) or 0, marca)
            mv = marca | {'!' + str(n), '~' + campo}
            # en Vencido(e, dias), e es el dato viejo; los días salen de restar fechas y no son un dato vencido
            env2 = dict(env); env2[nd[0]] = (NIVEL['vencido'], mv); env2[nd[1]] = (0, frozenset())
            return unir(origen(cv, env1, revisar), origen(cd, env2, revisar))
        if k == 'bloque':
            env2 = dict(env); o = (0, frozenset())
            ligados.append(dict(ligados[-1]))
            for st in e[1]:
                if st and st[0] == 'asigna':
                    env2[st[1]] = origen(st[2], env2, revisar)
                    ligados[-1][st[1]] = st[2]
                else:
                    o = origen(st, env2, revisar)
            ligados.pop()
            return o
        if k in ('rec', 'con'):
            pares = e[2]
            if k == 'con':
                origen(e[1], env, revisar)
            if True:
                nombres = {cn for cn, _ in pares}
                valores = dict(pares)
                for cn, ce in pares:
                    if revisar and cn in vig and vig[cn][2] in nombres:
                        dv = resolver(valores[vig[cn][2]])
                        fija = dv[:1] == ('num',) or (dv[:1] == ('var',) and dv[1] in consts) or (dv[:1] == ('campo',) and dv[2] == vig[cn][2])
                        cv = resolver(ce)
                        copia = any(isinstance(v, tuple) and v[:1] == ('campo',) and reg_de.get(id(v)) == vig[cn][0] for _, v in pares)
                        def es_escrito(x):
                            # un número escrito, aunque lleve signo, una cuenta de números escritos o una conversión: -0.008 mm, 2 um como mm
                            x = resolver(x)
                            if not isinstance(x, tuple) or not x:
                                return False
                            if x[0] == 'num' or (x[0] == 'var' and x[1] in consts):
                                return True
                            if x[0] in ('neg', 'convierte'):
                                return es_escrito(x[1])
                            if x[0] == 'bin' and x[1] in ('+', '-', '*', '/'):
                                return es_escrito(x[2]) and es_escrito(x[3])
                            return False
                        escrito = k == 'rec' and not copia and es_escrito(cv)
                        marca_dato = marca_campo(vig[cn][0], cn)
                        estimado = marca_dato is not None and marca_dato == NIVEL['supuesto']
                        if revisar and not solo_pruebas[0]:
                            # la fecha de un dato que vence: en un cambio, solo el reloj; nunca en el futuro
                            def es_reloj(x):
                                return isinstance(x, tuple) and x[:1] == ('campo',) and x[2] in relojes
                            if dv[:2] == ('bin', '+') and es_reloj(resolver(dv[2])):
                                errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                                f'«{vig[cn][2]}», la fecha de «{cn}», queda en el futuro: un dato se cuenta o se calcula hoy; '
                                                f'escribe «{vig[cn][2]}: {texto_corto(resolver(dv[2]))}»'))
                            elif k == 'con' and (dv[:1] == ('num',) or (dv[:1] == ('var',) and dv[1] in consts and dv[1] not in hoy_consts)) and relojes:
                                errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                                f'«con» pone en «{vig[cn][2]}», la fecha de «{cn}», un día escrito: en un cambio, la fecha de un dato que vence '
                                                f'es el día de hoy, el reloj del modelo («{vig[cn][2]}: m.hoy»); un día escrito solo vale en los datos iniciales'))
                        if revisar and not fija and not escrito and not estimado and not solo_pruebas[0] and not (cv[:1] == ('como',) and cv[2] == 'medido'):
                            errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                            f'{"«con»" if k == "con" else "un registro nuevo"} pone fecha nueva a «{cn}» con un valor que no se acaba de contar: '
                                            f'una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde se cuenta; si «{cn}» es una estimación '
                                            f'que se recalcula (un pronóstico), márcalo «supuesto» en el tipo y escribe el valor recalculado'
                                            + ('; un número escrito solo vale en un registro nuevo que no copia otro del mismo tipo' if es_escrito(cv) else '')))
                    if revisar and cn in vig and vig[cn][2] in nombres and '@' + cn in origen(ce, env, False)[1]:
                        errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                        f'{"«con»" if k == "con" else "un registro nuevo"} pone fecha nueva a «{cn}» con un valor sacado del mismo «{cn}»: eso le alarga la vida sin volver a calcularlo'))
            reg = e[1] if k == 'rec' else reg_de.get(id(e))
            for cn, ce in pares:
                if cn in relojes:
                    x = ce
                    while x[:1] == ('var',) and x[1] in ligados[-1]:
                        x = ligados[-1][x[1]]
                    if x[:1] == ('como',) and x[2] == 'regreso':
                        regresos.add(id(x))
                oc = origen(ce, env, revisar)
                if not revisar and actual[0] is not None:
                    if cn in vig and vig[cn][2] in nombres:
                        sigue(oc, actual[0], renueva, cn)
                    elif cn not in vig and reg is not None and numero_suelto(tipo_campo.get((reg, cn))):
                        sigue(oc, actual[0], guarda, (reg, cn))
                        lleva.setdefault((reg, cn), set()).update(x for x in oc[1] if x.startswith('@'))
                tope = marca_campo(reg, cn)
                # un registro, o una lista de registros, no lleva origen propio: lo llevan sus campos, que ya se revisaron
                # al armarlo; elegirlo con un dato reportado no vuelve reportados sus campos
                if tipo_campo.get((reg, cn)) and not fluye(tipo_campo[(reg, cn)]):
                    # salvo cuántos son, si los hizo «rango» con un número menos firme: contarlos sería contar ese número
                    hechos = max([int(x[1:]) for x in oc[1] if x[0] == '#'], default=0)
                    oc = (hechos, frozenset(x for x in oc[1] if not x.startswith(('~',))))
                if not revisar:
                    anotar_limite(oc, tope if tope is not None else 0)
                if revisar and cn in relojes and not reloj_valido(ce, cn, k == 'rec', reg):
                    errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                    f'«{cn}» es un reloj: solo avanza, con «x.{cn} + n» (n un número o constante que no sea negativo, o un nombre intermedio con esa suma), o empieza con una constante que no sea negativa en un registro nuevo; para volver a un día guardado (Deshacer), escribe «{cn}: f.{cn} como regreso», donde f es una foto cuyo «{cn}» solo se copia de otro reloj'))
                if revisar and tope is None and oc[0] == NIVEL['vencido']:
                    errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                    f'el campo «{cn}» no tiene marca y recibe un dato vencido: al leerlo se perdería la marca; '
                                    f'si de verdad guarda un dato vencido, escríbelo en el tipo («{cn}: Flotante vencido»)'))
                elif revisar and tope is None and oc[0] > 0:
                    errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                    f'el campo «{cn}» no tiene marca y recibe un dato {ORIGENES[oc[0]]}: al leerlo saldría medido; '
                                    f'márcalo en el tipo (escribe «{ORIGENES[oc[0]]}» después del tipo de «{cn}»), o si de verdad se contó, escribe «... como medido»'))
                elif revisar and tope is not None and oc[0] > tope:
                    errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                    f'el campo «{cn}» acepta datos hasta {ORIGENES[tope]}, y recibe uno {ORIGENES[oc[0]]}: '
                                    + ('es un dato vencido' + de_donde(oc) if oc[0] == NIVEL['vencido'] else f'márcalo «{ORIGENES[oc[0]]}» en el tipo de «{cn}», o, si de verdad se contó, escribe «... como medido» donde se cuenta')))
            return (0, frozenset())
        if k == 'llamada':
            nombre, args = e[1], e[2]
            oargs = [origen(a, env, revisar) for a in args]
            if nombre in fns:
                f = fns[nombre]
                topes = marcas.get(nombre, ({}, None))[0]
                for (pn, pt), oa in zip(f[2], oargs):
                    if revisar and pn in topes and oa[0] > NIVEL[topes[pn]]:
                        errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                        f'«{nombre}» acepta en «{pn}» datos hasta {topes[pn]}, y recibe uno {ORIGENES[oa[0]]}' + (de_donde(oa) if oa[0] == NIVEL['vencido'] else '')))
                    elif revisar and pn not in topes and pn in limites[nombre] and oa[0] > limites[nombre][pn]:
                        errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                        f'«{nombre}» guarda «{pn}» en un campo que acepta hasta {ORIGENES[limites[nombre][pn]]}, y recibe uno {ORIGENES[oa[0]]}'
                                        + (de_donde(oa) if oa[0] == NIVEL['vencido'] else ': marca el parámetro o el campo')))
                    if revisar and pn in por.get(nombre, {}):
                        m = revisar_por(por[nombre][pn], oa, f'«{pn}» de «{nombre}»')
                        if m:
                            errores.append((e[-1] if isinstance(e[-1], int) else 0, m))
                    for p2, campo in sorted(renueva[nombre]):
                        if p2 == pn and not revisar:
                            sigue(oa, actual[0], renueva, campo)
                        elif p2 == pn and '@' + campo in oa[1]:
                            errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                            f'«{nombre}» le pone fecha nueva a «{campo}» con lo que recibe en «{pn}», y aquí le llega un valor sacado del mismo «{campo}»: '
                                            f'eso le alarga la vida sin volver a calcularlo'))
                    for p2, dato in sorted(guarda[nombre]) if not revisar and actual[0] is not None else ():
                        if p2 == pn:
                            sigue(oa, actual[0], guarda, dato)
                            lleva.setdefault(dato, set()).update(x for x in oa[1] if x.startswith('@'))
                    if not revisar and pn in limites[nombre]:
                        anotar_limite(oa, limites[nombre][pn])
                nivel, pasan = resumen[nombre]
                usados = [oa for (pn, _), oa in zip(f[2], oargs) if pn in pasan]
                # lo que la función contó «como medido» deja de ser reportado, pero sigue siendo el mismo valor
                contados = [(0, frozenset(x if x.startswith(('@', '&')) else '&' + x for x in oa[1] if not x.startswith(('!', '~', '#'))))
                            for (pn, _), oa in zip(f[2], oargs) if '&' + pn in pasan]
                return unir((nivel, frozenset(x for x in pasan if x.startswith(('@', '!', '~', '#')))), *usados, *contados)
            if nombre == 'rango' and max(oa[0] for oa in oargs) > 0:
                return unir((0, frozenset(['#' + str(max(oa[0] for oa in oargs))])), *oargs)
            if nombre in ctor_marcas or nombre in eventos:
                for i, oa in enumerate(oargs):
                    tope = ctor_marcas.get(nombre, {}).get(i)
                    if tope is None and i in eventos.get(nombre, ()):
                        # el dato de un evento sin marca se lee medido: la pantalla no puede ofrecer ahí un dato reportado
                        if not revisar:
                            anotar_limite(oa, 0)
                        elif oa[0] > 0 and not solo_pruebas[0]:
                            errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                            f'el dato {i + 1} del evento «{nombre}» no tiene marca y recibe uno {ORIGENES[oa[0]]}: al atenderlo saldría medido; márcalo en el tipo del evento'))
                    if revisar and tope is not None and oa[0] > tope:
                        errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                        f'el dato {i + 1} de «{nombre}» acepta hasta {ORIGENES[tope]}, y recibe uno {ORIGENES[oa[0]]}'))
            return unir(*oargs)
        def ligar(env2, nombres, o):
            for x in nombres:
                if isinstance(x, str) and x != '_':
                    env2[x] = o
        if k == 'comp':
            cuerpo, var, fuente, filtro = e[1], e[2], e[3], e[5]
            of = origen(fuente, env, revisar)
            env2 = dict(env); ligar(env2, [var], of)
            if len(e) > 6 and isinstance(e[6], str):
                ligar(env2, [e[6]], of)
            # de cuántos elementos salen decide la fuente: su origen también cuenta
            claves = [origen(x[0] if isinstance(x, tuple) and x and isinstance(x[0], tuple) else x, env2, revisar) for x in (e[7] if len(e) > 7 and e[7] else ()) if isinstance(x, tuple)]
            return unir(of, *claves, origen(cuerpo, env2, revisar), origen(filtro, env2, revisar) if filtro else (0, frozenset()))
        if k == 'acum':
            estado, inicio, cuerpo, var, fuente = e[1:6]
            of = origen(fuente, env, revisar); oi = origen(inicio, env, revisar)
            env2 = dict(env); ligar(env2, [var], of); ligar(env2, [estado], oi)
            o = origen(cuerpo, env2, False)
            ligar(env2, [estado], unir(oi, o))
            return unir(of, oi, origen(cuerpo, env2, revisar))
        if k == 'pcomp':
            primero, pat, fuente, filtro = e[1:5]
            of = origen(fuente, env, revisar)
            env2 = dict(env); ligar_patron(env2, pat, of)
            return unir(of, origen(primero, env2, revisar), origen(filtro, env2, revisar) if filtro else (0, frozenset()))
        if k == 'par':
            primero, var, fuente, pos, fuente2, filtro = e[1:7]
            of = unir(origen(fuente, env, revisar), origen(fuente2, env, revisar) if isinstance(fuente2, tuple) else (0, frozenset()))
            env2 = dict(env); ligar(env2, [var, pos] if isinstance(pos, str) else [var], of)
            return unir(of, origen(primero, env2, revisar), origen(filtro, env2, revisar) if filtro else (0, frozenset()))
        if k == 'segun':
            oe = origen(e[1], env, revisar); os_ = [oe]
            for caso in e[2]:
                env2 = dict(env); ligar_patron(env2, caso[0], oe)
                os_ += [origen(x, env2, revisar) for x in caso[1:] if isinstance(x, tuple)]
            return unir(*os_)
        return unir(*[origen(x, env, revisar) for x in e[1:] if isinstance(x, tuple)])
    # funciones que solo usan las propiedades: arman datos de prueba y pueden poner fechas a mano
    def llamadas(e, out):
        if isinstance(e, tuple):
            if e[:1] == ('llamada',) and isinstance(e[1], str) and e[1] in fns:
                out.add(e[1])
            elif e[:1] == ('var',) and isinstance(e[1], str) and e[1] in fns:
                out.add(e[1])
            for x in e:
                llamadas(x, out)
        elif isinstance(e, str) and e in fns:
            out.add(e)
        return out
    def alcanza(raices):
        vistos, pend = set(), list(raices)
        while pend:
            x = pend.pop()
            if x not in vistos:
                vistos.add(x); pend += list(llamadas(fns[x][7], set()))
        return vistos
    de_pruebas = alcanza(llamadas(tuple(d for d in decl if d[0] in ('propiedad', 'busqueda')), set()))
    # las marcas de la firma nombran a su función, y eso no es usarla. Pero en un archivo sin página, a una regla
    # tampoco la usa nadie más que las propiedades: ahí, la que lleva marcas en su firma se revisa
    firmas = ('unidad_fn', 'origen_fn', 'vencido_por') if any(d[0] == 'anfitrion' for d in decl) else ()
    raices = llamadas(tuple(d for d in decl if d[0] not in ('propiedad', 'busqueda', 'fn') + firmas), set()) | (set(fns) - de_pruebas)
    prop_only = de_pruebas - alcanza(raices)
    # punto fijo de los resúmenes
    for _ in range(len(fns) + 2):
        cambio = False
        for n, f in fns.items():
            env = {pn: ((0, frozenset([pn])) if fluye(pt) else (0, frozenset())) for pn, pt in f[2]}
            antes = (dict(limites[n]), len(renueva[n]), len(guarda[n]), sum(map(len, lleva.values()))); actual[0] = n if n not in prop_only else None
            o = origen(f[7], env, False)
            actual[0] = None
            # un resultado marcado dice qué es lo que devuelve, como un campo: «-> Flotante supuesto» devuelve estimaciones,
            # aunque estén escritas a mano en una tabla
            tope_r = marcas.get(n, ({}, None))[1]
            if tope_r is not None and NIVEL[tope_r] > o[0]:
                o = (NIVEL[tope_r], o[1])
            if '' in por.get(n, {}):
                o = (o[0], o[1] | etiquetas_por(por[n]['']))
            if o != resumen[n] or (limites[n], len(renueva[n]), len(guarda[n]), sum(map(len, lleva.values()))) != antes:
                resumen[n] = o; cambio = True
        if not cambio:
            break
    llamadas_todas = llamadas(tuple(f[7] for f in fns.values()) + tuple(d for d in decl if d[0] not in ('fn', 'unidad_fn', 'origen_fn', 'vencido_por')), set())
    # en los datos iniciales, nada se contó ni se calculó después del primer día: si el modelo empieza
    # con el reloj en un día escrito, ninguna fecha escrita de un dato que vence puede pasarlo
    valores_const = {d[1]: d[3] for d in decl if d[0] == 'const'}
    def dia_escrito(x):
        if isinstance(x, tuple) and x[:1] == ('num',):
            return float(x[1])
        if isinstance(x, tuple) and x[:1] == ('var',) and x[1] in valores_const:
            return dia_escrito(valores_const[x[1]])
        return None
    def nodos(x):
        if isinstance(x, tuple):
            yield x
            for y in x:
                yield from nodos(y)
        elif isinstance(x, list):
            for y in x:
                yield from nodos(y)
    fechas_vig = {(r, f): cn for cn, (r, _, f) in vig.items()}
    recs_de = {nf: [x for x in nodos(f[7]) if x[:1] == ('rec',)] for nf, f in fns.items() if nf not in prop_only}
    # solo el reloj que abre los datos que vencen (al m.hoy): un modelo puede tener otros contadores
    hoy_inicial = [dia_escrito(ce) for rs in recs_de.values() for x in rs if x[1] in relojes_al
                   for cn, ce in x[2] if cn in relojes and dia_escrito(ce) is not None]
    h = min(hoy_inicial) if hoy_inicial else None
    for nf, rs in recs_de.items() if h is not None else ():
        f = fns[nf]
        for x in rs:
            for cn, ce in x[2]:
                v = dia_escrito(ce)
                if (x[1], cn) in fechas_vig and v is not None and v > h:
                    errores.append((x[-1] if isinstance(x[-1], int) else f[-1],
                                    f'«{cn}: {v:g}», la fecha de «{fechas_vig[(x[1], cn)]}», queda después del día en que empieza el modelo ({h:g}): '
                                    f'en los datos iniciales, todo se contó o se calculó ese día o antes'))
    # revisión: cada parámetro marcado vale su marca; uno sin marca, medido
    for n, f in fns.items():
        solo_pruebas[0] = n in prop_only
        topes, tope_ret = marcas.get(n, ({}, None))
        # un parámetro «vencido por x» trae vencidos de x; uno «vencido» a secas, de cualquier campo
        env = {pn: (NIVEL[topes[pn]] if pn in topes else 0,
                    etiquetas_por(por[n][pn]) if pn in por.get(n, {}) else frozenset(['~*']) if topes.get(pn) == 'vencido' else frozenset())
               for pn, _ in f[2]}
        # una función que solo usan las pruebas arma datos de prueba: como las propiedades, no se revisa su origen
        o = origen(f[7], env, n not in prop_only)
        if tope_ret is not None and o[0] > NIVEL[tope_ret] and n not in prop_only:
            errores.append((f[-1], f'«{n}» promete datos hasta {tope_ret}, y su resultado es {ORIGENES[o[0]]}' + (de_donde(o) if o[0] == NIVEL['vencido'] else '')))
        if n not in prop_only:
            sin = [pn for pn, mk in topes.items() if mk == 'vencido' and pn not in por.get(n, {})]
            def numerico(t):
                return bool(t) and (t[0] in ('Flotante', 'Entero') or (t[0] == 'Lista' and len(t) > 1 and numerico(t[1])))
            # una función que nadie llama no lleva datos a ningún lado (las de prueba, al quitar las propiedades)
            if tope_ret is None and o[0] == NIVEL['vencido'] and herramienta and numerico(f[3]) and n in llamadas_todas:
                cs = sorted(de_que(o) - {'*'})
                errores.append((f[-1], f'«{n}» no marca su resultado y le llegan datos vencidos: no dice de qué dato puede venir'
                                       + (f'; si de verdad trabaja con esos datos viejos, márcalo «vencido por {" o ".join(cs)}»' if cs else '')
                                       + '. Si alguno no debe entrar, ábrelo con «segun ... al» y usa la rama Vigente'))
            if tope_ret == 'vencido' and '' not in por.get(n, {}):
                cs = sorted(de_que(o) - {'*'})
                errores.append((f[-1], f'«{n}» marca su resultado «vencido» y no dice de qué dato puede venir'
                                       + (f': si de verdad trabaja con esos datos viejos, escribe «vencido por {" o ".join(cs)}»; si alguno no debe entrar, ábrelo con «segun ... al»' if cs else
                                          f': no le llega ningún dato vencido; márcalo «{ORIGENES[o[0]]}»' if o[0] < NIVEL['vencido'] else
                                          ': escribe «vencido por» y el campo')
                                       + ', para que otro dato vencido no entre sin aviso'))
            for pn in sin:
                errores.append((f[-1], f'«{n}» marca «{pn}» como «vencido» y no dice de qué dato puede venir: escribe «vencido por» y el campo'))
        if '' in por.get(n, {}) and n not in prop_only:
            m = revisar_por(por[n][''], o, f'el resultado de «{n}»')
            if m:
                errores.append((f[-1], m))
    errores[:0] = errores_por
    for d in decl:
        if d[0] in ('propiedad', 'busqueda'):
            # las propiedades arman datos de prueba a mano: no se les revisan los topes
            env = {v: (0, frozenset()) for v, _ in d[2]}
            origen(d[3], env, False)
    fechas = {}
    def juntar_fechas(e):
        if isinstance(e, tuple):
            if e and e[0] == 'vigencia_segun' and isinstance(e[3], tuple) and e[3][:1] == ('var',):
                fechas.setdefault(e[3][1], e[-1])
            elif e and e[0] == 'vigencia_segun' and isinstance(e[3], tuple) and (e[3][:1] == ('campo',) or (e[3][:2] == ('bin', '+') and e[3][2][:1] == ('campo',))):
                h = e[3] if e[3][0] == 'campo' else e[3][2]
                if h[2] in relojes:
                    fechas.setdefault('el reloj ' + str(reg_de.get(id(h), '?')) + '.' + h[2], e[-1])
            for x in e:
                juntar_fechas(x)
    juntar_fechas(tuple(decl))
    if len(fechas) > 1:
        (a, _), (b, nb) = sorted(fechas.items(), key=lambda kv: kv[1])[:2]
        errores.append((nb, f'«segun ... al» abre datos con «{a}» y con «{b}»: todas las aperturas usan la misma fecha de hoy, o un dato vencido pasaría por vigente con la otra'))
    vistos, out = set(), []
    for x in errores:
        if x not in vistos:
            vistos.add(x); out.append(x)
    return out


def vigencias_de(decl):
    """campo -> (registro, días, campo de la fecha), de las declaraciones «vale N dias desde fecha»."""
    out = {}
    for d in decl:
        if d[0] == 'vigencia':
            for campo, dias, fecha, n in d[2]:
                if campo in out and out[campo][0] != d[1]:
                    raise ErrorCompilacion(f'línea {n}: «{campo}» ya tiene vigencia en {out[campo][0]}; usa otro nombre de campo')
                out[campo] = (d[1], dias, fecha)
    return out


def desarmar_vigencia(e, vig):
    """segun m.demanda al hoy → si (hoy - m.calculada) <= 30 entonces (d = ...; vigente) sino (d = ...; dias = ...; vencido)."""
    _, obj, campo, hoy, (nv, cv), (nd, cd), n = e
    _, dias, fecha = vig[campo]
    valor = ('campo', obj, campo, n, 'libre')
    edad = ('bin', '-', hoy, ('campo', obj, fecha, n), n)
    def rama(asignas, cuerpo):
        resto = cuerpo[1] if cuerpo[0] == 'bloque' else (cuerpo,)
        return ('bloque', tuple(asignas) + tuple(resto))
    return ('si', ('bin', '<=', edad, dias, n),
            rama([('asigna', nv[0], valor, n)], cv),
            rama([('asigna', nd[0], valor, n), ('asigna', nd[1], edad, n)], cd), n)
