"""Prototipo de Xyn: un intérprete para un subconjunto del lenguaje.

Cubre: tipos suma, funciones con tipos, efectos declarados, contratos
(requiere / asegura), Resultado con el operador ?, segun exhaustivo,
si / sino, propiedades probadas con casos aleatorios, registros
(exploracion / produccion) y palabras clave en español o alemán sobre
una sola forma canónica.
"""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

getcontext().prec = 28

# ---------------------------------------------------------------- palabras clave
CANON = ['tipo', 'fn', 'efectos', 'requiere', 'asegura', 'segun', 'si', 'sino',
         'propiedad', 'para', 'todo', 'y', 'o', 'no', 'verdadero', 'falso',
         'ninguno', 'ok', 'error', 'resultado', 'Decimal', 'Texto', 'Bool',
         'Nada', 'Resultado', 'mostrar', 'texto', 'raiz', 'abs', 'escribe',
         'constante', 'con', 'min', 'max', 'acotar', 'Flotante', 'flotante', 'decimal',
         'anfitrion', 'en', 'Lista', 'largo', 'ultimos', 'rango', 'Figura', 'Rect', 'Circulo',
         'Letrero', 'Linea', 'inicio', 'actualizar', 'dibujar', 'modelo', 'evento',
         'suma', 'techo', 'piso', 'redondear', 'aplanar', 'Etiqueta', 'Caja', 'Zona',
         'textos_en', 'zonas_en', 'todas', 'alguna', 'entre', 'primeros', 'incluye', 'empieza_con', 'termina_con', 'por', 'menor_de', 'mayor_de', 'entonces', 'es',
         'mayusculas', 'palabras', 'juntar', 'cuando', 'buscar', 'casi_igual',
         'vale', 'dias', 'desde', 'al', 'aunque', 'vencido', 'Vigente', 'Vencido',
         'medido', 'reportado', 'supuesto', 'como', 'reloj', 'regreso']
ES = {w: w for w in CANON}
DE = {'tipo': 'typ', 'fn': 'fn', 'efectos': 'effekte', 'requiere': 'erfordert',
      'asegura': 'sichert', 'segun': 'gemäß', 'si': 'wenn', 'sino': 'sonst',
      'propiedad': 'eigenschaft', 'para': 'für', 'todo': 'alle', 'y': 'und',
      'o': 'oder', 'no': 'nicht', 'verdadero': 'wahr', 'falso': 'falsch',
      'ninguno': 'keine', 'ok': 'ok', 'error': 'fehler', 'resultado': 'ergebnis',
      'Decimal': 'Dezimal', 'Texto': 'Text', 'Bool': 'Wahrheit', 'Nada': 'Nichts',
      'Resultado': 'Ergebnis', 'mostrar': 'zeige', 'texto': 'text', 'raiz': 'wurzel',
      'abs': 'betrag', 'escribe': 'schreibt', 'constante': 'konstante', 'con': 'mit',
      'min': 'min', 'max': 'max', 'acotar': 'begrenze', 'Flotante': 'Gleitkomma',
      'flotante': 'gleitkomma', 'decimal': 'dezimal', 'anfitrion': 'gastgeber', 'en': 'in',
      'Lista': 'Liste', 'largo': 'länge', 'ultimos': 'letzte', 'rango': 'bereich', 'Figura': 'Figur',
      'Rect': 'Rechteck', 'Circulo': 'Kreis', 'Letrero': 'Schild', 'Linea': 'Linie',
      'inicio': 'start', 'actualizar': 'aktualisieren', 'dibujar': 'zeichnen', 'modelo': 'modell',
      'evento': 'ereignis', 'suma': 'summe', 'techo': 'aufrunden', 'piso': 'abrunden',
      'redondear': 'runde', 'aplanar': 'abflachen', 'Etiqueta': 'Beschriftung', 'Caja': 'Kasten', 'Zona': 'Zone',
      'textos_en': 'texte_in', 'zonas_en': 'zonen_in',
      'todas': 'jede', 'alguna': 'irgendeine', 'entre': 'zwischen',
      'primeros': 'erste', 'incluye': 'enthält', 'empieza_con': 'beginnt_mit', 'termina_con': 'endet_mit',
      'por': 'nach', 'menor_de': 'kleinstes_von', 'mayor_de': 'größtes_von', 'entonces': 'dann', 'es': 'ist',
      'mayusculas': 'großbuchstaben', 'palabras': 'wörter', 'juntar': 'verbinde', 'cuando': 'falls', 'buscar': 'suche', 'casi_igual': 'fast_gleich',
      'vale': 'gilt', 'dias': 'tage', 'desde': 'ab', 'al': 'am', 'aunque': 'obwohl', 'vencido': 'abgelaufen', 'Vigente': 'Gueltig', 'Vencido': 'Abgelaufen',
      'medido': 'gemessen', 'reportado': 'gemeldet', 'supuesto': 'angenommen', 'como': 'als', 'reloj': 'uhr', 'regreso': 'rückkehr'}
LOCALES = {'es': ES, 'de': DE}
KEYWORDS = {'tipo', 'fn', 'efectos', 'requiere', 'asegura', 'segun', 'si', 'sino',
            'propiedad', 'para', 'todo', 'y', 'o', 'no', 'verdadero', 'falso',
            'ninguno', 'ok', 'error', 'constante', 'con', 'anfitrion', 'en'}


# Palabras clave contextuales (versión 8): valen como nombres donde se espera un nombre.
CONTEXTUALES = {'o', 'y', 'si', 'no'}
EMPIEZA_OPERANDO = {'name', 'num', 'str'}


class XynError(Exception):
    pass

class ErrorCompilacion(XynError):
    pass

class ContratoRoto(XynError):
    pass


# ---------------------------------------------------------------- léxico
TOKEN_RE = re.compile(r'''
    (?P<num>\d+(\.\d+)?)
  | (?P<str>"[^"\n]*")
  | (?P<op>\+\+|->|==|!=|<=|>=|\|>|[-+*/<>=(),:\[\]|?{}.])
  | (?P<name>[^\W\d]\w*)
  | (?P<ws>[ \t]+)
  | (?P<bad>.)
''', re.X)


def leer_registro(fuente):
    m = re.match(r'\s*#\s*(registro|register)\s*:\s*(\w+)', fuente)
    if not m:
        return 'exploracion'
    r = m.group(2)
    return {'produktion': 'produccion', 'erkundung': 'exploracion'}.get(r, r)


OPS_QUE_SIGUEN = {'++', '+', '-', '*', '/', '==', '!=', '<', '>', '<=', '>='}


def tokenizar(fuente, locale='es'):
    inv = {v: k for k, v in LOCALES[locale].items()}
    toks, pila = [], [0]
    abiertos = []                      # paréntesis, corchetes y llaves sin cerrar: la línea sigue abajo
    colgada = False                    # la línea anterior terminó en un operador
    for n, linea in enumerate(fuente.split('\n'), 1):
        sin_com = re.sub(r'#.*$', '', linea) if '"' not in linea else _quitar_comentario(linea)
        if not sin_com.strip():
            continue
        ind = len(sin_com) - len(sin_com.lstrip(' '))
        if not abiertos and not colgada:   # en una continuación la sangría no cuenta
            if ind > pila[-1]:
                pila.append(ind); toks.append(('INDENT', None, n))
            while ind < pila[-1]:
                pila.pop(); toks.append(('DEDENT', None, n))
            if ind != pila[-1]:
                raise ErrorCompilacion(f'línea {n}: sangría inconsistente')
        for m in TOKEN_RE.finditer(sin_com.strip()):
            k = m.lastgroup
            v = m.group()
            if k == 'ws':
                continue
            if k == 'bad':
                raise ErrorCompilacion(f'línea {n}: carácter inesperado {v!r}')
            if k == 'op' and v in ')]}' and toks and toks[-1][:2] == ('op', ','):
                toks.pop()                 # coma final: [a, b,] es [a, b]
            if k == 'op' and v in '([{':
                abiertos.append((v, n))
            elif k == 'op' and v in ')]}':
                if not abiertos or '([{'[')]}'.index(v)] != abiertos[-1][0]:
                    raise ErrorCompilacion(f'línea {n}: «{v}» no cierra nada abierto' if not abiertos else f'línea {n}: «{v}» cierra el «{abiertos[-1][0]}» de la línea {abiertos[-1][1]}, que necesita «{")]}"["([{".index(abiertos[-1][0])]}»')
                abiertos.pop()
            if k == 'name':
                v = inv.get(v, v)          # a la forma canónica
                k = 'kw' if v in KEYWORDS else 'name'
            toks.append((k, v, n, (ind + m.start(), ind + m.end())))
        ultimo = toks[-1] if toks else None
        colgada = ultimo is not None and ultimo[0] == 'op' and (ultimo[1] in OPS_QUE_SIGUEN or ultimo[1] == ',') and ultimo[2] == n
        # «y» y «o» al final también siguen, si hacen de operador: hay algo antes en la línea y no es «.», «->» ni «=»
        # (así «j.pelota.y», «-> o» o una línea con solo «o» no siguen). Regla probada en experimentos/fase2/hofstadter.
        if ultimo is not None and ultimo[2] == n and ultimo[0] == 'kw' and ultimo[1] in ('y', 'o') and len(toks) > 1:
            previo = toks[-2]
            if previo[2] == n and previo[0] not in ('NL', 'INDENT', 'DEDENT') and previo[1] not in ('.', '->', '='):
                colgada = True
        if not abiertos and not colgada:   # termina en un operador: la expresión sigue abajo
            toks.append(('NL', None, n))
    if colgada:
        raise ErrorCompilacion(f'línea {ultimo[2]}: la línea termina en «{ultimo[1]}» y no sigue nada')
    if abiertos:
        v, n = abiertos[-1]
        raise ErrorCompilacion(f'línea {n}: «{v}» se abre y nunca se cierra')
    while len(pila) > 1:
        pila.pop(); toks.append(('DEDENT', None, 0))
    toks.append(('EOF', None, 0))
    return toks


