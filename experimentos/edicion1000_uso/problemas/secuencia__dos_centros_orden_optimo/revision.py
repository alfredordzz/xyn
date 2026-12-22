# Otro camino: el orden sale de una sola ordenacion con llave; el tiempo total es el minimo de todos los
# ordenes posibles (fuerza bruta) y se exige que el orden de la regla lo alcance.
from itertools import permutations


def total(sec):
    # camino critico: el peor punto de cambio de A a B
    return max((sum(x[1] for x in sec[:k + 1]) + sum(x[2] for x in sec[k:]) for k in range(len(sec))), default=0)


def revisar(e):
    T = [(t["nombre"], t["centro_a"], t["centro_b"], i) for i, t in enumerate(e["trabajos"])]
    primeros = sorted((t for t in T if t[1] <= t[2]), key=lambda t: (t[1], t[3]))
    ultimos = sorted((t for t in T if t[1] > t[2]), key=lambda t: (-t[2], -t[3]))
    sec = primeros + ultimos
    mejor = min((total(p) for p in permutations(T)), default=0)
    assert abs(total(sec) - mejor) < 1e-9, "la regla no dio el minimo"
    return {"orden": [t[0] for t in sec], "tiempo_total": mejor, "ocio_b": mejor - sum(t[2] for t in T), "cabe": mejor - e["horas_disponibles"] < 1e-9}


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
