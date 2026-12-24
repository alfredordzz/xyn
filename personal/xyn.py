"""Xyn personal: todo Python, y encima unas pocas palabras propias.

    xyn programa.xyn            corre un programa
    xyn                         abre una consola para probar
    xyn --python programa.xyn   enseña el Python que resulta

Sin instalar, es lo mismo con «python3 xyn.py» en lugar de «xyn».

Cada palabra nueva se reconoce solo donde Python daría error de sintaxis (dos nombres seguidos,
como «muestra total»). La excepción es «muestra (» e «intenta (», con espacio, que son las palabras si el
programa no usa ese nombre para otra cosa. Un programa de Python corre igual que siempre.
"""
from __future__ import annotations

import code
import io
import keyword
import linecache
import math
import os
import sys
import tokenize
import traceback
from typing import Any, Callable

DINERO = {"USD", "MXN", "EUR"}


class ErrorXyn(Exception):
    """Algo que no se puede contestar sin adivinar."""


# ---------------------------------------------------------------- lo que falta

class Falta:
    """Un dato que no se tiene, con el motivo. Las cuentas que lo usan también faltan; preguntarle algo es un error."""

    __pandas_priority__ = 5000
    __array_ufunc__ = None

    def __init__(self, motivo: str = "sin dato") -> None:
        self.motivo = motivo

    def _sigue(self, *_: Any) -> Falta:
        return self

    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = __truediv__ = __rtruediv__ = _sigue
    __floordiv__ = __rfloordiv__ = __mod__ = __rmod__ = __pow__ = __rpow__ = __neg__ = __pos__ = __abs__ = __round__ = _sigue

    def _no(self, *_: Any) -> Any:
        raise ErrorXyn(f"no se puede decidir con un dato que falta ({self.motivo}); revisa antes con falta(x) o usa si_falta(x, valor)")

    __bool__ = __lt__ = __le__ = __gt__ = __ge__ = __float__ = __int__ = _no

    def __eq__(self, otro: object) -> bool:
        if otro is self or otro is None:
            return otro is self
        return self._no()

    __hash__ = object.__hash__

    def __format__(self, _: str) -> str:
        return "N/A"

    def __str__(self) -> str:
        return "N/A"

    def __repr__(self) -> str:
        return f"Falta({self.motivo!r})"


def _dato(x: Any) -> Any:
    """None y NaN se vuelven Falta; lo demás queda igual."""
    if x is None:
        return Falta("vino vacío")
    if isinstance(x, float) and math.isnan(x):
        return Falta("no es un número")
    return x


def falta(x: Any) -> bool:
    return isinstance(_dato(x), Falta)


def si_falta(x: Any, valor: Any) -> Any:
    return valor if falta(x) else x


