"""Traductor de Xyn a WebAssembly (fase 7, primera edición: el núcleo numérico).

Genera el formato de texto de WebAssembly (WAT); `wasm/ensamblar.js` lo vuelve binario con wabt.
Esta edición traduce lo que no necesita memoria: números `Flotante` (f64), sí o no (i32), funciones,
llamadas (también recursivas), `si`, nombres intermedios, `segun` sobre números, constantes,
contratos (`requiere`, `asegura`) y las funciones de números (`raiz`, `abs`, `min`, `max`, `acotar`,
`piso`, `techo`, `redondear`, `casi_igual`). Las unidades ya no existen aquí: las conversiones llegan
como multiplicaciones y una unidad no cambia el número.

Una función que usa algo más (textos, listas, registros, casos) no se traduce todavía: `traducir`
dice cuáles quedaron fuera y por qué. Un contrato roto detiene el módulo (`unreachable`), como el
error que lanza el intérprete.
"""
import math

F64, I32 = 'f64', 'i32'


class NoSoportado(Exception):
    pass


def _tipo(t):
    if t in (('Flotante',),):
        return F64
    if t in (('Bool',),):
        return I32
    raise NoSoportado(f'el tipo {t[0] if t else "?"} todavía no se traduce')


def _f64(v):
    # un número como lo escribe WAT, sin perder bits
    if math.isnan(v):
        return 'nan'
    if math.isinf(v):
        return 'inf' if v > 0 else '-inf'
    return float(v).hex()


