"""Propiedades: casos al azar, recorridos y encogimiento."""
import re, math, random, sys
from math import floor as _piso
from decimal import Decimal, getcontext

# lo que esta etapa recibe de las otras (fase 6: cada etapa dice qué usa de las demás)
from .unidades import enteras_de
from .entrada import MOTIVOS, carga_valida, entradas_de
from .interprete import Ctor, Interprete, Res, fmt
from .lexico import ContratoRoto, FALTA, XynError
from .tipos import nombre_tipo

# su interfaz: lo que entrega a otras etapas y al paquete (ver INTERFACES.md)
__all__ = ['Generador', 'buscar', 'encoger', 'encoger_recorrido_roto', 'fmt_tipado', 'pasa', 'probar_propiedades', 'motivo_de']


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
        # un campo que puede faltar sale a veces como Falta: así las propiedades prueban también ese caso
        self.faltas = {(d[1], c) for d in decl if d[0] == 'falta_campos' for c in d[2]}
        self.lits = literales_de(decl)
        # lo que se mide en una unidad «entera» sale siempre sin decimales: un caso con media pieza no puede pasar
        self.enteras = set().union(*enteras_de(decl)[2:])
        self.textos = textos_de(decl)
        # Los textos del estado inicial de la herramienta (folios, claves, nombres) son los valores del dominio:
        # salen más seguido que los demás textos del programa.
        self.dominio = ()
        self.anf = next((dict(d[1]) for d in decl if d[0] == 'anfitrion'), None)
        self.decl = decl
        # los casos del evento que entrega una entrada: solo se prueban cargas que el lector podría dar
        self.cargas = {e['caso']: e for e in entradas_de(decl).values()}
        self.hoy = None                    # el día en que empieza el reloj: las cargas al azar no traen conteos de después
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
                m0 = Interprete(decl, []).llamar(inicio[0] if isinstance(inicio, tuple) else inicio, [])
                self.hoy = next((m0[e['hoy']] for e in self.cargas.values() if e['hoy']), None)
                juntar(m0)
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
                # una carga no es un clic: llega de un archivo, en cualquier momento
                e = self.carga(r.choice(sorted(self.cargas))) if self.cargas and r.random() < 0.08 else r.choice(zonas)
                self.ultimo = clics + [e]
                sig = it.llamar(a['actualizar'], [m, e])
                if sig not in vistos:
                    break
            clics.append(e)
            m = sig
            vistos.append(m)
        return clics

    def carga(self, caso):
        """Lo que podría entregar una entrada: filas que cumplen su declaración, y algunos rechazos."""
        r, e = self.rng, self.cargas[caso]
        tipos = dict(self.registros[e['registro']])
        filas = []
        for _ in range(min(int(r.expovariate(1 / 6)), 30)):
            fila = {}
            for c in e['columnas']:
                cn = c['campo']
                if c['falta'] and r.random() < 0.25:
                    fila[cn] = FALTA
                elif c['vacia'] and r.random() < 0.2:
                    fila[cn] = ''
                elif c['fecha']:
                    h = self.hoy if self.hoy is not None else 0.0
                    x = h - r.randint(0, 14) if r.random() < 0.8 else h - r.randint(0, 400)
                    x = x if c['fecha']['pasada'] else x + r.randint(0, 14)
                    fila[cn] = x if c['minimo'] is None else float(min(max(x, c['minimo']), c['maximo']))
                elif c['numero']:
                    if c['minimo'] is None:
                        x = self.valor(('Flotante',))
                    else:
                        a, b = c['minimo'], c['maximo']
                        x = r.choice((a, b, min(b, a + r.randint(0, 10)), min(b, a + r.randint(0, 10)), a + (b - a) * r.random()))
                    fila[cn] = x * c['factor'] if not c['entera'] else float(round(x * c['factor']))
                elif c['valores'] is not None:
                    fila[cn] = r.choice(c['valores'])
                else:
                    fila[cn] = ' '.join(self.valor(tipos[cn]).split()) or 'x'
            if carga_valida(e, filas + [fila], self.hoy):
                filas.append({cn: fila[cn] for cn in e['campos']})
        nr, nc, nv, nm = e['rechazo']
        rechazos = [{nr: float(r.randint(2, 60)), nc: r.choice(e['columnas'])['columnas'][0], nv: self.valor(('Texto',)), nm: MOTIVOS['no_numero']}
                    for _ in range(r.randint(12, 60) if r.random() < 0.15 else min(int(r.expovariate(1 / 2)), 20))]
        return Ctor(caso, [filas, rechazos])

    def evento(self):
        return self.anf['evento'] if self.anf else ('?',)

    def limites(self, t):
        if self.it is None:
            self.it = Interprete(self.decl, [])
        a, b = float(self.it.ev(t[2], {})), float(self.it.ev(t[3], {}))
        return (a, b) if a <= b else (b, a)

    def entero(self, lugar, v):
        return type(v)(int(v)) if lugar in self.enteras and isinstance(v, (float, Decimal)) else v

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
            return {cn: (FALTA if (n, cn) in self.faltas and r.random() < 0.25 else self.entero((n, cn), self.valor(ct, prof - 1))) for cn, ct in self.registros[n]}
        if n in self.tipos:
            ctors, args = self.tipos[n]
            opciones = list(zip(ctors, args))
            if prof <= 0 and any(not a for _, a in opciones):
                opciones = [o for o in opciones if not o[1]]
            c, a = r.choice(opciones)
            if c in self.cargas:
                return self.carga(c)
            return Ctor(c, [self.entero((c, i), self.valor(x, prof - 1)) for i, x in enumerate(a)])
        raise XynError(f'no sé generar valores de tipo {nombre_tipo(t)}')

    def mas_simples(self, v, t):
        """Valores parecidos a v pero más simples, del más simple al menos simple."""
        if t[0] == 'Rango':
            a, b = self.limites(t)
            conv = (lambda x: float(x)) if isinstance(v, float) else (lambda x: Decimal(repr(x)))
            # hacia el cero si cabe en el rango; si no, hacia el límite de abajo
            p = 0.0 if a <= 0 <= b else a
            cands = [p] + [float(k) for k in range(int(p), int(p) + 4) if a <= k <= b] + ([float(int(v))] if a <= int(v) <= b else [])
            return [conv(c) for c in dict.fromkeys(cands) if abs(c - p) < abs(float(v) - p)]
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
                if v[cn] is FALTA:
                    continue
                out += [{**v, cn: y} for y in self.mas_simples(v[cn], ct)]
            return out
        if n in self.tipos and isinstance(v, Ctor):
            ctors, args = self.tipos[n]
            out = [Ctor(c) for c, a in zip(ctors, args) if not a and c != v.nombre and ctors.index(c) < ctors.index(v.nombre)]
            a = dict(zip(ctors, args))[v.nombre]
            for i, x in enumerate(v.args):
                out += [Ctor(v.nombre, v.args[:i] + (y,) + v.args[i + 1:]) for y in self.mas_simples(x, a[i])]
            if v.nombre in self.cargas:
                out = [x for x in out if x.nombre != v.nombre or carga_valida(self.cargas[v.nombre], x.args[0], self.hoy)]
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
                motivo = motivo_de(it, e, falla)
                falla = {v: fmt_tipado(falla[v], t, gen) if t[0] not in ('Decimal', 'Flotante', 'N', 'Rango') else falla[v] for v, t in vars_}
                if motivo:
                    falla['motivo'] = motivo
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


def motivo_de(it, e, env):
    """Si la propiedad falla porque se rompe un contrato, cuál; si solo es falsa, None."""
    try:
        it.ev(e, dict(env))
    except ContratoRoto as x:
        return str(x)
    except RecursionError:
        return 'una función se llama a sí misma sin terminar'
    return None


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
