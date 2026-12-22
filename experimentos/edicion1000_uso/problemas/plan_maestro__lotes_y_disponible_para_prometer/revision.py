# Otro camino: ATP por acumulados. Lo prometible hasta t sin romper ninguna promesa posterior es el minimo,
# de t en adelante, de (oferta acumulada - pedidos acumulados) al final de cada tramo; el ATP es su incremento.
def revisar(e):
    sale = [max(a, b) for a, b in zip(e["pronostico"], e["pedidos"])]
    n, L = len(sale), e["lote"]
    prog = []
    for t in range(n):
        q = 0
        while e["inventario_inicial"] + sum(prog) + q < sum(sale[:t + 1]) and q // L != e["lotes_maximos"]:
            q += L
        prog.append(q)
    proy = [e["inventario_inicial"] + sum(prog[:t + 1]) - sum(sale[:t + 1]) for t in range(n)]
    cortes = [0] + [t for t in range(1, n) if prog[t]]
    fines = [c - 1 for c in cortes[1:]] + [n - 1]
    neto = [e["inventario_inicial"] + sum(prog[:f + 1]) - sum(e["pedidos"][:f + 1]) for f in fines]
    libre = [min(neto[k:]) for k in range(len(neto))]
    atp = [None] * n
    for k, c in enumerate(cortes):
        atp[c] = libre[k] - (libre[k - 1] if k else 0)
    return {"programado": prog, "inventario_proyectado": proy, "atp": atp, "sobrevendido": libre[0] < 0}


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
