# Otro camino: programa entero mixto con una variable de precedencia por cada par en la misma maquina.
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def revisar(e):
    ops = [(j, k, o["maquina"], o["duracion"]) for j, r in enumerate(e["trabajos"]) for k, o in enumerate(r)]
    n = len(ops)
    carga = max((sum(o[3] for o in ops if o[2] == m) for m in {o[2] for o in ops}), default=0)
    if n == 0:
        return {"tiempo_minimo": 0, "carga_maxima": 0, "cumple": True}
    pares = [(a, b) for a in range(n) for b in range(a + 1, n) if ops[a][2] == ops[b][2] and ops[a][0] != ops[b][0]]
    M = 2 * sum(o[3] for o in ops)
    nv = n + 1 + len(pares)
    filas, bajos = [], []
    def fila(c, lb):
        f = np.zeros(nv)
        for i, v in c:
            f[i] += v
        filas.append(f)
        bajos.append(lb)
    for i, o in enumerate(ops):
        fila([(n, 1), (i, -1)], o[3])
        for i2, o2 in enumerate(ops):
            if o2[0] == o[0] and o2[1] == o[1] + 1:
                fila([(i2, 1), (i, -1)], o[3])
    for p, (a, b) in enumerate(pares):
        fila([(b, 1), (a, -1), (n + 1 + p, -M)], ops[a][3] - M)
        fila([(a, 1), (b, -1), (n + 1 + p, M)], ops[b][3])
    c = np.zeros(nv)
    c[n] = 1
    r = milp(c, constraints=LinearConstraint(np.array(filas), bajos, np.inf), integrality=np.r_[np.zeros(n + 1), np.ones(len(pares))],
             bounds=Bounds(np.zeros(nv), np.r_[np.full(n + 1, 2 * M), np.ones(len(pares))]))
    v = int(round(r.fun))
    return {"tiempo_minimo": v, "carga_maxima": carga, "cumple": v <= e["fecha_limite"]}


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
