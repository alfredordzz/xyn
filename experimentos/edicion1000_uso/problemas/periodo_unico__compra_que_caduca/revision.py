# Otro camino: sin razon critica. El ideal es el primer nivel en que subir una pieza ya no baja el costo;
# el costo se arma con la suma de colas (faltante esperado = suma de P(D > x) desde el nivel).
import math


def revisar(e):
    D = e["demanda"]
    if D["tipo"] == "poisson":
        m = D["media"]
        f = [math.exp(-m + d * math.log(m) - math.lgamma(d + 1)) for d in range(int(m * 3 + 100))]
    else:
        f = [0.0] * (max(D["valores"]) + 1)
        for v, p in zip(D["valores"], D["probabilidades"]):
            f[v] = p
    h, p = e["costo_sobrante"], e["costo_faltante"]
    F = lambda y: sum(f[:y + 1])
    sobra = lambda y: sum(F(x) for x in range(y))
    falta = lambda y: sum(1 - F(x) for x in range(y, len(f)))
    costo = lambda y: h * sobra(y) + p * falta(y)
    y = 0
    while costo(y + 1) < costo(y) - 1e-9 * (h + p):
        y += 1
    q = max(e["existencia"], y)
    return {"nivel_ideal": y, "compra": q - e["existencia"], "costo_esperado": costo(q), "probabilidad_de_cubrir": min(1.0, F(q))}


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