def _quitar_comentario(linea):
    dentro = False
    for i, ch in enumerate(linea):
        if ch == '"':
            dentro = not dentro
        elif ch == '#' and not dentro:
            return linea[:i]
    return linea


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
        self.saltar_nl()
        while not self.es('EOF'):
            if (self.ver()[0] == 'name' and self.ver()[1] == 'unidad' and self.ver(1)[0] == 'name'
                    and self.ver(2)[0] == 'op' and self.ver(2)[1] == '='):
                # «unidad semanas = 5 dias»: una unidad que se convierte en otra con un factor fijo
                n = self.ver()[2]; self.i += 1
                nueva = self.tomar('name')[1]; self.tomar('op', '=')
                factor = self.tomar('num')[1]
                base_u = self.tomar('name')[1]
                if base_u not in getattr(self, 'unidades', set()):
                    raise ErrorCompilacion(f'línea {n}: «{nueva} = {factor} {base_u}» convierte a «{base_u}», que no se ha declarado: declara primero «unidad {base_u}»')
                self.tomar('NL')
                self.unidades = set(self.unidades) | {nueva}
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
                nombres = [self.tomar('name')[1]]
                while self.es('op', ','):
                    self.i += 1; nombres.append(self.tomar('name')[1])
                self.tomar('NL')
                self.unidades = set(getattr(self, 'unidades', set())) | set(nombres)
                if 'dias' in nombres:
                    self.unidades.add('fecha')     # con «dias», «fecha» es un día del calendario: dias es cuánto dura
                decl.append(('unidades', tuple(nombres), n))
            elif self.es('kw', 'tipo'):
                self.unidades_pend = []
                self.unidades_ctor_pend = []
                self.vigencias_pend = []
                self.origenes_pend = []
                self.relojes_pend = []
                self.ctor_marcas_pend = []
                decl.append(self.tipo())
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
                decl.append(self.fn())
                if self.unidades_fn[0] or self.unidades_fn[1] is not None:
                    decl.append(('unidad_fn', decl[-1][1], tuple(self.unidades_fn[0].items()), self.unidades_fn[1]))
                if self.origenes_fn[0] or self.origenes_fn[1] is not None:
                    decl.append(('origen_fn', decl[-1][1], tuple(self.origenes_fn[0].items()), self.origenes_fn[1], decl[-1][-1]))
            elif self.es('kw', 'propiedad'):
                decl.append(self.propiedad())
            elif self.ver()[0] == 'name' and self.ver()[1] == 'buscar' and self.ver(1)[0] == 'str':
                decl.append(self.busqueda())
            elif self.es('kw', 'anfitrion'):
                n = self.tomar('kw', 'anfitrion')[2]; self.tomar('NL'); self.tomar('INDENT')
                campos = {}
                while not self.es('DEDENT'):
                    clave = self.tomar('name')[1]; self.tomar('op', ':')
                    if clave in ('cuenta', 'regresa'):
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
                    o = self.origen_opcional()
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
            return tk[1]
        return interna

    def campos_tipo(self):
        self.tomar('op', '{')
        campos = []
        while not self.es('op', '}'):
            cn = self.nombre_campo(); self.tomar('op', ':')
            campos.append((cn, self.tipo_expr()))
            u = self.unidad_opcional()
            if u is not None and hasattr(self, 'unidades_pend'):
                self.unidades_pend.append((cn, u))
            o = self.origen_opcional()
            if o is not None and hasattr(self, 'origenes_pend'):
                self.origenes_pend.append((cn, o))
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
                if not (self.ver()[0] == 'name' and self.ver()[1] == 'dias'):
                    raise ErrorCompilacion(f'línea {n}: la vigencia se escribe «vale 30 dias desde fecha»')
                self.i += 1
                if not (self.ver()[0] == 'name' and self.ver()[1] == 'desde'):
                    raise ErrorCompilacion(f'línea {n}: la vigencia se escribe «vale 30 dias desde fecha»')
                self.i += 1
                fecha = self.nombre_campo()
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
                self.o_interna = self.ver()[1]; self.i += 1     # «Lista[Flotante pz medido]»: la lista lleva el origen de sus elementos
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
                self.i += 1; e = ('campo', e, self.nombre_campo(), n)
                if self.ver()[0] == 'name' and self.ver()[1] == 'aunque' and self.ver(1)[0] == 'name' and self.ver(1)[1] == 'vencido':
                    # «m.demanda aunque vencido»: lee un dato con vigencia sin abrirlo, a la vista de quien revisa
                    self.i += 2; e = e + ('libre',)
            elif self.es('kw', 'con'):
                self.i += 1; e = ('con', e, self.campos_valor(), n)
            elif (self.ver()[0] == 'name' and self.ver()[1] == 'como' and self.ver(1)[0] == 'name'
                    and self.ver(1)[1] in ('medido', 'reportado', 'supuesto', 'regreso')):
                # «l.reportada como medido»: cambia el origen de un número a la vista (al recibir y contar)
                self.i += 2; e = ('como', e, self.t[self.i - 1][1], n)
            elif (self.es('name', 'como') and self.ver(1)[0] == 'name'
                    and self.ver(1)[1] in getattr(self, 'unidades', ())):
                # «plazo como dias»: convierte con el factor declarado; se escribe como una multiplicación
                destino = self.ver(1)[1]; self.i += 2
                convs = getattr(self, 'conversiones', {})
                origenes_u = sorted(o for (o, d) in convs if d == destino)
                if self.es('name', 'desde') and self.ver(1)[0] == 'name':
                    origenes_u = [self.ver(1)[1]]; self.i += 2
                if not origenes_u:
                    raise ErrorCompilacion(f'línea {n}: «como {destino}» convierte con un factor declarado, y nada se convierte a {destino}: '
                                           f'declara la conversión desde la unidad del número, por ejemplo «unidad h = 60 min» antes de «como min»')
                if len(origenes_u) == 1:
                    # se escribe como una multiplicación por el factor, con su unidad: semanas por dias/semanas da dias
                    desde = origenes_u[0]
                    e = ('bin', '*', e, ('num', repr(convs[(desde, destino)]), u_norm([destino], [desde])), n)
                else:
                    # varias unidades se convierten a esta: el factor sale de la unidad del número, al revisar unidades
                    e = ('convierte', e, destino, n)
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
        if tk[0] == 'num':
            self.i += 1
            u = self.unidad_opcional() if not getattr(self, 'sin_unidad_literal', False) else None
            # «7 dias», «20 tarimas»: un número escrito con su unidad
            return ('num', tk[1], u) if u is not None else ('num', tk[1])
        if tk[0] == 'str':
            self.i += 1; return ('str', tk[1][1:-1])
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
DIAS = (('dias', 1),)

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
MARCAS = set(MARCAS_COMO.values())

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
    m = re.search(r'^\s*#\s*(numeros|números|zahlen)\s*:\s*(\w+)', fuente, re.M)
    if not m:
        return 'decimal'
    v = m.group(2).lower()
    return {'gleitkomma': 'flotante', 'dezimal': 'decimal'}.get(v, v)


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
        self.registros = {d[1]: dict(d[2]) for d in decl if d[0] == 'registro'}
        self.vig = vigencias_de(decl)
        self.consts = {d[1]: d[2] for d in decl if d[0] == 'const'}
        self.const_neg = {d[1] for d in decl if d[0] == 'const' and isinstance(d[3], tuple) and
                          (d[3][:1] == ('neg',) or (d[3][:1] == ('num',) and float(d[3][1]) < 0))}
        ev = next((dict(d[1]).get('evento') for d in decl if d[0] == 'anfitrion'), None)
        self.evento = ev if ev else TXT
        self.errores = []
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

    def err(self, n, msg):
        self.errores.append(f'línea {n}: {msg}')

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
        for n, msg in analizar_origenes(decl, self.vig, self.reg_de):
            self.err(n, msg)
        self.revisar_marcas(decl)
        self.conversiones_resueltas = {}
        for n, msg in analizar_unidades(decl, self.reg_de, self.solo_pruebas, self.conversiones_resueltas):
            self.err(n, msg)
        if self.errores:
            raise ErrorCompilacion('\n'.join(self.errores))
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
        def reinicia(e):
            # armar el modelo con un día escrito es volver a empezar el calendario: regresa el día
            if e[:1] == ('rec',) and e[1] == modelo:
                for cn, ce in e[2]:
                    if (modelo, cn) in relojes and isinstance(ce, tuple) and (ce[:1] == ('num',) or (ce[:1] == ('var',) and ce[1] in consts)):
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
        for pat, rama in ramas:
            usa = marcas(rama, set())
            for ev in sorted(nombres_pat(pat)):
                for m in sorted(usa):
                    if ev not in permitidos[m]:
                        verbo = 'decir que algo se contó' if m == 'cuenta' else 'regresar el día'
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
                        pista = ' (es un Resultado: usa ? o segun)' if t and t[0] == 'Resultado' else ''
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
            for cn, ce in campos:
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
            # poner fecha nueva a un dato que vence es decir que se acaba de contar: el efecto «cuenta», con o sin «como medido»
            valores = dict(e[2])
            if not getattr(self, 'en_propiedad', False) and any(
                    reg == t[0] and fecha in valores and not (isinstance(valores[fecha], tuple) and valores[fecha][:1] == ('campo',) and valores[fecha][2] == fecha)
                    for campo, (reg, _, fecha) in self.vig.items()):
                ef = set(ef) | {'cuenta'}
            for cn, ce in e[2]:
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


