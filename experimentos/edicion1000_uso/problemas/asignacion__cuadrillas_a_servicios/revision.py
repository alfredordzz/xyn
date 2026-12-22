# Otro camino: algoritmo hungaro de scipy, con multa grande por casilla prohibida.
import numpy as np
from scipy.optimize import linear_sum_assignment


def revisar(e):
    n = e["servicios"]
    if not e["distancias"] or n == 0:
        return {"atendidos": 0, "sin_atender": n, "distancia_total": 0, "completo": n == 0}
    multa = 10.0 ** 6
    C = np.array([[multa if x is None else x for x in r] for r in e["distancias"]], float)
    f, c = linear_sum_assignment(C)
    vale = [C[i, j] for i, j in zip(f, c) if C[i, j] < multa]
    return {"atendidos": len(vale), "sin_atender": n - len(vale), "distancia_total": float(sum(vale)) * e["viajes"], "completo": len(vale) == n}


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
