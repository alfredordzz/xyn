# Otro camino: se prueban todos los conjuntos de periodos con preparacion. Fijo el conjunto,
# lo mas barato es fabricar lo mas tarde posible (recorrido de atras hacia adelante).
from itertools import product


def revisar(e):
    d, cap = list(e["demanda"]), e["capacidad"]
    n = len(d)
    neto, x = [], e["inventario_inicial"]
    viejo = 0
    for q in d:
        usa = min(x, q)
        x -= usa
        neto.append(q - usa)
        viejo += x
    mejor = None
    for abre in product((0, 1), repeat=n):
        falta, guardado = 0, 0
        for t in reversed(range(n)):
            falta += neto[t]
            if abre[t]:
                falta -= falta if cap is None else min(cap, falta)
            guardado += falta if t else 0
        if falta == 0:
            c = sum(k for k, a in zip(e["costo_preparar"], abre) if a) + e["costo_mantener"] * (guardado + viejo)
            mejor = c if mejor is None or c < mejor else mejor
    if mejor is not None:
        return {"factible": True, "costo_minimo": mejor, "primer_periodo_sin_cubrir": None}
    t = min(t for t in range(n) if sum(d[:t + 1]) > e["inventario_inicial"] + cap * (t + 1))
    return {"factible": False, "costo_minimo": None, "primer_periodo_sin_cubrir": t + 1}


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
