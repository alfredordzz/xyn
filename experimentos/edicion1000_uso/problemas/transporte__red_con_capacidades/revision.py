# Otro camino: programa lineal con premio grande por unidad entregada.
import numpy as np
from scipy.optimize import linprog


def revisar(e):
    N, T = e["nodos"], e["tramos"]
    pide = [i for i, s in enumerate(N) if s < 0]
    pedido = -sum(N[i] for i in pide)
    premio = 1 + sum(t["costo"] for t in T)
    nv = len(T) + len(pide)
    if nv == 0:
        return {"entregado": 0, "faltante": 0, "costo": 0, "alcanza": True}
    c = np.r_[[t["costo"] for t in T], [-premio] * len(pide)].astype(float)
    # salida neta de cada nodo + consumo <= oferta;  = 0 si no es origen
    Aeq, beq, Aub, bub = [], [], [], []
    for i, s in enumerate(N):
        f = np.zeros(nv)
        for k, t in enumerate(T):
            f[k] += (t["de"] == i) - (t["a"] == i)
        if s < 0:
            f[len(T) + pide.index(i)] = 1
        if s > 0:
            Aub.append(f); bub.append(s)
            Aub.append(-f); bub.append(0)
        else:
            Aeq.append(f); beq.append(0)
    r = linprog(c, A_ub=Aub or None, b_ub=bub or None, A_eq=Aeq or None, b_eq=beq or None,
                bounds=[(0, t["capacidad"]) for t in T] + [(0, -N[i]) for i in pide], method="highs")
    ent = int(round(sum(r.x[len(T):])))
    costo = int(round(sum(x * t["costo"] for x, t in zip(r.x, T))))
    return {"entregado": ent, "faltante": pedido - ent, "costo": costo, "alcanza": ent == pedido}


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
