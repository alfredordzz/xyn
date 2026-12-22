# Otro camino: cadena de Markov. Se arma la matriz de transicion del inventario tras revisar,
# se resuelve la distribucion estacionaria y se cobran los costos. Busqueda completa cerca del optimo.
import math
import numpy as np


def costo_markov(s, S, m, h, p, K):
    n = S - s
    pr = [math.exp(-m) * m ** d / math.factorial(d) for d in range(120)]
    T = np.zeros((n, n))
    for i in range(n):                 # estado i: hay S - i piezas despues de revisar
        for j in range(i, n):
            T[i, j] += pr[j - i]
        T[i, 0] += 1 - sum(pr[:n - i])  # cae a s o menos: se pide y regresa a S
    A = np.vstack([T.T - np.eye(n), np.ones(n)])
    pi = np.linalg.lstsq(A, np.r_[np.zeros(n), 1], rcond=None)[0]
    total = 0
    for i in range(n):
        y = S - i
        total += pi[i] * (sum(q * (h * max(y - d, 0) + p * max(d - y, 0)) for d, q in enumerate(pr)) + K * (1 - sum(pr[:n - i])))
    return total


def revisar(e):
    a = (e["demanda_media"], e["costo_sobrante"], e["costo_faltante"], e["costo_pedido"])
    m = round(e["demanda_media"])
    ancho = int(3 * math.sqrt(2 * (a[3] + 1) * a[0] / a[1])) + 6
    pares = [(costo_markov(s, S, *a), s, S) for s in range(m - 16, m + 14) for S in range(s + 1, min(s + ancho, s + 45))]
    c0 = min(pares)[0]
    c, s, S = min((x for x in pares if x[0] <= c0 + 1e-8), key=lambda x: x[1:])
    return {"minimo": s, "tope": S, "costo_promedio": float(c)}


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
