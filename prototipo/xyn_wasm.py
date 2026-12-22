"""Traductor de Xyn a WebAssembly (fase 7).

Genera el formato de texto de WebAssembly (WAT); `wasm/correr.js` lo vuelve binario con wabt.

Edición 9.52, el núcleo numérico: números `Flotante` (f64), sí o no (i32), funciones, llamadas
(también recursivas), `si`, nombres intermedios, `segun`, constantes, contratos (`requiere`,
`asegura`) y las funciones de números (`raiz`, `abs`, `min`, `max`, `acotar`, `piso`, `techo`,
`redondear`, `casi_igual`). Las unidades ya no existen aquí: las conversiones llegan como
multiplicaciones y una unidad no cambia el número.

Edición 9.53, registros y casos, en memoria lineal:
- Un valor de registro o de caso es la dirección (i32) de un bloque; cada campo ocupa 8 bytes
  (f64, o i32 para sí o no y para otra dirección). Un caso guarda en los primeros 8 bytes cuál
  de sus formas es (su número en la declaración) y después sus datos.
- La memoria solo avanza (`$__nuevo`): los valores de Xyn no cambian después de creados, así que
  nada se libera dentro de una llamada. Quien llama puede volver la memoria a como quedó después de
  las constantes (`__reiniciar`).
- `==` entre registros o casos es igual que en JavaScript: el mismo valor es igual a sí mismo, y si
  no, se comparan campo por campo (un NaN no es igual a otro NaN).
- `segun` y `es` casan formas anidadas, nombres, `_`, números y sí o no escritos, y alternativas.
- Las constantes de registro o de caso se construyen al cargar el módulo (`start`).

Edición 9.54, listas y recorridos:
- Una lista es la dirección de un bloque: su largo en los primeros 8 bytes y después un elemento
  cada 8 bytes. Como todos los espacios miden lo mismo, copiar, cortar, unir y aplanar no dependen
  del tipo de los elementos.
- Recorridos (`[f(x) para x en l si c]`, con posición, con patrón, en pares) y acumulados.
- `largo`, `suma` (de izquierda a derecha, como JavaScript), `rango`, `primeros`, `ultimos`,
  `aplanar`, `todas`, `alguna`, `menor_de`, `mayor_de` y `++`, con el significado de JavaScript
  en sus bordes (NaN, infinitos, fracciones, -0).
- `segun` casa listas por su forma: `[]`, `[a, b]`, `[x, ...resto]`.

Edición 9.55, textos, datos que faltan, vigencia y Resultado:
- Un texto es la dirección de un bloque: cuántas unidades UTF-16 tiene, en los primeros 8 bytes, y
  después 2 bytes por unidad, como en JavaScript. Los textos escritos en el programa van en un
  segmento de datos, una sola vez cada uno.
- `texto(x)` escribe el número como String(x): los dígitos más cortos que vuelven a dar x, con
  aritmética exacta (Steele y White, Burger y Dybvig), sin pedirle nada a quien llama.
- `++`, `==`, `<`, `mayusculas`, `palabras`, `juntar`, `incluye`, `empieza_con`, `termina_con`,
  `textos_en`, `zonas_en`. `mayusculas` no cambia letras fuera del plano básico de Unicode.
- `Falta` es un NaN con una marca propia en un campo Flotante, y -1 en los demás.
- El recorrido ordenado (`por`), estable, por números, textos o sí o no.
- `ok(v)` y `error(e)` son un bloque de dos espacios; `?` sale de la función con el error.

Una función que usa algo más (`mostrar`, `misma_clave`, un recorrido sobre algo sin tipo) no se traduce todavía: `traducir` dice
cuáles quedaron fuera y por qué. Un contrato roto detiene el módulo (`unreachable`), como el error
que lanza el intérprete.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from compilador.lexico import FALTA  # noqa: E402
from compilador.origen import desarmar_vigencia, vigencias_de  # noqa: E402
from compilador.tipos import caso_suelto  # noqa: E402

import wasm_textos  # noqa: E402

FL, BO, TX = ('Flotante',), ('Bool',), ('Texto',)
FALTA_F64 = 'nan:0x8fa17a0000000'          # la marca de Falta en un campo Flotante
FALTA_BITS = '0x7ff8fa17a0000000'
INICIO_DATOS = 1024                        # antes van los números grandes con que trabaja $__texto
DE_TEXTO = ('mayusculas', 'palabras', 'juntar', 'incluye', 'empieza_con', 'termina_con', 'textos_en', 'zonas_en')


class NoSoportado(Exception):
    pass


def _f64(v):
    # un número como lo escribe WAT, sin perder bits
    if math.isnan(v):
        return 'nan'
    if math.isinf(v):
        return 'inf' if v > 0 else '-inf'
    return float(v).hex()


def _y(pruebas):
    # en corto: la segunda prueba no se evalúa (ni lee memoria) si la primera falla
    if not pruebas:
        return '(i32.const 1)'
    if len(pruebas) == 1:
        return pruebas[0]
    return f'(if (result i32) {pruebas[0]} (then {_y(pruebas[1:])}) (else (i32.const 0)))'


def _o(pruebas):
    if len(pruebas) == 1:
        return pruebas[0]
    return f'(if (result i32) {pruebas[0]} (then (i32.const 1)) (else {_o(pruebas[1:])}))'


def _literal(x):
    # el valor de un número o un sí o no escrito en un caso
    if x[0] == 'num':
        return FL, float(x[1])
    if x[0] == 'neg' and x[1][0] == 'num':
        return FL, -float(x[1][1])
    if x[0] == 'bool':
        return BO, bool(x[1])
    raise NoSoportado('un caso que no es un número ni un sí o no escrito')


def nombre_de(t):
    """El tipo como lo lee wasm/correr.js: '#F', '#B', '#T', ['L', tipo], ['R', tipo, tipo] o el nombre."""
    if t[0] == 'Lista':
        return ['L', nombre_de(t[1])]
    if t[0] == 'Resultado':
        return ['R', nombre_de(t[1]), nombre_de(t[2])]
    return {FL: '#F', BO: '#B', TX: '#T'}.get(t, t[0])


class WASM:
    def __init__(self, decl, consts):
        self.fns = {d[1]: d for d in decl if d[0] == 'fn'}
        self.regs = {d[1]: tuple(d[2]) for d in decl if d[0] == 'registro'}
        self.tipos = {d[1]: tuple(zip(d[2], d[4])) for d in decl if d[0] == 'tipo'}
        self.ctor_de = {c: (t, i, tuple(args)) for t, cs in self.tipos.items() for i, (c, args) in enumerate(cs)}
        # registros y casos que se traducen: todos sus campos se traducen (punto fijo: admite tipos recursivos)
        self.faltas = {(d[1], c) for d in decl if d[0] == 'falta_campos' for c in d[2]}
        self.vig = vigencias_de(decl)
        self.datos = bytearray()                # los textos escritos en el programa
        self.escritos = {}
        self.usa_mayusculas = False
        # cada contrato tiene su número (requiere y asegura, en el orden del programa): quien llama sabe cuál se rompió
        self.contratos = {}
        for n, f in self.fns.items():
            for verbo, cond in (('requiere', f[5]), ('asegura', f[6])):
                if cond is not None:
                    self.contratos[n, verbo] = len(self.contratos) + 1
        ok = set(self.regs) | set(self.tipos)
        cambio = True
        while cambio:
            cambio = False
            for n in sorted(ok):
                partes = [t for _, t in self.regs[n]] if n in self.regs else [a for _, args in self.tipos[n] for a in args]
                if not all(self._base(t, ok) for t in partes):
                    ok.discard(n)
                    cambio = True
        self.compuestos = ok
        self.consts = {c: v for c, v in consts.items() if self._base(v[0], ok)}   # nombre -> (tipo, valor)
        self.eqs = set()
        self.sig = {}
        for n, f in self.fns.items():
            try:
                self.sig[n] = ([self.valido(t) for _, t in f[2]], self.valido(f[3]) if f[3] else None)
            except NoSoportado:
                pass

    # ------------------------------------------------------------------ tipos
    @staticmethod
    def _base(t, ok):
        if t in (FL, BO, TX) or (len(t) == 1 and t[0] in ok):
            return True
        if len(t) == 3 and t[0] == 'Resultado':
            return all(isinstance(u, tuple) and WASM._base(u, ok) for u in t[1:])
        return len(t) == 2 and t[0] == 'Lista' and isinstance(t[1], tuple) and WASM._base(t[1], ok)

    def valido(self, t):
        if self._base(t, self.compuestos):
            return t
        raise NoSoportado(f'el tipo {t[0] if t else "?"} todavía no se traduce')

    @staticmethod
    def wt(t):
        if t is None:
            raise NoSoportado('una lista vacía de la que no se sabe el tipo')
        return 'f64' if t == FL else 'i32'

    @staticmethod
    def hueco(t):
        # [] no dice de qué es la lista: su tipo lleva None hasta que otra rama lo diga
        return t is None or (t[0] in ('Lista', 'Resultado') and any(WASM.hueco(u) for u in t[1:]))

    @staticmethod
    def unir(a, b):
        # lo que una rama no sabe, lo dice la otra: ok(v) no dice el tipo del error, ni error(e) el del valor
        if a is None or b is None:
            return b if a is None else a
        if len(a) > 1 and len(a) == len(b) and a[0] == b[0]:
            return (a[0],) + tuple(WASM.unir(u, v) for u, v in zip(a[1:], b[1:]))
        return a

    @staticmethod
    def mangle(t):
        return '.'.join([t[0]] + [WASM.mangle(u) for u in t[1:]])

    def elem(self, t):
        if t is None or t[0] != 'Lista':
            raise NoSoportado('un recorrido sobre algo que no es una lista')
        if t[1] is None:
            raise NoSoportado('una lista vacía de la que no se sabe el tipo')
        return t[1]

    def mejor(self, tipos):
        t = None
        for u in tipos:
            t = self.unir(t, u)
        return t

    def campo(self, t, nombre):
        if len(t) != 1 or t[0] not in self.regs:
            raise NoSoportado('un campo de algo que no es un registro')
        for j, (cn, ct) in enumerate(self.regs[t[0]]):
            if cn == nombre:
                return 8 * j, ct
        raise NoSoportado(f'el campo «{nombre}» no existe')

    def tipo(self, x, env):
        k = x[0]
        if k == 'num':
            return FL
        if k == 'str':
            return TX
        if k == 'ok':
            return ('Resultado', self.tipo(x[1], env), None)
        if k == 'error':
            return ('Resultado', None, self.tipo(x[1], env))
        if k == 'prueba':
            t = self.tipo(x[1], env)
            if t[0] != 'Resultado' or t[1] is None:
                raise NoSoportado('«?» sobre algo que no es un Resultado')
            return t[1]
        if k == 'es_falta':
            return BO
        if k == 'vigencia_segun':
            return self.tipo(desarmar_vigencia(x, self.vig), env)
        if k == 'bool':
            return BO
        if k == 'var':
            n = x[1]
            if n in env:
                return env[n]
            if n in self.consts:
                return self.consts[n][0]
            if n in self.ctor_de and not self.ctor_de[n][2]:
                return self.valido((self.ctor_de[n][0],))
            raise NoSoportado(f'el nombre «{n}» no se traduce')
        if k == 'neg':
            return FL
        if k in ('no', 'es'):
            return BO
        if k == 'como':
            return self.tipo(x[1], env)
        if k == 'bin':
            if x[1] in ('+', '-', '*', '/'):
                return FL
            if x[1] in ('==', '!=', '<', '<=', '>', '>=', 'y', 'o'):
                return BO
            if x[1] == '++':
                t = self.mejor([self.tipo(x[2], env), self.tipo(x[3], env)])
                if t[0] != 'Lista' and t != TX:
                    raise NoSoportado('«++» entre algo que no es lista ni texto')
                return t
            raise NoSoportado(f'«{x[1]}» todavía no se traduce')
        if k == 'lista':
            if not x[1]:
                return ('Lista', None)
            return ('Lista', self.mejor([self.tipo(y, env) for y in x[1]]))
        if k == 'comp':
            env2 = dict(env)
            env2[x[2]] = self.elem(self.tipo(x[3], env))
            if len(x) > 6 and x[6] is not None:
                env2[x[6]] = FL
            return ('Lista', self.tipo(x[1], env2))
        if k == 'pcomp':
            te = self.elem(self.tipo(x[3], env))
            env2 = dict(env)
            env2.update({n: t for n, t, _ in self.patron(x[2], te, '')[1]})
            return ('Lista', self.tipo(x[1], env2))
        if k == 'par':
            env2 = dict(env)
            env2[x[2]] = self.elem(self.tipo(x[3], env))
            env2[x[4]] = self.elem(self.tipo(x[5], env))
            return ('Lista', self.tipo(x[1], env2))
        if k == 'acum':
            return ('Lista', self.tipo(x[2], env))
        if k == 'llamada':
            n = x[1]
            if n in ('raiz', 'abs', 'min', 'max', 'acotar', 'piso', 'techo', 'redondear'):
                return FL
            if n == 'casi_igual':
                return BO
            if n == 'texto' or (n in ('mayusculas', 'juntar') and n not in self.fns):
                return TX
            if n in ('incluye', 'empieza_con', 'termina_con') and n not in self.fns:
                if self.tipo(x[2][0], env) != TX:
                    raise NoSoportado(f'«{n}» sobre algo que no es un texto')
                return BO
            if n in ('palabras', 'textos_en') and n not in self.fns:
                return ('Lista', TX)
            if n == 'zonas_en' and n not in self.fns:
                return ('Lista', self.valido(self.ctor_de['Zona'][2][4]) if 'Zona' in self.ctor_de else None)
            if n in ('largo', 'suma') or (n in ('menor_de', 'mayor_de') and n not in self.fns):
                return FL
            if n in ('todas', 'alguna') and n not in self.fns:
                return BO
            if n == 'rango':
                return ('Lista', FL)
            if n == 'ultimos' or (n == 'primeros' and n not in self.fns):
                return self.tipo(x[2][0], env)
            if n == 'aplanar':
                t = self.tipo(x[2][0], env)
                return t[1] if t[1] is not None else ('Lista', None)
            if n in self.ctor_de:
                if len(self.ctor_de[n][2]) != len(x[2]):
                    raise NoSoportado(f'«{n}» con otro número de datos')
                return self.valido((self.ctor_de[n][0],))
            if n in self.sig:
                return self.sig[n][1]
            raise NoSoportado(f'la llamada a «{n}» todavía no se traduce')
        if k == 'si':
            if x[3] is None:
                raise NoSoportado('un «si» sin «si no»')
            t = self.tipo(x[2], env)
            return self.mejor([t, self.tipo(x[3], env)]) if self.hueco(t) else t
        if k == 'bloque':
            env = dict(env)
            for s in x[1]:
                if s[0] == 'asigna':
                    env[s[1]] = self.tipo(s[2], env)
            if x[1][-1][0] == 'asigna':
                raise NoSoportado('un bloque que termina en un nombre')
            return self.tipo(x[1][-1], env)
        if k == 'segun':
            ts = self.tipo(x[1], env)
            tipos = []
            for pat, cuerpo in x[2]:
                env2 = dict(env)
                env2.update({n: t for n, t, _ in self.patron(pat, ts, '')[1]})
                tipos.append(self.tipo(cuerpo, env2))
                if not self.hueco(tipos[-1]):
                    break
            return self.mejor(tipos)
        if k == 'rec':
            if x[1] not in self.regs:
                raise NoSoportado(f'«{x[1]}» no es un registro')
            return self.valido((x[1],))
        if k == 'campo':
            return self.campo(self.tipo(x[1], env), x[2])[1]
        if k == 'con':
            return self.tipo(x[1], env)
        raise NoSoportado(f'«{k}» todavía no se traduce')

    # ------------------------------------------------------------------ patrones
    def patron(self, pat, t, camino):
        """(prueba, ligaduras): la prueba es código WAT que da i32 (None si siempre casa); cada ligadura
        es (nombre, tipo, código que lee su valor). `camino` es el código que da el valor que se casa."""
        k = pat[0]
        if k == 'nombre':
            n = pat[1]
            if n in self.ctor_de:
                tn, i, args = self.ctor_de[n]
                if t != (tn,):
                    raise NoSoportado('un caso de otro tipo')
                if args:   # como en el intérprete: un caso con datos escrito sin paréntesis no casa
                    return '(i32.const 0)', []
                return f'(i32.eq (i32.load {camino}) (i32.const {i}))', []
            if n == '_':
                return None, []
            return None, [(n, t, camino)]
        if k in ('ctor', 'ctorx'):
            if pat[1] not in self.ctor_de:
                raise NoSoportado(f'«{pat[1]}» no es un caso')
            tn, i, args = self.ctor_de[pat[1]]
            if t != (tn,):
                raise NoSoportado('un caso de otro tipo')
            pruebas = [f'(i32.eq (i32.load {camino}) (i32.const {i}))']
            ligs = []
            if k == 'ctor':
                if len(pat[2]) != len(args):
                    return '(i32.const 0)', []
                for j, (sp, at) in enumerate(zip(pat[2], args)):
                    p, l = self.patron(sp, at, f'({self.wt(at)}.load offset={8 * (j + 1)} {camino})')
                    if p is not None:
                        pruebas.append(p)
                    ligs += l
            return _y(pruebas), ligs
        if k in ('ok', 'error'):
            tv = t[1 if k == 'ok' else 2] if t[0] == 'Resultado' else None
            if tv is None:
                raise NoSoportado('un Resultado del que no se sabe el tipo')
            prueba = f'(i32.eq (i32.load {camino}) (i32.const {int(k == "ok")}))'
            p, ligs = self.patron(pat[1], tv, f'({self.wt(tv)}.load offset=8 {camino})')
            return _y([prueba] + ([p] if p is not None else [])), ligs
        if k == 'str' or (k == 'lit' and pat[1][0] == 'str'):
            if t != TX:
                raise NoSoportado('un caso escrito de otro tipo')
            return f'(call $__eq_Texto {camino} {self.escrito(pat[1] if k == "str" else pat[1][1])})', []
        if k in ('lit', 'num', 'neg', 'bool'):
            lt, v = _literal(pat[1] if k == 'lit' else pat)
            if lt != t:
                raise NoSoportado('un caso escrito de otro tipo')
            if t == FL:
                return f'(f64.eq {camino} (f64.const {_f64(v)}))', []
            return f'(i32.eq {camino} (i32.const {int(v)}))', []
        if k == 'plista':
            te = self.elem(t) if pat[1] or pat[2] is not None else None
            subs, resto = pat[1], pat[2]
            cmp = 'i32.eq' if resto is None else 'i32.ge_u'
            pruebas = [f'({cmp} (i32.load {camino}) (i32.const {len(subs)}))']
            ligs = []
            for j, sp in enumerate(subs):
                p, l = self.patron(sp, te, f'({self.wt(te)}.load offset={8 * (j + 1)} {camino})')
                if p is not None:
                    pruebas.append(p)
                ligs += l
            if resto is not None and resto != '_':
                ligs.append((resto, t, f'(call $__desde {camino} (i32.const {len(subs)}))'))
            return _y(pruebas), ligs
        if k == 'alt':
            ps = [self.patron(p, t, camino) for p in pat[1]]
            if any(l for _, l in ps):
                raise NoSoportado('una alternativa que nombra datos')
            if any(p is None for p, _ in ps):
                return None, []
            return _o([p for p, _ in ps]), []
        raise NoSoportado(f'el caso «{k}» todavía no se traduce')

    # ------------------------------------------------------------------ expresiones
    @staticmethod
    def local(locs, nombre, t):
        # se reserva antes de traducir lo de adentro, para que un nombre anidado no lo repita
        n = f'v{len(locs)}_{nombre}'
        locs.append((n, t))
        return n

    @staticmethod
    def te(env):
        return {v: t for v, (t, _) in env.items()}

    def e(self, x, env, out, locs):
        k = x[0]
        if k == 'num':
            out.append(f'(f64.const {_f64(float(x[1]))})')
        elif k == 'bool':
            out.append(f'(i32.const {1 if x[1] else 0})')
        elif k == 'str':
            out.append(self.escrito(x[1]))
        elif k in ('ok', 'error'):
            w = self.wt(self.tipo(x[1], self.te(env)))
            p = self.local(locs, 'res', 'i32')
            out.append(f'(local.set ${p} (call $__nuevo (i32.const 16))) (i32.store (local.get ${p}) (i32.const {int(k == "ok")}))')
            out.append(f'({w}.store offset=8 (local.get ${p})'); self.e(x[1], env, out, locs); out.append(f') (local.get ${p})')
        elif k == 'prueba':
            # con error, la función termina ahí y da ese mismo error (no se revisa «asegura»)
            t = self.tipo(x, self.te(env))
            p = self.local(locs, 'prueba', 'i32')
            self.e(x[1], env, out, locs)
            out.append(f'(local.set ${p}) (if (i32.eqz (i32.load (local.get ${p}))) (then (return (local.get ${p}))))')
            out.append(f'({self.wt(t)}.load offset=8 (local.get ${p}))')
        elif k == 'es_falta':
            t = self.tipo(x[1], self.te(env))
            if t == FL:
                out.append('(i64.eq (i64.reinterpret_f64'); self.e(x[1], env, out, locs); out.append(f') (i64.const {FALTA_BITS}))')
            else:
                out.append('(i32.eq'); self.e(x[1], env, out, locs); out.append('(i32.const -1))')
        elif k == 'vigencia_segun':
            self.e(desarmar_vigencia(x, self.vig), env, out, locs)
        elif k == 'var':
            if x[1] in env:
                out.append(f'(local.get ${env[x[1]][1]})')
            elif x[1] in self.consts:
                out.append(f'(global.get $c_{x[1]})')
            else:
                self.tipo(x, {})
                self.ctor(x[1], (), env, out, locs)
        elif k == 'como':
            self.e(x[1], env, out, locs)
        elif k == 'neg':
            out.append('(f64.neg'); self.e(x[1], env, out, locs); out.append(')')
        elif k == 'no':
            out.append('(i32.eqz'); self.e(x[1], env, out, locs); out.append(')')
        elif k == 'bin':
            self.bin(x, env, out, locs)
        elif k == 'llamada':
            self.llamada(x, env, out, locs)
        elif k == 'si':
            t = self.tipo(x, self.te(env))
            out.append(f'(if (result {self.wt(t)})'); self.e(x[1], env, out, locs)
            out.append('(then'); self.e(x[2], env, out, locs); out.append(')')
            out.append('(else'); self.e(x[3], env, out, locs); out.append('))')
        elif k == 'bloque':
            env = dict(env)
            for s in x[1][:-1]:
                if s[0] != 'asigna':
                    raise NoSoportado('un renglón que no nombra nada')
                t = self.tipo(s[2], self.te(env))
                nombre = self.local(locs, s[1], self.wt(t))
                self.e(s[2], env, out, locs)
                out.append(f'(local.set ${nombre})')
                env[s[1]] = (t, nombre)
            self.e(x[1][-1], env, out, locs)
        elif k == 'segun':
            self.segun(x, env, out, locs)
        elif k in ('lista', 'comp', 'pcomp', 'par', 'acum'):
            self.listas(x, env, out, locs)
        elif k == 'es':
            ts = self.tipo(x[1], self.te(env))
            v = self.local(locs, 'es', self.wt(ts))
            self.e(x[1], env, out, locs)
            out.append(f'(local.set ${v})')
            prueba, _ = self.patron(caso_suelto(x[2], set(self.ctor_de)), ts, f'(local.get ${v})')
            out.append(prueba or '(i32.const 1)')
        elif k == 'rec':
            self.tipo(x, {})
            dados = dict(x[2])
            campos = self.regs[x[1]]
            if set(dados) != {cn for cn, _ in campos}:
                raise NoSoportado('un registro con campos de más o de menos')
            p = self.local(locs, 'reg', 'i32')
            out.append(f'(local.set ${p} (call $__nuevo (i32.const {8 * len(campos)})))')
            for j, (cn, ct) in enumerate(campos):
                out.append(f'({self.wt(ct)}.store offset={8 * j} (local.get ${p})'); self.dato(dados[cn], ct, env, out, locs); out.append(')')
            out.append(f'(local.get ${p})')
        elif k == 'campo':
            off, ct = self.campo(self.tipo(x[1], self.te(env)), x[2])
            out.append(f'({self.wt(ct)}.load offset={off}'); self.e(x[1], env, out, locs); out.append(')')
        elif k == 'con':
            t = self.tipo(x[1], self.te(env))
            if len(t) != 1 or t[0] not in self.regs:
                raise NoSoportado('«con» sobre algo que no es un registro')
            campos = self.regs[t[0]]
            dados = dict(x[2])
            if not set(dados) <= {cn for cn, _ in campos}:
                raise NoSoportado('«con» con un campo que no existe')
            viejo = self.local(locs, 'viejo', 'i32')
            nuevo = self.local(locs, 'reg', 'i32')
            self.e(x[1], env, out, locs)
            out.append(f'(local.set ${viejo})')
            out.append(f'(local.set ${nuevo} (call $__nuevo (i32.const {8 * len(campos)})))')
            for j, (cn, ct) in enumerate(campos):
                w = self.wt(ct)
                out.append(f'({w}.store offset={8 * j} (local.get ${nuevo})')
                if cn in dados:
                    self.dato(dados[cn], ct, env, out, locs)
                else:
                    out.append(f'({w}.load offset={8 * j} (local.get ${viejo}))')
                out.append(')')
            out.append(f'(local.get ${nuevo})')
        else:
            raise NoSoportado(f'«{k}» todavía no se traduce')

    def dato(self, x, t, env, out, locs):
        # el valor de un campo: puede ser Falta
        if x[0] == 'falta':
            out.append(f'(f64.const {FALTA_F64})' if t == FL else '(i32.const -1)')
        else:
            self.e(x, env, out, locs)

    def escrito(self, v):
        # la dirección de un texto escrito en el programa (una sola copia de cada uno)
        if v not in self.escritos:
            b = v.encode('utf-16-le')
            self.escritos[v] = INICIO_DATOS + len(self.datos)
            self.datos += (len(b) // 2).to_bytes(8, 'little') + b + bytes(-len(b) % 8)
        return f'(i32.const {self.escritos[v]})'

    def etiqueta(self):
        self.n_etiq = getattr(self, 'n_etiq', 0) + 1
        return self.n_etiq

    def listas(self, x, env, out, locs):
        k = x[0]
        t = self.tipo(x, self.te(env))
        if k == 'lista':
            p = self.local(locs, 'lista', 'i32')
            out.append(f'(local.set ${p} (call $__lista (i32.const {len(x[1])})))')
            for j, y in enumerate(x[1]):
                out.append(f'({self.wt(t[1])}.store offset={8 * (j + 1)} (local.get ${p})'); self.e(y, env, out, locs); out.append(')')
            out.append(f'(local.get ${p})')
            return
        n_ = self.etiqueta()
        i, n, kk, res = (self.local(locs, a, 'i32') for a in ('i', 'n', 'k', 'res'))
        elem = lambda lista, te: f'({self.wt(te)}.load offset=8 (i32.add (local.get ${lista}) (i32.shl (local.get ${i}) (i32.const 3))))'
        if k == 'comp' and len(x) > 7:
            self.ordenado(x, t[1], n_, (i, n, kk, res), env, out, locs)
            return
        env2 = dict(env)
        cuerpo, filtro, ligar, prueba = None, None, [], None
        if k == 'acum':
            # [s para s = inicio, luego f(s, x) para x en l]: el estado inicial y uno más por elemento
            src = self.local(locs, 'src', 'i32')
            te = self.elem(self.tipo(x[5], self.te(env)))
            ts = t[1]
            s_ = self.local(locs, x[1], self.wt(ts))
            xv = self.local(locs, x[4], self.wt(te))
            self.e(x[2], env, out, locs); out.append(f'(local.set ${s_})')
            self.e(x[5], env, out, locs); out.append(f'(local.set ${src})')
            out.append(f'(local.set ${n} (i32.load (local.get ${src})))')
            out.append(f'(local.set ${res} (call $__lista (i32.add (local.get ${n}) (i32.const 1))))')
            out.append(f'({self.wt(ts)}.store offset=8 (local.get ${res}) (local.get ${s_}))')
            env2[x[1]] = (ts, s_); env2[x[4]] = (te, xv)
            out.append(f'(local.set ${i} (i32.const 0))')
            out.append(f'(block $fin{n_} (loop $mas{n_} (br_if $fin{n_} (i32.ge_u (local.get ${i}) (local.get ${n})))')
            out.append(f'(local.set ${xv} {elem(src, te)})')
            self.e(x[3], env2, out, locs); out.append(f'(local.set ${s_})')
            out.append(f'({self.wt(ts)}.store offset=16 (i32.add (local.get ${res}) (i32.shl (local.get ${i}) (i32.const 3))) (local.get ${s_}))')
            out.append(f'(local.set ${i} (i32.add (local.get ${i}) (i32.const 1))) (br $mas{n_})))')
            out.append(f'(local.get ${res})')
            return
        if k == 'par':
            # en pares, hasta la lista más corta
            a, b = self.local(locs, 'srca', 'i32'), self.local(locs, 'srcb', 'i32')
            ta, tb = self.elem(self.tipo(x[3], self.te(env))), self.elem(self.tipo(x[5], self.te(env)))
            va, vb = self.local(locs, x[2], self.wt(ta)), self.local(locs, x[4], self.wt(tb))
            self.e(x[3], env, out, locs); out.append(f'(local.set ${a})')
            self.e(x[5], env, out, locs); out.append(f'(local.set ${b})')
            out.append(f'(local.set ${n} (select (i32.load (local.get ${a})) (i32.load (local.get ${b})) '
                       f'(i32.lt_u (i32.load (local.get ${a})) (i32.load (local.get ${b})))))')
            env2[x[2]] = (ta, va); env2[x[4]] = (tb, vb)
            antes = [f'(local.set ${va} {elem(a, ta)})', f'(local.set ${vb} {elem(b, tb)})']
            cuerpo, filtro = x[1], x[6]
        else:
            src = self.local(locs, 'src', 'i32')
            te = self.elem(self.tipo(x[3], self.te(env)))
            self.e(x[3], env, out, locs); out.append(f'(local.set ${src})')
            out.append(f'(local.set ${n} (i32.load (local.get ${src})))')
            xv = self.local(locs, 'elem', self.wt(te))
            antes = [f'(local.set ${xv} {elem(src, te)})']
            if k == 'comp':
                env2[x[2]] = (te, xv)
                if len(x) > 6 and x[6] is not None:
                    pos = self.local(locs, x[6], 'f64')
                    antes.append(f'(local.set ${pos} (f64.convert_i32_u (local.get ${i})))')
                    env2[x[6]] = (FL, pos)
                cuerpo, filtro = x[1], x[5]
            else:   # pcomp: solo los elementos que casan con el patrón
                prueba, ligs = self.patron(x[2], te, f'(local.get ${xv})')
                for nombre, lt, cod in ligs:
                    loc = self.local(locs, nombre, self.wt(lt))
                    ligar.append(f'(local.set ${loc} {cod})')
                    env2[nombre] = (lt, loc)
                cuerpo, filtro = x[1], x[4]
        tr = t[1]
        out.append(f'(local.set ${res} (call $__lista (local.get ${n})))')
        out.append(f'(local.set ${i} (i32.const 0)) (local.set ${kk} (i32.const 0))')
        out.append(f'(block $fin{n_} (loop $mas{n_} (br_if $fin{n_} (i32.ge_u (local.get ${i}) (local.get ${n})))')
        out.extend(antes)
        cierres = 0
        if prueba is not None:
            out.append(f'(if {prueba} (then'); cierres += 1
        out.extend(ligar)
        if filtro is not None:
            out.append('(if'); self.e(filtro, env2, out, locs); out.append('(then'); cierres += 1
        out.append(f'({self.wt(tr)}.store offset=8 (i32.add (local.get ${res}) (i32.shl (local.get ${kk}) (i32.const 3)))')
        self.e(cuerpo, env2, out, locs)
        out.append(f') (local.set ${kk} (i32.add (local.get ${kk}) (i32.const 1)))')
        out.append('))' * cierres)
        out.append(f'(local.set ${i} (i32.add (local.get ${i}) (i32.const 1))) (br $mas{n_})))')
        out.append(f'(i32.store (local.get ${res}) (local.get ${kk})) (local.get ${res})')

    def ordenado(self, x, tr, n_, locales, env, out, locs):
        # [f(x) para x, i en l si c por k1, k2]: cada elemento que pasa va a un renglón con su valor, su
        # posición y sus claves; los renglones se ordenan por inserción (con claves iguales se queda el
        # orden de la lista) y al final se calcula f de cada uno. Un NaN en una clave no tiene orden definido.
        i, n, kk, res = locales
        src, ren, j, otro = (self.local(locs, a, 'i32') for a in ('src', 'ren', 'j', 'otro'))
        te = self.elem(self.tipo(x[3], self.te(env)))
        xv, pos = self.local(locs, x[2], self.wt(te)), self.local(locs, x[6] or 'pos', 'f64')
        env2 = dict(env); env2[x[2]] = (te, xv)
        if x[6] is not None:
            env2[x[6]] = (FL, pos)
        claves = [self.tipo(c, self.te(env2)) for c in x[7]]
        if any(tc not in (FL, BO, TX) for tc in claves):
            raise NoSoportado('un orden por algo que no es número, texto ni sí o no')
        lugar = lambda lista, idx: f'(i32.add (local.get ${lista}) (i32.shl (local.get ${idx}) (i32.const 3)))'
        self.e(x[3], env, out, locs); out.append(f'(local.set ${src})')
        out.append(f'(local.set ${n} (i32.load (local.get ${src}))) (local.set ${res} (call $__lista (local.get ${n})))')
        out.append(f'(local.set ${i} (i32.const 0)) (local.set ${kk} (i32.const 0))')
        out.append(f'(block $fin{n_} (loop $mas{n_} (br_if $fin{n_} (i32.ge_u (local.get ${i}) (local.get ${n})))')
        out.append(f'(local.set ${xv} ({self.wt(te)}.load offset=8 {lugar(src, i)})) (local.set ${pos} (f64.convert_i32_u (local.get ${i})))')
        if x[5] is not None:
            out.append('(if'); self.e(x[5], env2, out, locs); out.append('(then')
        out.append(f'(local.set ${ren} (call $__nuevo (i32.const {8 * (2 + len(claves))})))')
        out.append(f'({self.wt(te)}.store (local.get ${ren}) (local.get ${xv})) (f64.store offset=8 (local.get ${ren}) (local.get ${pos}))')
        for m, (c, tc) in enumerate(zip(x[7], claves)):
            out.append(f'({self.wt(tc)}.store offset={8 * (2 + m)} (local.get ${ren})'); self.e(c, env2, out, locs); out.append(')')
        # va después de todos los que no son mayores que él
        mayor = '(i32.const 0)'
        for m, tc in reversed(list(enumerate(claves))):
            a, b = (f'({self.wt(tc)}.load offset={8 * (2 + m)} (local.get ${q}))' for q in (otro, ren))
            if tc == TX:
                gt, lt = (f'(i32.{o} (call $__orden {a} {b}) (i32.const 0))' for o in ('gt_s', 'lt_s'))
            else:
                suf = '' if tc == FL else '_u'
                gt, lt = (f'({self.wt(tc)}.{o}{suf} {a} {b})' for o in ('gt', 'lt'))
            mayor = f'(if (result i32) {gt} (then (i32.const 1)) (else (if (result i32) {lt} (then (i32.const 0)) (else {mayor}))))'
        out.append(f'(local.set ${j} (local.get ${kk}))')
        out.append(f'(block $ya{n_} (loop $baja{n_} (br_if $ya{n_} (i32.eqz (local.get ${j})))')
        out.append(f'(local.set ${otro} (i32.load {lugar(res, j)}))')      # el anterior: 8 bytes antes de offset=8
        out.append(f'(br_if $ya{n_} (i32.eqz {mayor}))')
        out.append(f'(i32.store offset=8 {lugar(res, j)} (local.get ${otro}))')
        out.append(f'(local.set ${j} (i32.sub (local.get ${j}) (i32.const 1))) (br $baja{n_})))')
        out.append(f'(i32.store offset=8 {lugar(res, j)} (local.get ${ren})) (local.set ${kk} (i32.add (local.get ${kk}) (i32.const 1)))')
        if x[5] is not None:
            out.append('))')
        out.append(f'(local.set ${i} (i32.add (local.get ${i}) (i32.const 1))) (br $mas{n_})))')
        out.append(f'(i32.store (local.get ${res}) (local.get ${kk})) (local.set ${i} (i32.const 0))')
        out.append(f'(block $fino{n_} (loop $maso{n_} (br_if $fino{n_} (i32.ge_u (local.get ${i}) (local.get ${kk})))')
        out.append(f'(local.set ${ren} (i32.load offset=8 {lugar(res, i)}))')
        out.append(f'(local.set ${xv} ({self.wt(te)}.load (local.get ${ren}))) (local.set ${pos} (f64.load offset=8 (local.get ${ren})))')
        out.append(f'({self.wt(tr)}.store offset=8 {lugar(res, i)}'); self.e(x[1], env2, out, locs); out.append(')')
        out.append(f'(local.set ${i} (i32.add (local.get ${i}) (i32.const 1))) (br $maso{n_})))')
        out.append(f'(local.get ${res})')

    def ctor(self, n, args, env, out, locs):
        tn, i, tipos = self.ctor_de[n]
        p = self.local(locs, 'caso', 'i32')
        out.append(f'(local.set ${p} (call $__nuevo (i32.const {8 * (1 + len(tipos))})))')
        out.append(f'(i32.store (local.get ${p}) (i32.const {i}))')
        for j, (a, at) in enumerate(zip(args, tipos)):
            out.append(f'({self.wt(at)}.store offset={8 * (j + 1)} (local.get ${p})'); self.e(a, env, out, locs); out.append(')')
        out.append(f'(local.get ${p})')

    def bin(self, x, env, out, locs):
        op = x[1]
        if op in ('y', 'o'):
            # en corto, como en el intérprete: «a y b» no evalúa b si a es falso
            out.append('(if (result i32)'); self.e(x[2], env, out, locs)
            if op == 'y':
                out.append('(then'); self.e(x[3], env, out, locs); out.append(') (else (i32.const 0)))')
            else:
                out.append('(then (i32.const 1)) (else'); self.e(x[3], env, out, locs); out.append('))')
            return
        if op == '++':
            t = self.tipo(x, self.te(env))
            out.append('(call $__pegar' if t == TX else '(call $__unir'); self.e(x[2], env, out, locs); self.e(x[3], env, out, locs); out.append(')')
            return
        ta = self.mejor([self.tipo(x[2], self.te(env)), self.tipo(x[3], self.te(env))])
        if ta not in (FL, BO):
            if op not in ('==', '!='):
                if ta == TX:
                    ins = {'<': 'lt_s', '<=': 'le_s', '>': 'gt_s', '>=': 'ge_s'}[op]
                    out.append(f'(i32.{ins} (call $__orden'); self.e(x[2], env, out, locs); self.e(x[3], env, out, locs)
                    out.append(') (i32.const 0))')
                    return
                raise NoSoportado(f'«{op}» entre registros, casos o listas')
            if self.hueco(ta):
                raise NoSoportado('«==» entre listas vacías de las que no se sabe el tipo')
            self.eqs.add(ta)
            if op == '!=':
                out.append('(i32.eqz')
            out.append(f'(call $__eq_{self.mangle(ta)}'); self.e(x[2], env, out, locs); self.e(x[3], env, out, locs); out.append(')')
            if op == '!=':
                out.append(')')
            return
        ins = {'+': 'add', '-': 'sub', '*': 'mul', '/': 'div', '==': 'eq', '!=': 'ne',
               '<': 'lt', '<=': 'le', '>': 'gt', '>=': 'ge'}[op]
        if ta == BO and op not in ('==', '!='):
            raise NoSoportado(f'«{op}» entre sí o no')
        out.append(f'({self.wt(ta)}.{ins}'); self.e(x[2], env, out, locs); self.e(x[3], env, out, locs); out.append(')')

    def llamada(self, x, env, out, locs):
        n, args = x[1], x[2]
        self.tipo(x, self.te(env))
        una = {'raiz': 'f64.sqrt', 'abs': 'f64.abs', 'piso': 'f64.floor', 'techo': 'f64.ceil'}
        if n in una:
            out.append(f'({una[n]}'); self.e(args[0], env, out, locs); out.append(')')
        elif n in ('min', 'max'):
            out.append(f'(f64.{n}'); self.e(args[0], env, out, locs); self.e(args[1], env, out, locs); out.append(')')
        elif n == 'acotar':
            out.append('(f64.min (f64.max'); self.e(args[0], env, out, locs); self.e(args[1], env, out, locs)
            out.append(')'); self.e(args[2], env, out, locs); out.append(')')
        elif n in ('redondear', 'casi_igual'):
            out.append(f'(call $__{n}'); self.e(args[0], env, out, locs); self.e(args[1], env, out, locs); out.append(')')
        elif n in ('largo', 'suma', 'rango', 'ultimos', 'aplanar', 'texto') or n in DE_TEXTO and n not in self.fns or (
                n in ('primeros', 'menor_de', 'mayor_de', 'todas', 'alguna') and n not in self.fns):
            if n == 'mayusculas':
                self.usa_mayusculas = True
            out.append(f'(call $__{n}')
            for a in args:
                self.e(a, env, out, locs)
            out.append(')')
        elif n in self.ctor_de:
            self.ctor(n, args, env, out, locs)
        else:
            out.append(f'(call $f_{n}')
            for a in args:
                self.e(a, env, out, locs)
            out.append(')')

    def segun(self, x, env, out, locs):
        te = self.te(env)
        ts = self.tipo(x[1], te)
        t = self.tipo(x, te)
        v = self.local(locs, 'segun', self.wt(ts))
        self.e(x[1], env, out, locs)
        out.append(f'(local.set ${v})')
        cierres = 0
        for pat, cuerpo in x[2]:
            prueba, ligs = self.patron(pat, ts, f'(local.get ${v})')
            env2 = dict(env)
            antes = []
            for n, lt, cod in ligs:
                loc = self.local(locs, n, self.wt(lt))
                antes.append(f'(local.set ${loc} {cod})')
                env2[n] = (lt, loc)
            if prueba is None:
                out.extend(antes); self.e(cuerpo, env2, out, locs)
                break
            out.append(f'(if (result {self.wt(t)}) {prueba} (then')
            out.extend(antes); self.e(cuerpo, env2, out, locs)
            out.append(') (else')
            cierres += 1
        else:
            out.append('(unreachable)')
        out.append('))' * cierres)

    # ------------------------------------------------------------------ igualdad, constantes, funciones y módulo
    def igual_de(self, t, a, b, pendientes):
        if t == FL:
            return f'(f64.eq {a} {b})'
        if t == BO:
            return f'(i32.eq {a} {b})'
        pendientes.add(t)
        return f'(call $__eq_{self.mangle(t)} {a} {b})'

    def fn_igual(self, t, pendientes):
        # como __igual en JavaScript: el mismo valor es igual a sí mismo; si no, campo por campo
        ca = lambda off, t, q: f'({self.wt(t)}.load offset={off} (local.get ${q}))'
        m = self.mangle(t)
        if t[0] == 'Lista':
            te = t[1]
            el = lambda q: f'({self.wt(te)}.load offset=8 (i32.add (local.get ${q}) (i32.shl (local.get $i) (i32.const 3))))'
            return (f'  (func $__eq_{m} (param $a i32) (param $b i32) (result i32) (local $i i32) (local $n i32)\n'
                    f'    (if (i32.eq (local.get $a) (local.get $b)) (then (return (i32.const 1))))\n'
                    f'    (local.set $n (i32.load (local.get $a)))\n'
                    f'    (if (i32.ne (local.get $n) (i32.load (local.get $b))) (then (return (i32.const 0))))\n'
                    f'    (block $fin (loop $mas (br_if $fin (i32.ge_u (local.get $i) (local.get $n)))\n'
                    f'      (if (i32.eqz {self.igual_de(te, el("a"), el("b"), pendientes)}) (then (return (i32.const 0))))\n'
                    f'      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $mas)))\n'
                    f'    (i32.const 1))')
        n = t[0]
        if n == 'Resultado':
            resto = (f'(if (result i32) (i32.ne (i32.load (local.get $a)) (i32.load (local.get $b))) (then (i32.const 0)) '
                     f'(else (if (result i32) (i32.load (local.get $a)) '
                     f'(then {self.igual_de(t[1], ca(8, t[1], "a"), ca(8, t[1], "b"), pendientes)}) '
                     f'(else {self.igual_de(t[2], ca(8, t[2], "a"), ca(8, t[2], "b"), pendientes)}))))')
        elif n in self.regs:
            def campo(j, cn, t):
                a, b = ca(8 * j, t, 'a'), ca(8 * j, t, 'b')
                ig = self.igual_de(t, a, b, pendientes)
                if (n, cn) not in self.faltas:
                    return ig
                # Falta es igual a Falta y a nada más
                fa, fb = ((f'(i64.eq (i64.load offset={8 * j} (local.get ${q})) (i64.const {FALTA_BITS}))' if t == FL
                           else f'(i32.eq {v} (i32.const -1))') for q, v in (('a', a), ('b', b)))
                return f'(if (result i32) (i32.or {fa} {fb}) (then (i32.and {fa} {fb})) (else {ig}))'
            resto = _y([campo(j, cn, t) for j, (cn, t) in enumerate(self.regs[n])])
        else:
            cadena = '(i32.const 1)'
            for i, (_, args) in reversed(list(enumerate(self.tipos[n]))):
                if args:
                    pruebas = [self.igual_de(t, ca(8 * (j + 1), t, 'a'), ca(8 * (j + 1), t, 'b'), pendientes)
                               for j, t in enumerate(args)]
                    cadena = f'(if (result i32) (i32.eq (i32.load (local.get $a)) (i32.const {i})) (then {_y(pruebas)}) (else {cadena}))'
            resto = (f'(if (result i32) (i32.ne (i32.load (local.get $a)) (i32.load (local.get $b))) '
                     f'(then (i32.const 0)) (else {cadena}))')
        return (f'  (func $__eq_{m} (param $a i32) (param $b i32) (result i32)\n'
                f'    (if (result i32) (i32.eq (local.get $a) (local.get $b)) (then (i32.const 1)) (else {resto})))')

    def valor(self, v, t, out, locs):
        # el código que construye un valor ya calculado por el intérprete (para las constantes)
        if t == FL:
            out.append(f'(f64.const {_f64(float(v))})')
        elif t == BO:
            out.append(f'(i32.const {1 if v else 0})')
        elif t == TX:
            out.append(self.escrito(v))
        elif t[0] == 'Resultado':
            raise NoSoportado('una constante que es un Resultado')
        elif t[0] == 'Lista':
            p = self.local(locs, 'lista', 'i32')
            out.append(f'(local.set ${p} (call $__lista (i32.const {len(v)})))')
            for j, a in enumerate(v):
                out.append(f'({self.wt(t[1])}.store offset={8 * (j + 1)} (local.get ${p})'); self.valor(a, t[1], out, locs); out.append(')')
            out.append(f'(local.get ${p})')
        elif t[0] in self.regs:
            campos = self.regs[t[0]]
            p = self.local(locs, 'reg', 'i32')
            out.append(f'(local.set ${p} (call $__nuevo (i32.const {8 * len(campos)})))')
            for j, (cn, ct) in enumerate(campos):
                out.append(f'({self.wt(ct)}.store offset={8 * j} (local.get ${p})')
                if v[cn] is FALTA:
                    self.dato(('falta',), ct, {}, out, locs)
                else:
                    self.valor(v[cn], ct, out, locs)
                out.append(')')
            out.append(f'(local.get ${p})')
        else:
            tn, i, tipos = self.ctor_de[v.nombre]
            p = self.local(locs, 'caso', 'i32')
            out.append(f'(local.set ${p} (call $__nuevo (i32.const {8 * (1 + len(tipos))})))')
            out.append(f'(i32.store (local.get ${p}) (i32.const {i}))')
            for j, (a, at) in enumerate(zip(v.args, tipos)):
                out.append(f'({self.wt(at)}.store offset={8 * (j + 1)} (local.get ${p})'); self.valor(a, at, out, locs); out.append(')')
            out.append(f'(local.get ${p})')

    def funcion(self, n):
        f = self.fns[n]
        if n not in self.sig:
            raise NoSoportado('sus parámetros o su resultado son de un tipo que todavía no se traduce')
        params, ret = self.sig[n]
        if ret is None:
            raise NoSoportado('no tiene resultado')
        env = {p: (t, f'p_{p}') for (p, _), t in zip(f[2], params)}
        cuerpo, locs = [], []
        req, aseg = f[5], f[6]
        if req is not None:
            cuerpo.append('(if (i32.eqz'); self.e(req, env, cuerpo, locs); cuerpo.append(f') (then (global.set $__motivo (i32.const {self.contratos[n, "requiere"]})) (unreachable)))')
        self.e(f[7], env, cuerpo, locs)
        if aseg is not None:
            locs.append(('resultado', self.wt(ret)))
            cuerpo.append('(local.set $resultado)')
            if ret[0] == 'Resultado':
                # se revisa solo si salió bien, y sobre el valor de adentro
                locs.append(('valor', self.wt(ret[1])))
                cuerpo.append('(if (i32.load (local.get $resultado)) (then')
                cuerpo.append(f'(local.set $valor ({self.wt(ret[1])}.load offset=8 (local.get $resultado)))')
            env2 = dict(env); env2['resultado'] = (ret[1], 'valor') if ret[0] == 'Resultado' else (ret, 'resultado')
            cuerpo.append('(if (i32.eqz'); self.e(aseg, env2, cuerpo, locs); cuerpo.append(f') (then (global.set $__motivo (i32.const {self.contratos[n, "asegura"]})) (unreachable)))')
            if ret[0] == 'Resultado':
                cuerpo.append('))')
            cuerpo.append('(local.get $resultado)')
        ps = ' '.join(f'(param $p_{p} {self.wt(t)})' for (p, _), t in zip(f[2], params))
        ls = ' '.join(f'(local ${a} {t})' for a, t in locs)
        return f'  (func $f_{n} (export "{n}") {ps} (result {self.wt(ret)}) {ls}\n    ' + ' '.join(cuerpo) + ')'

    def modulo(self):
        fuera = {}
        hechas = {}
        for n in self.fns:
            eqs_antes = set(self.eqs)
            try:
                hechas[n] = self.funcion(n)
            except NoSoportado as e:
                fuera[n] = str(e)
                self.eqs = eqs_antes
        # una función que no se traduce deja fuera, en cadena, a las que la llaman
        cambio = True
        while cambio:
            cambio = False
            for n in list(hechas):
                usa = set()
                def junta(x):
                    if isinstance(x, tuple):
                        if x[:1] == ('llamada',) and x[1] in self.fns:
                            usa.add(x[1])
                        for y in x:
                            junta(y)
                junta(self.fns[n][5:8])
                malas = [u for u in usa if u not in hechas]
                if malas:
                    fuera[n] = f'llama a «{malas[0]}», que no se traduce'
                    del hechas[n]; cambio = True
        # constantes: los números y sí o no son globales fijos; los registros y casos se construyen al cargar
        globales, inicio, locs_inicio = [], [], []
        for c, (t, v) in self.consts.items():
            if t == FL:
                globales.append(f'  (global $c_{c} f64 (f64.const {_f64(v)}))')
            elif t == BO:
                globales.append(f'  (global $c_{c} i32 (i32.const {1 if v else 0}))')
            else:
                globales.append(f'  (global $c_{c} (mut i32) (i32.const 0))')
                self.valor(v, t, inicio, locs_inicio)
                inicio.append(f'(global.set $c_{c})')
        # la igualdad de cada registro o caso que se compara, y de los que tienen adentro
        iguales, hechos_eq = [], set()
        pendientes = set(self.eqs)
        hechos_eq.add(TX)
        while pendientes - hechos_eq:
            n = sorted(pendientes - hechos_eq, key=repr)[0]
            hechos_eq.add(n)
            iguales.append(self.fn_igual(n, pendientes))
        textos = wasm_textos.ayudas(self)       # puede escribir más textos: va antes de medir los datos
        tope = INICIO_DATOS + len(self.datos)
        if self.datos:
            textos.append(f'  (data (i32.const {INICIO_DATOS}) "' + ''.join(f'\\{b:02x}' for b in self.datos) + '")')
        memoria = [
            f'  (memory (export "memoria") {(tope >> 16) + 1})',
            '  (global $__motivo (export "__motivo") (mut i32) (i32.const 0))',
            f'  (global $__hp (mut i32) (i32.const {tope}))',
            f'  (global $__base (mut i32) (i32.const {tope}))',
            # pide n bytes (múltiplo de 8); la memoria crece si hace falta
            '  (func $__nuevo (export "__nuevo") (param $n i32) (result i32) (local $p i32)',
            '    (local.set $p (global.get $__hp))',
            '    (global.set $__hp (i32.add (local.get $p) (local.get $n)))',
            '    (if (i32.gt_u (global.get $__hp) (i32.mul (memory.size) (i32.const 65536)))',
            '      (then (if (i32.eq (memory.grow (i32.add (i32.shr_u (i32.sub (global.get $__hp) (i32.mul (memory.size) (i32.const 65536))) (i32.const 16)) (i32.const 1))) (i32.const -1))',
            '        (then (unreachable)))))',
            '    (local.get $p))',
            '  (func $__reiniciar (export "__reiniciar") (global.set $__hp (global.get $__base)))',
            '  (func $__inicio ' + ' '.join(f'(local ${a} {t})' for a, t in locs_inicio),
            '    ' + ' '.join(inicio) + ' (global.set $__base (global.get $__hp)))',
            '  (start $__inicio)',
        ]
        listas = [
            # una lista nueva de n elementos (el largo en los primeros 8 bytes)
            '  (func $__lista (param $n i32) (result i32) (local $p i32)',
            '    (if (i32.gt_u (local.get $n) (i32.const 0x0FFFFFFF)) (then (unreachable)))',
            '    (local.set $p (call $__nuevo (i32.add (i32.const 8) (i32.shl (local.get $n) (i32.const 3)))))',
            '    (i32.store (local.get $p) (local.get $n)) (local.get $p))',
            # una copia de los elementos ini..fin; todos los espacios miden 8 bytes, sea cual sea el tipo
            '  (func $__tramo (param $l i32) (param $ini i32) (param $fin i32) (result i32) (local $r i32) (local $i i32)',
            '    (local.set $r (call $__lista (i32.sub (local.get $fin) (local.get $ini))))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (i32.add (local.get $ini) (local.get $i)) (local.get $fin)))',
            '      (i64.store offset=8 (i32.add (local.get $r) (i32.shl (local.get $i) (i32.const 3)))',
            '        (i64.load offset=8 (i32.add (local.get $l) (i32.shl (i32.add (local.get $ini) (local.get $i)) (i32.const 3)))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $r))',
            '  (func $__desde (param $l i32) (param $k i32) (result i32) (call $__tramo (local.get $l) (local.get $k) (i32.load (local.get $l))))',
            '  (func $__unir (param $a i32) (param $b i32) (result i32) (local $r i32) (local $na i32) (local $nb i32) (local $i i32)',
            '    (local.set $na (i32.load (local.get $a))) (local.set $nb (i32.load (local.get $b)))',
            '    (local.set $r (call $__lista (i32.add (local.get $na) (local.get $nb))))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (local.get $na)))',
            '      (i64.store offset=8 (i32.add (local.get $r) (i32.shl (local.get $i) (i32.const 3))) (i64.load offset=8 (i32.add (local.get $a) (i32.shl (local.get $i) (i32.const 3)))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.set $i (i32.const 0))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (local.get $nb)))',
            '      (i64.store offset=8 (i32.add (local.get $r) (i32.shl (i32.add (local.get $na) (local.get $i)) (i32.const 3))) (i64.load offset=8 (i32.add (local.get $b) (i32.shl (local.get $i) (i32.const 3)))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $r))',
            '  (func $__aplanar (param $ll i32) (result i32) (local $r i32) (local $i i32)',
            '    (local.set $r (call $__lista (i32.const 0)))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $ll))))',
            '      (local.set $r (call $__unir (local.get $r) (i32.load offset=8 (i32.add (local.get $ll) (i32.shl (local.get $i) (i32.const 3))))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $r))',
            '  (func $__largo (param $l i32) (result f64) (f64.convert_i32_u (i32.load (local.get $l))))',
            # de izquierda a derecha, desde 0, como reduce en JavaScript
            '  (func $__suma (param $l i32) (result f64) (local $s f64) (local $i i32)',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))',
            '      (local.set $s (f64.add (local.get $s) (f64.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3))))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $s))',
            # Math.min(...l) y Math.max(...l); una lista vacía da d
            '  (func $__menor_de (param $l i32) (param $d f64) (result f64) (local $s f64) (local $i i32)',
            '    (if (i32.eqz (i32.load (local.get $l))) (then (return (local.get $d))))',
            '    (local.set $s (f64.load offset=8 (local.get $l))) (local.set $i (i32.const 1))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))',
            '      (local.set $s (f64.min (local.get $s) (f64.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3))))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $s))',
            '  (func $__mayor_de (param $l i32) (param $d f64) (result f64) (local $s f64) (local $i i32)',
            '    (if (i32.eqz (i32.load (local.get $l))) (then (return (local.get $d))))',
            '    (local.set $s (f64.load offset=8 (local.get $l))) (local.set $i (i32.const 1))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))',
            '      (local.set $s (f64.max (local.get $s) (f64.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3))))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $s))',
            '  (func $__todas (param $l i32) (result i32) (local $i i32)',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))',
            '      (if (i32.eqz (i32.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3))))) (then (return (i32.const 0))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (i32.const 1))',
            '  (func $__alguna (param $l i32) (result i32) (local $i i32)',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (i32.load (local.get $l))))',
            '      (if (i32.load offset=8 (i32.add (local.get $l) (i32.shl (local.get $i) (i32.const 3)))) (then (return (i32.const 1))))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (i32.const 0))',
            # Array.from({length: n}): NaN y los negativos dan []; más de 2^32 - 1 no cabe
            '  (func $__rango (param $n f64) (result i32) (local $k i32) (local $r i32) (local $i i32)',
            '    (if (f64.ge (local.get $n) (f64.const 4294967296)) (then (unreachable)))',
            '    (if (f64.ge (local.get $n) (f64.const 1)) (then (local.set $k (i32.trunc_f64_u (local.get $n)))))',
            '    (local.set $r (call $__lista (local.get $k)))',
            '    (block $f (loop $m (br_if $f (i32.ge_u (local.get $i) (local.get $k)))',
            '      (f64.store offset=8 (i32.add (local.get $r) (i32.shl (local.get $i) (i32.const 3))) (f64.convert_i32_u (local.get $i)))',
            '      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $m)))',
            '    (local.get $r))',
            # l.slice(0, max(0, trunc(n)))
            '  (func $__primeros (param $l i32) (param $n f64) (result i32) (local $fin i32)',
            '    (if (f64.ge (local.get $n) (f64.convert_i32_u (i32.load (local.get $l))))',
            '      (then (local.set $fin (i32.load (local.get $l))))',
            '      (else (if (f64.ge (local.get $n) (f64.const 1)) (then (local.set $fin (i32.trunc_f64_u (local.get $n)))))))',
            '    (call $__tramo (local.get $l) (i32.const 0) (local.get $fin)))',
            # n > 0 ? l.slice(-n) : []; con 0 < n < 1, slice(-0) es toda la lista
            '  (func $__ultimos (param $l i32) (param $n f64) (result i32) (local $len i32) (local $k i32)',
            '    (local.set $len (i32.load (local.get $l)))',
            '    (if (i32.eqz (f64.gt (local.get $n) (f64.const 0))) (then (return (call $__lista (i32.const 0)))))',
            '    (if (f64.ge (local.get $n) (f64.convert_i32_u (local.get $len))) (then (return (call $__tramo (local.get $l) (i32.const 0) (local.get $len)))))',
            '    (local.set $k (i32.trunc_f64_u (local.get $n)))',
            '    (call $__tramo (local.get $l) (select (i32.const 0) (i32.sub (local.get $len) (local.get $k)) (i32.eqz (local.get $k))) (local.get $len)))',
        ]
        ayudas = [
            # igual que Math.round en JavaScript y que el intérprete: piso(x * 10^d + 0.5) / 10^d
            '  (func $__pot10 (param $d f64) (result f64) (local $r f64) (local $n f64)',
            '    (local.set $r (f64.const 1)) (local.set $n (f64.abs (local.get $d)))',
            '    (block $fin (loop $mas (br_if $fin (f64.le (local.get $n) (f64.const 0)))',
            '      (local.set $r (f64.mul (local.get $r) (f64.const 10))) (local.set $n (f64.sub (local.get $n) (f64.const 1))) (br $mas)))',
            '    (if (result f64) (f64.lt (local.get $d) (f64.const 0)) (then (f64.div (f64.const 1) (local.get $r))) (else (local.get $r))))',
            '  (func $__redondear (param $x f64) (param $d f64) (result f64) (local $f f64) (local $y f64) (local $r f64)',
            '    (local.set $f (call $__pot10 (f64.trunc (local.get $d))))',
            '    (local.set $y (f64.mul (local.get $x) (local.get $f)))',
            '    (local.set $r (f64.floor (f64.add (local.get $y) (f64.const 0.5))))',
            # un cero conserva el signo, como Math.round(-0.4), que es -0
            '    (f64.div (select (f64.copysign (local.get $r) (local.get $y)) (local.get $r) (f64.eq (local.get $r) (f64.const 0))) (local.get $f)))',
            # |a - b| <= 1e-9 * max(1, |a|, |b|), como en el intérprete y en JavaScript
            '  (func $__casi_igual (param $a f64) (param $b f64) (result i32)',
            '    (f64.le (f64.abs (f64.sub (local.get $a) (local.get $b)))',
            '            (f64.mul (f64.const 1e-9) (f64.max (f64.const 1) (f64.max (f64.abs (local.get $a)) (f64.abs (local.get $b)))))))',
        ]
        wat = '(module\n' + '\n'.join(memoria + globales + listas + textos + ayudas + iguales + list(hechas.values())) + '\n)\n'
        # un nombre de Xyn puede llevar letras que WAT no admite en los suyos
        wat = re.sub(r'\$[^\s()"]+', lambda m: re.sub(r'[^\x21-\x7e]', lambda c: f'.{ord(c[0]):x}.', m[0]), wat)
        return wat, sorted(hechas), fuera

    def disposicion(self):
        """Cómo están en memoria los registros y casos que se traducen, para quien llama desde afuera."""
        nombre = nombre_de
        d = {}
        for n in sorted(self.compuestos):
            if n in self.regs:
                d[n] = {'campos': [[cn, nombre(ct), (n, cn) in self.faltas] for cn, ct in self.regs[n]]}
            else:
                d[n] = {'ctores': [[c, [nombre(a) for a in args]] for c, args in self.tipos[n]]}
        return d


def traducir(decl, interprete, disposicion=False):
    """Da (wat, funciones traducidas, {función: por qué quedó fuera}); con `disposicion`, también cómo
    están en memoria los registros y casos. `interprete` evalúa las constantes."""
    consts = {}
    for d in decl:
        if d[0] == 'const' and d[1] in interprete.consts:
            v = interprete.consts[d[1]]
            if d[2] == BO and isinstance(v, bool):
                consts[d[1]] = (BO, v)
            elif d[2] == FL and isinstance(v, (int, float)) and not isinstance(v, bool):
                consts[d[1]] = (FL, float(v))
            elif d[2] not in (FL, BO):   # textos, registros, casos y listas
                consts[d[1]] = (d[2], v)
    w = WASM(decl, consts)
    r = w.modulo()
    return r + (w.disposicion(),) if disposicion else r
