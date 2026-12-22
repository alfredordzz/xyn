"""Etapa 3, tipos y efectos: el verificador."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .diagnosticos import AVISOS, AVISOS_SUAVES, Diagnostico
from .entrada import analizar_entradas, trae_conteo
from .lexico import ErrorCompilacion, Linea
from .origen import analizar_origenes, desarmar_vigencia, vigencias_de
from .referencias import analizar_referencias
from .sintaxis import texto_expr
from .unidades import MARCAS, MARCAS_COMO, analizar_enteras, analizar_unidades

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['Verificador', 'caso_suelto', 'dividir', 'leer_numeros', 'nombre_tipo']


# ---------------------------------------------------------------- tipos y efectos
DEC, TXT, BOOL, NADA = ('Decimal',), ('Texto',), ('Bool',), ('Nada',)
FLO, NUM = ('Flotante',), ('N',)      # NUM: el tipo numérico que declara el módulo
COMODIN = ('?',)
VALORES = {'Decimal', 'Flotante', 'Texto', 'N'}   # tipos que un «segun» separa por valores literales


def dividir(a, b):
    # entre cero, un Flotante da lo mismo que en JavaScript (infinito o NaN), no un error del intérprete
    if isinstance(a, float) and isinstance(b, float) and b == 0:
        if a == 0 or a != a:
            return float('nan')
        return math.copysign(float('inf'), a) * math.copysign(1.0, b)
    return a / b


def linea_de(e):
    # la línea de un nodo: el primer número de línea que aparezca en él
    if isinstance(e, tuple):
        if len(e) > 1 and isinstance(e[-1], int) and not isinstance(e[-1], bool):
            return e[-1]
        for x in e:
            n = linea_de(x)
            if n:
                return n
    return 0


def caso_suelto(pat, ctores):
    # en «x es Caso», un caso sin paréntesis vale traiga o no datos
    if pat[0] == 'nombre' and pat[1] in ctores:
        return ('ctorx', pat[1])
    if pat[0] == 'alt':
        return ('alt', tuple(caso_suelto(p, ctores) for p in pat[1]))
    return pat


def ver_literal(e):
    if e[0] == 'str':
        return '"' + e[1] + '"'
    if e[0] == 'neg':
        return '-' + ver_literal(e[1])
    return str(e[1])


def libres_de(pat, ctores):
    # nombres que un patrón ataría a un dato
    if pat[0] == 'nombre':
        return pat[1] not in ctores and pat[1] != '_'
    if pat[0] == 'ctor':
        return any(libres_de(p, ctores) for p in pat[2])
    if pat[0] in ('ok', 'error'):
        return libres_de(pat[1], ctores)
    return pat[0] == 'plista'
BUILTINS = {  # nombre: (parámetros, retorno, efectos)
    'mostrar': ((TXT,), NADA, ('escribe',)),
    'texto': ((NUM,), TXT, ()),
    'raiz': ((NUM,), NUM, ()),
    'abs': ((NUM,), NUM, ()),
    'min': ((NUM, NUM), NUM, ()),
    'max': ((NUM, NUM), NUM, ()),
    'acotar': ((NUM, NUM, NUM), NUM, ()),
    'techo': ((NUM,), NUM, ()),
    'piso': ((NUM,), NUM, ()),
    'redondear': ((NUM, NUM), NUM, ()),
    'flotante': ((DEC,), FLO, ()),
    'decimal': ((FLO,), DEC, ()),
}


def leer_numeros(fuente):
    m = re.search(r'^\s*#\s*(numeros|números|zahlen|numbers)\s*:\s*(\w+)', fuente, re.M)
    if not m:
        return 'decimal'
    v = m.group(2).lower()
    return {'gleitkomma': 'flotante', 'dezimal': 'decimal', 'float': 'flotante'}.get(v, v)


def nombre_tipo(t):
    if t is None:
        return 'sin tipo'
    if len(t) == 1:
        return t[0]
    return f'{t[0]}[' + ', '.join(nombre_tipo(x) for x in t[1:]) + ']'


def compatible(a, b):
    if a == COMODIN or b == COMODIN or a is None or b is None:
        return True
    if a[0] != b[0] or len(a) != len(b):
        return False
    return all(compatible(x, y) for x, y in zip(a[1:], b[1:]))


def unir(a, b):
    if a == COMODIN or a is None:
        return b
    if b == COMODIN or b is None:
        return a
    if len(a) > 1 and len(a) == len(b):
        return (a[0],) + tuple(unir(x, y) for x, y in zip(a[1:], b[1:]))
    return a


class Verificador:
    def __init__(self, decl, registro):
        self.registro = registro
        self.numeros = next((d[1] for d in decl if d[0] == 'numeros'), 'decimal')
        self.NUM = FLO if self.numeros == 'flotante' else DEC
        self.tipos = {d[1]: d[2] for d in decl if d[0] == 'tipo'}
        self.nombre_actualizar = next((dict(d[1]).get('actualizar') for d in decl if d[0] == 'anfitrion'), None)
        # funciones que solo usan las propiedades: arman datos de prueba y no declaran «cuenta» ni «regresa»
        cuerpos = {d[1]: d[7] for d in decl if d[0] == 'fn'}
        def llamadas_de(e, out):
            if isinstance(e, tuple):
                if e[:1] == ('llamada',) and isinstance(e[1], str) and e[1] in cuerpos:
                    out.add(e[1])
                for x in e:
                    llamadas_de(x, out)
            return out
        def alcanza_de(raices):
            vistos, pend = set(), list(raices)
            while pend:
                x = pend.pop()
                if x not in vistos:
                    vistos.add(x); pend += list(llamadas_de(cuerpos[x], set()))
            return vistos
        de_props = alcanza_de(llamadas_de(tuple(d for d in decl if d[0] in ('propiedad', 'busqueda')), set()))
        anf_fns = {v for d in decl if d[0] == 'anfitrion' for k, v in d[1] if isinstance(v, str) and v in cuerpos}
        raices = anf_fns | (set(cuerpos) - de_props) if anf_fns else set(cuerpos) - de_props
        self.solo_pruebas = de_props - alcanza_de(raices)
        self.ctor_args = {c: a for d in decl if d[0] == 'tipo' for c, a in zip(d[2], d[4])}
        self.ctor_tipo = {c: t for t, cs in self.tipos.items() for c in cs}
        self.fns = {d[1]: d for d in decl if d[0] == 'fn'}
        # una entrada es una función de los renglones de un archivo al evento que entrega
        for d in decl:
            if d[0] == 'entrada' and d[1] not in self.fns:
                ev = next((dict(x[1]).get('evento') for x in decl if x[0] == 'anfitrion'), None)
                # si trae la fecha de un conteo, recibe también el reloj: nadie cuenta mañana
                con_hoy = trae_conteo(decl, d)
                self.fns[d[1]] = ('fn', d[1], ((('hoy', FLO),) if con_hoy else ()) + (('renglones', ('Lista', TXT)),), ev or COMODIN, (), None, None, ('bloque', ()), d[-1])
        self.registros = {d[1]: dict(d[2]) for d in decl if d[0] == 'registro'}
        self.vig = vigencias_de(decl)
        # campos que pueden faltar: «seguridad: Flotante pz o falta»
        self.faltas = {(d[1], c) for d in decl if d[0] == 'falta_campos' for c in d[2]}
        self.consts = {d[1]: d[2] for d in decl if d[0] == 'const'}
        self.const_neg = {d[1] for d in decl if d[0] == 'const' and isinstance(d[3], tuple) and
                          (d[3][:1] == ('neg',) or (d[3][:1] == ('num',) and float(d[3][1]) < 0))}
        ev = next((dict(d[1]).get('evento') for d in decl if d[0] == 'anfitrion'), None)
        self.evento = ev if ev else TXT
        self.errores = []; self.columnas = []
        self.revisiones = []
        self.inferidos = {}
        self.ef_inferidos = {}
        self.dinamicos = []
        self.reg_de = {}
        self.relojes = {c for d in decl if d[0] == 'reloj_campos' for c in d[2]}
        self.revisar_hoy(decl)

    def revisar_hoy(self, decl):
        # «segun x.dato al HOY»: HOY tiene que ser una constante del programa, no un nombre local que la tape:
        # si no, «HOY = m.calculada» haría pasar por vigente cualquier dato.
        def nodos(e):
            if isinstance(e, tuple):
                yield e
                for y in e:
                    yield from nodos(y)
        for d in decl:
            if d[0] not in ('fn', 'propiedad', 'busqueda'):
                continue
            locales = set()
            if d[0] == 'fn':
                locales |= {pn for pn, _ in d[2]}
            else:
                locales |= {v for v, _ in d[2]}
            for x in nodos(d):
                if x and x[0] == 'asigna' and isinstance(x[1], str):
                    locales.add(x[1])
                elif x and x[0] in ('comp', 'par', 'acum', 'pcomp') and len(x) > 2 and isinstance(x[2], str):
                    locales.add(x[2])
                elif x and x[0] == 'nombre' and isinstance(x[1], str):
                    locales.add(x[1])
            for x in nodos(d):
                if x and x[0] == 'vigencia_segun':
                    hoy = x[3]
                    # «al m.hoy + n» pregunta por un día que viene (n un número o constante no negativos): es más estricto que hoy
                    if hoy[0] == 'bin' and hoy[1] == '+' and ((hoy[3][0] == 'num' and float(hoy[3][1]) >= 0) or
                            (hoy[3][0] == 'var' and hoy[3][1] in self.consts and hoy[3][1] not in locales and hoy[3][1] not in self.const_neg)):
                        hoy = hoy[2]
                    es_reloj = hoy[0] == 'campo' and len(hoy) < 5 and hoy[2] in self.relojes and hoy[1][:1] == ('var',)
                    if not (es_reloj or (hoy[0] == 'var' and hoy[1] in self.consts and hoy[1] not in locales)):
                        # decir cuál de las tres cosas falló, no las tres juntas
                        h0 = x[3]
                        if h0[0] == 'bin' and h0[1] in ('+', '-'):
                            sumado = texto_expr(h0[3])
                            if h0[1] == '-' or (h0[3][0] == 'num' and float(h0[3][1]) < 0) or (h0[3][0] == 'var' and h0[3][1] in self.const_neg):
                                msg = f'«al» solo pregunta por hoy o por un día que viene: restar o sumar un número negativo ({sumado}) haría pasar por vigente un dato vencido'
                            elif h0[3][0] == 'var' and h0[3][1] in locales:
                                msg = f'«al» suma al reloj «{sumado}», que es un nombre local: escribe el número o una constante del programa, para que se vea que no es negativo'
                            else:
                                msg = f'«al» suma al reloj «{sumado}»: solo se puede sumar un número escrito o una constante del programa que no sean negativos'
                        elif hoy[0] == 'var' and hoy[1] in locales:
                            msg = f'«al {hoy[1]}» usa un nombre local: abre el dato con el reloj del modelo (como m.hoy) o con una constante del programa, como HOY'
                        elif hoy[0] == 'llamada':
                            msg = f'«al» lee la fecha de una llamada ({texto_expr(hoy)}): lee el reloj del modelo que llega como parámetro, como m.hoy'
                        else:
                            msg = 'la fecha de «segun ... al» tiene que ser una constante del programa (como HOY) o un campo declarado «reloj» (como m.hoy): con otra fecha cualquier dato pasaría por vigente'
                        self.err(x[6], msg)

    def campo_que_falta(self, ce, env, ret):
        tobj, _ = self.expr(ce[1], env, ret)
        return tobj not in (None, COMODIN) and (tobj[0], ce[2]) in self.faltas

    def efecto_renovar(self, reg, campo, valor=None):
        # contar (como medido) es «cuenta» aunque el campo sea supuesto: el husillo se lee al cerrar el mantenimiento
        if isinstance(valor, tuple) and valor[:1] == ('como',) and valor[2] == 'medido':
            return 'cuenta'
        supuestos = {(d[1], c) for d in self.decl_todo if d[0] == 'origen_campos' for c, o in d[2] if o == 'supuesto'}
        return 'recalcula' if (reg, campo) in supuestos else 'cuenta'

    def err(self, n, msg):
        self.errores.append(f'línea {n}: {msg}')
        # las columnas de lo que se marca, si se saben: los diagnósticos ponen la marca justo debajo
        self.columnas.append((n.desde, n.hasta) if isinstance(n, Linea) and n.desde is not None else None)

    def numerico(self, t):
        return t is None or t == COMODIN or t in (DEC, FLO)

    def mezcla(self, ta, tb, op, n):
        if ta in (DEC, FLO) and tb in (DEC, FLO) and ta != tb:
            self.err(n, f'{op} mezcla Decimal con Flotante; convierte uno de los dos con decimal(...) o flotante(...)')

    def inferir_retornos(self):
        for _ in range(2):
            for nombre, f in list(self.fns.items()):
                if f[3] is None:
                    env = dict(self.consts); env.update({pn: pt for pn, pt in f[2]})
                    errores = list(self.errores)
                    t, ef = self.expr(f[7], env, None)
                    self.errores = errores
                    self.inferidos[nombre] = t
                if f[4] is None:
                    env = dict(self.consts); env.update({pn: pt for pn, pt in f[2]})
                    errores = list(self.errores)
                    _, ef = self.expr(f[7], env, f[3])
                    self.errores = errores
                    self.ef_inferidos[nombre] = tuple(sorted(ef))

    def verificar(self, decl):
        self.decl_todo = decl
        self.inferir_retornos()
        for d in decl:
            if d[0] == 'fn':
                self.fn(d)
            elif d[0] == 'const':
                t, _ = self.expr(d[3], dict(self.consts), None)
                if not compatible(t, d[2]):
                    self.err(d[4], f'la constante «{d[1]}» declara {nombre_tipo(d[2])} y vale {nombre_tipo(t)}')
            elif d[0] == 'anfitrion':
                self.anfitrion(dict(d[1]), d[2])
            elif d[0] in ('propiedad', 'busqueda'):
                self.en_propiedad = True
                env = dict(self.consts)
                for v, tv in d[2]:
                    if tv[0] == 'Rango':
                        for lim in tv[2:]:
                            tl, _ = self.expr(lim, dict(self.consts), None)
                            if tl not in (None, COMODIN, self.NUM, DEC, FLO):
                                self.err(d[4], f'«{v}»: los límites de «entre» deben ser números')
                        if tv[1] not in (DEC, FLO, ('N',)):
                            self.err(d[4], f'«{v}»: «entre» solo se usa con variables numéricas')
                        tv = tv[1]
                    if tv == ('Recorrido',):
                        anf = next((dict(x[1]) for x in decl if x[0] == 'anfitrion'), None)
                        if anf is None or 'evento' not in anf:
                            self.err(d[4], f'«{v}: Recorrido» necesita un módulo con anfitrión: un recorrido son clics sobre lo que la herramienta dibuja')
                            tv = ('Lista', COMODIN)
                        else:
                            tv = ('Lista', anf['evento'])
                    env[v] = tv
                t, _ = self.expr(d[3], env, None)
                if not compatible(t, BOOL):
                    self.err(d[4], f'la propiedad «{d[1]}» debe ser Bool y es {nombre_tipo(t)}')
                self.en_propiedad = False
        for n, msg in analizar_entradas(decl):
            self.err(n, msg)
        etapa = [0] * len(self.errores)          # tipos
        for n, msg in analizar_origenes(decl, self.vig, self.reg_de):
            self.err(n, msg)
        self.revisar_marcas(decl)
        etapa += [2] * (len(self.errores) - len(etapa))     # origen y marcas
        self.conversiones_resueltas = {}
        for n, msg in analizar_unidades(decl, self.reg_de, self.solo_pruebas, self.conversiones_resueltas):
            self.err(n, msg)
        for n, msg in analizar_enteras(decl, self.reg_de, self.solo_pruebas):
            self.err(n, msg)
        for n, msg in analizar_referencias(decl):
            self.err(n, msg)
        etapa += [1] * (len(self.errores) - len(etapa))     # unidades
        if self.errores:
            # en el orden del programa; en un mismo renglón, primero la causa: tipos, luego unidades, luego origen.
            # Un número con la unidad mal puesta también parece un dato que no se contó, y el error de fondo es el primero
            def clave(i):
                m = re.match(r'línea (\d+):', self.errores[i])
                n = int(m.group(1)) if m and int(m.group(1)) > 0 else 10 ** 9
                # un número escrito sin unidad o una conversión sin prueba no cambian ningún valor: van al final
                forma = Diagnostico(0, re.sub(r'^línea \d+: ', '', self.errores[i])).codigo in AVISOS
                return (forma, n, etapa[i], i)
            orden = sorted(range(len(self.errores)), key=clave)
            vistos, textos, columnas = set(), [], []
            for i in orden:
                if self.errores[i] not in vistos:
                    vistos.add(self.errores[i]); textos.append(self.errores[i]); columnas.append(self.columnas[i])
            # los avisos (un número escrito sin su unidad, una conversión sin prueba) no cambian ningún valor:
            # en un programa suelto se dicen y el programa compila; en una herramienta (con anfitrión) bloquean
            cods = [Diagnostico(0, re.sub(r'^línea \d+: ', '', t)).codigo for t in textos]
            avisos = [c in AVISOS for c in cods]
            herramienta = any(d[0] == 'anfitrion' for d in decl)
            # una propiedad sin ancla (XP01) es una prueba débil, no un valor equivocado: se dice y no bloquea nunca
            if all(avisos) and (not herramienta or all(c in AVISOS_SUAVES for c in cods)):
                self.avisos = list(zip(textos, columnas))
                return self.revisiones
            error = ErrorCompilacion('\n'.join(textos))
            error.columnas = columnas
            raise error
        return self.revisiones

    def revisar_marcas(self, decl):
        # «cuenta» y «regresa» solo pueden llegar a actualizar por las ramas de los eventos que el anfitrión nombra
        anf = next((dict(d[1]) for d in decl if d[0] == 'anfitrion'), None)
        if not anf or anf.get('actualizar') not in self.fns:
            return
        f = self.fns[anf['actualizar']]
        permitidos = {m: set(anf.get(m, ())) for m in MARCAS}
        tipos_ev = {c for d in decl if d[0] == 'tipo' and anf.get('evento') and d[1] == anf['evento'][0] for c in d[2]}
        for m, evs in permitidos.items():
            for ev in sorted(evs - tipos_ev):
                self.err(f[-1], f'el anfitrión deja «{m}» al evento «{ev}», y el evento no tiene ese caso')
        relojes = {(d[1], c) for d in decl if d[0] == 'reloj_campos' for c in d[2]}
        modelo = anf.get('modelo', ('',))[0]
        # volver al inicio solo regresa el día si el modelo tiene reloj
        inicio = anf.get('inicio') if any(r == modelo for r, _ in relojes) else None
        consts = {d[1] for d in decl if d[0] == 'const'}
        fechas_vig = {(reg, fecha) for campo, (reg, _, fecha) in self.vig.items()}
        def escrito(ce):
            return isinstance(ce, tuple) and (ce[:1] == ('num',) or (ce[:1] == ('neg',) and ce[1][:1] == ('num',)) or (ce[:1] == ('var',) and ce[1] in consts))
        def reinicia(e):
            # armar el modelo con un día escrito es volver a empezar el calendario: regresa el día
            if e[:1] == ('rec',) and e[1] == modelo:
                for cn, ce in e[2]:
                    if (modelo, cn) in relojes and escrito(ce):
                        return True
            # volver a armar un dato que vence con su día escrito (los datos iniciales) también es volver atrás:
            # renueva el dato sin contarlo, como si el tiempo no hubiera pasado
            if e[:1] == ('rec',):
                for cn, ce in e[2]:
                    if (e[1], cn) in fechas_vig and escrito(ce):
                        return True
            return False
        def marcas(e, vistos):
            out = set()
            if isinstance(e, tuple):
                if e[:1] == ('como',) and e[2] in MARCAS_COMO:
                    out.add(MARCAS_COMO[e[2]])
                if reinicia(e):
                    out.add('regresa')
                if e[:1] == ('llamada',) and isinstance(e[1], str) and e[1] in self.fns and e[1] not in vistos:
                    g = self.fns[e[1]]
                    out |= set(g[4] or ()) & MARCAS
                    if e[1] == inicio:
                        out.add('regresa')          # volver al inicio regresa el día
                    else:
                        out |= marcas(g[7], vistos | {e[1]}) & {'regresa'} if reinicia_en(e[1]) else set()
                for x in e:
                    out |= marcas(x, vistos)
            return out
        memo_rein = {}
        def reinicia_en(nombre, vistos=()):
            # si una función, o alguna que llama, vuelve al inicio o arma el modelo con un día escrito
            if nombre in memo_rein:
                return memo_rein[nombre]
            if nombre in vistos or nombre not in self.fns:
                return False
            res = False
            def recorre(e):
                nonlocal res
                if res or not isinstance(e, tuple):
                    return
                if reinicia(e) or (e[:1] == ('llamada',) and e[1] == inicio):
                    res = True; return
                if e[:1] == ('llamada',) and isinstance(e[1], str) and e[1] in self.fns and reinicia_en(e[1], vistos + (nombre,)):
                    res = True; return
                for x in e:
                    recorre(x)
            recorre(self.fns[nombre][7])
            memo_rein[nombre] = res
            return res
        # la herramienta no llama a actualizar: sería una puerta para que cualquier evento cuente o regrese el día
        def llama(e, nombre):
            if isinstance(e, tuple):
                if e[:1] == ('llamada',) and e[1] == nombre:
                    return True
                return any(llama(x, nombre) for x in e)
            return False
        alcanzables, pend = set(), [anf.get(k) for k in ('inicio', 'actualizar', 'dibujar') if anf.get(k) in self.fns]
        while pend:
            x = pend.pop()
            if x in alcanzables:
                continue
            alcanzables.add(x)
            def junta(e):
                if isinstance(e, tuple):
                    if e[:1] == ('llamada',) and isinstance(e[1], str) and e[1] in self.fns:
                        pend.append(e[1])
                    for y in e:
                        junta(y)
            junta(self.fns[x][7])
        for x in sorted(alcanzables):
            if llama(self.fns[x][7], anf['actualizar']):
                self.err(self.fns[x][-1], f'«{x}» llama a «{anf["actualizar"]}»: dentro de la herramienta, cada evento llega una sola vez y por el anfitrión; '
                                          f'llamar a «{anf["actualizar"]}» con otro evento le saltaría sus permisos')
        cuerpo = f[7]
        while cuerpo[:1] == ('bloque',) and len(cuerpo[1]) == 1:
            cuerpo = cuerpo[1][0]
        evp = f[2][1][0] if len(f[2]) > 1 else None
        def nombres_pat(p):
            if p[0] in ('ctor', 'ctorx', 'nombre'):
                return {p[1]}
            if p[0] == 'alt':
                return set().union(*(nombres_pat(q) for q in p[1]))
            return {'_'}
        if cuerpo[:1] == ('segun',) and cuerpo[1][:2] == ('var', evp):
            ramas = cuerpo[2]
        else:
            ramas = ((('nombre', '_'), cuerpo),)
        # cargar un archivo no hace pasar los días: el reloj de quien carga se queda donde estaba
        def adelanta(e, vistos):
            if not isinstance(e, tuple):
                return False
            if e[:1] in (('rec',), ('con',)):
                reg = e[1] if e[0] == 'rec' else self.reg_de.get(id(e))
                for cn, v in e[2]:
                    if (reg, cn) in relojes and v[:1] != ('campo',):
                        return True
            if e[:1] == ('llamada',) and isinstance(e[1], str) and e[1] in self.fns and e[1] not in vistos and e[1] != inicio:
                vistos.add(e[1])
                if adelanta(self.fns[e[1]][7], vistos):
                    return True
            return any(adelanta(x, vistos) for x in e)
        de_archivo = {d[2]: d for d in decl if d[0] == 'entrada'}
        for pat, rama in ramas:
            usa = marcas(rama, set())
            for ev in sorted(nombres_pat(pat) & set(de_archivo)):
                if adelanta(rama, set()):
                    self.err(f[-1], f'el evento «{ev}» llega de un archivo y mueve el reloj: un archivo no adelanta el reloj, eso lo hace otro evento')
            for ev in sorted(nombres_pat(pat)):
                for m in sorted(usa):
                    if ev not in permitidos[m]:
                        verbo = {'cuenta': 'decir que algo se contó', 'regresa': 'regresar el día', 'recalcula': 'recalcular una estimación'}[m]
                        self.err(f[-1], f'el evento «{ev}» llega a «{m}» ({verbo}), y el anfitrión no se lo deja: '
                                        f'escribe «{m}: {ev}» en el anfitrión si de verdad le toca, o quita la llamada de esa rama')

    def anfitrion(self, c, n):
        falta = [k for k in ('modelo', 'evento', 'inicio', 'actualizar', 'dibujar') if k not in c]
        if falta:
            self.err(n, f'al anfitrión le falta: {", ".join(falta)}')
            return
        M, E = c['modelo'], c['evento']
        firmas = {'inicio': ((), M), 'actualizar': ((M, E), M), 'dibujar': ((M,), ('Lista', ('Figura',)))}
        for clave, (params, ret) in firmas.items():
            f = self.fns.get(c[clave])
            if f is None:
                self.err(n, f'el anfitrión nombra «{c[clave]}» como {clave}, y no existe')
                continue
            pts = tuple(pt for _, pt in f[2])
            if len(pts) != len(params) or not all(compatible(a, b) for a, b in zip(pts, params)) or not compatible(f[3], ret):
                esperado = '(' + ', '.join(nombre_tipo(p) for p in params) + ') -> ' + nombre_tipo(ret)
                self.err(n, f'«{c[clave]}» debe tener la forma {esperado} para servir como {clave}')
            efs = f[4] if f[4] is not None else self.ef_inferidos.get(c[clave], ())
            if clave == 'actualizar':
                efs = [x for x in efs if x not in MARCAS]
            if efs:
                self.err(n, f'«{c[clave]}» tiene efectos ({", ".join(efs)}); en la frontera, solo el anfitrión los tiene')
        self.frontera = c

    def fn(self, d):
        _, nombre, params, ret, efectos, req, aseg, cuerpo, n = d
        if self.registro == 'produccion':
            for pn, pt in params:
                if pt is None:
                    self.err(n, f'registro de producción: el parámetro «{pn}» de «{nombre}» necesita tipo')
            if ret is None:
                self.err(n, f'registro de producción: «{nombre}» necesita tipo de retorno')
            if efectos is None:
                self.err(n, f'registro de producción: «{nombre}» debe declarar sus efectos')
        env = dict(self.consts); env.update({pn: pt for pn, pt in params})
        if req is not None:
            t, _ = self.expr(req, env, ret)
            if not compatible(t, BOOL):
                self.err(n, f'«requiere» de «{nombre}» debe ser Bool')
        t, usados = self.expr(cuerpo, dict(env), ret)
        if ret is not None and not compatible(t, ret):
            pista = ''
            if t and t[0] == 'Resultado' and ret[0] != 'Resultado':
                pista = '; un Resultado puede ser un error: atiéndelo con segun o propágalo con ?'
            self.err(n, f'«{nombre}» declara {nombre_tipo(ret)} pero su cuerpo da {nombre_tipo(t)}{pista}')
        if aseg is not None:
            env2 = dict(env)
            env2['resultado'] = ret[1] if ret and ret[0] == 'Resultado' else ret
            t2, _ = self.expr(aseg, env2, ret)
            if not compatible(t2, BOOL):
                self.err(n, f'«asegura» de «{nombre}» debe ser Bool')
        if efectos is not None:
            sobran = sorted(set(usados) - set(efectos) - (MARCAS if nombre in self.solo_pruebas else set()))
            if sobran:
                decl = 'ninguno' if not efectos else ', '.join(efectos)
                self.err(n, f'«{nombre}» declara efectos: {decl}, pero usa: {", ".join(sobran)}')
        self.revisiones.append(nombre)

    def expr(self, e, env, ret):
        k = e[0]
        if k == 'falta':
            self.err(e[1], '«Falta» solo va como valor de un campo marcado «o falta»: un dato que falta no entra a una cuenta, una lista ni una función')
            return COMODIN, set()
        if k == 'es_falta':
            t, ef = self.expr(e[1], env, ret)
            tobj, _ = self.expr(e[1][1], env, ret)
            if tobj not in (None, COMODIN) and tobj[0] in self.registros and (tobj[0], e[1][2]) not in self.faltas:
                # sin la marca, «Hay» atraparía cualquier valor y la rama «Falta» nunca se usaría
                self.err(e[2], f'«{e[1][2]}» de {tobj[0]} no está marcado «o falta»: la rama Falta nunca se usaría. '
                               f'Márcalo en el tipo si de verdad puede no saberse, o léelo directamente')
            return BOOL, ef
        if k == 'num':
            return self.NUM, set()
        if k == 'str':
            return TXT, set()
        if k == 'bool':
            return BOOL, set()
        if k == 'var':
            if e[1] in env:
                return env[e[1]], set()
            if e[1] in self.ctor_tipo:
                return (self.ctor_tipo[e[1]],), set()
            if e[1] == 'Falta':
                self.err(e[2], '«Falta» solo existe en un programa con algún campo marcado «o falta»: márcalo en el tipo si de verdad puede no saberse')
            else:
                self.err(e[2], f'nombre desconocido «{e[1]}»')
            return COMODIN, set()
        if k in ('ok', 'error'):
            t, ef = self.expr(e[1], env, ret)
            return (('Resultado', t, COMODIN) if k == 'ok' else ('Resultado', COMODIN, t)), ef
        if k == 'convierte':
            t, ef = self.expr(e[1], env, ret)
            if not self.numerico(t):
                self.err(e[3], f'«como {e[2]}» convierte un número, y esto es {nombre_tipo(t)}')
            return t, ef
        if k == 'como':
            t, ef = self.expr(e[1], env, ret)
            if not self.numerico(t):
                self.err(e[3], f'«como {e[2]}» cambia el origen de un número, y esto es {nombre_tipo(t)}')
            # decir que algo se contó o regresar el día son efectos: se declaran y el anfitrión dice en qué evento
            marca = MARCAS_COMO.get(e[2])
            return t, (set(ef) | {marca}) if marca else ef
        if k == 'neg':
            t, ef = self.expr(e[1], env, ret)
            if not self.numerico(t):
                self.err(e[2], f'no se puede negar un {nombre_tipo(t)}')
            return (t if self.numerico(t) and t not in (None, COMODIN) else self.NUM), ef
        if k == 'no':
            t, ef = self.expr(e[1], env, ret)
            return BOOL, ef
        if k == 'bin':
            op, a, b, n = e[1:]
            ta, ea = self.expr(a, env, ret)
            tb, eb = self.expr(b, env, ret)
            ef = ea | eb
            if op in ('+', '-', '*', '/'):
                for t in (ta, tb):
                    if not self.numerico(t):
                        pista = (' (es un Resultado: usa ? o segun)' if t and t[0] == 'Resultado'
                                 else ' (los textos se unen con ++)' if op == '+' and t == TXT else '')
                        self.err(n, f'la operación {op} necesita un número y recibió {nombre_tipo(t)}{pista}')
                self.mezcla(ta, tb, op, n)
                return (ta if ta not in (None, COMODIN) and self.numerico(ta) else tb if tb not in (None, COMODIN) else self.NUM), ef
            if op == '++' and ((ta and ta[0] == 'Lista') or (tb and tb[0] == 'Lista')):
                if not compatible(ta, tb):
                    self.err(n, f'++ no puede unir {nombre_tipo(ta)} con {nombre_tipo(tb)}')
                return unir(ta, tb), ef
            if op == '++':
                for t in (ta, tb):
                    if not compatible(t, TXT):
                        self.err(n, f'++ une textos y recibió {nombre_tipo(t)}')
                return TXT, ef
            if op in ('y', 'o'):
                return BOOL, ef
            if op in ('==', '!='):
                if not compatible(ta, tb):
                    self.err(n, f'no se puede comparar {nombre_tipo(ta)} con {nombre_tipo(tb)}')
                return BOOL, ef
            if ta == TXT or tb == TXT:
                # textos: se comparan por el orden de sus caracteres, el mismo de `por`
                for t in (ta, tb):
                    if t not in (None, COMODIN, TXT):
                        self.err(n, f'{op} compara dos números o dos textos, y recibió {nombre_tipo(ta)} y {nombre_tipo(tb)}')
                        break
                return BOOL, ef
            for t in (ta, tb):
                if not self.numerico(t):
                    self.err(n, f'{op} necesita un número o un texto y recibió {nombre_tipo(t)}')
            self.mezcla(ta, tb, op, n)
            return BOOL, ef
        if k == 'prueba':
            t, ef = self.expr(e[1], env, ret)
            if t is None or t == COMODIN:
                self.dinamicos.append(e[2])
                return COMODIN, ef
            if t[0] != 'Resultado':
                self.err(e[2], f'? solo se usa con Resultado, no con {nombre_tipo(t)}')
                return COMODIN, ef
            if not ret or ret[0] != 'Resultado':
                self.err(e[2], '? propaga un error, así que la función debe devolver Resultado')
            elif not compatible(t[2], ret[2]):
                self.err(e[2], f'? propaga {nombre_tipo(t[2])} pero la función devuelve errores {nombre_tipo(ret[2])}')
            return t[1], ef
        if k == 'llamada':
            nombre, args, n = e[1:]
            tipos_args, ef = [], set()
            for a in args:
                t, ea = self.expr(a, env, ret)
                tipos_args.append(t); ef |= ea
            if nombre == 'aplanar':
                t0 = tipos_args[0] if tipos_args else COMODIN
                if len(args) != 1:
                    self.err(n, '«aplanar» recibe 1 argumento: una lista de listas')
                    return ('Lista', COMODIN), ef
                if t0 in (None, COMODIN):
                    return ('Lista', COMODIN), ef
                if t0[0] != 'Lista' or (len(t0) > 1 and t0[1] not in (None, COMODIN) and t0[1][0] != 'Lista'):
                    self.err(n, f'«aplanar» recibe una lista de listas, no {nombre_tipo(t0)}')
                    return ('Lista', COMODIN), ef
                interior = t0[1] if len(t0) > 1 else COMODIN
                return (interior if interior not in (None, COMODIN) else ('Lista', COMODIN)), ef
            if nombre in ('todas', 'alguna') and nombre not in self.fns:
                # todas([...]) es verdadero si ninguna afirmación de la lista es falsa; alguna, si al menos una es verdadera
                t0 = tipos_args[0] if tipos_args else COMODIN
                if len(args) != 1:
                    self.err(n, f'«{nombre}» recibe 1 argumento: una lista de afirmaciones')
                elif t0 not in (None, COMODIN) and not (t0[0] == 'Lista' and len(t0) > 1 and t0[1] in (BOOL, None, COMODIN)):
                    self.err(n, f'«{nombre}» recibe una Lista[Bool], no {nombre_tipo(t0)}')
                return BOOL, ef
            if nombre in ('textos_en', 'zonas_en') and nombre not in self.fns:
                # lo que se ve en un dibujo: sus textos, o los eventos de sus zonas, en orden
                t0 = tipos_args[0] if tipos_args else COMODIN
                if len(args) != 1:
                    self.err(n, f'«{nombre}» recibe 1 argumento: una lista de figuras')
                elif t0 not in (None, COMODIN) and t0 != ('Lista', ('Figura',)) and not (t0[0] == 'Lista' and len(t0) > 1 and t0[1] in (None, COMODIN)):
                    self.err(n, f'«{nombre}» recibe una Lista[Figura], no {nombre_tipo(t0)}')
                return ('Lista', TXT if nombre == 'textos_en' else self.evento), ef
            if nombre == 'suma':
                t0 = tipos_args[0] if tipos_args else COMODIN
                if len(args) != 1:
                    self.err(n, '«suma» recibe 1 argumento')
                elif t0 not in (None, COMODIN) and (t0[0] != 'Lista' or (len(t0) > 1 and t0[1] not in (COMODIN, None) and t0[1] != self.NUM)):
                    self.err(n, f'«suma» recibe una Lista de números, no {nombre_tipo(t0)}')
                return self.NUM, ef
            if nombre in ('menor_de', 'mayor_de') and nombre not in self.fns:
                # menor_de(xs, si_vacia): el menor número de la lista, o si_vacia cuando la lista no tiene elementos
                if len(args) != 2:
                    self.err(n, f'«{nombre}» recibe 2 argumentos: la lista y el valor para cuando está vacía')
                else:
                    t0, t1 = tipos_args[0], tipos_args[1]
                    if t0 not in (None, COMODIN) and not (t0[0] == 'Lista' and (len(t0) < 2 or t0[1] in (None, COMODIN, self.NUM, DEC, FLO))):
                        self.err(n, f'«{nombre}» recibe una Lista de números, no {nombre_tipo(t0)}')
                    if t1 not in (None, COMODIN, self.NUM, DEC, FLO):
                        self.err(n, f'el valor para la lista vacía de «{nombre}» debe ser un número, no {nombre_tipo(t1)}')
                return self.NUM, ef
            if nombre == 'casi_igual' and nombre not in self.fns:
                # dos números iguales salvo el error de redondeo de los flotantes (tolerancia relativa de 1e-9)
                if len(args) != 2:
                    self.err(n, '«casi_igual» recibe 2 números')
                for t in tipos_args:
                    if t not in (None, COMODIN) and not self.numerico(t):
                        self.err(n, f'«casi_igual» compara números, no {nombre_tipo(t)}')
                return BOOL, ef
            if nombre in ('mayusculas', 'palabras', 'juntar') and nombre not in self.fns:
                # textos: mayusculas(t), palabras(t) y juntar(xs, separador)
                if nombre == 'juntar':
                    if len(args) != 2:
                        self.err(n, '«juntar» recibe 2 argumentos: la lista de textos y el texto que va entre ellos')
                    else:
                        t0, t1 = tipos_args
                        if t0 not in (None, COMODIN) and not (t0[0] == 'Lista' and (len(t0) < 2 or t0[1] in (None, COMODIN, TXT))):
                            self.err(n, f'«juntar» recibe una Lista de textos, no {nombre_tipo(t0)}')
                        if t1 not in (None, COMODIN, TXT):
                            self.err(n, f'el separador de «juntar» debe ser un Texto, no {nombre_tipo(t1)}')
                    return TXT, ef
                if len(args) != 1:
                    self.err(n, f'«{nombre}» recibe 1 argumento: un texto')
                elif tipos_args[0] not in (None, COMODIN, TXT):
                    self.err(n, f'«{nombre}» recibe un Texto, no {nombre_tipo(tipos_args[0])}')
                return (('Lista', TXT) if nombre == 'palabras' else TXT), ef
            if nombre == 'misma_clave' and nombre not in self.fns:
                if len(args) != 2:
                    self.err(n, '«misma_clave» recibe 2 argumentos: las dos claves que se comparan')
                elif any(ta not in (None, COMODIN, TXT) for ta in tipos_args):
                    self.err(n, '«misma_clave» compara dos Textos')
                return BOOL, ef
            if nombre in ('incluye', 'empieza_con', 'termina_con') and nombre not in self.fns:
                # búsqueda dentro de un texto: incluye("OF-201-R", "-R")
                if len(args) != 2:
                    self.err(n, f'«{nombre}» recibe 2 argumentos: el texto y la parte que se busca')
                else:
                    for ta in tipos_args:
                        if ta not in (None, COMODIN, TXT):
                            self.err(n, f'«{nombre}» recibe dos Textos, no {nombre_tipo(ta)}')
                return BOOL, ef
            if nombre in ('largo', 'ultimos', 'rango', 'primeros'):
                t0 = tipos_args[0] if tipos_args else COMODIN
                if nombre == 'rango':
                    if len(args) != 1:
                        self.err(n, '«rango» recibe 1 argumento: rango(n) da 0, 1, ..., n-1; para los últimos valores usa ultimos(xs, n)')
                    return ('Lista', self.NUM), ef
                if t0 not in (None, COMODIN) and t0[0] != 'Lista':
                    self.err(n, f'«{nombre}» recibe una Lista, no {nombre_tipo(t0)}')
                return (self.NUM if nombre == 'largo' else t0), ef
            if nombre in self.ctor_args:
                pts, rt, efs = self.ctor_args[nombre], (self.ctor_tipo[nombre],), ()
            elif nombre in BUILTINS:
                pts, rt, efs = BUILTINS[nombre]
                pts = tuple(self.NUM if p == NUM else p for p in pts)
                rt = self.NUM if rt == NUM else rt
            elif nombre in self.fns:
                f = self.fns[nombre]
                pts = tuple(pt for _, pt in f[2]); rt = f[3] if f[3] is not None else self.inferidos.get(nombre, COMODIN)
                efs = f[4] if f[4] is not None else self.ef_inferidos.get(nombre, ())
                if nombre == self.nombre_actualizar:
                    # actualizar guarda sus marcas: el anfitrión ya dijo en qué evento valen
                    efs = tuple(x for x in efs if x not in MARCAS)
            else:
                self.err(n, f'función desconocida «{nombre}»')
                return COMODIN, ef
            if len(pts) != len(args):
                self.err(n, f'«{nombre}» recibe {len(pts)} argumentos y se le dieron {len(args)}')
            for i, (pt, ta) in enumerate(zip(pts, tipos_args)):
                if not compatible(pt, ta):
                    pista = ' (es un Resultado: usa ? o segun)' if ta and ta[0] == 'Resultado' else ''
                    self.err(n, f'argumento {i + 1} de «{nombre}»: se esperaba {nombre_tipo(pt)} y llegó {nombre_tipo(ta)}{pista}')
            return rt, ef | set(efs)
        if k == 'rec':
            nombre, campos, n = e[1:]
            if nombre not in self.registros:
                self.err(n, f'«{nombre}» no es un registro')
                return COMODIN, set()
            esperado, ef = self.registros[nombre], set()
            dados = {cn for cn, _ in campos}
            # un registro nuevo fechado con el reloj del modelo también renueva el dato: es contarlo o recalcularlo, como con «con»
            if not getattr(self, 'en_propiedad', False):
                relojes = {c for d in self.decl_todo if d[0] == 'reloj_campos' for c in d[2]}
                valores = dict(campos)
                for campo, (reg, _, fecha) in self.vig.items():
                    v = valores.get(fecha)
                    if reg == nombre and isinstance(v, tuple) and v[:1] == ('campo',) and v[2] in relojes:
                        ef |= {self.efecto_renovar(reg, campo, valores.get(campo))}
            for cn, ce in campos:
                if (isinstance(ce, tuple) and ce[:1] == ('campo',) and len(ce) == 4 and (nombre, cn) in self.faltas
                        and self.campo_que_falta(ce, env, ret)):
                    # «seguridad: p.seguridad»: copiar un dato que puede faltar a otro campo que puede faltar lo conserva tal cual
                    continue
                if isinstance(ce, tuple) and ce[:1] == ('falta',):
                    if (nombre, cn) not in self.faltas:
                        self.err(ce[1], f'«{cn}: Falta»: el campo «{cn}» de {nombre} no puede faltar; márcalo «o falta» en el tipo si de verdad puede no saberse')
                    continue
                t, ec = self.expr(ce, env, ret); ef |= ec
                if cn not in esperado:
                    self.err(n, f'{nombre} no tiene el campo «{cn}»')
                elif not compatible(t, esperado[cn]):
                    self.err(n, f'el campo «{cn}» de {nombre} es {nombre_tipo(esperado[cn])} y recibió {nombre_tipo(t)}')
            faltan = [c for c in esperado if c not in dados]
            if faltan:
                self.err(n, f'a {nombre} le faltan los campos: {", ".join(faltan)}')
            return (nombre,), ef
        if k == 'campo':
            t, ef = self.expr(e[1], env, ret)
            if t is None or t == COMODIN:
                return COMODIN, ef
            if t[0] not in self.registros:
                self.err(e[3], f'{nombre_tipo(t)} no tiene campos')
                return COMODIN, ef
            if e[2] not in self.registros[t[0]]:
                self.err(e[3], f'{t[0]} no tiene el campo «{e[2]}»')
                return COMODIN, ef
            self.reg_de[id(e)] = t[0]
            if (t[0], e[2]) in self.faltas and not (len(e) > 4 and e[4] == 'falta'):
                self.err(e[3], f'«{e[2]}» de {t[0]} puede faltar: ábrelo con «segun x.{e[2]}» y los casos Hay(q) y Falta, '
                               f'para decir qué hacer cuando no se sabe')
                return self.registros[t[0]][e[2]], ef
            if e[2] in self.vig and self.vig[e[2]][0] == t[0] and len(e) < 5:
                self.err(e[3], f'«{e[2]}» de {t[0]} vale {texto_expr(self.vig[e[2]][1])} días desde «{self.vig[e[2]][2]}»: ábrelo con «segun x.{e[2]} al HOY» (o con el reloj, «al m.hoy»), con los casos Vigente(d) y Vencido(d, dias), o léelo a la vista con «x.{e[2]} aunque vencido»')
            return self.registros[t[0]][e[2]], ef
        if k == 'con':
            t, ef = self.expr(e[1], env, ret)
            if t is None or t == COMODIN or t[0] not in self.registros:
                if t not in (None, COMODIN):
                    self.err(e[3], f'«con» solo actualiza registros, no {nombre_tipo(t)}')
                return COMODIN, ef
            self.reg_de[id(e)] = t[0]
            cambiados = {cn for cn, _ in e[2]}
            for campo, (reg, _, fecha) in self.vig.items():
                if reg == t[0] and fecha in cambiados and campo not in cambiados and not getattr(self, 'en_propiedad', False):
                    self.err(e[3], f'«con» cambia «{fecha}» sin cambiar «{campo}»: una fecha nueva necesita el dato nuevo que se calculó en ella')
            # poner fecha nueva a un dato que vence es decir que se acaba de contar: el efecto «cuenta», con o sin «como medido».
            # Si el dato es una estimación (supuesto), es recalcularla: el efecto «recalcula», con su propio permiso
            valores = dict(e[2])
            if not getattr(self, 'en_propiedad', False):
                for campo, (reg, _, fecha) in self.vig.items():
                    if reg == t[0] and fecha in valores and not (isinstance(valores[fecha], tuple) and valores[fecha][:1] == ('campo',) and valores[fecha][2] == fecha):
                        ef = set(ef) | {self.efecto_renovar(reg, campo, valores.get(campo))}
            for cn, ce in e[2]:
                if (isinstance(ce, tuple) and ce[:1] == ('campo',) and len(ce) == 4 and (t[0], cn) in self.faltas
                        and self.campo_que_falta(ce, env, ret)):
                    # «seguridad: p.seguridad»: copiar un dato que puede faltar a otro campo que puede faltar lo conserva tal cual
                    continue
                if isinstance(ce, tuple) and ce[:1] == ('falta',):
                    if (t[0], cn) not in self.faltas:
                        self.err(ce[1], f'«{cn}: Falta»: el campo «{cn}» de {t[0]} no puede faltar; márcalo «o falta» en el tipo si de verdad puede no saberse')
                    continue
                tc, ec = self.expr(ce, env, ret); ef |= ec
                if cn not in self.registros[t[0]]:
                    self.err(e[3], f'{t[0]} no tiene el campo «{cn}»')
                elif not compatible(tc, self.registros[t[0]][cn]):
                    self.err(e[3], f'el campo «{cn}» de {t[0]} es {nombre_tipo(self.registros[t[0]][cn])} y recibió {nombre_tipo(tc)}')
            return t, ef
        if k == 'lista':
            t, ef = COMODIN, set()
            for x in e[1]:
                tx, ex = self.expr(x, env, ret); ef |= ex
                if not compatible(t, tx):
                    self.err(e[2], f'una lista mezcla {nombre_tipo(t)} con {nombre_tipo(tx)}')
                t = unir(t, tx)
            return ('Lista', t), ef
        if k == 'acum':
            estado, inicio, cuerpo, var, fuente, n = e[1:7]
            ti, ef = self.expr(inicio, env, ret)
            tf, ef2 = self.expr(fuente, env, ret); ef |= ef2
            if tf not in (None, COMODIN) and tf[0] != 'Lista':
                self.err(n, f'«para ... en» recorre una Lista, no {nombre_tipo(tf)}')
            env2 = dict(env); env2[estado] = ti
            env2[var] = tf[1] if tf and tf[0] == 'Lista' and len(tf) > 1 else COMODIN
            tc, ec = self.expr(cuerpo, env2, ret)
            if not compatible(ti, tc):
                self.err(n, f'el estado «{estado}» empieza como {nombre_tipo(ti)} y el paso siguiente da {nombre_tipo(tc)}; deben ser del mismo tipo')
            return ('Lista', unir(ti, tc)), ef | ec
        if k == 'pcomp':
            cuerpo, pat, fuente, filtro, n = e[1:6]
            tf, ef = self.expr(fuente, env, ret)
            env2 = dict(env)
            elem = tf[1] if tf and tf[0] == 'Lista' and len(tf) > 1 else COMODIN
            if tf not in (None, COMODIN) and tf[0] != 'Lista':
                self.err(n, f'«para ... en» recorre una Lista, no {nombre_tipo(tf)}')
            elif pat[0] != 'ctor':
                self.err(n, 'en «para Caso(...) en» va un caso con sus datos entre paréntesis, como Elegir(h)')
            elif elem not in (None, COMODIN) and pat[1] not in self.tipos.get(elem[0], ()):
                self.err(n, f'«{pat[1]}» no es un caso de {nombre_tipo(elem)}')
            else:
                tipos_a = self.ctor_args.get(pat[1], ())
                if pat[1] not in self.ctor_tipo:
                    self.err(n, f'«{pat[1]}» no es un caso de ningún tipo')
                elif len(tipos_a) != len(pat[2]):
                    self.err(n, f'«{pat[1]}» lleva {len(tipos_a)} datos y el patrón tiene {len(pat[2])}')
                for sub, ta in zip(pat[2], tipos_a):
                    if sub[0] != 'nombre' or sub[1] in self.ctor_tipo:
                        self.err(n, 'en un recorrido, los datos del caso se toman con nombres o «_»; para elegir por valor usa el filtro «si»')
                    elif sub[1] != '_':
                        env2[sub[1]] = ta
            tc, ec = self.expr(cuerpo, env2, ret)
            if filtro is not None:
                tfi, efi = self.expr(filtro, env2, ret); ec |= efi
                if tfi not in (None, COMODIN) and tfi != ('Bool',):
                    self.err(n, f'el filtro de «para ... en ... si» debe ser Bool, no {nombre_tipo(tfi)}')
            return ('Lista', tc), ef | ec
        if k == 'par':
            cuerpo, v1, f1, v2, f2, filtro, n = e[1:8]
            env2 = dict(env); ef = set()
            for v, f in ((v1, f1), (v2, f2)):
                tf, ef2 = self.expr(f, env, ret); ef |= ef2
                if tf not in (None, COMODIN) and tf[0] != 'Lista':
                    self.err(n, f'«para ... en» recorre listas, y «{v}» va sobre {nombre_tipo(tf)}')
                env2[v] = tf[1] if tf and tf[0] == 'Lista' and len(tf) > 1 else COMODIN
            tc, ec = self.expr(cuerpo, env2, ret)
            if filtro is not None:
                tfi, efi = self.expr(filtro, env2, ret); ec |= efi
                if tfi not in (None, COMODIN) and tfi != ('Bool',):
                    self.err(n, f'el filtro de «para ... en ... si» debe ser Bool, no {nombre_tipo(tfi)}')
            return ('Lista', tc), ef | ec
        if k == 'comp':
            cuerpo, var, fuente, n, filtro = e[1:6]
            tf, ef = self.expr(fuente, env, ret)
            if tf not in (None, COMODIN) and tf[0] != 'Lista':
                self.err(n, f'«para ... en» recorre una Lista, no {nombre_tipo(tf)}')
            env2 = dict(env); env2[var] = tf[1] if tf and tf[0] == 'Lista' and len(tf) > 1 else COMODIN
            if len(e) > 6 and e[6] is not None:
                env2[e[6]] = self.NUM
            for clave in (e[7] if len(e) > 7 else ()):
                tk, ek = self.expr(clave, env2, ret); ef |= ek
                if tk not in (None, COMODIN, TXT, self.NUM, DEC, FLO):
                    self.err(n, f'«por» ordena por números o textos, no por {nombre_tipo(tk)}')
            tc, ec = self.expr(cuerpo, env2, ret)
            if filtro is not None:
                tfi, efi = self.expr(filtro, env2, ret); ec |= efi
                if tfi not in (None, COMODIN) and tfi != ('Bool',):
                    self.err(n, f'el filtro de «para ... en ... si» debe ser Bool, no {nombre_tipo(tfi)}')
            return ('Lista', tc), ef | ec
        if k == 'asigna':
            t, ef = self.expr(e[2], env, ret)
            env[e[1]] = t
            return NADA, ef
        if k == 'bloque':
            t, ef = NADA, set()
            for j, s in enumerate(e[1]):
                t, es_ = self.expr(s, env, ret); ef |= es_
                if j < len(e[1]) - 1 and s[0] != 'asigna' and not es_ and t != NADA:
                    # un valor sin nombre que no es el último: nadie lo usa, y casi siempre falta un operador
                    self.err(linea_de(s), 'esta línea calcula un valor que nadie usa; si debía seguir a la de arriba, falta un operador al final de esa línea (por ejemplo «++»)')
            return t, ef
        if k == 'si':
            tc, ef = self.expr(e[1], env, ret)
            if not compatible(tc, BOOL):
                self.err(e[4], f'la condición de «si» debe ser Bool y es {nombre_tipo(tc)}')
            t1, e1 = self.expr(e[2], dict(env), ret)
            if e[3] is None:
                return NADA, ef | e1
            t2, e2 = self.expr(e[3], dict(env), ret)
            if not compatible(t1, t2):
                self.err(e[4], f'las ramas de «si» dan {nombre_tipo(t1)} y {nombre_tipo(t2)}')
            return unir(t1, t2), ef | e1 | e2
        if k == 'segun':
            return self.segun(e, env, ret)
        if k == 'vigencia_segun':
            tobj, ef = self.expr(e[1], env, ret)
            if tobj not in (None, COMODIN) and not (e[2] in self.vig and self.vig[e[2]][0] == tobj[0]):
                self.err(e[6], f'«segun ... al» abre un campo con vigencia, y «{e[2]}» de {nombre_tipo(tobj)} no la tiene')
                return COMODIN, ef
            if tobj in (None, COMODIN):
                return COMODIN, ef
            t, ef2 = self.expr(desarmar_vigencia(e, self.vig), env, ret)
            return t, ef | ef2
        if k == 'es':
            ts, ef = self.expr(e[1], env, ret)
            pats = e[2][1] if e[2][0] == 'alt' else (e[2],)
            for pat in pats:
                if pat[0] == 'nombre' and pat[1] not in self.ctor_tipo:
                    self.err(e[3], f'«{pat[1]}» no es un caso de {nombre_tipo(ts)}')
                elif libres_de(pat, self.ctor_tipo):
                    self.err(e[3], '«es» solo pregunta por el caso: no puede tomar datos con nombres; usa «_» o «(..)»')
                elif pat[0] == 'lit':
                    tl, _ = self.expr(pat[1], env, ret)
                    if not compatible(ts, tl):
                        self.err(e[3], f'«es» compara {nombre_tipo(ts)} con {ver_literal(pat[1])}')
                elif pat[0] in ('ctor', 'ctorx', 'nombre') and pat[1] not in self.tipos.get(ts[0], ()):
                    self.err(e[3], f'«{pat[1]}» no es un caso de {nombre_tipo(ts)}')
                elif pat[0] == 'ctor' and len(self.ctor_args.get(pat[1], ())) != len(pat[2]):
                    self.err(e[3], f'«{pat[1]}» lleva {len(self.ctor_args.get(pat[1], ()))} datos y el patrón tiene {len(pat[2])}')
            return BOOL, ef
        raise ErrorCompilacion(f'expresión no soportada: {k}')

    def segun(self, e, env, ret):
        _, sujeto, casos, n = e
        ts, ef = self.expr(sujeto, env, ret)
        cubiertos, comodin_ok, comodin_err = set(), False, False
        t_res = COMODIN
        es_lista = ts and ts[0] == 'Lista'
        exactos, desde, comodin_lista = set(), None, False
        literales, comodin_valor, despues_comodin = set(), False, False
        for pat_caso, cuerpo in casos:
            env2 = dict(env)
            alternativa = pat_caso[0] == 'alt'
            if alternativa and any(libres_de(p, self.ctor_tipo) for p in pat_caso[1]):
                self.err(n, 'un caso unido con «|» no puede tomar datos con nombres; usa casos separados')
            for pat in (pat_caso[1] if alternativa else (pat_caso,)):
                if despues_comodin:
                    self.err(n, '«segun» tiene casos después del caso que toma todo lo demás; nunca se usarían')
                if pat[0] == 'lit':
                    tl, _ = self.expr(pat[1], env, ret)
                    if es_lista or ts[0] in self.tipos or ts[0] == 'Resultado' or not compatible(ts, tl):
                        self.err(n, f'el caso {ver_literal(pat[1])} es {nombre_tipo(tl)} y el «segun» es sobre {nombre_tipo(ts)}')
                    clave = repr(pat[1][:2] if pat[1][0] != 'neg' else ('neg', pat[1][1][:2]))
                    if clave in literales:
                        self.err(n, f'el caso {ver_literal(pat[1])} aparece dos veces en el «segun»')
                    literales.add(clave)
                elif pat[0] == 'nombre' and ts[0] in VALORES and pat[1] not in self.ctor_tipo:
                    if alternativa:
                        self.err(n, 'un caso unido con «|» no puede tomar un valor con un nombre')
                    comodin_valor = True; despues_comodin = True; env2[pat[1]] = ts
                elif es_lista or pat[0] == 'plista':
                    if not es_lista:
                        self.err(n, f'un patrón de lista solo aplica a una Lista, no a {nombre_tipo(ts)}')
                    elem = ts[1] if es_lista and len(ts) > 1 else COMODIN
                    if pat[0] == 'plista':
                        subs, resto = pat[1], pat[2]
                        for sp in subs:
                            if sp[0] == 'nombre' and sp[1] not in self.ctor_tipo:
                                env2[sp[1]] = elem
                            elif sp[0] in ('ctor', 'nombre') and elem not in (None, COMODIN) and (sp[1] not in self.tipos.get(elem[0], ())):
                                self.err(n, f'«{sp[1]}» no es un caso de {nombre_tipo(elem)}')
                        if resto is not None:
                            env2[resto] = ts if es_lista else ('Lista', COMODIN)
                        libres = all(sp[0] == 'nombre' and sp[1] not in self.ctor_tipo for sp in subs)
                        if libres and resto is None:
                            exactos.add(len(subs))
                        elif libres:
                            desde = len(subs) if desde is None else min(desde, len(subs))
                    elif pat[0] == 'nombre' and pat[1] not in self.ctor_tipo:
                        comodin_lista = True; env2[pat[1]] = ts
                    else:
                        self.err(n, 'para una Lista usa los patrones [], [x], [x, ...resto] o un nombre que la tome completa')
                elif pat[0] == 'ctorx':
                    if pat[1] not in self.tipos.get(ts[0], ()):
                        self.err(n, f'«{pat[1]}» no es un caso de {nombre_tipo(ts)}')
                    else:
                        cubiertos.add(pat[1])
                elif pat[0] == 'ctor':
                    if pat[1] not in self.tipos.get(ts[0], ()):
                        self.err(n, f'«{pat[1]}» no es un caso de {nombre_tipo(ts)}')
                    else:
                        cubiertos.add(pat[1])
                        tipos_a = self.ctor_args.get(pat[1], ())
                        if len(tipos_a) != len(pat[2]):
                            self.err(n, f'«{pat[1]}» lleva {len(tipos_a)} datos y el patrón tiene {len(pat[2])}')
                        for sub, ta in zip(pat[2], tipos_a):
                            if sub[0] == 'nombre' and sub[1] not in self.ctor_tipo:
                                env2[sub[1]] = ta
                elif pat[0] == 'nombre':
                    if ts[0] == 'Resultado':
                        self.err(n, 'para un Resultado usa los patrones ok(...) y error(...)')
                    elif pat[1] in self.tipos.get(ts[0], ()):
                        cubiertos.add(pat[1])
                    else:
                        self.err(n, f'«{pat[1]}» no es un caso de {nombre_tipo(ts)}')
                else:
                    if ts[0] != 'Resultado':
                        self.err(n, f'ok(...) y error(...) solo aplican a Resultado, no a {nombre_tipo(ts)}')
                    inner = pat[1]
                    if pat[0] == 'ok':
                        comodin_ok = True
                        if inner[0] == 'nombre':
                            env2[inner[1]] = ts[1] if len(ts) > 1 else COMODIN
                    else:
                        tipo_err = ts[2] if len(ts) > 2 else COMODIN
                        if inner[0] == 'nombre' and inner[1] in self.ctor_tipo:
                            cubiertos.add(inner[1])
                        elif inner[0] == 'nombre':
                            comodin_err = True; env2[inner[1]] = tipo_err
            tc, ec = self.expr(cuerpo, env2, ret)
            ef |= ec
            if not compatible(t_res, tc):
                self.err(n, f'los casos de «segun» dan tipos distintos: {nombre_tipo(t_res)} y {nombre_tipo(tc)}')
            t_res = unir(t_res, tc)
        # exhaustividad
        if es_lista:
            if not comodin_lista:
                faltan = []
                if desde is None:
                    faltan.append(f'listas de {max(exactos) + 1 if exactos else 0} o más elementos ([x, ...resto])')
                    tope = max(exactos) if exactos else 0
                else:
                    tope = desde
                faltan = [('[]' if k == 0 else f'listas de {k} elemento' + ('s' if k > 1 else '')) for k in range(tope) if k not in exactos] + faltan
                if faltan:
                    self.err(n, f'«segun» sobre una lista no cubre todos los largos; faltan: {", ".join(faltan)}')
        elif ts[0] == 'Resultado':
            faltan = []
            if not comodin_ok:
                faltan.append('ok(...)')
            if not comodin_err and len(ts) > 2 and ts[2][0] in self.tipos:
                faltan += [f'error({c})' for c in self.tipos[ts[2][0]] if c not in cubiertos]
            if faltan:
                self.err(n, f'«segun» no cubre todos los casos; faltan: {", ".join(faltan)}')
        elif ts[0] in VALORES:
            if not comodin_valor:
                self.err(n, f'«segun» sobre {nombre_tipo(ts)} necesita un último caso con un nombre que tome cualquier otro valor, por ejemplo «otro -> ...»')
        elif ts[0] in self.tipos:
            faltan = [c for c in self.tipos[ts[0]] if c not in cubiertos]
            if faltan:
                self.err(n, f'«segun» no cubre todos los casos de {ts[0]}; faltan: {", ".join(faltan)}')
        return t_res, ef
