"""Etapa 2, sintaxis: del texto al árbol (la clase P)."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .lexico import CONTEXTUALES, EMPIEZA_OPERANDO, ErrorCompilacion, Pos
from .origen import ORIGENES
from .unidades import u_norm, u_texto

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['P', 'texto_expr']


# ---------------------------------------------------------------- sintaxis
class P:
    """Analizador sintáctico de descenso recursivo. Produce tuplas (el árbol canónico)."""
    def __init__(self, toks):
        self.t, self.i = toks, 0
        self.ctx = set()        # índices de palabras clave usadas como nombres

    def ver(self, k=0):
        return self.t[self.i + k]

    def es(self, kind, val=None, k=0):
        tk = self.ver(k)
        return tk[0] == kind and (val is None or tk[1] == val)

    def tomar(self, kind, val=None):
        tk = self.ver()
        if not self.es(kind, val):
            esperado = val or kind
            raise ErrorCompilacion(f'línea {tk[2]}: se esperaba {esperado!r} y llegó {tk[1] or tk[0]!r}')
        self.i += 1
        return tk

    def si_de_una_linea(self, k=0):
        # «si c entonces a sino b»: un «si» que da un valor en la misma línea
        j = self.i + k
        while j < len(self.t) and self.t[j][0] not in ('NL', 'EOF', 'INDENT', 'DEDENT'):
            if self.t[j][0] == 'name' and self.t[j][1] == 'entonces':
                return True
            j += 1
        return False

    def es_nombre(self, k=0):
        tk = self.ver(k)
        return tk[0] == 'name' or (tk[0] == 'kw' and tk[1] in CONTEXTUALES)

    def nombre(self):
        tk = self.ver()
        if self.es_nombre():
            if tk[0] == 'kw':
                self.ctx.add(self.i)
            self.i += 1
            return tk[1]
        if tk[0] == 'kw':
            raise ErrorCompilacion(f'línea {tk[2]}: «{tk[1]}» es palabra reservada y no puede ser nombre; usa otro nombre')
        return self.tomar('name')[1]

    def saltar_nl(self):
        while self.es('NL'):
            self.i += 1

    # programa
    def programa(self):
        decl = []
        # las unidades en que se escribe una vigencia («vale 2 h desde contado») miden el tiempo del programa:
        # con ellas existe «fecha», un momento, como con «dias»
        self.tiempos = {self.t[k + 2][1] for k in range(len(self.t) - 3)
                        if self.t[k][:2] == ('name', 'vale') and self.t[k + 1][0] in ('num', 'name')
                        and self.t[k + 2][0] == 'name' and self.t[k + 3][:2] == ('name', 'desde')} - {'dias'}
        self.saltar_nl()
        while not self.es('EOF'):
            if (self.ver()[0] == 'name' and self.ver()[1] == 'unidad' and self.ver(1)[0] == 'name'
                    and self.ver(2)[0] == 'op' and self.ver(2)[1] == '='):
                # «unidad semanas = 5 dias»: una unidad que se convierte en otra con un factor fijo
                n = self.ver()[2]; self.i += 1
                nueva = self.tomar('name')[1]; self.tomar('op', '=')
                if nueva == 'fecha' or (self.ver(1)[0] == 'name' and self.ver(1)[1] == 'fecha'):
                    raise ErrorCompilacion(f'línea {n}: una fecha no se convierte: es un día del calendario, no una cantidad. '
                                           f'Lo que se convierte son los días entre dos fechas')
                if nueva in getattr(self, 'unidades', set()):
                    raise ErrorCompilacion(f'línea {n}: «{nueva}» ya está declarada: cada unidad se declara una sola vez y con una sola conversión, '
                                           f'para que un mismo número no pueda valer dos cosas')
                if self.es('op', '-'):
                    raise ErrorCompilacion(f'línea {n}: el factor de «unidad {nueva}» es negativo: una conversión dice cuántas de una unidad caben en otra, y es mayor que cero')
                factor = self.tomar('num')[1]
                if float(factor) == 0:
                    raise ErrorCompilacion(f'línea {n}: el factor de «unidad {nueva}» es cero: una conversión dice cuántas de una unidad caben en otra, y es mayor que cero')
                base_u = self.tomar('name')[1]
                if base_u not in getattr(self, 'unidades', set()):
                    raise ErrorCompilacion(f'línea {n}: «{nueva} = {factor} {base_u}» convierte a «{base_u}», que no se ha declarado: declara primero «unidad {base_u}»')
                self.tomar('NL')
                self.unidades = set(self.unidades) | {nueva}
                if nueva == 'dias' or nueva in self.tiempos:
                    self.unidades.add('fecha')     # como en «unidad dias»: con días también hay fechas
                self.conversiones = dict(getattr(self, 'conversiones', {}))
                f = float(factor)
                # también hacia lo que «base_u» ya sabía convertir: h = 60 min y min = 60 s dan h = 3600 s
                for (o, d), g in list(self.conversiones.items()):
                    if o == base_u and d != nueva:
                        self.conversiones[(nueva, d)] = f * g
                        self.conversiones[(d, nueva)] = 1 / (f * g)
                self.conversiones[(nueva, base_u)] = f
                self.conversiones[(base_u, nueva)] = 1 / f
                decl.append(('unidades', (nueva,), n))
                decl.append(('conversion', nueva, float(factor), base_u, n))
            elif self.ver()[0] == 'name' and self.ver()[1] == 'unidad' and self.ver(1)[0] == 'name':
                n = self.ver()[2]; self.i += 1
                nombres, enteras = [], []
                while True:
                    nombres.append(self.tomar('name')[1])
                    if self.ver()[:2] == ('name', 'entera'):
                        # «unidad pz entera»: se cuenta de uno en uno, no hay media pieza
                        self.i += 1; enteras.append(nombres[-1])
                    if not self.es('op', ','):
                        break
                    self.i += 1
                self.tomar('NL')
                self.unidades = set(getattr(self, 'unidades', set())) | set(nombres)
                if 'dias' in nombres or self.tiempos & set(nombres):
                    self.unidades.add('fecha')     # con «dias», «fecha» es un día del calendario: dias es cuánto dura
                decl.append(('unidades', tuple(nombres), n))
                if enteras:
                    decl.append(('enteras', tuple(enteras), n))
            elif self.es('kw', 'tipo'):
                self.unidades_pend = []
                self.unidades_ctor_pend = []
                self.vigencias_pend = []
                self.origenes_pend = []
                self.relojes_pend = []
                self.ctor_marcas_pend = []
                self.faltas_pend = []
                decl.append(self.tipo())
                if self.faltas_pend:
                    decl.append(('falta_campos', next(d for d in reversed(decl) if d[0] in ('registro', 'tipo'))[1], tuple(self.faltas_pend), decl[-1][-1]))
                if self.relojes_pend:
                    decl.append(('reloj_campos', decl[-1][1], tuple(self.relojes_pend), decl[-1][-1]))
                if self.ctor_marcas_pend:
                    decl.append(('origen_ctor', decl[-1][1], tuple(self.ctor_marcas_pend), decl[-1][-2]))
                if self.vigencias_pend:
                    decl.append(('vigencia', decl[-1][1], tuple(self.vigencias_pend), decl[-1][-1]))
                if self.origenes_pend:
                    decl.append(('origen_campos', decl[-2 if self.vigencias_pend else -1][1], tuple(self.origenes_pend), decl[-1][-1]))
                nombre_tipo_dec = next(d for d in reversed(decl) if d[0] in ('registro', 'tipo'))[1]
                if self.unidades_pend:
                    decl.append(('unidad_campos', nombre_tipo_dec, tuple(self.unidades_pend)))
                if self.unidades_ctor_pend:
                    decl.append(('unidad_ctor', nombre_tipo_dec, tuple(self.unidades_ctor_pend)))
            elif self.es('kw', 'fn'):
                self.origenes_fn = ({}, None)
                self.unidades_fn = ({}, None)
                self.por_fn = {}
                decl.append(self.fn())
                if self.por_fn:
                    decl.append(('vencido_por', decl[-1][1], tuple((pn, v[0]) for pn, v in self.por_fn.items()), decl[-1][-1]))
                if self.unidades_fn[0] or self.unidades_fn[1] is not None:
                    decl.append(('unidad_fn', decl[-1][1], tuple(self.unidades_fn[0].items()), self.unidades_fn[1]))
                if self.origenes_fn[0] or self.origenes_fn[1] is not None:
                    decl.append(('origen_fn', decl[-1][1], tuple(self.origenes_fn[0].items()), self.origenes_fn[1], decl[-1][-1]))
            elif self.es('kw', 'propiedad'):
                decl.append(self.propiedad())
            elif self.ver()[0] == 'name' and self.ver()[1] == 'buscar' and self.ver(1)[0] == 'str':
                decl.append(self.busqueda())
            elif self.ver()[:2] == ('name', 'fecha') and self.ver(1)[0] in ('num', 'op'):
                # fecha 1 es "2026-12-21": qué día del calendario es el número de una fecha
                n = self.ver()[2]; self.i += 1
                signo = -1 if self.es('op', '-') else 1
                self.i += signo < 0
                v = signo * float(self.tomar('num')[1]); self.tomar('name', 'es')
                decl.append(('calendario', v, self.tomar('str')[1][1:-1], n)); self.tomar('NL')
            elif (self.ver()[:2] == ('name', 'entrada') and self.ver(1)[0] == 'name' and self.ver(2)[:2] == ('op', ':')):
                self.medidos_entrada = []
                decl.append(self.entrada())
                if self.medidos_entrada:
                    decl.append(('entrada_medidos', decl[-1][1], tuple(self.medidos_entrada), decl[-1][-1]))
            elif self.es('kw', 'anfitrion'):
                n = self.tomar('kw', 'anfitrion')[2]; self.tomar('NL'); self.tomar('INDENT')
                campos = {}
                while not self.es('DEDENT'):
                    clave = self.tomar('name')[1]; self.tomar('op', ':')
                    if clave in ('cuenta', 'regresa', 'recalcula'):
                        evs = [self.tomar('name')[1]]
                        while self.es('op', ','):
                            self.i += 1; evs.append(self.tomar('name')[1])
                        campos[clave] = tuple(evs)
                    else:
                        campos[clave] = self.tipo_expr() if clave in ('modelo', 'evento') else self.tomar('name')[1]
                    self.tomar('NL')
                self.tomar('DEDENT')
                decl.append(('anfitrion', tuple(sorted(campos.items())), n))
            elif self.es('kw', 'constante'):
                n = self.tomar('kw', 'constante')[2]
                nombre = self.tomar('name')[1]; self.tomar('op', ':')
                t = self.tipo_expr()
                u = self.unidad_opcional()
                self.tomar('op', '=')
                e = self.expr(); self.tomar('NL')
                decl.append(('const', nombre, t, e, n))
                if u is not None:
                    decl.append(('unidad_const', nombre, u))
            else:
                tk = self.ver()
                raise ErrorCompilacion(f'línea {tk[2]}: declaración inesperada {tk[1]!r}')
            self.saltar_nl()
        tu = getattr(self, 'tiempo_usado', {})
        if tu and 'dias' not in tu:
            u, n = next(iter(tu.items()))
            decl.append(('tiempo', u, n))
        return decl

    def tipo(self):
        n = self.tomar('kw', 'tipo')[2]
        nombre = self.tomar('name')[1]
        self.tomar('op', '=')
        if self.es('op', '{'):
            campos = self.campos_tipo(); self.tomar('NL')
            return ('registro', nombre, campos, n)
        self.tomar('NL'); self.tomar('INDENT')
        ctors, args = [], []
        while self.es('op', '|'):
            self.i += 1
            ctors.append(self.tomar('name')[1])
            ts = []
            if self.es('op', '('):
                self.i += 1
                while not self.es('op', ')'):
                    ts.append(self.tipo_expr())
                    u = self.unidad_opcional()
                    if u is not None and hasattr(self, 'unidades_ctor_pend'):
                        self.unidades_ctor_pend.append((ctors[-1], len(ts) - 1, u))
                    o = self.origen_opcional(); self.sin_por()
                    if o is not None and hasattr(self, 'ctor_marcas_pend'):
                        self.ctor_marcas_pend.append((ctors[-1], len(ts) - 1, o))
                    if self.es('op', ','):
                        self.i += 1
                self.tomar('op', ')')
            args.append(tuple(ts)); self.tomar('NL')
        self.tomar('DEDENT')
        return ('tipo', nombre, tuple(ctors), n, tuple(args))

    def nombre_campo(self):
        tk = self.ver()
        if tk[0] in ('name', 'kw'):      # palabra clave contextual: puede ser nombre de campo
            if tk[0] == 'kw':
                self.ctx.add(self.i)
            self.i += 1
            return tk[1]
        return self.tomar('name')[1]

    def unidad_opcional(self):
        # «Flotante pz», «Flotante pz/dias»: en qué se mide un número (las unidades se declaran con «unidad»)
        interna = getattr(self, 'u_interna', None)
        self.u_interna = None
        tk = self.ver()
        if interna is not None and not (tk[0] == 'name' and tk[1] in getattr(self, 'unidades', ())):
            return interna
        if tk[0] == 'name' and tk[1] in getattr(self, 'unidades', ()):
            self.i += 1
            arriba, abajo = [tk[1]], []
            while self.es('op', '/') or self.es('op', '*'):
                sig = self.ver(1)
                if not (sig[0] == 'name' and sig[1] in self.unidades):
                    break
                (abajo if self.ver()[1] == '/' else arriba).append(sig[1]); self.i += 2
            return u_norm(arriba, abajo)
        return None

    def origen_opcional(self):
        # «Flotante medido», «Flotante reportado», «Flotante supuesto»: de dónde viene un número
        tk = self.ver()
        interna = getattr(self, 'o_interna', None)
        self.o_interna = None
        if tk[0] == 'name' and tk[1] in ORIGENES:
            self.i += 1
            if tk[1] == 'vencido' and self.ver()[:2] == ('name', 'por'):
                # «-> Flotante h vencido por estandar»: de qué datos vencidos puede venir; «por estandar o piezas» para varios
                self.i += 1
                nombres = [self.tomar('name')[1]]
                while self.es('kw', 'o') and self.ver(1)[0] == 'name' and self.ver(1)[1] != 'falta':
                    self.i += 1; nombres.append(self.tomar('name')[1])
                self.por_ultimo = (tuple(nombres), tk[2] if len(tk) > 2 else 0)
            return tk[1]
        return interna

    def origen_opcional_simple(self):
        guarda = getattr(self, 'o_interna', None)
        self.o_interna = None
        o = self.origen_opcional()
        return o if o is not None else guarda

    def sin_por(self):
        # «vencido por» solo dice algo en un parámetro o un resultado de función
        if getattr(self, 'por_ultimo', None):
            n = self.por_ultimo[1]; self.por_ultimo = None
            raise ErrorCompilacion(f'línea {n}: «vencido por ...» va en los parámetros y el resultado de una función; '
                                   f'en un campo o en el dato de un caso, escribe solo «vencido»')

    def campos_tipo(self):
        self.tomar('op', '{')
        campos = []
        while not self.es('op', '}'):
            cn = self.nombre_campo(); self.tomar('op', ':')
            campos.append((cn, self.tipo_expr()))
            u = self.unidad_opcional()
            if u is not None and hasattr(self, 'unidades_pend'):
                self.unidades_pend.append((cn, u))
            o = self.origen_opcional(); self.sin_por()
            if o is not None and hasattr(self, 'origenes_pend'):
                self.origenes_pend.append((cn, o))
            if self.es('kw', 'o') and self.ver(1)[0] == 'name' and self.ver(1)[1] == 'falta':
                # «seguridad: Flotante pz o falta»: el dato puede no saberse; no es lo mismo que un cero
                self.i += 2
                if hasattr(self, 'faltas_pend'):
                    self.faltas_pend.append(cn)
                self.con_falta = True
            if self.ver()[0] == 'name' and self.ver()[1] == 'reloj':
                # «hoy: Flotante reloj»: el día del modelo; «segun ... al m.hoy» puede abrir datos con él
                self.i += 1
                if hasattr(self, 'relojes_pend'):
                    self.relojes_pend.append(cn)
            # «demanda: Flotante vale 30 dias desde calculada»: el dato vence a los 30 días de su fecha
            if self.ver()[0] == 'name' and self.ver()[1] == 'vale':
                n = self.ver()[2]; self.i += 1
                self.sin_unidad_literal = True
                dias = self.suma()
                self.sin_unidad_literal = False
                if not (self.ver()[0] == 'name' and (self.ver()[1] == 'dias' or self.ver()[1] in getattr(self, 'tiempos', ()))):
                    raise ErrorCompilacion(f'línea {n}: la vigencia se escribe «vale 30 dias desde fecha», o con otra unidad de tiempo declarada: «vale 2 h desde contado»')
                u_vig = self.ver()[1]
                if u_vig != 'dias' and u_vig not in getattr(self, 'unidades', set()):
                    raise ErrorCompilacion(f'línea {n}: la vigencia se mide en «{u_vig}», que no se ha declarado: declara primero «unidad {u_vig}»')
                self.tiempo_usado = getattr(self, 'tiempo_usado', {})
                self.tiempo_usado.setdefault(u_vig, n)
                if len(self.tiempo_usado) > 1:
                    a, b = sorted(self.tiempo_usado, key=self.tiempo_usado.get)[:2]
                    raise ErrorCompilacion(f'línea {n}: una vigencia en «{b}» y otra en «{a}» (línea {self.tiempo_usado[a]}): '
                                           f'un programa mide el tiempo en una sola unidad, la de sus fechas y su reloj')
                self.i += 1
                if not (self.ver()[0] == 'name' and self.ver()[1] == 'desde'):
                    raise ErrorCompilacion(f'línea {n}: la vigencia se escribe «vale 30 dias desde fecha»')
                self.i += 1
                fecha = self.nombre_campo()
                if cn in getattr(self, 'faltas_pend', ()):
                    raise ErrorCompilacion(f'línea {n}: «{cn}» puede faltar y también vence: por ahora un dato hace una de las dos cosas; '
                                           f'si se sabe, vence; si no se sabe, falta')
                self.vigencias_pend.append((cn, dias, fecha, n))
            if self.es('op', ','):
                self.i += 1
        self.tomar('op', '}')
        return tuple(campos)

    def campos_valor(self):
        self.tomar('op', '{')
        campos = []
        while not self.es('op', '}'):
            cn = self.nombre_campo(); self.tomar('op', ':')
            campos.append((cn, self.expr()))
            if self.es('op', ','):
                self.i += 1
        self.tomar('op', '}')
        return tuple(campos)

    def tipo_expr(self):
        if self.es('kw', 'ninguno'):
            self.i += 1
            return ('Nada',)
        nombre = self.tomar('name')[1]
        if self.es('op', '['):
            self.i += 1
            args = [self.tipo_expr()]
            u = self.unidad_opcional()
            if u is not None:
                self.u_interna = u          # «Lista[Flotante pz]»: la lista se mide en lo que miden sus elementos
            if self.ver()[0] == 'name' and self.ver()[1] in ORIGENES:
                # «Lista[Flotante pz medido]»: la lista lleva el origen de sus elementos («Lista[Flotante pz vencido por llenos]» también)
                self.o_interna = self.origen_opcional_simple()
            while self.es('op', ','):
                self.i += 1; args.append(self.tipo_expr())
            self.tomar('op', ']')
            return (nombre,) + tuple(args)
        return (nombre,)

    def fn(self):
        n = self.tomar('kw', 'fn')[2]
        nombre = self.tomar('name')[1]
        self.tomar('op', '(')
        params = []
        while not self.es('op', ')'):
            pn = self.nombre()
            pt = None
            if self.es('op', ':'):
                self.i += 1; pt = self.tipo_expr()
                u = self.unidad_opcional()
                if u is not None and hasattr(self, 'unidades_fn'):
                    self.unidades_fn[0][pn] = u
                o = self.origen_opcional()
                if getattr(self, 'por_ultimo', None):
                    self.por_fn[pn] = self.por_ultimo; self.por_ultimo = None
                if o is not None and hasattr(self, 'origenes_fn'):
                    self.origenes_fn[0][pn] = o
            params.append((pn, pt))
            if self.es('op', ','):
                self.i += 1
        self.tomar('op', ')')
        ret = None
        if self.es('op', '->'):
            self.i += 1; ret = self.tipo_expr()
            u = self.unidad_opcional()
            if u is not None and hasattr(self, 'unidades_fn'):
                self.unidades_fn = (self.unidades_fn[0], u)
            o = self.origen_opcional()
            if getattr(self, 'por_ultimo', None):
                self.por_fn[''] = self.por_ultimo; self.por_ultimo = None
            if o is not None and hasattr(self, 'origenes_fn'):
                self.origenes_fn = (self.origenes_fn[0], o)
        self.tomar('NL')
        efectos, req, aseg = None, None, None
        if self.es('INDENT'):
            self.i += 1
            while not self.es('DEDENT'):
                clave = self.tomar('kw')[1]
                self.tomar('op', ':')
                if clave == 'efectos':
                    if self.es('kw', 'ninguno'):
                        self.i += 1; efectos = ()
                    else:
                        ef = [self.tomar('name')[1]]
                        while self.es('op', ','):
                            self.i += 1; ef.append(self.tomar('name')[1])
                        efectos = tuple(ef)
                elif clave == 'requiere':
                    req = self.expr()
                elif clave == 'asegura':
                    aseg = self.expr()
                else:
                    raise ErrorCompilacion(f'línea {n}: cláusula desconocida {clave!r}')
                self.tomar('NL')
            self.tomar('DEDENT')
        self.tomar('op', '='); self.tomar('NL')
        cuerpo = self.bloque()
        return ('fn', nombre, tuple(params), ret, efectos, req, aseg, cuerpo, n)

    def entrada(self):
        # entrada leer_x: Caso / campo: "Columna", "Otro nombre" en u entre a y b es "x" | "y" o "" unica
        n = self.ver()[2]; self.i += 1
        nombre = self.tomar('name')[1]; self.tomar('op', ':')
        caso = self.tomar('name')[1]; self.tomar('NL'); self.tomar('INDENT')
        columnas = []
        def texto():
            return self.tomar('str')[1][1:-1]
        def limite():
            signo = ''
            if self.es('op', '-'):
                self.i += 1; signo = '-'
            return (signo + str(self.tomar('num')[1]), self.unidad_opcional())
        while not self.es('DEDENT'):
            nc = self.ver()[2]
            campo = self.nombre_campo(); self.tomar('op', ':')
            textos = [texto()]
            while self.es('op', ','):
                self.i += 1; textos.append(texto())
            unidad = limites = valores = None
            vacia = unica = False
            if self.es('kw', 'en'):
                self.i += 1; tk = self.ver()
                unidad = self.unidad_opcional()
                if unidad is None:
                    raise ErrorCompilacion(f'línea {nc}: la entrada «{nombre}» lee «{campo}» en «{tk[1]}», que no es una unidad declarada')
            if self.ver()[:2] == ('name', 'entre'):
                self.i += 1; desde = limite(); self.tomar('kw', 'y'); limites = (desde, limite())
            if self.ver()[:2] == ('name', 'es'):
                self.i += 1; valores = [texto()]
                while self.es('op', '|'):
                    self.i += 1; valores.append(texto())
                valores = tuple(valores)
            if self.es('kw', 'o'):
                self.i += 1
                if texto() != '':
                    raise ErrorCompilacion(f'línea {nc}: la entrada «{nombre}» lee «{campo}» con un valor puesto cuando falta: '
                                           f'solo se acepta o "", que dice que la celda puede venir vacía; lo que nadie escribió no se inventa')
                vacia = True
            if self.ver()[:2] == ('name', 'unica'):
                self.i += 1; unica = True
                if self.es('kw', 'con'):
                    # la clave son dos columnas juntas: un pedido puede traer varias partes
                    self.i += 1; unica = self.nombre()
            if self.ver()[:2] == ('name', 'como') and self.ver(1)[:2] == ('name', 'medido'):
                # un conteo que hizo alguien más: se dice a la vista, como al contar en la herramienta
                self.i += 2; self.medidos_entrada.append(campo)
            self.tomar('NL')
            columnas.append((campo, tuple(textos), unidad, limites, valores, vacia, unica, nc))
        self.tomar('DEDENT')
        return ('entrada', nombre, caso, tuple(columnas), n)

    def busqueda(self):
        # buscar "texto" / con a: T entre x y z, ... / condición: el verificador busca valores que la cumplan
        n = self.ver()[2]; self.i += 1
        texto = self.tomar('str')[1][1:-1]
        self.tomar('NL'); self.tomar('INDENT')
        if not self.es('kw', 'con'):
            raise ErrorCompilacion(f'línea {n}: una búsqueda dice qué valores prueba con «con»: con a: Flotante entre 1 y 9')
        self.i += 1
        vars_ = []
        while True:
            vn = self.nombre(); self.tomar('op', ':')
            tv = self.tipo_expr()
            if self.ver()[0] == 'name' and self.ver()[1] == 'entre':
                self.i += 1
                desde = self.suma(); self.tomar('kw', 'y'); hasta = self.suma()
                tv = ('Rango', tv, desde, hasta)
            vars_.append((vn, tv))
            if not self.es('op', ','):
                break
            self.i += 1
        self.tomar('NL')
        e = self.bloque()
        if len(e[1]) == 1:
            e = e[1][0]
        self.tomar('DEDENT')
        return ('busqueda', texto, tuple(vars_), e, n)

    def propiedad(self):
        n = self.tomar('kw', 'propiedad')[2]
        texto = self.tomar('str')[1][1:-1]
        self.tomar('NL'); self.tomar('INDENT')
        vars_ = []
        if not self.es('kw', 'para'):
            # propiedad fija: sin «para todo», se revisa una vez
            stmts = []
            while not self.es('DEDENT'):
                stmts.append(self.sentencia())
            self.tomar('DEDENT')
            e = stmts[0] if len(stmts) == 1 else ('bloque', tuple(stmts))
            return ('propiedad', texto, (), e, n)
        self.tomar('kw', 'para'); self.tomar('kw', 'todo')
        while True:
            vn = self.nombre(); self.tomar('op', ':')
            tv = self.tipo_expr()
            # «d: Flotante entre 1 y 5»: el verificador solo arma valores dentro de ese rango
            if self.ver()[0] == 'name' and self.ver()[1] == 'entre':
                self.i += 1
                desde = self.suma(); self.tomar('kw', 'y'); hasta = self.suma()
                tv = ('Rango', tv, desde, hasta)
            vars_.append((vn, tv))
            if not self.es('op', ','):
                break
            self.i += 1
        # «para todo m: Material cuando m.lote > 0»: los casos que no cumplen se descartan antes del cuerpo
        cuando = None
        if self.ver()[0] == 'name' and self.ver()[1] == 'cuando':
            self.i += 1
            cuando = self.expr()
        self.tomar('NL')
        # el cuerpo es un bloque: puede nombrar valores intermedios, y la última línea es la afirmación
        e = self.bloque()
        if len(e[1]) == 1:
            e = e[1][0]
        self.tomar('DEDENT')
        if cuando is not None:
            e = ('si', cuando, e, ('bool', True), n)
        return ('propiedad', texto, tuple(vars_), e, n)

    def bloque(self):
        self.tomar('INDENT')
        stmts = []
        while not self.es('DEDENT'):
            stmts.append(self.sentencia())
        self.tomar('DEDENT')
        return ('bloque', tuple(stmts))

    def sentencia(self):
        n = self.ver()[2]
        if self.ver()[0] == 'kw' and self.es('op', '=', 1) and not self.es_nombre():
            raise ErrorCompilacion(f'línea {n}: «{self.ver()[1]}» es palabra reservada y no puede ser nombre; usa otro nombre')
        if self.es_nombre() and self.es('op', '=', 1):
            nombre = self.nombre(); self.i += 1
            sig, sig2 = self.ver(), self.ver(1)
            if sig[0] == 'kw' and sig[1] in ('si', 'segun') and not (sig2[0] == 'op' and sig2[1] not in ('(', '[', '-')) and sig2[0] != 'NL' and not (sig[1] == 'si' and self.si_de_una_linea()):
                # una decisión puede dar el valor de un nombre: cada rama termina con el valor
                e = self.si() if sig[1] == 'si' else self.segun()
                if e[0] == 'si' and e[3] is None:
                    raise ErrorCompilacion(f'línea {n}: «{nombre} = si ...» necesita un «sino»: si la condición no se cumple, {nombre} también necesita un valor')
                return ('asigna', nombre, e, n)
            e = self.expr(); self.tomar('NL')
            return ('asigna', nombre, e, n)
        if self.es('kw', 'segun'):
            return self.segun()
        if self.es('kw', 'si'):
            sig = self.ver(1)
            # «si» abre una decisión salvo que lo siga un operador: entonces es un nombre
            if not ((sig[0] == 'op' and sig[1] not in ('(', '[', '-')) or sig[0] == 'NL') and not self.si_de_una_linea():
                return self.si()
        if False:
            nombre = None
            e = self.expr(); self.tomar('NL')
            return ('asigna', nombre, e, n)
        e = self.expr(); self.tomar('NL')
        return e

    def segun(self):
        n = self.tomar('kw', 'segun')[2]
        e = self.expr()
        hoy = None
        if self.ver()[0] == 'name' and self.ver()[1] == 'al':
            # «segun m.demanda al HOY»: abre un dato con vigencia, con los casos Vigente(d) y Vencido(d, dias)
            self.i += 1
            hoy = self.expr()
        self.tomar('NL'); self.tomar('INDENT')
        casos = []
        while not self.es('DEDENT'):
            pat = self.patron()
            if self.es('op', '|'):            # casos unidos: A | B -> ...
                alts = [pat]
                while self.es('op', '|'):
                    self.i += 1; alts.append(self.patron())
                pat = ('alt', tuple(alts))
            self.tomar('op', '->')
            if self.es('NL'):
                # rama de varias líneas: un bloque con sangría, que termina con el valor de la rama
                self.i += 1
                cuerpo = self.bloque()
                if len(cuerpo[1]) == 1 and cuerpo[1][0][0] != 'asigna':
                    cuerpo = cuerpo[1][0]
            else:
                cuerpo = self.expr(); self.tomar('NL')
            casos.append((pat, cuerpo))
        self.tomar('DEDENT')
        def hay_o_falta(p):
            return (p[0] == 'ctor' and p[1] == 'Hay') or (p[0] in ('nombre', 'ctorx') and p[1] in ('Falta', 'Hay'))
        if hoy is None and e[0] == 'campo' and any(p[0] == 'alt' and any(hay_o_falta(q) for q in p[1]) for p, _ in casos):
            raise ErrorCompilacion(f'línea {n}: unir Hay y Falta en un mismo caso no decide nada: el dato puede faltar, y hay que decir qué hacer '
                                   f'cuando está (Hay(q) -> ...) y cuando no (Falta -> ...), en dos casos')
        if hoy is None and e[0] == 'campo' and any(hay_o_falta(p) for p, _ in casos):
            # «segun x.seguridad / Hay(q) -> ... / Falta -> ...»: abre un dato que puede faltar
            ramas = {}
            for pat, cuerpo in casos:
                if pat[0] == 'ctor' and pat[1] == 'Hay' and len(pat[2]) == 1 and pat[2][0][0] == 'nombre':
                    ramas['Hay'] = (pat[2][0][1], cuerpo)
                elif pat[0] == 'ctorx' and pat[1] == 'Hay':
                    ramas['Hay'] = ('_', cuerpo)
                elif pat[0] in ('nombre', 'ctorx') and pat[1] == 'Falta':
                    ramas['Falta'] = cuerpo
                else:
                    raise ErrorCompilacion(f'línea {n}: un dato que puede faltar se abre con dos casos: Hay(q) y Falta')
            if set(ramas) != {'Hay', 'Falta'}:
                falta_caso = ({'Hay', 'Falta'} - set(ramas)).pop()
                raise ErrorCompilacion(f'línea {n}: falta el caso {falta_caso}: un dato que puede faltar puede estar o no, y hay que decir qué hacer en los dos')
            valor = ('campo', e[1], e[2], e[3], 'falta')
            nombre_hay, cuerpo_hay = ramas['Hay']
            resto = cuerpo_hay[1] if cuerpo_hay[0] == 'bloque' else (cuerpo_hay,)
            hay = ('bloque', ((('asigna', nombre_hay, valor, n),) if nombre_hay != '_' else ()) + tuple(resto))
            return ('si', ('es_falta', valor, n), ramas['Falta'], hay, n)
        if hoy is not None:
            if e[0] != 'campo':
                raise ErrorCompilacion(f'línea {n}: «segun ... al» abre un campo con vigencia, como «segun m.demanda al HOY» o «segun e.a_mano al m.hoy»')
            ramas = {}
            for pat, cuerpo in casos:
                if pat[0] == 'ctorx' and pat[1] in ('Vigente', 'Vencido'):
                    # «Vigente(..)» y «Vencido(..)»: el caso sin nombrar sus datos
                    ramas[pat[1]] = (('_',) if pat[1] == 'Vigente' else ('_', '_'), cuerpo)
                elif pat[0] == 'ctor' and pat[1] == 'Vigente' and len(pat[2]) == 1 and pat[2][0][0] == 'nombre':
                    ramas['Vigente'] = ((pat[2][0][1],), cuerpo)
                elif pat[0] == 'ctor' and pat[1] == 'Vencido' and len(pat[2]) == 2 and all(x[0] == 'nombre' for x in pat[2]):
                    ramas['Vencido'] = ((pat[2][0][1], pat[2][1][1]), cuerpo)
                else:
                    raise ErrorCompilacion(f'línea {n}: «segun ... al» lleva dos casos: Vigente(d) y Vencido(d, dias)')
            if set(ramas) != {'Vigente', 'Vencido'}:
                falta = ({'Vigente', 'Vencido'} - set(ramas)).pop()
                raise ErrorCompilacion(f'línea {n}: falta el caso {falta}: un dato con vigencia puede estar vigente o vencido, y hay que decir qué hacer en los dos')
            return ('vigencia_segun', e[1], e[2], hoy, ramas['Vigente'], ramas['Vencido'], n)
        return ('segun', e, tuple(casos), n)

    def patron(self):
        tk = self.ver()
        if tk[0] in ('num', 'str') or (self.es('op', '-') and self.ver(1)[0] == 'num'):
            return ('lit', self.unario())          # un valor literal: 3, -1, "MT-40"
        if self.es('op', '['):                       # patrones de lista: [], [x], [x, ...resto]
            self.i += 1
            subs, resto = [], None
            while not self.es('op', ']'):
                if self.es('op', '.') and self.es('op', '.', 1) and self.es('op', '.', 2):
                    self.i += 3; resto = self.nombre()
                    break
                subs.append(self.patron())
                if self.es('op', ','):
                    self.i += 1
            self.tomar('op', ']')
            return ('plista', tuple(subs), resto)
        if self.es('kw', 'ok') or self.es('kw', 'error'):
            k = self.tomar('kw')[1]
            self.tomar('op', '('); inner = self.patron(); self.tomar('op', ')')
            return (k, inner)
        nombre = self.nombre()
        if self.es('op', '(') and self.es('op', '.', 1) and self.es('op', '.', 2) and self.es('op', ')', 3):
            self.i += 4
            return ('ctorx', nombre)                 # «Caso(..)»: el caso, con los datos que traiga
        if self.es('op', '('):
            self.i += 1
            subs = []
            while not self.es('op', ')'):
                subs.append(self.patron())
                if self.es('op', ','):
                    self.i += 1
            self.tomar('op', ')')
            return ('ctor', nombre, tuple(subs))
        return ('nombre', nombre)

    def si(self):
        n = self.tomar('kw', 'si')[2]
        cond = self.expr(); self.tomar('NL')
        entonces = self.bloque()
        sino = None
        if self.es('kw', 'sino'):
            self.i += 1
            if self.es('kw', 'si'):          # «sino si»: una cadena sin anidar
                sino = ('bloque', (self.si(),))
            else:
                self.tomar('NL'); sino = self.bloque()
        return ('si', cond, entonces, sino, n)

    # expresiones, de menor a mayor precedencia
    def expr(self):
        return self.o_()

    def o_(self):
        e = self.y_()
        while self.es('kw', 'o'):
            n = self.ver()[2]; self.i += 1
            e = ('bin', 'o', e, self.y_(), n)
        return e

    def y_(self):
        e = self.no_()
        while self.es('kw', 'y'):
            n = self.ver()[2]; self.i += 1
            e = ('bin', 'y', e, self.no_(), n)
        return e

    def no_(self):
        if self.es('kw', 'no'):
            sig = self.ver(1)
            if sig[0] in EMPIEZA_OPERANDO or (sig[0] == 'kw' and sig[1] in {'verdadero', 'falso', 'ok', 'error', 'no', 'o', 'y', 'si'}) or (sig[0] == 'op' and sig[1] in ('(', '[', '-')):
                n = self.ver()[2]; self.i += 1
                return ('no', self.no_(), n)
        return self.comp()

    def var_recorrido(self):
        # «para o, k en xs»: k es la posición de o en xs, contando desde 0
        var = self.nombre(); pos = None
        if self.es('op', ','):
            self.i += 1; pos = self.nombre()
            if pos == var:
                raise ErrorCompilacion(f'línea {self.ver()[2]}: el elemento y su posición necesitan nombres distintos')
        return var, pos

    @staticmethod
    def nodo_comp(cuerpo, var, fuente, n, filtro, pos, claves=()):
        # sin posición ni orden, el árbol es el mismo de siempre
        if claves:
            return ('comp', cuerpo, var, fuente, n, filtro, pos, claves)
        return ('comp', cuerpo, var, fuente, n, filtro) if pos is None else ('comp', cuerpo, var, fuente, n, filtro, pos)

    def comp(self):
        e = self.concat()
        hoy = None
        if e[0] == 'campo' and self.ver()[0] == 'name' and self.ver()[1] == 'al':
            guarda = self.i
            n = self.ver()[2]; self.i += 1
            try:
                hoy = self.postfijo()
            except ErrorCompilacion:
                hoy = None
            if not (hoy is not None and self.ver()[0] == 'name' and self.ver()[1] == 'es'):
                self.i = guarda; hoy = None
            else:
                self.i += 1
        if hoy is not None:
            # «m.demanda al HOY es Vencido»: pregunta si el dato venció, sin abrirlo
            pats = [self.patron()]
            while self.es('op', '|'):
                self.i += 1; pats.append(self.patron())
            casos = set()
            for p in pats:
                nom = p[1] if p[0] in ('nombre', 'ctorx') or (p[0] == 'ctor' and all(x[0] == 'nombre' and x[1] == '_' for x in p[2])) else None
                if nom not in ('Vigente', 'Vencido'):
                    raise ErrorCompilacion(f'línea {n}: «al ... es» pregunta por Vigente o Vencido, sin nombrar sus datos (para usarlos, abre el dato con «segun ... al»)')
                casos.add(nom)
            return ('vigencia_segun', e[1], e[2], hoy, (('_',), ('bool', 'Vigente' in casos)), (('_', '_'), ('bool', 'Vencido' in casos)), n)
        if self.ver()[0] == 'name' and self.ver()[1] == 'es' and self.ver(1)[0] in ('name', 'num', 'str'):
            # «x es Caso»: ¿el valor es de ese caso?, sin nombrar sus datos
            n = self.ver()[2]; self.i += 1
            pat = self.patron()
            if self.es('op', '|'):
                alts = [pat]
                while self.es('op', '|'):
                    self.i += 1; alts.append(self.patron())
                pat = ('alt', tuple(alts))
            if e[0] == 'campo' and pat[0] in ('nombre', 'ctorx', 'ctor') and pat[1] in ('Hay', 'Falta'):
                # «p.seguridad es Falta»: ¿falta el dato?, sin abrirlo
                pregunta = ('es_falta', ('campo', e[1], e[2], e[3], 'falta'), n)
                return pregunta if pat[1] == 'Falta' else ('no', pregunta, n)
            return ('es', e, pat, n)
        while self.ver()[0] == 'op' and self.ver()[1] in ('==', '!=', '<', '<=', '>', '>='):
            op, n = self.ver()[1], self.ver()[2]; self.i += 1
            # «x == no y»: un «no» justo después de la comparación niega solo el lado derecho
            der = self.no_() if self.es('kw', 'no') and self.ver(1)[0] != 'op' else self.concat()
            e = ('bin', op, e, der, n)
        return e

    def concat(self):
        e = self.suma()
        while self.es('op', '++'):
            n = self.ver()[2]; self.i += 1
            e = ('bin', '++', e, self.suma(), n)
        return e

    def suma(self):
        e = self.mult()
        while self.ver()[0] == 'op' and self.ver()[1] in ('+', '-'):
            op, n = self.ver()[1], self.ver()[2]; self.i += 1
            e = ('bin', op, e, self.mult(), n)
        return e

    def mult(self):
        e = self.unario()
        while self.ver()[0] == 'op' and self.ver()[1] in ('*', '/'):
            op, n = self.ver()[1], self.ver()[2]; self.i += 1
            e = ('bin', op, e, self.unario(), n)
        return e

    def unario(self):
        if self.es('op', '-'):
            n = self.ver()[2]; self.i += 1
            return ('neg', self.unario(), n)
        return self.postfijo()

    def postfijo(self):
        e = self.primario()
        while True:
            n = self.ver()[2]
            if self.es('op', '?'):
                self.i += 1; e = ('prueba', e, n)
            elif self.es('op', '.'):
                self.i += 1; tkc = self.ver(); nc = self.nombre_campo()
                if len(tkc) > 3:
                    nc = Pos(nc, int(tkc[2]), tkc[3][0], tkc[3][1])     # para marcar «x.ciclo_real» entero en un error
                e = ('campo', e, nc, n)
                if self.ver()[0] == 'name' and self.ver()[1] == 'aunque' and self.ver(1)[0] == 'name' and self.ver(1)[1] == 'vencido':
                    # «m.demanda aunque vencido»: lee un dato con vigencia sin abrirlo, a la vista de quien revisa
                    self.i += 2; e = e + ('libre',)
            elif self.es('kw', 'con'):
                self.i += 1; e = ('con', e, self.campos_valor(), n)
            elif (self.ver()[0] == 'name' and self.ver()[1] == 'como' and self.ver(1)[0] == 'name'
                    and self.ver(1)[1] in ('reportado', 'supuesto')):
                # desde la 9.44 solo hay una forma de cambiar el origen a la vista: decir que se contó
                raise ErrorCompilacion(f'línea {n}: «como {self.ver(1)[1]}» ya no existe: lo único que cambia el origen de un número es contarlo '
                                       f'(«... como medido», donde se cuenta). Un dato más firme ya entra donde va uno {self.ver(1)[1]}, sin decir nada')
            elif (self.ver()[0] == 'name' and self.ver()[1] == 'como' and self.ver(1)[0] == 'name'
                    and self.ver(1)[1] in ('medido', 'regreso')):
                # «l.reportada como medido»: cambia el origen de un número a la vista (al recibir y contar)
                self.i += 2; e = ('como', e, self.t[self.i - 1][1], n)
            elif (self.es('name', 'como') and self.ver(1)[0] == 'name' and getattr(self, 'unidades', ())
                    and self.ver(1)[1] not in getattr(self, 'unidades', ())):
                raise ErrorCompilacion(f'línea {n}: «como {self.ver(1)[1]}»: «{self.ver(1)[1]}» no es una unidad declarada '
                                       f'(las unidades son {", ".join(sorted(self.unidades))}), ni un origen (medido, regreso)')
            elif (self.es('name', 'como') and self.ver(1)[0] == 'name'
                    and self.ver(1)[1] in getattr(self, 'unidades', ())):
                # «plazo como dias»: convierte con el factor declarado; se escribe como una multiplicación
                destino = self.ver(1)[1]; self.i += 2
                convs = getattr(self, 'conversiones', {})
                origenes_u = sorted(o for (o, d) in convs if d == destino)
                desde_escrito = None
                if self.es('name', 'desde') and self.ver(1)[0] == 'name':
                    desde_escrito = self.ver(1)[1]; origenes_u = [desde_escrito]; self.i += 2
                    if (desde_escrito, destino) not in convs:
                        raise ErrorCompilacion(f'línea {n}: «como {destino} desde {desde_escrito}»: no hay conversión declarada de {desde_escrito} a {destino}')
                if not origenes_u:
                    raise ErrorCompilacion(f'línea {n}: «como {destino}»: ninguna conversión llega a {destino}. Si el número ya está en {destino}, '
                                           f'quita el «como»; si es un número escrito, escríbelo con su unidad, como «20 {destino}»')
                # el factor sale de la unidad del número, al revisar unidades; si el número no trae unidad,
                # de la única conversión que llega aquí o de la que dice «desde»
                e = ('convierte', e, destino, n, desde_escrito or (origenes_u[0] if len(origenes_u) == 1 else None))
            elif self.es('op', '['):
                raise ErrorCompilacion(f'línea {n}: Xyn no tiene índices de lista (xs[i]); usa ultimos(xs, n), largo, suma o un recorrido [... para x en xs]')
            else:
                return e

    def primario(self):
        tk = self.ver(); n = tk[2]
        if self.es('kw', 'si') and self.si_de_una_linea():
            self.i += 1
            cond = self.expr()
            if not (self.ver()[0] == 'name' and self.ver()[1] == 'entonces'):
                raise ErrorCompilacion(f'línea {n}: falta «entonces» en el «si» de una línea')
            self.i += 1
            a = self.expr()
            if not self.es('kw', 'sino'):
                raise ErrorCompilacion(f'línea {n}: un «si» de una línea necesita «sino»: si la condición no se cumple también hace falta un valor')
            self.i += 1
            b = self.expr()
            return ('si', cond, a, b, n)
        if (tk[0] == 'name' and tk[1] == 'Falta' and getattr(self, 'con_falta', False)
                and not (self.ver(1)[0] == 'op' and self.ver(1)[1] == '(')):
            self.i += 1
            return ('falta', tk[2])
        if tk[0] == 'num':
            self.i += 1
            u = self.unidad_opcional() if not getattr(self, 'sin_unidad_literal', False) else None
            # «7 dias», «20 tarimas»: un número escrito con su unidad
            fin = self.t[self.i - 1]
            v = Pos(tk[1], int(tk[2]), tk[3][0], fin[3][1] if len(fin) > 3 and fin[2] == tk[2] else tk[3][1]) if len(tk) > 3 else tk[1]
            return ('num', v, u) if u is not None else ('num', v)
        if tk[0] == 'str':
            self.i += 1
            return ('str', Pos(tk[1][1:-1], int(tk[2]), tk[3][0], tk[3][1]) if len(tk) > 3 else tk[1][1:-1])
        if self.es('kw', 'verdadero') or self.es('kw', 'falso'):
            self.i += 1; return ('bool', tk[1] == 'verdadero')
        if self.es('kw', 'ok') or self.es('kw', 'error'):
            self.i += 1; self.tomar('op', '(')
            e = self.expr(); self.tomar('op', ')')
            return (tk[1], e, n)
        if self.es('op', '('):
            self.i += 1; e = self.expr(); self.tomar('op', ')'); return e
        if self.es('op', '['):
            self.i += 1
            if self.es('op', ']'):
                self.i += 1; return ('lista', (), n)
            if self.es_nombre() and self.es('op', '=', 1):
                # [s = inicio, siguiente para x en xs]: acumula un estado a lo largo de la lista
                estado = self.nombre(); self.i += 1
                inicio = self.expr(); self.tomar('op', ',')
                cuerpo = self.expr(); self.tomar('kw', 'para')
                var = self.nombre(); self.tomar('kw', 'en')
                fuente = self.expr()
                if var == estado:
                    raise ErrorCompilacion(f'línea {n}: el estado y el elemento necesitan nombres distintos')
                if not self.es('op', ']'):
                    raise ErrorCompilacion(f'línea {n}: un recorrido que acumula termina después de su lista: no lleva «si», «por» ni otro «para»')
                self.i += 1
                return ('acum', estado, inicio, cuerpo, var, fuente, n)
            primero = self.expr()
            if self.es('kw', 'para') and self.ver(1)[0] == 'name' and self.es('op', '(', 2):
                # [h para Elegir(h) en zonas]: solo los elementos de ese caso, con sus datos
                self.i += 1
                pat = self.patron(); self.tomar('kw', 'en')
                fuente = self.expr(); filtro = None
                if self.es('kw', 'si'):
                    self.i += 1; filtro = self.expr()
                if not self.es('op', ']'):
                    raise ErrorCompilacion(f'línea {n}: un recorrido con un caso termina después de su filtro: no lleva «por» ni otro «para»')
                self.i += 1
                return ('pcomp', primero, pat, fuente, filtro, n)
            if self.es('kw', 'para'):
                self.i += 1
                var, pos = self.var_recorrido(); self.tomar('kw', 'en')
                fuente = self.expr(); filtro = None
                if pos is not None and self.es('op', ','):
                    # [r - f para r, f en reales, pronosticos]: dos listas a la par
                    self.i += 1
                    fuente2 = self.expr()
                    if self.es('kw', 'si'):
                        self.i += 1; filtro = self.expr()
                    if not self.es('op', ']'):
                        raise ErrorCompilacion(f'línea {n}: un recorrido de dos listas a la par termina después de su filtro: no lleva «por» ni otro «para»')
                    self.i += 1
                    return ('par', primero, var, fuente, pos, fuente2, filtro, n)
                if self.es('kw', 'para'):
                    # dos recorridos: [e para a en xs para b en ys si c] junta todos los pares
                    self.i += 1
                    var2, pos2 = self.var_recorrido(); self.tomar('kw', 'en')
                    fuente2 = self.expr()
                    if self.es('kw', 'si'):
                        self.i += 1; filtro = self.expr()
                    if self.ver()[0] == 'name' and self.ver()[1] == 'por':
                        raise ErrorCompilacion(f'línea {self.ver()[2]}: «por» no se usa con dos recorridos; ordena primero cada lista y después júntalas')
                    self.tomar('op', ']')
                    return ('llamada', 'aplanar', (self.nodo_comp(self.nodo_comp(primero, var2, fuente2, n, filtro, pos2), var, fuente, n, None, pos),), n)
                if self.es('kw', 'si'):
                    self.i += 1; filtro = self.expr()
                claves = []
                if self.ver()[0] == 'name' and self.ver()[1] == 'por':
                    # [o para o en xs si c por o.dia, o.secuencia]: los elementos que pasan el filtro, ordenados
                    self.i += 1
                    claves.append(self.suma())
                    while self.es('op', ','):
                        self.i += 1; claves.append(self.suma())
                self.tomar('op', ']')
                return self.nodo_comp(primero, var, fuente, n, filtro, pos, tuple(claves))
            elems = [primero]
            while self.es('op', ','):
                self.i += 1; elems.append(self.expr())
            self.tomar('op', ']')
            return ('lista', tuple(elems), n)
        if tk[0] == 'name' or (tk[0] == 'kw' and tk[1] in CONTEXTUALES):
            if tk[0] == 'kw':
                self.ctx.add(self.i)
            self.i += 1
            if self.es('op', '{'):
                return ('rec', tk[1], self.campos_valor(), n)
            if self.es('op', '('):
                self.i += 1
                args = []
                while not self.es('op', ')'):
                    args.append(self.expr())
                    if self.es('op', ','):
                        self.i += 1
                self.tomar('op', ')')
                return ('llamada', tk[1], tuple(args), n)
            return ('var', tk[1], n)
        if tk[0] == 'kw' and tk[1] == 'segun':
            raise ErrorCompilacion(f'línea {n}: un «segun» no puede ir dentro de otra expresión (entre paréntesis, en una suma o como argumento): dale un nombre en su propio renglón (x = segun ...) o ponlo en una función')
        if tk[0] == 'kw' and tk[1] == 'fn':
            raise ErrorCompilacion(f'línea {n}: Xyn no tiene funciones como valor ni lambdas: escribe una función con nombre y llámala')
        if tk[0] == 'kw':
            raise ErrorCompilacion(f'línea {n}: «{tk[1]}» es palabra reservada y no puede usarse aquí como nombre; usa otro nombre')
        raise ErrorCompilacion(f'línea {n}: expresión inesperada {tk[1] or tk[0]!r}')


def texto_expr(e):
    k = e[0]
    if k == 'num':
        return e[1] + (' ' + u_texto(e[2]) if len(e) > 2 else '')
    if k == 'var':
        return e[1]
    if k == 'bin':
        return f'{texto_expr(e[2])} {e[1]} {texto_expr(e[3])}'
    if k == 'llamada':
        return f'{e[1]}(' + ', '.join(texto_expr(a) for a in e[2]) + ')'
    if k == 'campo':
        return f'{texto_expr(e[1])}.{e[2]}'
    if k == 'neg':
        return f'-{texto_expr(e[1])}'
    if k == 'como':
        return f'{texto_expr(e[1])} como {e[2]}'
    return '…'
