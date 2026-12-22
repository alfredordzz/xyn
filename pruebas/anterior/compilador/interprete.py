"""Ejecución: el intérprete de referencia."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .entrada import clave_de, entradas_de, leer_entrada
from .lexico import ContratoRoto, FALTA, XynError
from .origen import desarmar_vigencia, vigencias_de
from .sintaxis import texto_expr
from .tipos import caso_suelto, dividir

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['Ctor', 'Interprete', 'Res', 'fmt']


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


def _numero_js(v):
    """Igual que String(x) en JavaScript. Los dígitos son los mismos que da repr (los más cortos que
    vuelven a dar x); cambia dónde va el punto y cuándo se usa el exponente."""
    if v != v:
        return 'NaN'
    if math.isinf(v):
        return 'Infinity' if v > 0 else '-Infinity'
    if v == 0:
        return '0'
    signo, dig, exp = Decimal(repr(v)).as_tuple()
    dig = ''.join(map(str, dig))
    k = len(dig) + exp                      # 0.dígitos por 10 a la k
    dig = dig.rstrip('0')
    if 0 < k <= 21:
        t = dig.ljust(k, '0') if len(dig) <= k else dig[:k] + '.' + dig[k:]
    elif -6 < k <= 0:
        t = '0.' + '0' * -k + dig
    else:
        t = dig[0] + ('.' + dig[1:] if len(dig) > 1 else '') + f'e{k - 1:+d}'
    return '-' * signo + t


def _orden(v):
    # los textos se ordenan por sus unidades UTF-16, como en JavaScript
    return v.encode('utf-16-be', 'surrogatepass') if isinstance(v, str) else v


def fmt(v):
    if isinstance(v, float):
        return _numero_js(v)
    if isinstance(v, Decimal):
        s = format(v.normalize(), 'f') if v == v.to_integral() else format(v, 'f')
        return s
    return str(v)


def _clave(a):
    if isinstance(a, float):
        # 0 y -0 son iguales con ==, pero no son el mismo argumento: 1 / -0 es -infinito
        return (float, a, math.copysign(1.0, a))
    if a is None or isinstance(a, (str, int, bool, Decimal)):
        return (type(a), a)
    if isinstance(a, Ctor) and not a.args:
        return ('C', a.nombre)
    if isinstance(a, list) and len(a) <= 64:
        # una lista se reconoce por sus elementos: así «resto» en un patrón [x, ...resto] también se recuerda
        return ('L',) + tuple(_clave(x) for x in a)
    return ('id', id(a))


def _igual(a, b):
    """«==» como __igual en JavaScript: el mismo registro, caso o lista es igual a sí mismo; si no, se
    compara parte por parte, y un NaN nunca es igual a otro (Python, dentro de un diccionario o una
    tupla, da por igual un número que es el mismo objeto, aunque sea NaN)."""
    if a is b and not isinstance(a, float):
        return True
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_igual(a[k], b[k]) for k in a)
    if isinstance(a, Ctor) and isinstance(b, Ctor):
        return a.nombre == b.nombre and len(a.args) == len(b.args) and all(map(_igual, a.args, b.args))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(_igual, a, b))
    if isinstance(a, Res) and isinstance(b, Res):
        return a.ok == b.ok and _igual(a.valor, b.valor)
    return a == b


def _min_js(a, b):
    # Math.min: un NaN gana; entre 0 y -0, -0
    if a != a or b != b:
        return math.nan
    if a == b:
        return a if math.copysign(1.0, a) < 0 else b
    return a if a < b else b


def _max_js(a, b):
    if a != a or b != b:
        return math.nan
    if a == b:
        return b if math.copysign(1.0, a) < 0 else a
    return a if a > b else b


def _entero_js(n):
    # ToIntegerOrInfinity: NaN es 0, lo demás se trunca hacia el cero
    if n != n:
        return 0
    if math.isinf(n):
        return n
    return int(n)


def _como_js(x, f, signo=None):
    # piso, techo y redondeo como en JavaScript: un infinito o un NaN pasan tal cual, y un cero conserva su signo
    # (Math.floor(-0) es -0, Math.ceil(-0.5) es -0, Math.round(-0.4) es -0)
    import math
    if x != x or x in (math.inf, -math.inf):
        return x
    r = float(f(x))
    s = x if signo is None else signo
    if r == 0 and math.copysign(1.0, s) < 0:
        return -0.0
    return r


class Interprete:
    def __init__(self, decl, salida):
        self.flotante = any(d[0] == 'numeros' and d[1] == 'flotante' for d in decl)
        self.fns = {d[1]: d for d in decl if d[0] == 'fn'}
        self.ctores = {c for d in decl if d[0] == 'tipo' for c in d[2]}
        self.ctor_args = {c: a for d in decl if d[0] == 'tipo' for c, a in zip(d[2], d[4])}
        self.vig = vigencias_de(decl)
        self.entradas = entradas_de(decl)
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
            if isinstance(args[0], float):
                # Math.sqrt: bien redondeada (x ** 0.5 a veces falla en el último dígito), y NaN si es negativo
                return math.sqrt(args[0]) if args[0] >= 0 else math.nan
            return args[0].sqrt()
        if nombre in self.ctor_args:
            return Ctor(nombre, args)
        if nombre in self.entradas:
            *hoy, renglones = args
            filas, rechazos, _ = leer_entrada(self.entradas[nombre], list(renglones), *hoy)
            return Ctor(self.entradas[nombre]['caso'], [filas, rechazos])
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
            if self.flotante:
                # de izquierda a derecha, como reduce en JavaScript (sum de Python compensa el redondeo)
                s_ = 0.0
                for x in args[0]:
                    s_ += x
                return s_
            return sum(args[0], Decimal(0))
        if nombre in ('techo', 'piso'):
            f = math.ceil if nombre == 'techo' else math.floor
            if self.flotante:
                return _como_js(args[0], f)
            return Decimal(f(args[0]))
        if nombre == 'redondear':
            if self.flotante:
                # igual que Math.round en JavaScript: la mitad redondea hacia arriba (round de Python redondea al par)
                f = 10.0 ** int(args[1])
                y = args[0] * f
                return _como_js(y + 0.5, _piso, y) / f
            return args[0].quantize(Decimal(1).scaleb(-int(args[1])), rounding='ROUND_HALF_UP')
        if nombre == 'largo':
            return float(len(args[0])) if self.flotante else Decimal(len(args[0]))
        if nombre == 'ultimos':
            if self.flotante:
                # l.slice(-n) si n > 0: ultimos(l, 0.5) es toda la lista, como slice(-0)
                if not args[1] > 0:
                    return []
                k = _entero_js(args[1])
                return list(args[0][max(len(args[0]) - k, 0):]) if k else list(args[0])
            n = int(args[1])
            return list(args[0][-n:]) if n > 0 else []
        if nombre == 'primeros' and nombre not in self.fns:
            if self.flotante:
                k = max(0, _entero_js(args[1]))
                return list(args[0][:k]) if k < len(args[0]) else list(args[0])
            n = int(args[1])
            return list(args[0][:n]) if n > 0 else []
        if nombre == 'menor_de' and nombre not in self.fns:
            if self.flotante and args[0]:
                r = args[0][0]
                for x in args[0][1:]:
                    r = _min_js(r, x)
                return r
            return min(args[0]) if args[0] else args[1]
        if nombre == 'mayor_de' and nombre not in self.fns:
            if self.flotante and args[0]:
                r = args[0][0]
                for x in args[0][1:]:
                    r = _max_js(r, x)
                return r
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
        if nombre == 'misma_clave' and nombre not in self.fns:
            return clave_de(args[0]) == clave_de(args[1])
        if nombre == 'termina_con' and nombre not in self.fns:
            return args[0].endswith(args[1])
        if nombre == 'rango':
            if self.flotante:
                # Array.from({length: n}): NaN y los negativos son 0; más de 2^32 - 1 no cabe
                k = _entero_js(args[0])
                if k > 2 ** 32 - 1:
                    raise XynError('rango: la lista no cabe')
                return [float(i) for i in range(max(k, 0))]
            return [Decimal(i) for i in range(int(args[0]))]
        if nombre == 'flotante':
            return float(args[0])
        if nombre == 'decimal':
            return Decimal(repr(args[0]))
        if nombre == 'abs':
            return abs(args[0])
        if nombre == 'min':
            return _min_js(*args) if self.flotante else min(args)
        if nombre == 'max':
            return _max_js(*args) if self.flotante else max(args)
        if nombre == 'acotar':
            if self.flotante:
                return _min_js(_max_js(args[0], args[1]), args[2])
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
            if op in ('<', '<=', '>', '>='):
                a, b = _orden(a), _orden(b)
            return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: dividir(a, b),
                    '++': lambda: a + b, '==': lambda: _igual(a, b), '!=': lambda: not _igual(a, b),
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
                    pasan.sort(key=lambda env2: tuple(_orden(self.ev(c, env2)) for c in e[7]))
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
        if k == 'falta':
            return FALTA
        if k == 'es_falta':
            return self.ev(e[1], env) is FALTA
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


