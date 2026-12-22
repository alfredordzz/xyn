# Otro camino: promedio de una variable positiva = area bajo P(reparacion > t), integrada numericamente.
import math


def revisar(e):
    d = [(x["probabilidad"], x["ritmo_reparacion"]) for x in e["defectos"]]
    fin = 40 / min(r for _, r in d)
    n = 200000
    paso = fin / n
    def cola(t):
        return 1 - math.prod(1 - p * math.exp(-r * t) for p, r in d)
    area = (cola(0) + cola(fin)) + sum((4 if k % 2 else 2) * cola(k * paso) for k in range(1, n))
    m = e["minutos_fijos"] + area * paso / 3
    # horas de trabajo que pide una hora de demanda
    uso = e["demanda_por_hora"] * m / 60
    return {"minutos_promedio": m, "capacidad_por_hora": 60 / m, "uso": uso, "estable": uso < 1 - 1e-7}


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
