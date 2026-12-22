# Otro camino: reparto proporcional directo con fracciones (el total por la parte de cada promedio).
from fractions import Fraction as F


def revisar(e):
    n = len(e["capacidad"])
    cols = [[F(str(a[s])) for a in e["historia"] if a[s] is not None] for s in range(n)]
    if not all(cols) or not any(map(sum, cols)):
        return {"valido": False, "indices": None, "pronostico": None, "falta_capacidad": None}
    p = [sum(c) / len(c) for c in cols]
    q = [F(str(e["total_anual"])) * x / sum(p) for x in p]
    return {"valido": True, "indices": [float(n * x / sum(p)) for x in p], "pronostico": [float(x) for x in q],
            "falta_capacidad": [float(x - F(str(c))) if c is not None and x > F(str(c)) else 0 for x, c in zip(q, e["capacidad"])]}


def iguales(a, b, tol):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str) or isinstance(b, str):
        return type(a) is type(b) and a == b
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(iguales(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(iguales(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


if __name__ == "__main__":
    import json, pathlib, sys
    aqui = pathlib.Path(__file__).parent
    sys.path.insert(0, str(aqui))
    from referencia import resolver
    malos = 0
    casos = json.loads((aqui / "casos.json").read_text())
    for c in casos:
        ok_ref = iguales(resolver(c["entrada"]), c["salida"], c["tolerancia"])
        ok_rev = iguales(revisar(c["entrada"]), c["salida"], c["tolerancia"])
        if not (ok_ref and ok_rev):
            malos += 1
            print("FALLA", c["nombre"], "referencia:", ok_ref, "revision:", ok_rev)
    print(f"{len(casos) - malos} de {len(casos)} casos pasan referencia y revision")
    sys.exit(1 if malos else 0)
