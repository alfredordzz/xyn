"""Traductor de Xyn a JavaScript. La compilación a WebAssembly está en xyn_wasm.py; las dos dan lo mismo.

Los números de Xyn se vuelven números de JavaScript (doble precisión), los casos de un
tipo suma se vuelven textos, los registros se vuelven objetos y los contratos se
comprueban al ejecutar cada llamada.
"""
import json, os
from xyn import caso_suelto
import xyn

BUILT = {
    'texto': lambda a: f'String({a[0]})',
    'raiz': lambda a: f'Math.sqrt({a[0]})',
    'abs': lambda a: f'Math.abs({a[0]})',
    'min': lambda a: f'Math.min({a[0]}, {a[1]})',
    'max': lambda a: f'Math.max({a[0]}, {a[1]})',
    'acotar': lambda a: f'Math.min(Math.max({a[0]}, {a[1]}), {a[2]})',
    'mostrar': lambda a: f'__host.mostrar({a[0]})',
    'largo': lambda a: f'({a[0]}).length',
    'ultimos': lambda a: f'__ultimos({a[0]}, {a[1]})',
    'menor_de': lambda a: f'((l, d) => l.length ? Math.min(...l) : d)({a[0]}, {a[1]})',
    'mayor_de': lambda a: f'((l, d) => l.length ? Math.max(...l) : d)({a[0]}, {a[1]})',
    'primeros': lambda a: f'({a[0]}).slice(0, Math.max(0, Math.trunc({a[1]})))',
    'incluye': lambda a: f'({a[0]}).includes({a[1]})',
    'empieza_con': lambda a: f'({a[0]}).startsWith({a[1]})',
    'termina_con': lambda a: f'({a[0]}).endsWith({a[1]})',
    'misma_clave': lambda a: f'(__clave({a[0]}) === __clave({a[1]}))',
    'casi_igual': lambda a: f'(Math.abs(({a[0]}) - ({a[1]})) <= 1e-9 * Math.max(1, Math.abs({a[0]}), Math.abs({a[1]})))',
    'mayusculas': lambda a: f'({a[0]}).toUpperCase()',
    'palabras': lambda a: f"({a[0]}).split(' ').filter((p) => p !== '')",
    'juntar': lambda a: f'({a[0]}).join({a[1]})',
    'suma': lambda a: f'({a[0]}).reduce((s, v) => s + v, 0)',
    'aplanar': lambda a: f'({a[0]}).flat()',
    'todas': lambda a: f'({a[0]}).every((b) => b)',
    'alguna': lambda a: f'({a[0]}).some((b) => b)',
    'textos_en': lambda a: f"({a[0]}).filter((f) => f.c === 'Letrero' || f.c === 'Etiqueta').map((f) => f.a[2])",
    'zonas_en': lambda a: f"({a[0]}).filter((f) => f.c === 'Zona').map((f) => f.a[4])",
    'techo': lambda a: f'Math.ceil({a[0]})',
    'piso': lambda a: f'Math.floor({a[0]})',
    'redondear': lambda a: f'__redondear({a[0]}, {a[1]})',
    'rango': lambda a: f'Array.from({{length: {a[0]}}}, (_, i) => i)',
}


