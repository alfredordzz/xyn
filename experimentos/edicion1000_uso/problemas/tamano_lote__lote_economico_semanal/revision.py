# Otro camino: el lote se busca por comparacion de enteros (sin raiz) y las llegadas por acumulados.
from fractions import Fraction as F


def revisar(e):
    d, h, k = e["demanda"], F(str(e["costo_mantener"])), F(str(e["costo_pedido"]))
    n = len(d)
    if not any(d):
        q = 0
    elif h == 0:
        q = None
    else:
        meta = 2 * k * sum(d) / n / h
        q = 0
        while (F(q) + F(1, 2)) ** 2 <= meta:
            q += 1
    lleg = []
    for t in range(n):
        falta = sum(d[:t + 1]) - e["inventario_inicial"] - sum(lleg)
        if falta <= 0:
            lleg.append(0)
        elif q is None:
            lleg.append(sum(d) - e["inventario_inicial"] - sum(lleg))
        else:
            lleg.append(falta if falta > q else q)
    cierre = [e["inventario_inicial"] + sum(lleg[:t + 1]) - sum(d[:t + 1]) for t in range(n)]
    cp, cm = k * len([x for x in lleg if x]), h * sum(cierre)
    return {"lote": q, "llegadas": lleg, "inventario_cierre": cierre, "costo_pedidos": float(cp), "costo_mantener": float(cm), "costo_total": float(cp + cm)}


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
