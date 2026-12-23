"""python3 pruebas.py: los errores se dicen, y lo que no se sabe no se contesta."""
import re
import sys
from pathlib import Path

from motor import Error, corre, prueba

ERRORES = [("decide x[i] de 0 a 2 for i in range(2) continua\nda x", "va antes del for"), ("a = 1", "no termina en «da»"), ("da a=x", "renglón 1"), ("a = 1\nif a:\n    b = 1\nda b", "renglón 2: no entiendo"), ("recorre d in [1] con x=0\n    x = x + d\nda x", "le falta «:»"),
           ("decide x de 0\nda x", "se escribe"), ("decide x de 0 a inf\nm = maximiza x\nda m", "no tiene tope"), ("decide x[i] de 0 a 2 for i in range(2)\ny = x[0] * x[1]\nda y", "no es lineal"),
           ("da a=poisson(1, -2)", "no puede ser negativa"), ("a = 1\nb = 1 / 0\nda b", "renglón 2: ZeroDivisionError"), ("recorre d in [1, 2]:\n    a = d\n    b = d + z\nda b", "renglón 3")]
BIEN = [("a, b = [1, 2]\nq = {'x': a}\nz = [q.x, {'y': b}.y]\nda z", {"z": [1, 2]}), ("recorre d in [1, 2]:\n    a, b = [d, 2 * d]\nda a, b", {"a": [1, 2], "b": [2, 4]}),
        ("decide x de 0 a 3\nsujeto x >= 5\nm = maximiza x\nda m", {"m": None}), ("da a=0.1 + 0.2 == 0.3, b=1 / 3 * 3", {"a": True, "b": 1}),
        ("da a=redondea(2.5), b=redondea(-2.5), c=arriba(7, 5), d=abajo(7, 5), e=redondea(7, 5)", {"a": 3, "b": -2, "c": 10, "d": 5, "e": 5}),
        ("recorre d in [1, 2, 3] con s=0:\n    s = s + d\n    v = antes.s[i - 1] if i else None\nda s, v", {"s": [1, 3, 6], "v": [None, 1, 3]}),
        ("recorre d in [] con s=0:\n    s = s + d\nda s", {"s": []}), ("recorre a in [1, 2]:\n    recorre b in [10, 20]:\n        c = a * b\n    t = sum(c)\nda t", {"t": [30, 60]}),
        ("decide x de 0 a 2 continua\nsujeto 3 * x <= 4\nm = maximiza x\nda ok=m == 4 / 3", {"ok": True}), ("fn f(n):\n    alto si n == 0: v=1\n    da v=n * f(n - 1).v, w=2\nda a=f(5).v, b=f(0).w", {"a": 120, "b": None}),
        ("da a=sin(None, 4), b=sin(0, 4), c=promedio([1, None, 2])", {"a": 4, "b": 0, "c": 1.5}),
        # valores de tabla; que sume 1 también con una media con la que la fórmula directa se sale de rango; y los bordes
        ("da a=[redondea(poisson(k, 2), 0.0001) for k in range(4)]", {"a": [0.1353, 0.2707, 0.2707, 0.1804]}), ("da a=[abs(sum(poisson(k, m) for k in range(8000)) - 1) < 1e-9 for m in [0.01, 1000, 5000.5]]", {"a": [True] * 3}),
        ("da a=poisson(0, 0), b=poisson(3, 0), c=poisson(-1, 2), d=poisson(1.5, 2)", {"a": 1, "b": 0, "c": 0, "d": 0})]

mal = 0
for t, dice in ERRORES:
    try:
        r = f"dio {corre(t, {})}"
    except Error as x:
        r = str(x)
    if dice not in r:
        mal += 1
        print("MAL", repr(t), "->", r)
for t, espera in BIEN:
    r = corre(t, {})
    if r != espera:
        mal += 1
        print("MAL", repr(t), "->", r)
INV = """recorre d in demanda con inv=inicial:
    pide = arriba(max(0, d - inv{}), lote)
    inv = inv + pide - d
da pide, cierre=inv
ejemplo demanda=[5, 9, 4], inicial=6, lote=5
donde lote > 0
cumple all(c >= 0 for c in cierre)
cumple cierre == [] or cierre[-1] == inicial + sum(pide) - sum(demanda)"""
SIN_TOPE = "decide x de 0 a n\nm = maximiza x\nda m\nejemplo n=3"
PRUEBAS = [(INV.format(""), "todo se cumple"), (INV.format(" - 1"), "no cumple: all(c >= 0"), (INV.format("").replace("donde lote > 0\n", ""), "ZeroDivisionError"), (INV.format("").split("cumple")[0], "ninguna regla nota si cambia: pide, cierre"),
           (SIN_TOPE, "coincide con probar todas"), ("da a=1", "falta un «ejemplo"), ("da a=n[0]\nejemplo n=[1, 2]\ndonde n", "todo se cumple"), ("da a=n[0]\nejemplo n=[1, 2]", "IndexError"), ("da a=x + 1\nejemplo x=1\nejemplo x=None", "TypeError")]
for t, dice in PRUEBAS:
    try:
        r = prueba(t)
    except Error as x:
        r = str(x)
    if dice not in r:
        mal += 1
        print("MAL", t, "->", r)
ejemplos = re.findall(r"```\n(.*?)```", (Path(__file__).parent / "guia.md").read_text(encoding="utf-8"), re.S)
dan = [corre(t, {"demanda": [5, 9, 4], "recibos": [0, 2, 0], "inicial": 6, "lote": 5, "horas": 10, "productos": [{"horas": 3, "margen": 5, "maximo": 2}, {"horas": 4, "margen": 6, "maximo": 3}]}) for t in ejemplos[:2]]
if "todo se cumple" not in prueba(ejemplos[2]):
    mal += 1
    print("MAL el ejemplo de prueba de la guía:", prueba(ejemplos[2]))
if dan != [{"pide": [0, 10, 0], "cierre": [1, 4, 0]}, {"margen": 16, "usadas": 10}]:
    mal += 1
    print("MAL los ejemplos de la guía:", dan)
print(f"{len(ERRORES) + len(BIEN) + len(PRUEBAS) + 2 - mal} de {len(ERRORES) + len(BIEN) + len(PRUEBAS) + 2}")
sys.exit(1 if mal else 0)
