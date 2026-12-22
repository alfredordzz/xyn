# Otro camino: lotes acumulados necesarios hasta cada semana (formula cerrada), y pedidos por diferencia.
def cuenta(a, d):
    n = len(d)
    lotes, k = [], 0
    for t in range(n):
        k = max(k, -(-(sum(d[:t + 1]) + a["seguridad"] - a["inventario"]) // a["lote"]))
        lotes.append(k)
    acum = lambda t: lotes[min(t, n - 1)] * a["lote"] if t >= 0 else 0
    p = a["plazo"]
    # pedido acumulado hasta la semana t = recibido acumulado hasta t + plazo
    ped = [acum(t + p) - (acum(t - 1 + p) if t else 0) for t in range(n)]
    return {"pedidos": ped, "cierre": [a["inventario"] + acum(t) - sum(d[:t + 1]) for t in range(n)], "vencido": acum(p - 1)}


def revisar(e):
    R = [{"nombre": r["nombre"]} | cuenta(r, r["demanda"]) for r in e["regionales"]]
    d = [0] * len(R[0]["pedidos"])
    for r in R:
        d = [x + y for x, y in zip(d, r["pedidos"])]
    C = {"demanda": d} | cuenta(e["central"], d)
    return {"regionales": R, "central": C, "factible": not (C["vencido"] or any(r["vencido"] for r in R))}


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