def _intenta(f: Callable[[], Any]) -> Any:
    try:
        return _dato(f())
    except (NameError, ImportError, SyntaxError, ErrorXyn):
        raise   # son errores del programa, no datos que no llegaron
    except Exception as e:
        return Falta(f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------- cantidades con unidad

class Cantidad:
    """Un número con su unidad. Sumar o comparar unidades distintas es un error; multiplicar y dividir las combina."""

    __pandas_priority__ = 5000
    __array_ufunc__ = None
    __slots__ = ("valor", "u")

    def __init__(self, valor: Any, u: dict[str, int]) -> None:
        self.valor, self.u = valor, u

    @property
    def unidad(self) -> str:
        def lado(signo: int) -> str:
            return "*".join(k + (f"^{abs(n)}" if abs(n) > 1 else "") for k, n in self.u.items() if n * signo > 0)
        return (lado(1) or "1") + (f"/{lado(-1)}" if lado(-1) else "")

    def _igual(self, otro: Any, que: str) -> Any:
        if isinstance(otro, Cantidad):
            if otro.u != self.u:
                raise ErrorXyn(f"no se puede {que} {self.unidad} con {otro.unidad}; convierte una con «x en {self.unidad} a TASA»")
            return otro.valor
        if isinstance(otro, (int, float)) and otro == 0:
            return otro   # sum() empieza en 0, y 0 es 0 en cualquier unidad
        raise ErrorXyn(f"no se puede {que} {self.unidad} con {otro!r}, que no tiene unidad")

    def _por(self, otro: Any, signo: int) -> Any:
        if isinstance(otro, Falta):
            return otro
        v, u = (otro.valor, otro.u) if isinstance(otro, Cantidad) else (otro, {})
        n = {k: self.u.get(k, 0) + signo * u.get(k, 0) for k in {**self.u, **u}}
        n = {k: e for k, e in n.items() if e}
        r = self.valor * v if signo > 0 else self.valor / v
        return Cantidad(r, n) if n else r

    def __add__(self, o: Any) -> Any:
        return o if isinstance(o, Falta) else Cantidad(self.valor + self._igual(o, "sumar"), self.u)

    __radd__ = __add__

    def __sub__(self, o: Any) -> Any:
        return o if isinstance(o, Falta) else Cantidad(self.valor - self._igual(o, "restar"), self.u)

    def __rsub__(self, o: Any) -> Any:
        return -(self - o)

    def __mul__(self, o: Any) -> Any:
        return self._por(o, 1)

    __rmul__ = __mul__

    def __truediv__(self, o: Any) -> Any:
        return self._por(o, -1)

    def __rtruediv__(self, o: Any) -> Any:
        return Cantidad(o / self.valor, {k: -n for k, n in self.u.items()})

    def __neg__(self) -> Cantidad:
        return Cantidad(-self.valor, self.u)

    def __abs__(self) -> Cantidad:
        return Cantidad(abs(self.valor), self.u)

    def __round__(self, n: int = 0) -> Cantidad:
        return Cantidad(round(self.valor, n), self.u)

    def __bool__(self) -> bool:
        return bool(self.valor)

    def __eq__(self, o: object) -> Any:
        return False if o is None else self.valor == self._igual(o, "comparar")

    def __lt__(self, o: Any) -> Any:
        return self.valor < self._igual(o, "comparar")

    def __le__(self, o: Any) -> Any:
        return self.valor <= self._igual(o, "comparar")

    def __gt__(self, o: Any) -> Any:
        return self.valor > self._igual(o, "comparar")

    def __ge__(self, o: Any) -> Any:
        return self.valor >= self._igual(o, "comparar")

    def __hash__(self) -> int:
        return hash((self.valor, frozenset(self.u.items())))

    def __format__(self, f: str) -> str:
        if len(self.u) == 1 and self.unidad in DINERO and isinstance(self.valor, (int, float)):
            return f"{'-' if self.valor < 0 else ''}${format(abs(self.valor), f or ',.2f')} {self.unidad}"
        return f"{format(self.valor, f) if f else _numero(self.valor)} {self.unidad}"

    def __str__(self) -> str:
        return format(self, "")

    __repr__ = __str__


def _en(x: Any, unidad: str, tasa: Any = None) -> Any:
    x = _dato(x)
    if isinstance(x, Falta):
        return x
    if not isinstance(x, Cantidad):
        if tasa is not None:
            raise ErrorXyn(f"«a TASA» convierte algo que ya tiene unidad, y {x!r} no tiene")
        if isinstance(x, (str, bool)):
            raise ErrorXyn(f"{x!r} no es un número y no puede llevar unidad")
        return Cantidad(x, {unidad: 1})
    if x.u == {unidad: 1}:
        return x
    if tasa is None:
        raise ErrorXyn(f"esto ya está en {x.unidad}; para pasarlo a {unidad} hace falta la tasa: «x en {unidad} a TASA»")
    if len(x.u) != 1 or list(x.u.values()) != [1]:
        raise ErrorXyn(f"solo se convierte una unidad simple, y esto está en {x.unidad}")
    tasa = _dato(tasa)
    if isinstance(tasa, Cantidad):
        raise ErrorXyn("la tasa se escribe como número: cuántos de la unidad nueva por uno de la vieja")
    return tasa if isinstance(tasa, Falta) else Cantidad(x.valor * tasa, {unidad: 1})


# ---------------------------------------------------------------- muestra

def _numero(x: Any) -> str:
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return str(x)
    return f"{x:,}" if isinstance(x, int) else f"{x:,.4f}".rstrip("0").rstrip(".")


def _muestra(*partes: tuple[str | None, Any, bool]) -> None:
    for nombre, x, por_ciento in partes:
        x = _dato(x)
        if isinstance(x, Falta):
            t = f"N/A ({x.motivo})"
        elif por_ciento:
            if isinstance(x, Cantidad):
                raise ErrorXyn(f"«como %» es para una proporción, y esto está en {x.unidad}")
            t = f"{x:.2%}"
        else:
            t = _numero(x)
        varios = "\n" if "\n" in t else " "
        print(t if nombre is None else f"{nombre}:{varios}{t}")


# ---------------------------------------------------------------- de Xyn a Python

_CIERRA = {")": "(", "]": "[", "}": "{"}
_VALE = {"None", "True", "False", "lambda"}


def _es_nombre(t: tokenize.TokenInfo) -> bool:
    return t.type == tokenize.NAME and not keyword.iskeyword(t.string)


def _empieza_valor(t: tokenize.TokenInfo) -> bool:
    return _es_nombre(t) or t.string in _VALE or t.type in (tokenize.NUMBER, tokenize.STRING, getattr(tokenize, "FSTRING_START", -1)) or t.string == "{"


def _acaba_valor(t: tokenize.TokenInfo) -> bool:
    return _es_nombre(t) or t.type in (tokenize.NUMBER, tokenize.STRING, getattr(tokenize, "FSTRING_END", -1)) or t.string in (")", "]")


def traduce(fuente: str) -> str:
    """El programa en Python, con los mismos renglones."""
    ts = [t for t in tokenize.generate_tokens(io.StringIO(fuente).readline) if t.type not in (tokenize.NL, tokenize.COMMENT)]
    inicio = [0]
    for r in fuente.splitlines(keepends=True):
        inicio.append(inicio[-1] + len(r))

    def ini(i: int) -> int:
        return inicio[ts[i].start[0] - 1] + ts[i].start[1]

    def fin(i: int) -> int:
        return inicio[ts[i].end[0] - 1] + ts[i].end[1]

    cambios: list[tuple[int, int, int, str]] = []   # dónde empieza, orden si empatan, dónde acaba, texto

    def cambia(a: int, b: int, orden: int, texto: str) -> None:
        cambios.append((a, orden, b, texto + "\n" * fuente[a:b].count("\n")))

    palabras: set[int] = set()    # dónde «muestra» e «intenta» son palabras y no nombres
    juntos: dict[int, int] = {}   # último token de un «x en U» -> su primero

    def atras(i: int) -> int:
        """El primer token del valor que acaba en `i`: un nombre o número con sus llamadas, índices y puntos."""
        while True:
            if i in juntos:
                i = juntos[i]
            elif ts[i].string in _CIERRA:
                nivel = 0
                while True:
                    nivel += (ts[i].string in _CIERRA) - (ts[i].string in _CIERRA.values() and ts[i].type == tokenize.OP)
                    if nivel == 0:
                        break
                    i -= 1
                if i > 0 and i - 1 not in palabras and (_acaba_valor(ts[i - 1]) or ts[i - 1].string == "}"):
                    i -= 1
                    continue
            elif ts[i].type == getattr(tokenize, "FSTRING_END", -1):
                while ts[i].type != tokenize.FSTRING_START:
                    i -= 1
            if i > 1 and ts[i - 1].string == ".":
                i -= 2
                continue
            return i

    def adelante(i: int) -> int:
        """El último token del valor que empieza en `i`."""
        if ts[i].string in ("(", "["):
            i = pareja(i)
        while ts[i + 1].string in ("(", "[", "."):
            i = i + 2 if ts[i + 1].string == "." else pareja(i + 1)
        return i

    def pareja(i: int) -> int:
        nivel = 0
        while True:
            if ts[i].type == tokenize.OP:
                nivel += (ts[i].string in "([{") - (ts[i].string in ")]}")
            if nivel == 0:
                return i
            i += 1

    def hasta(i: int, cortes: set[str]) -> int:
        """El último token de la expresión que empieza en `i`."""
        nivel = lambdas = 0
        while True:
            t = ts[i]
            if t.type in (tokenize.NEWLINE, tokenize.ENDMARKER):
                return i - 1
            if t.type == tokenize.OP and t.string in ")]}":
                if nivel == 0:
                    return i - 1
                nivel -= 1
            elif t.type == tokenize.OP and t.string in "([{":
                nivel += 1
            elif nivel == 0:
                if t.string == "lambda":
                    lambdas += 1
                elif t.string == ":" and lambdas:
                    lambdas -= 1
                elif t.string in cortes and t.type in (tokenize.OP, tokenize.NAME):
                    return i - 1
            i += 1

    # «muestra (a + b) / 2» también es Python: una llamada. Con un espacio antes del paréntesis es la palabra,
    # salvo que el programa use ese nombre para otra cosa.
    usados = {t.string for t, s in zip(ts, ts[1:]) if t.string in ("muestra", "intenta") and not _empieza_valor(s) and not (s.string in ("(", "[") and s.start != t.end)}

    def abre(i: int) -> bool:
        s = ts[i + 1]
        return _empieza_valor(s) or s.string in ("(", "[") and s.start != ts[i].end and ts[i].string not in usados

    for i, t in enumerate(ts):
        if t.type != tokenize.NAME or i + 1 >= len(ts):
            continue
        antes, sigue = ts[i - 1] if i else None, ts[i + 1]
        if t.string == "en" and antes is not None and _acaba_valor(antes) and _es_nombre(sigue):
            a, u = atras(i - 1), i + 1
            juntos[u] = a
            cambia(ini(a), ini(a), 5, "_en(")
            if ts[i + 2].string == "a" and (_empieza_valor(ts[i + 3]) or ts[i + 3].string == "("):
                b = adelante(i + 3)
                juntos[b] = a
                cambia(fin(i - 1), ini(i + 3), 2, f', "{sigue.string}", ')
                cambia(fin(b), fin(b), 3, ")")
            else:
                cambia(fin(i - 1), fin(u), 2, f', "{sigue.string}")')
        elif t.string == "intenta" and abre(i):
            palabras.add(i)
            b = hasta(i + 1, {",", ";", ":", "=", "for", "async", "if", "else"})
            cambia(ini(i), ini(i + 1), 4, "_intenta(lambda: ")
            cambia(fin(b), fin(b), 4, ")")
        elif t.string == "muestra" and abre(i) and (antes is None or antes.type in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT) or antes.string in (";", ":")):
            palabras.add(i)
            cambia(ini(i), ini(i + 1), 0, "_muestra(")
            j = i + 1
            while True:
                b = hasta(j, {",", ";"})
                v = b - 2 if ts[b].string == "%" and ts[b - 1].string == "como" else b
                solo_texto = v == j and ts[j].type == tokenize.STRING
                nombre = "None" if solo_texto else repr(" ".join(fuente[ini(j):fin(v)].split()))
                cambia(ini(j), ini(j), 1, f"({nombre}, ")
                cambia(fin(v), fin(b), 6, f", {v != b})")
                if ts[b + 1].string != ",":
                    break
                j = b + 2
            cambia(fin(b), fin(b), 7, ")")

    partes, p = [], 0
    for a, _, b, texto in sorted(cambios, key=lambda x: (x[0], x[1])):
        partes += [fuente[p:a], texto]
        p = max(p, b)
    return "".join(partes) + fuente[p:]