# ---------------------------------------------------------------- ejecución
class Ctor:
    def __init__(self, nombre, args=()):
        self.nombre, self.args = nombre, tuple(args)
    def __eq__(self, o):
        return isinstance(o, Ctor) and o.nombre == self.nombre and o.args == self.args
    def __hash__(self):
        return hash((self.nombre, self.args))
    def __repr__(self):
        return self.nombre + (f'({", ".join(map(fmt, self.args))})' if self.args else '')


class Res:
    def __init__(self, ok, valor):
        self.ok, self.valor = ok, valor
    def __eq__(self, o):
        return isinstance(o, Res) and o.ok == self.ok and o.valor == self.valor
    def __repr__(self):
        return f'{"ok" if self.ok else "error"}({fmt(self.valor)})'


class Propaga(Exception):
    def __init__(self, res):
        self.res = res


def fmt(v):
    if isinstance(v, float):        # igual que String(x) en JavaScript
        return str(int(v)) if v.is_integer() and abs(v) < 1e21 else repr(v)
    if isinstance(v, Decimal):
        s = format(v.normalize(), 'f') if v == v.to_integral() else format(v, 'f')
        return s
    return str(v)


def _clave(a):
    if a is None or isinstance(a, (str, float, int, bool, Decimal)):
        return (type(a), a)
    if isinstance(a, Ctor) and not a.args:
        return ('C', a.nombre)
    if isinstance(a, list) and len(a) <= 64:
        # una lista se reconoce por sus elementos: así «resto» en un patrón [x, ...resto] también se recuerda
        return ('L',) + tuple(_clave(x) for x in a)
    return ('id', id(a))


