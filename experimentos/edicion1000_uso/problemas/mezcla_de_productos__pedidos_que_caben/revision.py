# Otro camino: programa entero (dos etapas: margen y luego horas).
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def revisar(e):
    P, H = e["pedidos"], e["horas_disponibles"]
    if sum(p["horas"] for p in P if p["obligatorio"]) > H:
        return {"factible": False, "margen_maximo": None, "horas_usadas": None}
    if not P:
        return {"factible": True, "margen_maximo": 0, "horas_usadas": 0}
    m, h = np.array([p["margen"] for p in P], float), np.array([p["horas"] for p in P], float)
    b = Bounds([1.0 if p["obligatorio"] else 0.0 for p in P], np.ones(len(P)))
    op = {"mip_rel_gap": 0}
    r = milp(-m, constraints=LinearConstraint(h, -np.inf, H), integrality=np.ones(len(P)), bounds=b, options=op)
    z = round(-r.fun)
    r2 = milp(h, constraints=[LinearConstraint(h, -np.inf, H), LinearConstraint(m, z - 0.5, np.inf)], integrality=np.ones(len(P)), bounds=b, options=op)
    return {"factible": True, "margen_maximo": int(z), "horas_usadas": int(round(r2.fun))}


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
