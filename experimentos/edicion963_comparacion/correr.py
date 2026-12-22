"""python3 correr.py casos.json herramienta.py|herramienta.xyn [...]   Corre los mismos casos sobre herramientas en Xyn y en Python.

Cada caso: {"nombre", "regla", "grave": bool, "pasos": [...], "espera": {selector: valor}}.
Selectores: dia · aviso (true si hay) · ignoradas · rechazos (renglones, sin repetir) · tarimas (sus claves) ·
tarimas.<clave> (false: no está) · tarimas.<clave>.<campo> · camiones.<clave>.<campo>."""
import sys, os, json, dataclasses, importlib.util, math, traceback
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.environ.get('XYN_RAIZ', RAIZ))
sys.setrecursionlimit(20000)
CARGAS = {'cargar_tarimas': 'leer_tarimas', 'cargar_pesadas': 'leer_pesadas', 'cargar_tarifas': 'leer_tarifas', 'cargar_pesadas_lb': 'leer_pesadas_lb'}


class Xyn:
    def __init__(self, ruta):
        import compilador as X
        self.X = X
        d = X.compilar(open(ruta, encoding='utf-8').read())[0]
        self.it = X.Interprete(d, [])
        self.pide_hoy = {n: bool(e['hoy']) for n, e in X.entradas_de(d).items()}
        self.pide_hoy.update({x[1]: len(x[2]) == 2 for x in d if x[0] == 'fn'})
    def inicio(self): return self.it.llamar('inicio', [])
    def leer(self, fn, hoy, ls): return self.it.llamar(fn, ([float(hoy)] if self.pide_hoy[fn] else []) + [ls])
    def evento(self, n, args): return self.X.Ctor(n, [float(a) if isinstance(a, (int, float)) else a for a in args])
    def actualizar(self, m, e): return self.it.llamar('actualizar', [m, e])
    def resumen(self, m): return self.it.llamar('resumen', [m])


class Py:
    def __init__(self, ruta):
        nombre = 'h_' + str(abs(hash(ruta)))
        spec = importlib.util.spec_from_file_location(nombre, ruta); self.m = importlib.util.module_from_spec(spec)
        sys.modules[nombre] = self.m; spec.loader.exec_module(self.m)
    def inicio(self): return self.m.inicio()
    def leer(self, fn, hoy, ls):
        import inspect
        f = getattr(self.m, fn)
        return f(hoy, ls) if len(inspect.signature(f).parameters) == 2 else f(ls)
    def evento(self, n, args): return getattr(self.m, n)(*args)
    def actualizar(self, m, e): return self.m.actualizar(m, e)
    def resumen(self, m): return plano(self.m.resumen(m))


def plano(x):
    if dataclasses.is_dataclass(x): return {f.name: plano(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, (list, tuple, set, frozenset)): return [plano(y) for y in x]
    if hasattr(x, 'value') and not isinstance(x, (int, float, str)): return plano(x.value)
    return x


def ver(r, sel):
    p = sel.split('.', 2) if not sel.startswith('tarimas.') else ['tarimas'] + sel[8:].rsplit('.', 1)
    if sel == 'aviso': return r['aviso'] != ''
    if sel == 'rechazos': return sorted({int(x['renglon']) for x in r['rechazos']})
    if sel == 'tarimas': return sorted(x['tarima'] for x in r['tarimas'])
    if sel in ('dia', 'ignoradas'): return sorted(set(r[sel])) if sel == 'ignoradas' else r[sel]
    clave = 'tarima' if p[0] == 'tarimas' else 'camion'
    if len(p) == 3 and not any(x[clave] == p[1] for x in r[p[0]]) or len(p) == 2:
        todo = '.'.join(p[1:]); hay = any(x[clave] == todo for x in r[p[0]])
        return hay if len(p) == 2 or hay else None
    f = next(x for x in r[p[0]] if x[clave] == p[1])
    v = f[p[2]]
    return sorted(set(v)) if p[2] == 'motivos' else v


def igual(a, b):
    if isinstance(a, bool) or isinstance(b, bool): return a is b or (isinstance(a, bool) and isinstance(b, bool) and a == b)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return math.isclose(a, b, abs_tol=0.006)
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(igual(x, y) for x, y in zip(a, b))
    return a == b


def correr(h, caso):
    """[] si cumple; si no, lo que difiere."""
    try:
        m = h.inicio()
        for n, *args in caso['pasos']:
            if n in CARGAS: e = h.leer(CARGAS[n], int(h.resumen(m)['dia']), list(args[0]))
            else: e = h.evento(n, args)
            m = h.actualizar(m, e)
        r = h.resumen(m)
        return [(s, v, ver(r, s)) for s, v in caso['espera'].items() if not igual(ver(r, s), sorted(v) if s.endswith(('motivos', 'ignoradas', 'rechazos')) or s == 'tarimas' else v)]
    except Exception as x:
        return [('se detuvo', None, f'{type(x).__name__}: {str(x)[:160]}')]


if __name__ == '__main__':
    casos = json.load(open(sys.argv[1])); tabla = {}
    for ruta in sys.argv[2:]:
        h = (Xyn if ruta.endswith('.xyn') else Py)(ruta); mal = {}
        for c in casos:
            d = correr(h, c)
            if d: mal[c['nombre']] = d
        tabla[ruta] = mal
        g = sum(c['grave'] for c in casos if c['nombre'] in mal)
        print(f'{ruta}: falla {len(mal)} de {len(casos)}; graves {g} de {sum(c["grave"] for c in casos)}')
    if os.environ.get('DETALLE'): json.dump(tabla, open(os.environ['DETALLE'], 'w'), ensure_ascii=False, indent=1)
