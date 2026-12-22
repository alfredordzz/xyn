# Otro camino: el cruce se busca por biseccion sobre el signo de la diferencia, no con la formula.
def revisar(e):
    o, v = e["opciones"], e["volumen"]
    dif = lambda q: (o[0]["fijo"] - o[1]["fijo"]) + q * (o[0]["unitario"] - o[1]["unitario"])
    lejos = 1e9
    cruce = arriba = None
    if dif(0) * dif(lejos) < 0:
        x, y = 0.0, lejos
        for _ in range(200):
            m = (x + y) / 2
            if dif(0) * dif(m) > 0:
                x = m
            else:
                y = m
        cruce, arriba = y, o[0]["nombre"] if dif(lejos) < 0 else o[1]["nombre"]
    costos = [None if p["capacidad"] is not None and v > p["capacidad"] else p["fijo"] + sum([p["unitario"] * v]) for p in o]
    vivas = sorted((round(c, 6), i) for i, c in enumerate(costos) if c is not None)
    return {"costos": costos, "elegida": o[vivas[0][1]]["nombre"] if vivas else None,
            "ahorro": vivas[1][0] - vivas[0][0] if len(vivas) == 2 else None,
            "volumen_indiferente": cruce, "conviene_arriba": arriba}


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