BASE: dict[str, Any] = {"Falta": Falta, "falta": falta, "si_falta": si_falta, "_en": _en, "_intenta": _intenta, "_muestra": _muestra}


def corre(fuente: str, archivo: str = "<xyn>") -> dict[str, Any]:
    """Corre un programa y regresa sus nombres."""
    ambiente = {"__name__": "__main__", "__file__": archivo, **BASE}
    exec(compile(traduce(fuente), archivo, "exec"), ambiente)
    return ambiente


class Consola(code.InteractiveConsole):
    def runsource(self, source: str, filename: str = "<xyn>", symbol: str = "single") -> bool:
        try:
            source = traduce(source)
        except (tokenize.TokenError, IndentationError):
            pass   # todavía no acaba de escribirse: Python decide si falta algo
        return super().runsource(source, filename, symbol)

    def showtraceback(self) -> None:
        e = sys.exc_info()[1]
        if isinstance(e, ErrorXyn):
            self.write(f"{e}\n")
        else:
            super().showtraceback()


def _error(e: BaseException, archivo: str) -> str:
    """El error sin los renglones internos de Xyn, y en uno solo si el mensaje ya lo dice todo."""
    if not isinstance(e, (ErrorXyn, SyntaxError, tokenize.TokenError)):
        dentro = e.__traceback__
        while dentro is not None and dentro.tb_frame.f_code.co_filename != archivo:
            dentro = dentro.tb_next
        return "".join(traceback.format_exception(type(e), e, dentro or e.__traceback__)).rstrip()
    if isinstance(e, tokenize.TokenError):
        return f"{archivo}: un paréntesis, un corchete o un texto se quedó sin cerrar"
    if isinstance(e, SyntaxError):
        donde, n, que = e.filename or archivo, e.lineno, e.msg
    else:
        donde, que = archivo, str(e)
        n = next((r.lineno for r in reversed(traceback.extract_tb(e.__traceback__)) if r.filename == archivo), None)
    donde = archivo if donde == "<string>" else donde
    return f"{donde}, renglón {n}: {que}\n    {linecache.getline(donde, n or 0).strip()}"


def main(args: list[str] | None = None) -> int:
    args = sys.argv[1:] if args is None else args
    if not args:
        sys.path.insert(0, "")
        Consola(dict(BASE)).interact("Xyn personal. Todo Python, más: x en USD, intenta, muestra. Para salir, exit()", "")
        return 0
    solo_python = args[0] == "--python"
    args = args[solo_python:]
    if not args or args[0].startswith("-"):
        print("Uso: xyn [--python] programa.xyn", file=sys.stderr)
        return 2
    archivo = args[0]
    try:
        with open(archivo, encoding="utf-8-sig") as f:
            fuente = f.read()
    except OSError as e:
        print(f"no se pudo abrir {archivo}: {e.strerror}", file=sys.stderr)
        return 2
    try:
        if solo_python:
            print(traduce(fuente), end="")
        else:
            sys.argv = args   # como con python: el programa ve sus propios argumentos y encuentra los módulos de su carpeta
            sys.path.insert(0, os.path.dirname(os.path.abspath(archivo)))
            corre(fuente, archivo)
    except Exception as e:
        print(_error(e, archivo), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.modules["xyn"] = sys.modules["__main__"]   # que «import xyn» sea este mismo archivo, y no una copia con otras clases
    sys.exit(main())
