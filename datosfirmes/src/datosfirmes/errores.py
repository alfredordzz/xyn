"""Mete errores a propósito en un módulo y dice cuáles no detienen tus pruebas.

    datosfirmes errores reglas.py --pruebas "python -m pytest -q -x" --cuantos 40

Cambia una cosa a la vez (un `<=` por `<`, un signo, `and` por `or`, un número más uno) en una copia de la carpeta. Un
error que pasa señala una regla que ninguna prueba cuida, o un cambio que de verdad no importa: míralo.
"""
from __future__ import annotations

import ast
import random
import re
import shlex
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

_CONTRARIO: dict[type[ast.cmpop], type[ast.cmpop]] = {ast.LtE: ast.Lt, ast.Lt: ast.LtE, ast.GtE: ast.Gt, ast.Gt: ast.GtE, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
                                                     ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
_CUENTA: dict[type[ast.operator], type[ast.operator]] = {ast.Mult: ast.Div, ast.Div: ast.Mult, ast.FloorDiv: ast.Mult, ast.Mod: ast.FloorDiv}
_CIFRA = re.compile(r"-?[0-9]+(?:\.[0-9]+)?$")
_FUERA = (".git", "__pycache__", ".mypy_cache", ".pytest_cache", ".hypothesis", ".venv", "venv", "node_modules")


@dataclass(frozen=True)
class Error:
    linea: int
    clase: str
    antes: str
    despues: str
    fuente: str


def posibles(fuente: str, salta: Sequence[str] = ()) -> Iterator[Error]:
    """Todos los cambios de una cosa que se le pueden hacer al código. `salta`: funciones que no cuentan, como la pantalla."""
    n = 0
    while True:
        arbol = ast.parse(fuente)
        sitio = _sitio(arbol, n, set(salta))
        if sitio is None:
            return
        nodo, clase, cambia = sitio
        n += 1
        antes = ast.unparse(nodo)
        cambia()
        despues = ast.unparse(nodo)
        if despues != antes:
            yield Error(getattr(nodo, "lineno", 0), clase, antes, despues, ast.unparse(ast.fix_missing_locations(arbol)))


def _sin_negar(n: ast.UnaryOp) -> None:
    n.op, n.operand = ast.UAdd(), ast.Call(ast.Name("bool", ast.Load()), [n.operand], [])


def _sitio(arbol: ast.Module, cual: int, salta: set[str]) -> tuple[ast.AST, str, Callable[[], object]] | None:
    sitios: list[tuple[ast.AST, str, Callable[[], object]]] = []

    def anda(n: ast.AST, dentro: bool) -> None:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if n.name in salta:
                return
            for y in (*n.args.defaults, *(x for x in n.args.kw_defaults if x is not None), *n.body):
                anda(y, True)
            return
        if isinstance(n, ast.Lambda):
            dentro = True
        if dentro:
            if isinstance(n, ast.Compare):
                for i, op in enumerate(n.ops):
                    if type(op) in _CONTRARIO:
                        sitios.append((n, "comparación", lambda n=n, i=i, op=op: n.ops.__setitem__(i, _CONTRARIO[type(op)]())))  # type: ignore[misc]
            elif isinstance(n, ast.BoolOp):
                sitios.append((n, "y por o", lambda n=n: setattr(n, "op", ast.Or() if isinstance(n.op, ast.And) else ast.And())))  # type: ignore[misc]
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                sitios.append((n, "sin la negación", lambda n=n: _sin_negar(n)))  # type: ignore[misc]
            elif isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)) and not isinstance(n.left, (ast.JoinedStr, ast.List, ast.Tuple)) and not isinstance(n.right, (ast.JoinedStr, ast.List, ast.Tuple)):
                sitios.append((n, "signo", lambda n=n: setattr(n, "op", ast.Sub() if isinstance(n.op, ast.Add) else ast.Add())))  # type: ignore[misc]
            elif isinstance(n, ast.BinOp) and type(n.op) in _CUENTA and not isinstance(n.left, (ast.JoinedStr, ast.List)) and not (isinstance(n.left, ast.Constant) and isinstance(n.left.value, str)):
                sitios.append((n, "operación", lambda n=n: setattr(n, "op", _CUENTA[type(n.op)]())))  # type: ignore[misc]
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("max", "min"):
                sitios.append((n, "máximo por mínimo", lambda n=n: setattr(n.func, "id", "min" if n.func.id == "max" else "max")))  # type: ignore[misc]
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            sitios.append((n, "número más uno", lambda n=n: setattr(n, "value", n.value + 1)))  # type: ignore[misc]
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and _CIFRA.match(n.value):
            sitios.append((n, "número más uno", lambda n=n: setattr(n, "value", str(Decimal(n.value) + 1))))  # type: ignore[misc]
        for x in ast.iter_child_nodes(n):
            anda(x, dentro)

    anda(arbol, False)
    return sitios[cual] if cual < len(sitios) else None


def medir(archivo: Path, pruebas: str, cuantos: int = 40, salta: Sequence[str] = (), semilla: int = 0, espera: float = 300, dice: Callable[[str], object] = print, raiz: Path | None = None) -> list[Error]:
    """Los errores que pasan. Se detiene si las pruebas ya fallan solas, si no usan este archivo o si no hay qué cambiar.

    `raiz`: la carpeta del proyecto, cuando las pruebas no están junto al archivo."""
    archivo = archivo.resolve()
    aparte, raiz = raiz is None, (raiz or archivo.parent).resolve()
    if not archivo.is_relative_to(raiz):
        raise SystemExit(f"{archivo} no está dentro de {raiz}")
    lentas = 0
    fuente = archivo.read_text(encoding="utf-8")

    def corre(texto: str) -> bool:
        nonlocal lentas
        with tempfile.TemporaryDirectory() as t:
            copia = Path(t) / raiz.name
            shutil.copytree(raiz, copia, ignore=shutil.ignore_patterns(*_FUERA))
            (copia / archivo.relative_to(raiz)).write_text(texto, encoding="utf-8")
            try:
                return subprocess.run(shlex.split(pruebas), cwd=copia, capture_output=True, timeout=espera).returncode == 0
            except subprocess.TimeoutExpired:
                lentas += 1
                return False

    if not corre(ast.unparse(ast.parse(fuente))):
        raise SystemExit("las pruebas fallan sin ningún error puesto: arréglalas primero" + (". Si están en otra carpeta que el archivo, di cuál es la del proyecto con --raiz" if aparte else ""))
    if corre("raise RuntimeError('este archivo no debe servir')\n"):
        raise SystemExit(f"las pruebas pasan aunque {archivo.name} no sirva: no lo usan, o usan otra copia ya instalada")
    todos = list(posibles(fuente, salta))
    elegidos = random.Random(semilla).sample(todos, min(cuantos, len(todos)))
    if not elegidos:
        raise SystemExit(f"no hay ningún error que meter en {archivo.name}: esto no dice nada de tus pruebas")
    pasan: list[Error] = []
    for e in sorted(elegidos, key=lambda e: e.linea):
        if corre(e.fuente):
            pasan.append(e)
            dice(f"PASA  línea {e.linea}, {e.clase}:  {e.antes}  →  {e.despues}")
    dice(f"{len(elegidos) - len(pasan)} de {len(elegidos)} errores los detienen tus pruebas ({len(todos)} posibles en {archivo.name})" + (f"; {lentas} porque se acabó el tiempo, míralos aparte" if lentas else ""))
    return pasan