class WASM:
    def __init__(self, decl, consts):
        self.fns = {d[1]: d for d in decl if d[0] == 'fn'}
        self.consts = consts                    # nombre -> (tipo, valor), ya evaluadas por el intérprete
        self.sig = {}
        for n, f in self.fns.items():
            try:
                self.sig[n] = ([_tipo(t) for _, t in f[2]], _tipo(f[3]) if f[3] else None)
            except NoSoportado:
                pass

    # ------------------------------------------------------------------ tipos de las expresiones
    def tipo(self, x, env):
        k = x[0]
        if k == 'num':
            return F64
        if k == 'bool':
            return I32
        if k == 'var':
            if x[1] in env:
                return env[x[1]]
            if x[1] in self.consts:
                return self.consts[x[1]][0]
            if x[1] == 'resultado' and 'resultado' in env:
                return env['resultado']
            raise NoSoportado(f'el nombre «{x[1]}» no es un número')
        if k in ('neg',):
            return F64
        if k in ('no',):
            return I32
        if k == 'como':
            return self.tipo(x[1], env)
        if k == 'bin':
            if x[1] in ('+', '-', '*', '/'):
                return F64
            if x[1] in ('==', '!=', '<', '<=', '>', '>=', 'y', 'o'):
                return I32
            raise NoSoportado(f'«{x[1]}» todavía no se traduce')
        if k == 'llamada':
            n = x[1]
            if n in ('raiz', 'abs', 'min', 'max', 'acotar', 'piso', 'techo', 'redondear'):
                return F64
            if n == 'casi_igual':
                return I32
            if n in self.sig:
                return self.sig[n][1]
            raise NoSoportado(f'la llamada a «{n}» todavía no se traduce')
        if k == 'si':
            return self.tipo(x[2], env)
        if k == 'bloque':
            env = dict(env)
            for s in x[1]:
                if s[0] == 'asigna':
                    env[s[1]] = self.tipo(s[2], env)
            if x[1][-1][0] == 'asigna':
                raise NoSoportado('un bloque que termina en un nombre')
            return self.tipo(x[1][-1], env)
        if k == 'segun':
            caso = x[2][0]
            env2 = dict(env)
            if caso[0][0] == 'nombre':
                env2[caso[0][1]] = self.tipo(x[1], env)
            return self.tipo(caso[1], env2)
        raise NoSoportado(f'«{k}» todavía no se traduce')

    # ------------------------------------------------------------------ expresiones
    def e(self, x, env, out, locs):
        k = x[0]
        if k == 'num':
            out.append(f'(f64.const {_f64(float(x[1]))})')
        elif k == 'bool':
            out.append(f'(i32.const {1 if x[1] else 0})')
        elif k == 'var':
            if x[1] in env:
                out.append(f'(local.get ${env[x[1]][1]})')
            else:
                out.append(f'(global.get $c_{x[1]})')
        elif k == 'como':
            self.e(x[1], env, out, locs)
        elif k == 'neg':
            out.append('(f64.neg'); self.e(x[1], env, out, locs); out.append(')')
        elif k == 'no':
            out.append('(i32.eqz'); self.e(x[1], env, out, locs); out.append(')')
        elif k == 'bin':
            op = x[1]
            te = {v: t for v, (t, _) in env.items()}
            if op in ('y', 'o'):
                # en corto, como en el intérprete: «a y b» no evalúa b si a es falso
                out.append('(if (result i32)'); self.e(x[2], env, out, locs)
                if op == 'y':
                    out.append('(then'); self.e(x[3], env, out, locs); out.append(') (else (i32.const 0)))')
                else:
                    out.append('(then (i32.const 1)) (else'); self.e(x[3], env, out, locs); out.append('))')
                return
            ta = self.tipo(x[2], te)
            ins = {'+': 'add', '-': 'sub', '*': 'mul', '/': 'div', '==': 'eq', '!=': 'ne',
                   '<': 'lt', '<=': 'le', '>': 'gt', '>=': 'ge'}[op]
            if ta == I32 and op not in ('==', '!='):
                raise NoSoportado(f'«{op}» entre sí o no')
            out.append(f'({ta}.{ins}'); self.e(x[2], env, out, locs); self.e(x[3], env, out, locs); out.append(')')
        elif k == 'llamada':
            n, args = x[1], x[2]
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
            else:
                out.append(f'(call $f_{n}')
                for a in args:
                    self.e(a, env, out, locs)
                out.append(')')
        elif k == 'si':
            te = {v: t for v, (t, _) in env.items()}
            t = self.tipo(x, te)
            out.append(f'(if (result {t})'); self.e(x[1], env, out, locs)
            out.append('(then'); self.e(x[2], env, out, locs); out.append(')')
            out.append('(else'); self.e(x[3], env, out, locs); out.append('))')
        elif k == 'bloque':
            env = dict(env)
            for s in x[1][:-1]:
                if s[0] != 'asigna':
                    raise NoSoportado('un renglón que no nombra nada')
                te = {v: t for v, (t, _) in env.items()}
                t = self.tipo(s[2], te)
                nombre = f'v{len(locs)}_{s[1]}'
                self.e(s[2], env, out, locs)
                locs.append((nombre, t))
                out.append(f'(local.set ${nombre})')
                env[s[1]] = (t, nombre)
            self.e(x[1][-1], env, out, locs)
        elif k == 'segun':
            self.segun(x, env, out, locs)
        else:
            raise NoSoportado(f'«{k}» todavía no se traduce')

    def segun(self, x, env, out, locs):
        # «segun» sobre un número: cada caso es un número escrito; el último, un nombre que toma cualquier otro
        te = {v: t for v, (t, _) in env.items()}
        if self.tipo(x[1], te) != F64:
            raise NoSoportado('un «segun» que no es sobre un número')
        v = f'v{len(locs)}_segun'
        self.e(x[1], env, out, locs)
        locs.append((v, F64))
        out.append(f'(local.set ${v})')
        t = self.tipo(x, te)
        cierres = 0
        for caso in x[2]:
            pat, cuerpo = caso[0], caso[1]
            if pat[0] == 'num' or (pat[0] == 'neg' and pat[1][0] == 'num'):
                valor = float(pat[1]) if pat[0] == 'num' else -float(pat[1][1])
                out.append(f'(if (result {t}) (f64.eq (local.get ${v}) (f64.const {_f64(valor)}))')
                out.append('(then'); self.e(cuerpo, env, out, locs); out.append(') (else')
                cierres += 1
            elif pat[0] == 'nombre':
                env2 = dict(env)
                if pat[1] != '_':
                    env2[pat[1]] = (F64, v)
                self.e(cuerpo, env2, out, locs)
                break
            else:
                raise NoSoportado('un caso que no es un número escrito')
        else:
            out.append('(unreachable)')
        out.append('))' * cierres)

    # ------------------------------------------------------------------ funciones y módulo
    def funcion(self, n):
        f = self.fns[n]
        if n not in self.sig:
            raise NoSoportado('sus parámetros o su resultado no son números ni sí o no')
        params, ret = self.sig[n]
        if ret is None:
            raise NoSoportado('no tiene resultado')
        env = {p: (t, f'p_{p}') for (p, _), t in zip(f[2], params)}
        cuerpo, locs = [], []
        req, aseg = f[5], f[6]
        if req is not None:
            cuerpo.append('(if (i32.eqz'); self.e(req, env, cuerpo, locs); cuerpo.append(') (then (unreachable)))')
        self.e(f[7], env, cuerpo, locs)
        if aseg is not None:
            locs.append(('resultado', ret))
            cuerpo.append('(local.set $resultado)')
            env2 = dict(env); env2['resultado'] = (ret, 'resultado')
            cuerpo.append('(if (i32.eqz'); self.e(aseg, env2, cuerpo, locs); cuerpo.append(') (then (unreachable)))')
            cuerpo.append('(local.get $resultado)')
        ps = ' '.join(f'(param $p_{p} {t})' for (p, _), t in zip(f[2], params))
        ls = ' '.join(f'(local ${a} {t})' for a, t in locs)
        return f'  (func $f_{n} (export "{n}") {ps} (result {ret}) {ls}\n    ' + ' '.join(cuerpo) + ')'

    def modulo(self):
        partes, fuera = [], {}
        # una función que no se traduce deja fuera, en cadena, a las que la llaman
        hechas = {}
        for n in self.fns:
            try:
                hechas[n] = self.funcion(n)
            except NoSoportado as e:
                fuera[n] = str(e)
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
        globales = []
        for c, (t, v) in self.consts.items():
            valor = f'(f64.const {_f64(v)})' if t == F64 else f'(i32.const {1 if v else 0})'
            globales.append(f'  (global $c_{c} {t} {valor})')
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
        wat = '(module\n' + '\n'.join(globales + ayudas + list(hechas.values())) + '\n)\n'
        return wat, sorted(hechas), fuera


def traducir(decl, interprete):
    """Da (wat, funciones traducidas, {función: por qué quedó fuera}). `interprete` evalúa las constantes."""
    consts = {}
    for d in decl:
        if d[0] == 'const' and d[2] in (('Flotante',), ('Bool',)):
            v = interprete.consts.get(d[1])
            if isinstance(v, bool):
                consts[d[1]] = (I32, v)
            elif isinstance(v, (int, float)):
                consts[d[1]] = (F64, float(v))
    return WASM(decl, consts).modulo()