class Interprete:
    def __init__(self, decl, salida):
        self.flotante = any(d[0] == 'numeros' and d[1] == 'flotante' for d in decl)
        self.fns = {d[1]: d for d in decl if d[0] == 'fn'}
        self.ctores = {c for d in decl if d[0] == 'tipo' for c in d[2]}
        self.ctor_args = {c: a for d in decl if d[0] == 'tipo' for c, a in zip(d[2], d[4])}
        self.vig = vigencias_de(decl)
        self.salida = salida
        self.pila = []
        self.consts = {}
        # Memoria de llamadas: una función sin efectos con los mismos argumentos da siempre lo mismo.
        # Los valores de Xyn no cambian nunca después de creados, así que un mismo objeto es el mismo valor.
        self.memo = {}
        self.puras = {d[1] for d in decl if d[0] == 'fn' and d[4] == ()}
        for d in decl:
            if d[0] == 'const':
                self.consts[d[1]] = self.ev(d[3], {})

    def llamar(self, nombre, args):
        if nombre == 'mostrar':
            self.salida.append(args[0]); return None
        if nombre == 'texto':
            return fmt(args[0])
        if nombre == 'raiz':
            return args[0] ** 0.5 if isinstance(args[0], float) else args[0].sqrt()
        if nombre in self.ctor_args:
            return Ctor(nombre, args)
        if nombre == 'aplanar':
            return [x for sub in args[0] for x in sub]
        if nombre == 'todas' and nombre not in self.fns:
            return all(args[0])
        if nombre == 'alguna' and nombre not in self.fns:
            return any(args[0])
        if nombre == 'textos_en' and nombre not in self.fns:
            return [f.args[2] for f in args[0] if isinstance(f, Ctor) and f.nombre in ('Letrero', 'Etiqueta')]
        if nombre == 'zonas_en' and nombre not in self.fns:
            return [f.args[4] for f in args[0] if isinstance(f, Ctor) and f.nombre == 'Zona']
        if nombre == 'suma':
            return sum(args[0], 0.0 if self.flotante else Decimal(0))
        if nombre in ('techo', 'piso'):
            import math
            f = math.ceil if nombre == 'techo' else math.floor
            return float(f(args[0])) if self.flotante else Decimal(f(args[0]))
        if nombre == 'redondear':
            if self.flotante:
                # igual que Math.round en JavaScript: la mitad redondea hacia arriba (round de Python redondea al par)
                f = 10.0 ** int(args[1])
                return float(_piso(args[0] * f + 0.5) / f)
            return args[0].quantize(Decimal(1).scaleb(-int(args[1])), rounding='ROUND_HALF_UP')
        if nombre == 'largo':
            return float(len(args[0])) if self.flotante else Decimal(len(args[0]))
        if nombre == 'ultimos':
            n = int(args[1])
            return list(args[0][-n:]) if n > 0 else []
        if nombre == 'primeros' and nombre not in self.fns:
            n = int(args[1])
            return list(args[0][:n]) if n > 0 else []
        if nombre == 'menor_de' and nombre not in self.fns:
            return min(args[0]) if args[0] else args[1]
        if nombre == 'mayor_de' and nombre not in self.fns:
            return max(args[0]) if args[0] else args[1]
        if nombre == 'incluye' and nombre not in self.fns:
            return args[1] in args[0]
        if nombre == 'casi_igual' and nombre not in self.fns:
            a, b = float(args[0]), float(args[1])
            return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
        if nombre == 'mayusculas' and nombre not in self.fns:
            return args[0].upper()
        if nombre == 'palabras' and nombre not in self.fns:
            return [p for p in args[0].split(' ') if p != '']
        if nombre == 'juntar' and nombre not in self.fns:
            return args[1].join(args[0])
        if nombre == 'empieza_con' and nombre not in self.fns:
            return args[0].startswith(args[1])
        if nombre == 'termina_con' and nombre not in self.fns:
            return args[0].endswith(args[1])
        if nombre == 'rango':
            return [float(i) if self.flotante else Decimal(i) for i in range(int(args[0]))]
        if nombre == 'flotante':
            return float(args[0])
        if nombre == 'decimal':
            return Decimal(repr(args[0]))
        if nombre == 'abs':
            return abs(args[0])
        if nombre == 'min':
            return min(args)
        if nombre == 'max':
            return max(args)
        if nombre == 'acotar':
            return min(max(args[0], args[1]), args[2])
        if nombre in self.puras:
            clave = (nombre,) + tuple(_clave(a) for a in args)
            hit = self.memo.get(clave)
            if hit is not None:
                return hit[1]
            v = self._llamar(nombre, args)
            if len(self.memo) > 1000000:
                self.memo.clear()
            self.memo[clave] = (args, v)   # guarda los argumentos para que sus id no se reutilicen
            return v
        return self._llamar(nombre, args)

    def _llamar(self, nombre, args):
        f = self.fns[nombre]
        _, _, params, ret, _, req, aseg, cuerpo, n = f
        env = {pn: a for (pn, _), a in zip(params, args)}
        quien = self.pila[-1] if self.pila else 'el programa'
        if req is not None and not self.ev(req, env):
            raise ContratoRoto(f'contrato roto: «{nombre}» requiere {texto_expr(req)}, y «{quien}» lo llamó con '
                               + ', '.join(f'{pn} = {fmt(a)}' for (pn, _), a in zip(params, args)))
        self.pila.append(nombre)
        try:
            v = self.ev(cuerpo, env)
        except Propaga as p:
            v = p.res
        finally:
            self.pila.pop()
        if aseg is not None:
            r = v.valor if isinstance(v, Res) else v
            if not (isinstance(v, Res) and not v.ok):
                env2 = dict(env); env2['resultado'] = r
                if not self.ev(aseg, env2):
                    raise ContratoRoto(f'contrato roto: «{nombre}» asegura {texto_expr(aseg)} y devolvió {fmt(r)}')
        return v

    def ev(self, e, env):
        k = e[0]
        if k == 'num':
            return float(e[1]) if self.flotante else Decimal(e[1])
        if k in ('str', 'bool'):
            return e[1]
        if k == 'var':
            if e[1] in env:
                return env[e[1]]
            if e[1] in self.consts:
                return self.consts[e[1]]
            return Ctor(e[1])
        if k == 'ok':
            return Res(True, self.ev(e[1], env))
        if k == 'error':
            return Res(False, self.ev(e[1], env))
        if k == 'como':
            return self.ev(e[1], env)
        if k == 'neg':
            return -self.ev(e[1], env)
        if k == 'no':
            return not self.ev(e[1], env)
        if k == 'bin':
            op = e[1]
            if op == 'y':
                return self.ev(e[2], env) and self.ev(e[3], env)
            if op == 'o':
                return self.ev(e[2], env) or self.ev(e[3], env)
            a, b = self.ev(e[2], env), self.ev(e[3], env)
            return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: dividir(a, b),
                    '++': lambda: a + b, '==': lambda: a == b, '!=': lambda: a != b,
                    '<': lambda: a < b, '<=': lambda: a <= b, '>': lambda: a > b, '>=': lambda: a >= b}[op]()
        if k == 'lista':
            return [self.ev(x, env) for x in e[1]]
        if k == 'acum':
            s_ = self.ev(e[2], env); salida = [s_]
            for x in self.ev(e[5], env):
                s_ = self.ev(e[3], {**env, e[1]: s_, e[4]: x}); salida.append(s_)
            return salida
        if k == 'pcomp':
            salida = []
            for x in self.ev(e[3], env):
                env2 = dict(env)
                if self.casa(e[2], x, env2) and (e[4] is None or self.ev(e[4], env2)):
                    salida.append(self.ev(e[1], env2))
            return salida
        if k == 'par':
            salida = []
            for a, b in zip(self.ev(e[3], env), self.ev(e[5], env)):   # hasta la lista más corta
                env2 = {**env, e[2]: a, e[4]: b}
                if e[6] is None or self.ev(e[6], env2):
                    salida.append(self.ev(e[1], env2))
            return salida
        if k == 'comp':
            if len(e) > 6:
                num = float if self.flotante else Decimal
                pasan = []
                for i, x in enumerate(self.ev(e[3], env)):
                    env2 = {**env, e[2]: x}
                    if e[6] is not None:
                        env2[e[6]] = num(i)
                    if e[5] is None or self.ev(e[5], env2):
                        pasan.append(env2)
                if len(e) > 7:
                    # orden estable: con claves iguales, se queda el orden de la lista
                    pasan.sort(key=lambda env2: tuple(self.ev(c, env2) for c in e[7]))
                return [self.ev(e[1], env2) for env2 in pasan]
            return [self.ev(e[1], {**env, e[2]: x}) for x in self.ev(e[3], env)
                    if e[5] is None or self.ev(e[5], {**env, e[2]: x})]
        if k == 'rec':
            return {cn: self.ev(ce, env) for cn, ce in e[2]}
        if k == 'campo':
            return self.ev(e[1], env)[e[2]]
        if k == 'con':
            v = dict(self.ev(e[1], env))
            for cn, ce in e[2]:
                v[cn] = self.ev(ce, env)
            return v
        if k == 'prueba':
            r = self.ev(e[1], env)
            if r.ok:
                return r.valor
            raise Propaga(r)
        if k == 'llamada':
            return self.llamar(e[1], [self.ev(a, env) for a in e[2]])
        if k == 'asigna':
            env[e[1]] = self.ev(e[2], env); return None
        if k == 'bloque':
            v = None
            for s in e[1]:
                v = self.ev(s, env)
            return v
        if k == 'si':
            if self.ev(e[1], env):
                return self.ev(e[2], dict(env))
            return self.ev(e[3], dict(env)) if e[3] else None
        if k == 'es':
            return self.casa(caso_suelto(e[2], self.ctores), self.ev(e[1], env), {})
        if k == 'vigencia_segun':
            return self.ev(desarmar_vigencia(e, self.vig), env)
        if k == 'segun':
            v = self.ev(e[1], env)
            for pat, cuerpo in e[2]:
                env2 = dict(env)
                if self.casa(pat, v, env2):
                    return self.ev(cuerpo, env2)
            raise XynError('segun sin caso: el verificador debió impedirlo')
        raise XynError(f'no sé evaluar {k}')

    def casa(self, pat, v, env):
        if pat[0] == 'lit':
            return v == self.ev(pat[1], {})
        if pat[0] == 'alt':
            return any(self.casa(p, v, env) for p in pat[1])
        if pat[0] == 'ctorx':
            return isinstance(v, Ctor) and v.nombre == pat[1]
        if pat[0] == 'plista':
            subs, resto = pat[1], pat[2]
            if not isinstance(v, list) or (len(v) != len(subs) if resto is None else len(v) < len(subs)):
                return False
            if not all(self.casa(sp, x, env) for sp, x in zip(subs, v)):
                return False
            if resto is not None:
                env[resto] = list(v[len(subs):])
            return True
        if pat[0] == 'ctor':
            if not isinstance(v, Ctor) or v.nombre != pat[1] or len(v.args) != len(pat[2]):
                return False
            return all(self.casa(sp, a, env) for sp, a in zip(pat[2], v.args))
        if pat[0] == 'nombre':
            if pat[1] in self.ctores:
                return v == Ctor(pat[1])
            env[pat[1]] = v; return True
        if not isinstance(v, Res) or v.ok != (pat[0] == 'ok'):
            return False
        return self.casa(pat[1], v.valor, env)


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


# ---------------------------------------------------------------- propiedades
BORDES = [Decimal(x) for x in ('0', '1', '-1', '2', '3', '7', '0.1', '0.01', '100', '-100', '1000000')]


def generar(rng, literales=()):
    x = rng.random()
    if x < 0.25:
        return rng.choice(BORDES)
    if literales and x < 0.5:
        # los números que aparecen en el programa, y sus vecinos: ahí suelen estar las fronteras
        return rng.choice(literales) + Decimal(rng.choice((-1, 0, 0, 1)))
    if x < 0.65:
        return Decimal(rng.randint(-10, 10))
    return Decimal(rng.randint(-1000000, 1000000)) / Decimal(100)


def literales_de(decl):
    vistos = set()
    def recorrer(x):
        if isinstance(x, tuple):
            if len(x) >= 2 and x[0] == 'num':
                try:
                    vistos.add(Decimal(str(x[1])))
                except Exception:
                    pass
            for y in x:
                recorrer(y)
        elif isinstance(x, list):
            for y in x:
                recorrer(y)
    for d in decl:
        if d[0] != 'tipo':
            recorrer(d)
    return tuple(sorted(vistos))


def textos_de(decl):
    vistos = set()
    def recorrer(x):
        if isinstance(x, tuple):
            if len(x) == 2 and x[0] == 'str' and isinstance(x[1], str):
                vistos.add(x[1])
            for y in x:
                recorrer(y)
        elif isinstance(x, list):
            for y in x:
                recorrer(y)
    for d in decl:
        if d[0] not in ('tipo', 'propiedad'):
            recorrer(d)
    return tuple(sorted(vistos))


