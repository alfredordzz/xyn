"""Xyn 10: un lenguaje chico para problemas de planeación. python3 motor.py programa.xyn entrada.json

Si el archivo trae una lista de entradas, corre todas y da un resultado por renglón.

Las expresiones son las que ya conoce quien sabe Python; lo propio son las palabras de `guia.md`. Un programa es una
lista de definiciones que termina en `da`. Aquí se traduce a un árbol de Python y se corre.
"""
from __future__ import annotations

import ast
import contextlib
import json
import math
import os
import re
import sys
from fractions import Fraction
from typing import Any


class Error(Exception):
    pass


class Registro(dict):  # type: ignore[type-arg]
    def __getattr__(self, k: str) -> Any:
        if k in self:
            return self[k]
        raise Error(f"no hay «{k}»; hay {', '.join(map(str, self))}")


# ---------------------------------------------------------------- números exactos

def entra(x: Any) -> Any:
    if isinstance(x, dict):
        return Registro({k: entra(v) for k, v in x.items()})
    if isinstance(x, list):
        return [entra(v) for v in x]
    return Fraction(repr(x)) if isinstance(x, float) and math.isfinite(x) else x


def sale(x: Any) -> Any:
    if isinstance(x, Lineal):
        x = x.valor()
    if isinstance(x, dict):
        return {k: sale(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [sale(v) for v in x]
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else float(x)
    return x


def entre(a: Any, b: Any) -> Any:
    if isinstance(a, Lineal):
        return a * entre(1, b)
    return Fraction(a) / Fraction(b) if isinstance(a, (int, Fraction)) and isinstance(b, (int, Fraction)) else a / b


def redondea(x: Any, a: Any = 1) -> Any:
    """Al múltiplo de `a` más cercano; la mitad sube."""
    return math.floor(entre(x, a) + Fraction(1, 2)) * a


def arriba(x: Any, a: Any = 1) -> Any:
    return math.ceil(entre(x, a)) * a


def abajo(x: Any, a: Any = 1) -> Any:
    return math.floor(entre(x, a)) * a


def sin(x: Any, y: Any) -> Any:
    """`x`, o `y` si `x` falta."""
    return y if x is None else x


def promedio(xs: Any) -> Any:
    ys = [x for x in xs if x is not None]
    return entre(sum(ys), len(ys)) if ys else None


# ---------------------------------------------------------------- optimiza

class Lineal:
    """Una suma de decisiones por números."""

    def __init__(self, t: dict[Any, Any], c: Any, m: Modelo) -> None:
        self.t, self.c, self.m = t, c, m

    def _con(self, o: Any, s: int) -> Lineal:
        if not isinstance(o, Lineal):
            return Lineal(self.t, self.c + s * o, self.m)
        t = dict(self.t)
        for k, v in o.t.items():
            t[k] = t.get(k, 0) + s * v
        return Lineal(t, self.c + s * o.c, self.m)

    def __add__(self, o: Any) -> Lineal: return self._con(o, 1)
    __radd__ = __add__
    def __sub__(self, o: Any) -> Lineal: return self._con(o, -1)
    def __rsub__(self, o: Any) -> Lineal: return (self * -1)._con(o, 1)
    def __neg__(self) -> Lineal: return self * -1

    def __mul__(self, k: Any) -> Lineal:
        if isinstance(k, Lineal):
            raise Error("una decisión por otra no es lineal")
        return Lineal({v: c * k for v, c in self.t.items()}, self.c * k, self.m)
    __rmul__ = __mul__

    def __le__(self, o: Any) -> Any: return ("<=", self - o)
    def __ge__(self, o: Any) -> Any: return (">=", self - o)
    def __eq__(self, o: Any) -> Any: return ("==", self - o)
    __hash__ = None  # type: ignore[assignment]

    def valor(self) -> Any:
        if self.m.x is None:
            return None
        return sum((c * self.m.x[v] for v, c in self.t.items()), self.c)


@contextlib.contextmanager
def _callado() -> Any:
    """HiGHS a veces escribe avisos en la salida, y ahí va el resultado."""
    sys.stdout.flush()
    copia, nada = os.dup(1), os.open(os.devnull, os.O_WRONLY)
    os.dup2(nada, 1)
    try:
        yield
    finally:
        os.dup2(copia, 1)
        os.close(copia)
        os.close(nada)


class Modelo:
    def __init__(self) -> None:
        self.cotas: list[tuple[Any, Any, bool]] = []
        self.reglas: list[tuple[str, Lineal]] = []
        self.x: list[Any] | None = None
        self.imposible = False

    def decide(self, quien: dict[Any, tuple[Any, Any]], entera: bool) -> Registro:
        r = Registro()
        for k, (a, b) in quien.items():
            r[k] = Lineal({len(self.cotas): 1}, 0, self)
            self.cotas.append((a, b, entera))
        return r

    def sujeto(self, reglas: Any) -> None:
        for r in reglas:
            if isinstance(r, tuple):
                self.reglas.append(r)
            elif not r:
                self.imposible = True

    def mejor(self, signo: int, meta: Any) -> Any:
        import numpy as np
        from scipy.optimize import Bounds, LinearConstraint, milp
        from scipy.sparse import coo_matrix
        if self.imposible:
            self.x = None
            return None
        if not isinstance(meta, Lineal):
            meta = Lineal({}, meta, self)
        n = len(self.cotas)
        if n == 0:
            self.x = []
            return meta.valor()
        c = np.zeros(n)
        for v, k in meta.t.items():
            c[v] = -signo * float(k)
        f, col, dat, lo, hi = [], [], [], [], []
        for i, (que, l) in enumerate(self.reglas):
            for v, k in l.t.items():
                f.append(i); col.append(v); dat.append(float(k))
            lo.append(-math.inf if que == "<=" else -float(l.c)); hi.append(math.inf if que == ">=" else -float(l.c))
        with _callado():
            r = milp(c, integrality=np.array([int(e) for _, _, e in self.cotas]), bounds=Bounds([float(a) for a, _, _ in self.cotas], [float(b) for _, b, _ in self.cotas]),
                     constraints=LinearConstraint(coo_matrix((dat, (f, col)), shape=(len(lo), n)), lo, hi) if lo else None, options={"mip_rel_gap": 0})
        if r.x is None:
            # «no hay plan» solo se dice si de verdad se comprobó que no lo hay
            if r.status != 2:
                sin_tope = any(math.isinf(z) for a, b, _ in self.cotas for z in (a, b))
                raise Error("la meta no tiene tope: ponle límite a cada decisión" if sin_tope else f"no se pudo resolver: {r.message}")
            self.x = None
            return None
        self.x = [round(v) if e else v for v, (_, _, e) in zip(r.x.tolist(), self.cotas)]
        # una respuesta con decimales casi siempre es una fracción sencilla: si cumple todo exacto, es esa
        justa = [v if e else Fraction(v).limit_denominator(100_000) for v, (_, _, e) in zip(self.x, self.cotas)]
        casi, self.x = self.x, justa
        if not (all(a <= v <= b for v, (a, b, _) in zip(justa, self.cotas)) and all((l.valor() <= 0 if que == "<=" else l.valor() >= 0 if que == ">=" else l.valor() == 0) for que, l in self.reglas)):
            self.x = casi
        # el motor trabaja con decimales: lo que se da se comprueba aparte, con las cuentas exactas
        enteras = all(e for *_, e in self.cotas)
        for que, l in self.reglas:
            d = l.valor()
            if (d if que == "<=" else -d if que == ">=" else abs(d)) > (0 if enteras else 1e-6 * max(1, abs(l.c))):
                raise Error("el plan encontrado no cumple un «sujeto» al redondearlo: usa números menos grandes")
        v = meta.valor()
        # lo que sigue no puede empeorar lo ya logrado
        self.reglas.append((">=" if signo > 0 else "<=", meta - v + (0 if enteras else signo * 1e-7)))
        return v


# ---------------------------------------------------------------- traducción

_PARTE = r"((?:[^()\[\]{}'\"]|\"[^\"]*\"|'[^']*')*)"


def _renglones(fuente: str) -> list[tuple[int, int, str]]:
    out: list[tuple[int, int, str]] = []
    abre, junta, desde = 0, "", 0
    for n, l in enumerate(fuente.split("\n"), 1):
        l = re.sub(r"#(?=(?:[^\"']|\"[^\"]*\"|'[^']*')*$).*", "", l).rstrip()
        if not l.strip():
            continue
        junta, desde = (junta + " " + l.strip(), desde) if abre else (l, n)
        abre += sum(l.count(c) for c in "([{") - sum(l.count(c) for c in ")]}")
        if abre <= 0:
            out.append((desde, len(junta) - len(junta.lstrip()), junta.strip()))
            abre = 0
    return out


def _nivel(t: str, palabra: str) -> int:
    """Dónde está la palabra fuera de paréntesis y de textos, o -1."""
    p, q = 0, ""
    for i, c in enumerate(t):
        if q:
            q = "" if c == q else q
        elif c in "\"'":
            q = c
        elif c in "([{":
            p += 1
        elif c in ")]}":
            p -= 1
        elif p == 0 and t.startswith(palabra, i):
            return i
    return -1


def traduce(fuente: str) -> ast.Module:
    rs = _renglones(fuente)
    py: list[str] = []
    origen: list[int] = []
    pila: list[tuple[int, str, list[str]]] = []      # bloques recorre abiertos
    salidas: dict[int, list[str]] = {}
    duenos = [0]

    def pon(n: int, s: int, t: str) -> None:
        py.append(" " * s + t)
        origen.append(n)

    # qué da cada función, para llenar con null lo que no se sabe
    actual, sangria_fn = 0, -1
    for k, (n, s, t) in enumerate(rs):
        if t.startswith("fn "):
            actual, sangria_fn = k + 1, s
        elif s <= sangria_fn:
            actual, sangria_fn = 0, -1
        if t.startswith("da "):
            salidas[actual] = [a.arg if isinstance(a, ast.keyword) else ast.unparse(a) for a in _lista(t[3:], n)]
    actual, sangria_fn, cuerpo = 0, -1, 4

    def cierra(hasta: int, n: int) -> None:
        while pila and hasta <= pila[-1][0]:
            s, h, nombres = pila.pop()
            for x in nombres:
                pon(n, s + cuerpo, f"{x} = {h}[{x!r}]")

    pon(0, 0, "def _programa():")
    for k, (n, s, t) in enumerate(rs):
        cierra(s, n)
        if t.startswith("fn "):
            actual, sangria_fn = k + 1, s
            pon(n, s + cuerpo, "def " + t[3:])
            pon(n, (rs[k + 1][1] if k + 1 < len(rs) else s + 4) + cuerpo, "_m = Modelo()")
            continue
        if s <= sangria_fn:
            actual, sangria_fn = 0, -1
        S = s + cuerpo
        if m := re.match(r"recorre\s+(.+?)\s+in\s+", t):
            resto = t[m.end():]
            if not resto.endswith(":"):
                raise Error(f"renglón {n}: a «recorre» le falta «:» al final")
            resto = resto[:-1]
            c = _nivel(resto, " con ")
            xs, con = (resto, "") if c < 0 else (resto[:c], resto[c + 5:])
            nombres = []
            for _, s2, t2 in rs[k + 1:]:
                if s2 <= s:
                    break
                if s2 == rs[k + 1][1] and (m2 := re.match(r"(\w+(?:\s*,\s*\w+)*)\s*=(?!=)", t2)):
                    nombres += [x.strip() for x in m2[1].split(",")]
            h = f"_h{n}"
            pon(n, S, f"{h} = Registro({{x: [] for x in {nombres!r}}})")
            for a in _lista(con, n) if con else []:
                if not isinstance(a, ast.keyword) or a.arg is None:
                    raise Error(f"renglón {n}: después de «con» va nombre=valor")
                pon(n, S, f"{a.arg} = {ast.unparse(a.value)}")
            pon(n, S, f"for i, ({m[1]}) in enumerate({xs}):")
            dentro = rs[k + 1][1] + cuerpo
            pon(n, dentro, f"antes = {h}")
            pila.append((s, h, nombres))
            # al final de cada vuelta se guarda lo que se definió en ella
            fin = next((q for q in range(k + 1, len(rs)) if rs[q][1] <= s), len(rs))
            _guarda.setdefault(id(rs), {})[fin - 1] = [(dentro, h, nombres), *_guarda.get(id(rs), {}).get(fin - 1, [])]
        elif t.startswith("alto si "):
            c = _nivel(t, ":")
            pone = _lista(t[c + 1:], n) if c > 0 else []
            hay = {a.arg if isinstance(a, ast.keyword) else ast.unparse(a) for a in pone}
            pares = [_par(a) for a in pone]
            pares = [f"{x!r}: None" for x in salidas.get(actual, []) if x not in hay] + pares
            pon(n, S, f"if {t[8:c] if c > 0 else t[8:]}: return Registro({{{', '.join(pares)}}})")
        elif t.startswith("da "):
            pares = [_par(a) for a in _lista(t[3:], n)]
            pon(n, S, f"return Registro({{{', '.join(pares)}}})")
        elif m := re.match(r"decide\s+(\w+)(\[[^\]]*\])?\s+de\s+", t):
            resto = t[m.end():]
            f = _nivel(resto, " for ")
            cotas, para = (resto, "") if f < 0 else (resto[:f], resto[f:])
            if para.endswith(" continua"):
                raise Error(f"renglón {n}: «continua» va antes del for: decide x[i] de 0 a 10 continua for i in ...")
            entera = not cotas.endswith(" continua")
            cotas = cotas.removesuffix(" continua")
            a = _nivel(cotas, " a ")
            if a < 0:
                raise Error(f"renglón {n}: «decide» se escribe: decide x[i] de 0 a 10 for i in ...")
            llave = m[2][1:-1] if m[2] else "0"
            pon(n, S, f"{m[1]} = _m.decide({{({llave}): (({cotas[:a]}), ({cotas[a + 3:]})) {para or 'for _ in [0]'}}}, {entera})" + ("" if m[2] else "[0]"))
        elif t.startswith("sujeto "):
            f = _nivel(t, " for ")
            pon(n, S, f"_m.sujeto(({t[7:f] if f > 0 else t[7:]}) {t[f:] if f > 0 else 'for _ in [0]'})")
        elif m := re.match(r"(\w+)\s*=\s*(maximiza|minimiza)\s+(.+)$", t):
            pon(n, S, f"{m[1]} = _m.mejor({1 if m[2] == 'maximiza' else -1}, {m[3]})")
        elif re.match(r"\w+(\s*,\s*\w+)*\s*=(?!=)", t):
            pon(n, S, t)
        else:
            raise Error(f"renglón {n}: no entiendo «{t}»")
        for dentro, h, nombres in _guarda.get(id(rs), {}).get(k, []):
            for x in nombres:
                pon(n, dentro, f"{h}[{x!r}].append({x})")
    cierra(-1, rs[-1][0] if rs else 0)
    _guarda.pop(id(rs), None)
    if 0 not in salidas:
        raise Error("el programa no termina en «da»")
    try:
        arbol = ast.parse("\n".join(py))
    except SyntaxError as x:
        raise Error(f"renglón {origen[(x.lineno or 1) - 1]}: {x.msg}") from None
    for nodo in ast.walk(arbol):
        if hasattr(nodo, "lineno"):
            nodo.lineno = nodo.end_lineno = max(1, origen[min(nodo.lineno, len(origen)) - 1])
    return ast.fix_missing_locations(_Exacto().visit(arbol))


_guarda: dict[int, dict[int, list[tuple[int, str, list[str]]]]] = {}


def _lista(t: str, n: int) -> list[Any]:
    """«a, b=2, **c», en cualquier orden."""
    out: list[Any] = []
    while t.strip():
        c = _nivel(t, ",")
        uno, t = (t, "") if c < 0 else (t[:c], t[c + 1:])
        try:
            q = ast.parse(f"f({uno.strip()})", mode="eval").body
        except SyntaxError:
            raise Error(f"renglón {n}: no entiendo «{uno.strip()}»") from None
        assert isinstance(q, ast.Call)
        out += [*q.args, *q.keywords]
    return out


def _par(a: Any) -> str:
    if isinstance(a, ast.keyword):
        return f"**{ast.unparse(a.value)}" if a.arg is None else f"{a.arg!r}: {ast.unparse(a.value)}"
    return f"{ast.unparse(a)!r}: {ast.unparse(a)}"


class _Exacto(ast.NodeTransformer):
    def visit_Constant(self, n: ast.Constant) -> ast.AST:
        return ast.copy_location(ast.Call(ast.Name("Fraction", ast.Load()), [ast.Constant(repr(n.value))], []), n) if isinstance(n.value, float) else n

    def visit_Dict(self, n: ast.Dict) -> ast.AST:
        self.generic_visit(n)
        return ast.copy_location(ast.Call(ast.Name("Registro", ast.Load()), [n], []), n)

    def visit_DictComp(self, n: ast.DictComp) -> ast.AST:
        self.generic_visit(n)
        return ast.copy_location(ast.Call(ast.Name("Registro", ast.Load()), [n], []), n)

    def visit_BinOp(self, n: ast.BinOp) -> ast.AST:
        self.generic_visit(n)
        return ast.copy_location(ast.Call(ast.Name("_entre", ast.Load()), [n.left, n.right], []), n) if isinstance(n.op, ast.Div) else n


BASE = {"sum": sum, "max": max, "min": min, "len": len, "range": range, "zip": zip, "sorted": sorted, "enumerate": enumerate, "abs": abs, "any": any, "all": all,
        "list": list, "reversed": lambda x: list(reversed(x)), "int": int, "set": set, "str": str, "sqrt": math.sqrt, "exp": math.exp, "log": math.log, "inf": math.inf,
        "redondea": redondea, "arriba": arriba, "abajo": abajo, "sin": sin, "promedio": promedio, "valor": lambda x: x.valor() if isinstance(x, Lineal) else x,
        "Registro": Registro, "Modelo": Modelo, "Fraction": Fraction, "_entre": entre}


def corre(fuente: str, entrada: dict[str, Any]) -> Any:
    ambiente = {"__builtins__": {}, **BASE, **entra(entrada), "_m": Modelo()}
    codigo = compile(traduce(fuente), "<xyn>", "exec")
    try:
        exec(codigo, ambiente)
        return sale(ambiente["_programa"]())
    except Error:
        raise
    except Exception as x:
        tb, n = x.__traceback__, 0
        while tb:
            n = tb.tb_lineno if tb.tb_frame.f_code.co_filename == "<xyn>" else n
            tb = tb.tb_next
        raise Error(f"renglón {n}: {type(x).__name__}: {x}") from x


if __name__ == "__main__":
    programa, entradas = open(sys.argv[1], encoding="utf-8").read(), json.load(open(sys.argv[2], encoding="utf-8"))
    for una in entradas if isinstance(entradas, list) else [entradas]:
        try:
            print(json.dumps(corre(programa, una), ensure_ascii=False))
        except Error as x:
            print(f"ERROR {x}")