class JS:
    def __init__(self, decl):
        self.con_propiedades = False
        self.fns_propias = {d[1] for d in decl if d[0] == 'fn'}
        self.ctores = {c for d in decl if d[0] == 'tipo' for c in d[2]}
        self.vig = xyn.vigencias_de(decl)
        self.ctor_args = {c: a for d in decl if d[0] == 'tipo' for c, a in zip(d[2], d[4])}
        self.anfitrion = next((dict(d[1]) for d in decl if d[0] == 'anfitrion'), None)
        self.consts = {d[1] for d in decl if d[0] == 'const'}
        self.fns = {d[1] for d in decl if d[0] == 'fn'}
        self.decl = decl
        self.n = 0

    def tmp(self):
        self.n += 1
        return f'__t{self.n}'

    def nombre(self, x, env):
        if x in env:
            return 'v_' + x
        if x in self.consts:
            return 'C_' + x
        if x in self.ctores:
            return json.dumps(x)
        return 'v_' + x

    def e(self, x, env):
        k = x[0]
        if k == 'num':
            return x[1]
        if k == 'str':
            return json.dumps(x[1], ensure_ascii=False)
        if k == 'bool':
            return 'true' if x[1] else 'false'
        if k == 'var':
            return self.nombre(x[1], env)
        if k == 'ok':
            return f'{{ok: true, v: {self.e(x[1], env)}}}'
        if k == 'error':
            return f'{{ok: false, v: {self.e(x[1], env)}}}'
        if k == 'como':
            return self.e(x[1], env)
        if k == 'neg':
            return f'(-{self.e(x[1], env)})'
        if k == 'no':
            return f'(!{self.e(x[1], env)})'
        if k == 'bin':
            op, a, b = x[1], self.e(x[2], env), self.e(x[3], env)
            if op == '==':
                return f'__igual({a}, {b})'
            if op == '!=':
                return f'(!__igual({a}, {b}))'
            if op == '++':
                return f'__unir({a}, {b})'
            js = {'y': '&&', 'o': '||'}.get(op, op)
            return f'({a} {js} {b})'
        if k == 'prueba':
            return f'__probar({self.e(x[1], env)})'
        if k == 'llamada':
            args = [self.e(a, env) for a in x[2]]
            if x[1] in self.ctor_args and self.ctor_args[x[1]]:
                return f'({{c: {json.dumps(x[1])}, a: [' + ', '.join(args) + ']})'
            if x[1] in BUILT and not (x[1] in ('textos_en', 'zonas_en', 'todas', 'alguna', 'primeros', 'incluye', 'empieza_con', 'termina_con', 'misma_clave', 'menor_de', 'mayor_de', 'mayusculas', 'palabras', 'juntar', 'casi_igual') and x[1] in self.fns_propias):
                return BUILT[x[1]](args)
            return f'f_{x[1]}(' + ', '.join(args) + ')'
        if k == 'lista':
            return '[' + ', '.join(self.e(v, env) for v in x[1]) + ']'
        if k == 'acum':
            r = self.tmp(); env2 = set(env) | {x[1], x[4]}
            return (f'(() => {{ let v_{x[1]} = {self.e(x[2], env)}; const {r} = [v_{x[1]}]; '
                    f'for (const v_{x[4]} of {self.e(x[5], env)}) {{ v_{x[1]} = {self.e(x[3], env2)}; {r}.push(v_{x[1]}); }} return {r}; }})()')
        if k == 'pcomp':
            t = self.tmp(); env2 = set(env); binds = []
            cond = self.patron(x[2], t, env2, binds)
            ata = ' '.join(f'const v_{nm} = {ex};' for nm, ex in binds)
            filtro = self.e(x[4], env2) if x[4] is not None else 'true'
            return (f'({self.e(x[3], env)}).flatMap(({t}) => {{ if (!{cond}) return []; {ata} '
                    f'return ({filtro}) ? [{self.e(x[1], env2)}] : []; }})')
        if k == 'par':
            b = self.tmp(); env2 = set(env) | {x[2], x[4]}
            cond = self.e(x[6], env2) if x[6] is not None else 'true'
            return (f'((({b}) => ({self.e(x[3], env)}).slice(0, {b}.length).flatMap((v_{x[2]}, __i) => '
                    f'{{ const v_{x[4]} = {b}[__i]; return ({cond}) ? [{self.e(x[1], env2)}] : []; }}))({self.e(x[5], env)}))')
        if k == 'comp' and len(x) > 7:
            pos = x[6] if x[6] is not None else '__p'
            env2 = set(env) | {x[2], pos}
            cond = self.e(x[5], env2) if x[5] is not None else 'true'
            claves = '[' + ', '.join(self.e(c, env2) for c in x[7]) + ']'
            par = f'[v_{x[2]}, v_{pos}]'
            return (f'({self.e(x[3], env)}).map((v_{x[2]}, v_{pos}) => {par}).filter(({par}) => {cond})'
                    f'.map(({par}) => [v_{x[2]}, v_{pos}, {claves}]).sort((a, b) => __cmpClaves(a[2], b[2]))'
                    f'.map(([v_{x[2]}, v_{pos}]) => {self.e(x[1], env2)})')
        if k == 'comp' and len(x) > 6:
            env2 = set(env) | {x[2], x[6]}
            cond = self.e(x[5], env2) if x[5] is not None else 'true'
            return f'({self.e(x[3], env)}).flatMap((v_{x[2]}, v_{x[6]}) => ({cond}) ? [{self.e(x[1], env2)}] : [])'
        if k == 'comp':
            env2 = set(env) | {x[2]}
            src = f'({self.e(x[3], env)})'
            if len(x) > 5 and x[5] is not None:
                src += f'.filter((v_{x[2]}) => {self.e(x[5], env2)})'
            return f'{src}.map((v_{x[2]}) => {self.e(x[1], env2)})'
        if k == 'rec':
            return '({' + ', '.join(f'{cn}: {self.e(ce, env)}' for cn, ce in x[2]) + '})'
        if k == 'campo':
            return f'{self.e(x[1], env)}.{x[2]}'
        if k == 'con':
            return '({...' + self.e(x[1], env) + ', ' + ', '.join(f'{cn}: {self.e(ce, env)}' for cn, ce in x[2]) + '})'
        if k == 'si':
            sino = self.e(x[3], set(env)) if x[3] else 'null'
            return f'({self.e(x[1], env)} ? {self.e(x[2], set(env))} : {sino})'
        if k == 'segun':
            return self.segun(x, env)
        if k == 'vigencia_segun':
            return self.e(xyn.desarmar_vigencia(x, self.vig), env)
        if k == 'falta':
            return 'null'          # un dato que falta: en la página, null
        if k == 'es_falta':
            return f'({self.e(x[1], env)} === null)'
        if k == 'es':
            t = self.tmp()
            pat = caso_suelto(x[2], self.ctores)
            return f'(({t}) => {self.patron(pat, t, set(env), [])})({self.e(x[1], env)})'
        if k == 'bloque':
            return self.bloque(x, env)
        raise ValueError(k)

    def bloque(self, x, env):
        stmts = x[1]
        if len(stmts) == 1 and stmts[0][0] != 'asigna':
            return self.e(stmts[0], env)
        env = set(env)
        partes = []
        for i, s in enumerate(stmts):
            if s[0] == 'asigna':
                val = self.e(s[2], env)
                partes.append(f'{"let " if s[1] not in env else ""}v_{s[1]} = {val};')
                env.add(s[1])
            elif i == len(stmts) - 1:
                partes.append(f'return {self.e(s, env)};')
            else:
                partes.append(f'{self.e(s, env)};')
        if stmts[-1][0] == 'asigna':
            partes.append('return null;')
        return '(() => { ' + ' '.join(partes) + ' })()'

    def patron(self, pat, v, env, binds):
        if pat[0] == 'lit':
            return f'({v} === {self.e(pat[1], env)})'
        if pat[0] == 'ctorx':
            return f'({v} === {json.dumps(pat[1])} || ({v} && {v}.c === {json.dumps(pat[1])}))'
        if pat[0] == 'alt':
            return '(' + ' || '.join(self.patron(p, v, env, binds) for p in pat[1]) + ')'
        if pat[0] == 'plista':
            subs, resto = pat[1], pat[2]
            conds = [f'Array.isArray({v})', f'{v}.length {"===" if resto is None else ">="} {len(subs)}']
            for i, sp in enumerate(subs):
                conds.append(self.patron(sp, f'{v}[{i}]', env, binds))
            if resto is not None:
                binds.append((resto, f'{v}.slice({len(subs)})')); env.add(resto)
            return '(' + ' && '.join(conds) + ')'
        if pat[0] == 'ctor':
            conds = [f'{v} && {v}.c === {json.dumps(pat[1])}']
            for i, sp in enumerate(pat[2]):
                conds.append(self.patron(sp, f'{v}.a[{i}]', env, binds))
            return '(' + ' && '.join(conds) + ')'
        if pat[0] == 'nombre':
            if pat[1] in self.ctores:
                return f'{v} === {json.dumps(pat[1])}'
            if pat[1] != '_':             # «_» no ata nada: puede repetirse en un caso unido
                binds.append((pat[1], v)); env.add(pat[1])
            return 'true'
        cond = f'{v}.ok === {"true" if pat[0] == "ok" else "false"}'
        return f'({cond} && {self.patron(pat[1], v + ".v", env, binds)})'

    def segun(self, x, env):
        t = self.tmp()
        partes = [f'const {t} = {self.e(x[1], env)};']
        for pat, cuerpo in x[2]:
            env2, binds = set(env), []
            cond = self.patron(pat, t, env2, binds)
            lets = ' '.join(f'const v_{b} = {v};' for b, v in binds)
            partes.append(f'if ({cond}) {{ {lets} return {self.e(cuerpo, env2)}; }}')
        partes.append('throw new Error("segun sin caso");')
        return '(() => { ' + ' '.join(partes) + ' })()'

    def recuerda(self, params, efectos):
        if not any(d[0] == 'entrada' for d in self.decl) or efectos != ():
            return False
        regs = {d[1] for d in self.decl if d[0] == 'registro'}
        return any(t and (t[0] == 'Lista' or t[0] in regs) for _, t in params)

    def programa(self):
        out = ['"use strict";',
               'const __host = { mostrar: (t) => console.log(t) };',
               'function __igual(a, b) { if (a === b) return true; if (typeof a !== "object" || typeof b !== "object" || !a || !b) return false; const ka = Object.keys(a), kb = Object.keys(b); return ka.length === kb.length && ka.every(k => __igual(a[k], b[k])); }',
               'class __Propaga { constructor(r) { this.r = r; } }',
               'function __probar(r) { if (r.ok) return r.v; throw new __Propaga(r); }',
               'class ContratoRoto extends Error {}',
               'function __unir(a, b) { return Array.isArray(a) ? a.concat(b) : a + b; }',
               'function __ultimos(l, n) { return n > 0 ? l.slice(-n) : []; }',
               'function __cmpClaves(a, b) { for (let i = 0; i < a.length; i++) { if (a[i] < b[i]) return -1; if (a[i] > b[i]) return 1; } return 0; }',
               'function __redondear(x, d) { const f = Math.pow(10, Math.trunc(d)); return Math.round(x * f) / f; }']
        for d in self.decl:
            if d[0] == 'const':
                out.append(f'const C_{d[1]} = {self.e(d[3], set())};')
        for d in self.decl:
            if d[0] != 'fn':
                continue
            _, nombre, params, ret, efectos, req, aseg, cuerpo, n = d
            env = {pn for pn, _ in params}
            ps = ', '.join('v_' + pn for pn, _ in params)
            lineas = [f'function f_{nombre}({ps}) {{']
            if req is not None:
                lineas.append(f'  if (!({self.e(req, env)})) throw new ContratoRoto("contrato roto: «{nombre}» requiere {self.texto(req)}");')
            lineas.append('  let __r;')
            lineas.append(f'  try {{ __r = {self.e(cuerpo, env)}; }} catch (x) {{ if (x instanceof __Propaga) __r = x.r; else throw x; }}')
            if aseg is not None:
                env2 = set(env) | {'resultado'}
                lineas.append('  { const v_resultado = (__r && typeof __r === "object" && "ok" in __r) ? __r.v : __r;')
                lineas.append(f'    if (!(__r && __r.ok === false) && !({self.e(aseg, env2)})) throw new ContratoRoto("contrato roto: «{nombre}» asegura {self.texto(aseg)}"); }}')
            lineas.append('  return __r;')
            lineas.append('}')
            if self.recuerda(params, efectos):
                # con datos de un archivo, una misma lista se recorre muchas veces en un dibujo. Nada cambia después de
                # creado: si llegan los mismos valores (los mismos objetos), el resultado es el de la vez anterior
                a, k = [f'v_{pn}' for pn, _ in params], f'__u_{nombre}'
                lineas[0] = f'function __f_{nombre}({ps}) {{'
                lineas.append(f'let {k} = null;')
                lineas.append(f'function f_{nombre}({ps}) {{ if ({k} && ' + ' && '.join(f'{k}[{i}] === {x}' for i, x in enumerate(a)) +
                              f') return {k}[{len(a)}]; const r = __f_{nombre}({ps}); {k} = [{ps}, r]; return r; }}')
            out.append('\n'.join(lineas))
        if self.con_propiedades:
            # las propiedades también se traducen, para revisarlas sobre el mismo código que corre en la página
            ps = []
            for d in self.decl:
                if d[0] != 'propiedad':
                    continue
                _, texto, vars_, cuerpo, n = d
                env = {v for v, _ in vars_}
                args = ', '.join('v_' + v for v, _ in vars_)
                ps.append(f'{{ texto: {json.dumps(texto, ensure_ascii=False)}, f: ({args}) => {self.e(cuerpo, env)} }}')
            out.append('const __propiedades = [' + ',\n'.join(ps) + '];')
        entradas = xyn.entradas_de(self.decl)
        if entradas:
            # el lector de los datos de fuera va solo en los programas que tienen una entrada
            out.append('const __MOTIVOS = ' + json.dumps(xyn.MOTIVOS, ensure_ascii=False) + ';')
            out.append(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entrada.js')).read().rstrip())
            out.append('const __entradas = ' + json.dumps(entradas, ensure_ascii=False) + ';')
            for n in entradas:
                hoy = 'v_hoy, ' if entradas[n]['hoy'] else ''
                out.append(f'function f_{n}({hoy}v_renglones) {{ const r = __leer(__entradas.{n}, v_renglones{", v_hoy" if hoy else ""}); return {{c: __entradas.{n}.caso, a: [r.filas, r.rechazos]}}; }}')
        exporta = ', '.join(f'{f}: f_{f}' for f in self.fns)
        # el tamaño del lienzo: ANCHO y ALTO, o WIDTH y HEIGHT en un programa en inglés; la página lee los primeros
        tam = [f'{e}: C_{i}' for e, i in (('ANCHO', 'WIDTH'), ('ALTO', 'HEIGHT')) if self.anfitrion and i in self.consts and e not in self.consts]
        consts = ', '.join([f'{c}: C_{c}' for c in self.consts] + tam)
        fr = ''
        if self.anfitrion:
            a = self.anfitrion
            fr = f', anfitrion: {{ inicio: f_{a["inicio"]}, actualizar: f_{a["actualizar"]}, dibujar: f_{a["dibujar"]} }}'
        if entradas:
            fr += ', entradas: { ' + ', '.join(f'{n}: {{ esquema: __entradas.{n}, leer: (l, hoy) => __leer(__entradas.{n}, l, hoy), evento: f_{n} }}' for n in entradas) + ' }'
        extra = ', propiedades: __propiedades' if self.con_propiedades else ''
        out.append(f'const Xyn = {{ {exporta + ", " if exporta else ""}constantes: {{ {consts} }}, __host{fr}{extra} }};')
        if any('__clave' in x for x in out):
            out.insert(1, CLAVE_JS)
        return '\n'.join(out)

    def texto(self, x):
        import xyn
        return xyn.texto_expr(x).replace('"', "'")


# lo mismo que clave_de en compilador/entrada.py, escrito aparte: lo que tienen en común dos claves que se confunden
CLAVE_JS = r'function __clave(t) { const s = t.normalize("NFC").replace(/[ \t\u00a0\u2007\u2009\u202f\ufeff]+/g, " ").replace(/^ +| +$/g, "").toLowerCase().replace(/[\u2010-\u2015\u2212]/g, "-"); const m = /^0*([0-9]+)([.,]00?)?$/.exec(s); return m ? m[1] : s; }'


class TraduccionRechazada(Exception):
    pass


def compilar_js(decl, propiedades=False, forzar_flotante=False):
    # forzar_flotante: solo para la regresión, que compara dos traducciones entre sí y no con el intérprete
    numeros = next((d[1] for d in decl if d[0] == 'numeros'), 'decimal')
    if numeros != 'flotante' and not forzar_flotante:
        raise TraduccionRechazada(
            'este módulo declara números Decimal, y JavaScript solo tiene números de punto flotante; '
            'el traductor se niega a cambiar el significado del programa. Declara «# numeros: flotante» '
            'si el programa admite punto flotante, o compílalo a un destino con decimales exactos.')
    t = JS(decl)
    t.con_propiedades = propiedades
    return t.programa()
