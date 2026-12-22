# Otro camino: se busca por biseccion el nivel comun T en que las horas de los planes positivos suman lo disponible.
import math


def revisar(e):
    A = e["articulos"]
    if not any(a["pronostico"] for a in A):
        return {"tiempo_agotamiento": None, "plan_piezas": [0] * len(A), "plan_horas": [0.0] * len(A), "excluidos": [], "alcanza": True}
    plan = lambda T: [a["pronostico"] * (1 + T) - a["inventario"] for a in A]
    horas = lambda T: sum(max(0, q) * a["horas_por_pieza"] for q, a in zip(plan(T), A))
    lo, hi = -1.0, 1e6
    for _ in range(200):
        m = (lo + hi) / 2
        if horas(m) > e["horas_disponibles"]:
            hi = m
        else:
            lo = m
    q = plan(lo)
    fuera = [a["nombre"] for x, a in zip(q, A) if x < -1e-6]
    q = [max(0, x) for x in q]
    return {"tiempo_agotamiento": lo, "plan_piezas": [int(math.floor(x + 0.5 + 1e-7)) for x in q],
            "plan_horas": [x * a["horas_por_pieza"] for x, a in zip(q, A)], "excluidos": fuera, "alcanza": lo >= -1e-9}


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