class Generador:
    """Arma valores al azar de cualquier tipo del programa: números, textos, listas, registros y tipos con casos.
    Los textos y números que el programa escribe salen más seguido, porque ahí suelen estar las reglas."""
    def __init__(self, decl, rng):
        self.rng = rng
        self.flotante = any(d[0] == 'numeros' and d[1] == 'flotante' for d in decl)
        self.tipos = {d[1]: (d[2], d[4]) for d in decl if d[0] == 'tipo'}
        self.registros = {d[1]: tuple(d[2]) for d in decl if d[0] == 'registro'}
        self.lits = literales_de(decl)
        self.textos = textos_de(decl)
        # Los textos del estado inicial de la herramienta (folios, claves, nombres) son los valores del dominio:
        # salen más seguido que los demás textos del programa.
        self.dominio = ()
        self.anf = next((dict(d[1]) for d in decl if d[0] == 'anfitrion'), None)
        self.decl = decl
        self.it = None
        self.ultimo = []
        # En un caso «pequeño» todos los números salen de 0 a 10: así dos cálculos distintos coinciden
        # seguido y las propiedades llegan a las fronteras (posicion == reorden, a == b + 7 * c).
        self.pequeno = False
        inicio = next((dict(d[1]).get('inicio') for d in decl if d[0] == 'anfitrion'), None)
        if inicio:
            try:
                vistos = set()
                def juntar(v):
                    if isinstance(v, str):
                        vistos.add(v)
                    elif isinstance(v, dict):
                        for x in v.values(): juntar(x)
                    elif isinstance(v, (list, tuple)):
                        for x in v: juntar(x)
                    elif isinstance(v, Ctor):
                        for x in v.args: juntar(x)
                    elif isinstance(v, Res):
                        juntar(v.valor)
                juntar(Interprete(decl, []).llamar(inicio[0] if isinstance(inicio, tuple) else inicio, []))
                self.dominio = tuple(sorted(vistos))
            except Exception:
                self.dominio = ()

    def num(self):
        if self.pequeno:
            x = Decimal(self.rng.randint(0, 10))
        else:
            x = generar(self.rng, self.lits)
        return float(x) if self.flotante else x

    def nuevo_caso(self):
        self.pequeno = self.rng.random() < 0.3

    def recorrido(self):
        """Clics al azar sobre las zonas que la herramienta dibuja en cada paso, como alguien que la explora."""
        if self.it is None:
            self.it = Interprete(self.decl, [])
        r, it, a = self.rng, self.it, self.anf
        largo = min(int(r.expovariate(1 / 20)), 80)
        m = it.llamar(a['inicio'], [])
        vistos = [m]
        clics = []
        self.ultimo = clics
        for _ in range(largo):
            zonas = [f.args[4] for f in it.llamar(a['dibujar'], [m]) if isinstance(f, Ctor) and f.nombre == 'Zona']
            if not zonas:
                break
            # prefiere un clic que lleve a un estado nuevo: así el recorrido avanza en vez de dar vueltas
            e = sig = None
            for _ in range(4):
                e = r.choice(zonas)
                self.ultimo = clics + [e]
                sig = it.llamar(a['actualizar'], [m, e])
                if sig not in vistos:
                    break
            clics.append(e)
            m = sig
            vistos.append(m)
        return clics

    def evento(self):
        return self.anf['evento'] if self.anf else ('?',)

    def limites(self, t):
        if self.it is None:
            self.it = Interprete(self.decl, [])
        a, b = float(self.it.ev(t[2], {})), float(self.it.ev(t[3], {}))
        return (a, b) if a <= b else (b, a)

    def valor(self, t, prof=3):
        r, n = self.rng, t[0]
        if n == 'Recorrido':
            return self.recorrido()
        if n == 'Rango':
            a, b = self.limites(t)
            x = r.random()
            if x < 0.3:
                v = r.choice([a, b])
            elif x < 0.8 and int(b) - int(a) >= 0 and (int(a) >= a or int(a) + 1 <= b):
                lo = int(a) if int(a) >= a else int(a) + 1
                v = float(r.randint(lo, max(lo, int(b))))
            else:
                v = a + (b - a) * r.random()
            return float(v) if t[1][0] == 'Flotante' or (t[1][0] == 'N' and self.flotante) else Decimal(repr(round(v, 6)))
        if n in ('Decimal', 'Flotante', 'N'):
            x = Decimal(r.randint(0, 10)) if self.pequeno else generar(self.rng, self.lits)
            return float(x) if n == 'Flotante' or (n == 'N' and self.flotante) else x
        if n == 'Texto':
            x = r.random()
            if self.dominio and x < 0.6:
                return r.choice(self.dominio)
            if self.textos and x < 0.85:
                return r.choice(self.textos)
            base = self.dominio + tuple(self.textos)
            if base and x < 0.93:
                # una variante de un texto conocido: otras mayúsculas o espacios de más, para probar reglas que comparan textos
                t, v = r.choice(base), r.randint(0, 3)
                return t.upper() if v == 0 else t.lower() if v == 1 else ' ' + t + ' ' if v == 2 else t.replace(' ', '  ')
            return ''.join(r.choice('abcxyz-0123') for _ in range(r.randint(0, 5)))
        if n == 'Bool':
            return r.random() < 0.5
        if n == 'Nada':
            return None
        if n == 'Lista':
            largo = min(int(r.expovariate(1 / 6)), 40) if prof > 0 else 0
            return [self.valor(t[1], prof - 1) for _ in range(largo)]
        if n == 'Resultado':
            if r.random() < 0.5:
                return Res(True, self.valor(t[1], prof - 1))
            return Res(False, self.valor(t[2], prof - 1) if len(t) > 2 else None)
        if n in self.registros:
            return {cn: self.valor(ct, prof - 1) for cn, ct in self.registros[n]}
        if n in self.tipos:
            ctors, args = self.tipos[n]
            opciones = list(zip(ctors, args))
            if prof <= 0 and any(not a for _, a in opciones):
                opciones = [o for o in opciones if not o[1]]
            c, a = r.choice(opciones)
            return Ctor(c, [self.valor(x, prof - 1) for x in a])
        raise XynError(f'no sé generar valores de tipo {nombre_tipo(t)}')

    def mas_simples(self, v, t):
        """Valores parecidos a v pero más simples, del más simple al menos simple."""
        if t[0] == 'Rango':
            a, b = self.limites(t)
            conv = (lambda x: float(x)) if isinstance(v, float) else (lambda x: Decimal(repr(x)))
            cands = [a] + [float(k) for k in range(int(a), int(a) + 4) if a <= k <= b] + ([float(int(v))] if a <= int(v) <= b else [])
            return [conv(c) for c in dict.fromkeys(cands) if abs(c - a) < abs(float(v) - a)]
        if t[0] == 'Recorrido':
            # un recorrido se simplifica quitando clics; cada clic se queda como está
            out = []
            if len(v) > 1:
                out += [v[:len(v) // 2], v[len(v) // 2:]]
            return out + [v[:i] + v[i + 1:] for i in range(len(v))]
        n = t[0]
        if n in ('Decimal', 'Flotante', 'N'):
            simples = [0, 1, 2, 3, -1, 10, 100]
            hacia = [s for s in simples if abs(s) < abs(v)]
            if v != int(v):
                hacia.append(int(v))
            conv = (lambda x: float(x)) if isinstance(v, float) else (lambda x: Decimal(x))
            return [conv(s) for s in hacia]
        if n == 'Texto':
            return ([''] if v else []) + [x for x in self.textos if len(x) < len(v)][:5]
        if n == 'Bool':
            return [False] if v else []
        if n == 'Lista':
            out = []
            if len(v) > 1:
                out += [v[:len(v) // 2], v[len(v) // 2:]]
            out += [v[:i] + v[i + 1:] for i in range(len(v))]
            for i, x in enumerate(v):
                out += [v[:i] + [y] + v[i + 1:] for y in self.mas_simples(x, t[1])]
            return out
        if n in self.registros:
            out = []
            for cn, ct in self.registros[n]:
                out += [{**v, cn: y} for y in self.mas_simples(v[cn], ct)]
            return out
        if n in self.tipos and isinstance(v, Ctor):
            ctors, args = self.tipos[n]
            out = [Ctor(c) for c, a in zip(ctors, args) if not a and c != v.nombre and ctors.index(c) < ctors.index(v.nombre)]
            a = dict(zip(ctors, args))[v.nombre]
            for i, x in enumerate(v.args):
                out += [Ctor(v.nombre, v.args[:i] + (y,) + v.args[i + 1:]) for y in self.mas_simples(x, a[i])]
            return out
        return []


def fmt_tipado(v, t, gen):
    """Escribe un valor como se escribiría en Xyn."""
    n = t[0]
    if n == 'Recorrido':
        return fmt_tipado(v, ('Lista', gen.evento()), gen)
    if n == 'Texto':
        return '"' + v + '"'
    if n == 'Bool':
        return 'verdadero' if v else 'falso'
    if n == 'Lista':
        return '[' + ', '.join(fmt_tipado(x, t[1], gen) for x in v) + ']'
    if n in gen.registros:
        return n + ' { ' + ', '.join(f'{cn}: {fmt_tipado(v[cn], ct, gen)}' for cn, ct in gen.registros[n]) + ' }'
    if n in gen.tipos and isinstance(v, Ctor):
        a = dict(zip(*gen.tipos[n]))[v.nombre]
        return v.nombre + (('(' + ', '.join(fmt_tipado(x, at, gen) for x, at in zip(v.args, a)) + ')') if v.args else '')
    return fmt(v)


def buscar(decl, limite=20000, casos=2000, semilla=2026):
    """Corre las búsquedas: si todas sus variables son rangos con límites enteros y caben en `limite`
    combinaciones, las prueba todas en orden (de menor a mayor); si no, prueba `casos` valores al azar.
    Da, por búsqueda: texto, cuántas combinaciones cumplen, cuántas se probaron, la primera que cumple
    y si la búsqueda fue completa."""
    rng = random.Random(semilla)
    gen = Generador(decl, rng)
    it = Interprete(decl, [])
    gen.it = it
    out = []
    for d in decl:
        if d[0] != 'busqueda':
            continue
        _, texto, vars_, e, n = d
        rejilla = []
        for v, t in vars_:
            if t[0] != 'Rango':
                rejilla = None; break
            a, b = it.ev(t[2], {}), it.ev(t[3], {})
            if a != int(a) or b != int(b):
                rejilla = None; break
            rejilla.append([float(k) if gen.flotante else k for k in range(int(a), int(b) + 1)])
        total = 1
        for r in rejilla or []:
            total *= len(r)
        completa = rejilla is not None and total <= limite
        if completa:
            import itertools
            combos = (dict(zip([v for v, _ in vars_], c)) for c in itertools.product(*rejilla))
        else:
            combos = ({v: gen.valor(t[1] if t[0] == 'Rango' else t) for v, t in vars_} for _ in range(casos))
        cumplen, probadas, primera = 0, 0, None
        for env in combos:
            probadas += 1
            if pasa(it, e, env):
                cumplen += 1
                if primera is None:
                    primera = env
        fmtv = (lambda env: {v: fmt_tipado(env[v], t, gen) if t[0] not in ('Rango', 'Decimal', 'Flotante', 'N') else env[v] for v, t in vars_}) if True else None
        out.append((texto, cumplen, probadas, fmtv(primera) if primera else None, completa))
    return out


def probar_propiedades(decl, casos=1000, semilla=2026):
    rng = random.Random(semilla)
    gen = Generador(decl, rng)
    it = Interprete(decl, [])
    gen.it = it            # el generador y las propiedades comparten la memoria de llamadas
    # Los recorridos se arman una vez por revisión y los comparten todas las propiedades: el caso i de cada
    # propiedad usa el recorrido i. Así las propiedades repiten estados que la memoria ya conoce.
    recorridos = {}
    out = []
    for d in decl:
        if d[0] != 'propiedad':
            continue
        _, texto, vars_, e, n = d
        falla = None
        for i in range(casos if vars_ else 1):
            gen.nuevo_caso()
            try:
                env = {}
                for v, t in vars_:
                    if t == ('Recorrido',):
                        cuantos = sum(1 for x, t2 in vars_ if t2 == ('Recorrido',) and x < v)
                        if (i, cuantos) not in recorridos:
                            recorridos[(i, cuantos)] = gen.recorrido()
                        env[v] = recorridos[(i, cuantos)]
                    else:
                        env[v] = gen.valor(t)
            except ContratoRoto as ex:
                # recorrer la herramienta ya la rompió: eso también es una falla, con los clics que llevaron ahí
                clics, motivo = encoger_recorrido_roto(it, gen, list(gen.ultimo), str(ex))
                falla = {'recorrido': fmt_tipado(clics, ('Recorrido',), gen) + ' · ' + motivo}
                break
            if not pasa(it, e, env):
                falla = encoger(it, e, env, dict(vars_), gen)
                falla = {v: fmt_tipado(falla[v], t, gen) if t[0] not in ('Decimal', 'Flotante', 'N', 'Rango') else falla[v] for v, t in vars_}
                break
        out.append((texto, i + 1 if falla is not None else (casos if vars_ else 1), falla))
    return out


def encoger_recorrido_roto(it, gen, clics, motivo, intentos=300):
    """Quita clics mientras la herramienta se siga rompiendo al recorrerlos."""
    a = gen.anf
    def rompe(cs):
        try:
            m = it.llamar(a['inicio'], [])
            for e in cs:
                m = it.llamar(a['actualizar'], [m, e])
            return None
        except ContratoRoto as ex:
            return str(ex)
    mejoro = True
    while mejoro and intentos > 0:
        mejoro = False
        for cand in gen.mas_simples(clics, ('Recorrido',)):
            intentos -= 1
            m = rompe(cand)
            if m:
                clics, motivo, mejoro = cand, m, True
                break
            if intentos <= 0:
                break
    return clics, motivo


def pasa(it, e, env):
    try:
        return it.ev(e, dict(env))
    except ContratoRoto:
        return False
    except RecursionError:
        return False


def encoger(it, e, env, tipos, gen, intentos=400):
    """Busca un contraejemplo más simple que siga fallando: listas más cortas, números más chicos, casos más simples."""
    mejor = dict(env)
    mejoro = True
    while mejoro and intentos > 0:
        mejoro = False
        for v in list(mejor):
            for y in gen.mas_simples(mejor[v], tipos[v]):
                intentos -= 1
                prueba = dict(mejor); prueba[v] = y
                if not pasa(it, e, prueba):
                    mejor, mejoro = prueba, True
                    break
                if intentos <= 0:
                    break
            if mejoro or intentos <= 0:
                break
    return mejor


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


def leer_pruebas(fuente):
    """La interfaz de pruebas: «# pruebas: f, g, h» en la cabecera de la herramienta."""
    for l in fuente.split('\n')[:30]:
        m = re.match(r'#\s*(?:pruebas|prüfungen)\s*:\s*(.*)$', l.strip())
        if m:
            return [x.strip() for x in m.group(1).split(',') if x.strip()]
    return None


def sin_propiedades(fuente):
    """El programa sin sus propiedades: lo que queda para pegarle pruebas de otro."""
    out, dentro = [], False
    for l in fuente.split('\n'):
        if l.startswith('propiedad ') or l.startswith('eigenschaft '):
            dentro = True; continue
        if dentro and (l.strip() == '' or l[0] in ' \t'):
            continue
        dentro = False; out.append(l)
    return '\n'.join(out)


def unir_pruebas(herramienta, pruebas, locale='es'):
    """Pega pruebas escritas aparte a una herramienta, sin sus propiedades. Las pruebas solo pueden usar
    lo que la herramienta declara en «# pruebas:», y los tipos que aparecen en esas firmas."""
    expuestas = leer_pruebas(herramienta)
    if expuestas is None:
        raise ErrorCompilacion('la herramienta no declara su interfaz de pruebas: falta una línea «# pruebas: f, g» en su cabecera')
    dh = P(tokenizar(herramienta, locale)).programa()
    dp = P(tokenizar(pruebas, locale)).programa()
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


def analizar_unidades(decl, reg_de, solo_pruebas=frozenset(), resueltas=None):
    """Revisa que no se sumen, comparen ni guarden números de unidades distintas (piezas con días, por ejemplo).
    Un número sin unidad declarada no se revisa: las unidades se pueden ir poniendo de a poco."""
    errores = []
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
            u = uni(e[1], env); destino = e[2]
            if conocida(u) and len(u) == 1 and u[0][1] == 1 and (u[0][0], destino) in convs:
                resueltas[id(e)] = (convs[(u[0][0], destino)], u[0][0])
                return ((destino, 1),)
            if conocida(u):
                err(e[3], f'«como {destino}» no sabe convertir {u_texto(u)} a {destino}: declara la conversión, o revisa la unidad del número')
            else:
                err(e[3], f'«como {destino}» no sabe de qué unidad convierte: el número no tiene unidad conocida; escribe «como {destino} desde ...»')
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
                    escrita = next((u for u in unidades_decl if llana in (u, u + 's', u + 'es') or u in (llana + 's', llana + 'es')), escrita)
                if escrita in unidades_decl:
                    u = uni(izq[2][0], env)
                    if conocida(u) and u != () and u != ((escrita, 1),):
                        err(e[4], f'el texto pone «{escrita}» junto a un número en {u_texto(u)}: escribe la unidad que es')
            return juntar(uni(e[2], env), uni(e[3], env), e[4], 'une una lista de')
        if k == 'bin':
            op, a, b = e[1], uni(e[2], env), uni(e[3], env)
            if op in ('+', '-') and (a == FECHA or b == FECHA):
                # una fecha más días es una fecha; fecha menos fecha son días; dos fechas no se suman
                durac = lambda x: x in (DIAS, 'LIT', None)
                if op == '+' and a == FECHA and b == FECHA:
                    err(e[4], 'suma dos fechas: a una fecha se le suman días, no otra fecha')
                    return FECHA
                if op == '-' and a == FECHA and b == FECHA:
                    return DIAS
                if (a == FECHA and durac(b)) or (op == '+' and b == FECHA and durac(a)):
                    return FECHA
                if op == '-' and b == FECHA:
                    err(e[4], f'resta una fecha a {u_texto(a)}: se restan fechas entre sí, o días a una fecha')
                    return None
                otro = b if a == FECHA else a
                err(e[4], f'{"suma" if op == "+" else "resta"} una fecha con {u_texto(otro)}: a una fecha solo se le suman o restan días')
                return FECHA
            if op in ('+', '-'):
                return juntar(a, b, e[4], 'suma' if op == '+' else 'resta')
            if op in ('<', '>', '<=', '>=', '==', '!='):
                juntar(a, b, e[4], 'compara')
                return None
            if op in ('*', '/') and (a == FECHA or b == FECHA):
                err(e[4], f'{"multiplica" if op == "*" else "divide"} una fecha: una fecha no se escala; usa los días entre dos fechas')
                return None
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
            juntar(uh, uf, n, '«al» compara el día')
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
                if conocida(esperado) and conocida(u) and esperado != u:
                    err(linea(e), f'«{cn}» se mide en {u_texto(esperado)} y recibe {u_texto(u)}')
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
                for (pn, _), u in zip(params, us):
                    esperado = decl_u[0].get(pn)
                    if conocida(esperado) and conocida(u) and esperado != u:
                        err(e[-1], f'«{nombre}» espera «{pn}» en {u_texto(esperado)} y recibe {u_texto(u)}')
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
                        err(e[-1], f'«{nombre}» recibe un número en {u_texto(u)}: una posición o un tamaño en pantalla no tiene unidad; '
                                   f'divide entre una cantidad de la misma unidad (por ejemplo, la capacidad) para sacar una proporción')
                return None
            # constructor de un caso
            for i, u in enumerate(us):
                esperado = uctor.get((nombre, i))
                if conocida(esperado) and conocida(u) and esperado != u:
                    err(e[-1], f'el dato {i + 1} de «{nombre}» se mide en {u_texto(esperado)} y recibe {u_texto(u)}')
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
            us = uni(e[1], env); u = None
            for caso in e[2]:
                env2 = dict(env); ligar_pat(env2, caso[0], us)
                for x in caso[1:]:
                    if isinstance(x, tuple):
                        u = juntar(u, uni(x, env2), e[-1], 'una rama da')
            return u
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
        env.update({pn: ufn.get(f[1], ({}, None))[0].get(pn) for pn, _ in f[2]})
        return env
    # resúmenes de las funciones sin unidad declarada en su resultado
    guardado = list(errores)
    for _ in range(3):
        for n, f in fns.items():
            resumen[n] = uni(f[7], env_de(f))
    errores[:] = guardado; vistos_err.clear(); memo_u.clear()
    for n, f in fns.items():
        u = uni(f[7], env_de(f))
        esperado = ufn.get(n, ({}, None))[1]
        if conocida(esperado) and conocida(u) and esperado != u:
            err(f[-1], f'«{n}» promete un resultado en {u_texto(esperado)} y da {u_texto(u)}')
    # el cuerpo de las propiedades también se revisa: un error de unidades en una prueba la debilita sin avisar
    for d in decl:
        if d[0] in ('propiedad', 'busqueda'):
            uni(d[3], dict(base_pruebas))
    # «vale N dias desde fecha»: N se mide en días y la fecha también, si hay unidad «dias»
    if any(d[0] == 'unidades' and 'dias' in d[1] for d in decl):
        dias = (('dias', 1),)
        for d in decl:
            if d[0] == 'vigencia':
                for cn, n_dias, fecha, n in d[2]:
                    u = uni(n_dias, dict(base))
                    if conocida(u) and u != dias:
                        err(n, f'«vale ... dias» de «{cn}» se mide en {u_texto(u)}: la vigencia se cuenta en dias')
                    uf = ucampos.get((d[1], fecha))
                    if conocida(uf) and uf != FECHA:
                        err(n, f'«{fecha}», la fecha de «{cn}», se mide en {u_texto(uf)}: márcala «Flotante fecha»')
    for d in decl:
        if d[0] == 'const' and d[1] in uconst:
            u = uni(d[3], base)
            if conocida(u) and u != uconst[d[1]]:
                err(d[-1], f'la constante «{d[1]}» se mide en {u_texto(uconst[d[1]])} y vale {u_texto(u)}')
    return errores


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
    def de_donde(o):
        # para un error con un dato vencido: dónde se leyó vencido, y por qué marcar no lo arregla
        lineas = sorted(int(x[1:]) for x in o[1] if x.startswith('!'))
        lugares = [(l, lecturas_vencidas[l]) for l in lineas if l in lecturas_vencidas]
        lugares = [x for x in lugares if 'aunque' in x[1]] or lugares
        donde = (' (sale de ' + ' y '.join(f'{d}, línea {l}' for l, d in lugares[:2]) + ')') if lugares else ''
        return f'{donde}; marcar el parámetro o el campo no lo arregla: la decisión debe usar el conteo abierto con «segun ... al»'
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
    registros = {d[1] for d in decl if d[0] == 'registro'}
    def fluye(t):
        # un registro no lleva origen propio (sus campos sí); un número, un texto o una lista de ellos, sí
        return not (t and (t[0] in registros or (t[0] == 'Lista' and len(t) > 1 and t[1] and t[1][0] in registros)))
    # resumen de cada función: (nivel propio, parámetros cuyo origen pasa al resultado)
    resumen = {n: (0, frozenset()) for n in fns}
    limites = {n: {} for n in fns}      # función -> parámetro -> el origen más débil que acepta, por lo que hace con él
    actual = [None]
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
                return (NIVEL['vencido'], frozenset(['@' + e[2], '!' + str(e[3])]))
            base = marca_campo(reg_de.get(id(e)), e[2]) or 0
            return (base, frozenset())
        if k == 'como':
            o = origen(e[1], env, revisar)
            if e[2] == 'regreso':
                if revisar and id(e) not in regresos:
                    errores.append((e[3], '«como regreso» solo sirve para escribir un reloj con el de un día guardado (Deshacer): «hoy: f.hoy como regreso»'))
                return o
            if revisar and o[0] == NIVEL['vencido']:
                errores.append((e[3], f'«como {e[2]}» no puede tomar un dato vencido: un dato vencido no se vuelve firme por decirlo, hay que recalcularlo'))
            return (NIVEL[e[2]], frozenset(x for x in o[1] if x.startswith('@')))
        if k == 'vigencia_segun':
            _, obj, campo, hoy, (nv, cv), (nd, cd), n = e
            if isinstance(hoy, tuple) and hoy[:2] == ('bin', '+'):
                hoy = hoy[2]
            if revisar and isinstance(hoy, tuple) and hoy[:1] == ('campo',) and isinstance(hoy[1], tuple) and hoy[1][:1] == ('var',) and resolver(hoy[1])[:1] == ('rec',):
                errores.append((n, f'«al» lee el reloj de «{hoy[1][1]}», un registro armado aquí: lee el reloj del modelo que llega como parámetro'))
            marca = frozenset(['@' + campo])
            env1 = dict(env); env1[nv[0]] = (marca_campo(vig[campo][0] if campo in vig else None, campo) or 0, marca)
            mv = marca | {'!' + str(n)}
            env2 = dict(env); env2[nd[0]] = (NIVEL['vencido'], mv); env2[nd[1]] = (NIVEL['vencido'], mv)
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
                        escrito = k == 'rec' and not copia and (cv[:1] == ('num',) or (cv[:1] == ('var',) and cv[1] in consts))
                        if not fija and not escrito and not solo_pruebas[0] and not (cv[:1] == ('como',) and cv[2] == 'medido'):
                            errores.append((e[-1] if isinstance(e[-1], int) else 0,
                                            f'{"«con»" if k == "con" else "un registro nuevo"} pone fecha nueva a «{cn}» con un valor que no se acaba de contar: '
                                            f'una fecha nueva necesita un conteo nuevo, escrito «... como medido» donde se cuenta'
                                            + ('; un número escrito solo vale en un registro nuevo que no copia otro del mismo tipo' if cv[:1] == ('num',) or (cv[:1] == ('var',) and cv[1] in consts) else '')))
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
                tope = marca_campo(reg, cn)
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
                                    + ('es un dato vencido' + de_donde(oc) if oc[0] == NIVEL['vencido'] else f'si de verdad se contó, escribe «... como {ORIGENES[tope]}»')))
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
                    if not revisar and pn in limites[nombre]:
                        anotar_limite(oa, limites[nombre][pn])
                nivel, pasan = resumen[nombre]
                usados = [oa for (pn, _), oa in zip(f[2], oargs) if pn in pasan]
                return unir((nivel, frozenset(x for x in pasan if x.startswith(('@', '!')))), *usados)
            if nombre in ctor_marcas:
                for i, oa in enumerate(oargs):
                    tope = ctor_marcas[nombre].get(i)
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
                ligar(env2, [e[6]], (0, frozenset()))
            return unir(origen(cuerpo, env2, revisar), origen(filtro, env2, revisar) if filtro else (0, frozenset()))
        if k == 'acum':
            estado, inicio, cuerpo, var, fuente = e[1:6]
            of = origen(fuente, env, revisar); oi = origen(inicio, env, revisar)
            env2 = dict(env); ligar(env2, [var], of); ligar(env2, [estado], oi)
            o = origen(cuerpo, env2, False)
            ligar(env2, [estado], unir(oi, o))
            return unir(oi, origen(cuerpo, env2, revisar))
        if k == 'pcomp':
            primero, pat, fuente, filtro = e[1:5]
            of = origen(fuente, env, revisar)
            env2 = dict(env); ligar_patron(env2, pat, of)
            return unir(origen(primero, env2, revisar), origen(filtro, env2, revisar) if filtro else (0, frozenset()))
        if k == 'par':
            primero, var, fuente, pos, fuente2, filtro = e[1:7]
            of = unir(origen(fuente, env, revisar), origen(fuente2, env, revisar) if isinstance(fuente2, tuple) else (0, frozenset()))
            env2 = dict(env); ligar(env2, [var, pos] if isinstance(pos, str) else [var], of)
            return unir(origen(primero, env2, revisar), origen(filtro, env2, revisar) if filtro else (0, frozenset()))
        if k == 'segun':
            oe = origen(e[1], env, revisar); os_ = [oe]
            for caso in e[2]:
                env2 = dict(env); ligar_patron(env2, caso[0], oe)
                os_ += [origen(x, env2, revisar) for x in caso[1:] if isinstance(x, tuple)]
            return unir(*os_)
        return unir(*[origen(x, env, revisar) for x in e[1:] if isinstance(x, tuple)])
    # punto fijo de los resúmenes
    for _ in range(len(fns) + 2):
        cambio = False
        for n, f in fns.items():
            env = {pn: ((0, frozenset([pn])) if fluye(pt) else (0, frozenset())) for pn, pt in f[2]}
            antes = dict(limites[n]); actual[0] = n
            o = origen(f[7], env, False)
            actual[0] = None
            if o != resumen[n] or limites[n] != antes:
                resumen[n] = o; cambio = True
        if not cambio:
            break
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
    raices = llamadas(tuple(d for d in decl if d[0] not in ('propiedad', 'busqueda', 'fn')), set()) | (set(fns) - de_pruebas)
    prop_only = de_pruebas - alcanza(raices)
    # revisión: cada parámetro marcado vale su marca; uno sin marca, medido
    for n, f in fns.items():
        solo_pruebas[0] = n in prop_only
        topes, tope_ret = marcas.get(n, ({}, None))
        env = {pn: (NIVEL[topes[pn]] if pn in topes else 0, frozenset()) for pn, _ in f[2]}
        # una función que solo usan las pruebas arma datos de prueba: como las propiedades, no se revisa su origen
        o = origen(f[7], env, n not in prop_only)
        if tope_ret is not None and o[0] > NIVEL[tope_ret] and n not in prop_only:
            errores.append((f[-1], f'«{n}» promete datos hasta {tope_ret}, y su resultado es {ORIGENES[o[0]]}' + (de_donde(o) if o[0] == NIVEL['vencido'] else '')))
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
                    fechas.setdefault('el reloj «' + str(reg_de.get(id(h), '?')) + '.' + h[2] + '»', e[-1])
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


def compilar(fuente, locale='es'):
    registro = leer_registro(fuente)
    numeros = leer_numeros(fuente)
    num = 'Flotante' if numeros == 'flotante' else 'Decimal'
    modulo = P(tokenizar(fuente, locale)).programa()
    # Una Zona lleva un valor del tipo de evento que el módulo declara en su frontera:
    # el anfitrión lo devuelve tal cual cuando hay un clic, sin saber qué significa.
    ev = next((dict(d[1]).get('evento') for d in modulo if d[0] == 'anfitrion'), None)
    evento = ev[0] if ev and len(ev) == 1 else 'Texto'
    texto_preludio = PRELUDIO.replace('N,', num + ',').replace('N)', num + ')').replace('EVENTO', evento)
    preludio = P(tokenizar(texto_preludio, 'es')).programa()
    decl = [('numeros', numeros)] + preludio + modulo
    v = Verificador(decl, registro)
    revisadas = v.verificar(decl)
    resueltas = getattr(v, 'conversiones_resueltas', {})
    if resueltas:
        # «x como s» con varias conversiones posibles: ya se sabe de qué unidad viene; se vuelve una multiplicación
        def reescribe(e):
            if isinstance(e, tuple):
                if e[:1] == ('convierte',) and id(e) in resueltas:
                    f, desde = resueltas[id(e)]
                    return ('bin', '*', reescribe(e[1]), ('num', repr(f), u_norm([e[2]], [desde])), e[3])
                return tuple(reescribe(x) for x in e)
            if isinstance(e, list):
                return [reescribe(x) for x in e]
            return e
        decl = [reescribe(d) for d in decl]
    return decl, registro, revisadas


def ejecutar(decl, principal='principal'):
    salida = []
    Interprete(decl, salida).llamar(principal, [])
    return salida


def traducir(fuente, de='es', a='de'):
    """Traduce sobre el árbol: solo cambia las palabras que el analizador leyó como palabras clave
    o como nombres del lenguaje. Una palabra clave usada como nombre (una variable «o») se conserva."""
    toks = tokenizar(fuente, de)
    p = P(toks)
    p.programa()
    destino = LOCALES[a]
    lineas = fuente.split('\n')
    cambios = {}
    for idx, tk in enumerate(toks):
        if len(tk) < 4 or tk[0] not in ('kw', 'name') or idx in p.ctx:
            continue
        nuevo = destino.get(tk[1])
        if nuevo is None:
            continue
        cambios.setdefault(tk[2], []).append((tk[3][0], tk[3][1], nuevo))
    for n, cs in cambios.items():
        linea = lineas[n - 1]
        for c0, c1, nuevo in sorted(cs, reverse=True):
            linea = linea[:c0] + nuevo + linea[c1:]
        lineas[n - 1] = linea
    salida = '\n'.join(lineas)
    m = re.match(r'(\s*#\s*)(registro|register)(\s*:\s*)(\w+)', salida)
    if m:
        reg = {'es': {'produccion': 'produccion', 'exploracion': 'exploracion', 'produktion': 'produccion', 'erkundung': 'exploracion'},
               'de': {'produccion': 'produktion', 'exploracion': 'erkundung', 'produktion': 'produktion', 'erkundung': 'erkundung'}}[a]
        salida = m.group(1) + ('registro' if a == 'es' else 'register') + m.group(3) + reg.get(m.group(4), m.group(4)) + salida[m.end():]
    return salida


def traducir_texto(fuente, de='es', a='de'):
    """Cambia solo las palabras clave y los nombres del lenguaje; el árbol no cambia."""
    src_inv = {v: k for k, v in LOCALES[de].items()}
    destino = LOCALES[a]
    lineas = []
    for linea in fuente.split('\n'):
        partes = re.split(r'("[^"\n]*"|#.*$)', linea)
        nuevas = []
        for p in partes:
            if p.startswith('"') or p.startswith('#'):
                if p.startswith('#') and 'registro' in p:
                    p = p.replace('registro', 'register').replace('produccion', 'produktion').replace('exploracion', 'erkundung')
                nuevas.append(p)
            else:
                nuevas.append(re.sub(r'[^\W\d]\w*', lambda m: destino.get(src_inv.get(m.group(), ''), m.group()), p))
        lineas.append(''.join(nuevas))
    return '\n'.join(lineas)
