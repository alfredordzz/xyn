"""Que los dos programas den lo mismo, y cuánto miden. python3 compara.py"""
import re, sys
from pathlib import Path
from hypothesis import given, settings
AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "xyn10")]
import plan
from medir import tam
from motor import corre, sale
from prueba_plan import entradas

XYN = (AQUI / "plan.xyn").read_text()
PRUEBA = re.compile(r"(ejemplo|donde|cumple) ")
cuenta = {"iguales": 0, "firmes": 0, "con componentes": 0, "con pedidos": 0, "mismo costo con otro plan": 0}


@settings(max_examples=1500, deadline=None, database=None)
@given(entradas())
def iguales(e):
    x, p = corre(XYN, e), sale(plan.resolver(e))
    assert abs(x["costo_plan"] - p["costo_plan"]) < 1e-5, (x["costo_plan"], p["costo_plan"])
    if x["producir"] != p["producir"]:   # empate en el costo: lo demás se compara desde el mismo plan
        cuenta["mismo costo con otro plan"] += 1
        suyo, plan.maestro = plan.maestro, lambda _: (x["producir"], x["costo_plan"])
        try:
            p = sale(plan.resolver(e))
        finally:
            plan.maestro = suyo
    assert {**x, "costo_plan": 0} == {**p, "costo_plan": 0}
    cuenta["iguales"] += 1; cuenta["firmes"] += x["firme"]; cuenta["con componentes"] += bool(x["materiales"]); cuenta["con pedidos"] += bool(e["pedidos"])


def mide(t):
    r, z = tam(t)
    return r, z, sum(len(l.strip().encode()) + 1 for l in t.split("\n") if l.strip() and not l.strip().startswith("#"))


iguales()
print(cuenta)
ls = XYN.split("\n")
X = [mide("\n".join(l for l in ls if bool(PRUEBA.match(l)) == b)) for b in (False, True)]
P = [mide((AQUI / f).read_text()) for f in ("plan.py", "prueba_plan.py")]
for nombre, x, p in [("programa", X[0], P[0]), ("pruebas", X[1], P[1]), ("todo", [a + b for a, b in zip(*X)], [a + b for a, b in zip(*P)])]:
    print(f"{nombre:9}", *(f"{q} {a} / {b} ({100 * a / b:.0f}%)  " for q, a, b in zip(("renglones", "piezas", "bytes"), x, p)))
