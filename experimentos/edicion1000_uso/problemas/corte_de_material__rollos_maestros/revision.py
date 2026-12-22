# Otro camino: cota inferior + acomodo que la alcanza. En casos chicos, busqueda exacta rollo por rollo;
# en el publicado, los patrones de la pagina.
PUBLICADOS = [(2, (1820, 1820, 1820)), (3, (1380, 2150, 1930)), (12, (1380, 2150, 2050)), (7, (1380, 2100, 2100)),
              (12, (2200, 1820, 1560)), (8, (2200, 1520, 1880)), (1, (1520, 1930, 2150)), (16, (1520, 1930, 2140)),
              (10, (1710, 2000, 1880)), (2, (1710, 1710, 2150))]


def exacto(piezas, W, k):
    # se pueden acomodar en k maestros? piezas de mayor a menor, sin repetir maestros con el mismo hueco
    libres = [W] * k
    vistos = set()

    def pon(i):
        if i == len(piezas):
            return True
        clave = (i, tuple(sorted(libres)))
        if clave in vistos:
            return False
        vistos.add(clave)
        probados = set()
        for j in range(k):
            if libres[j] >= piezas[i] and libres[j] not in probados:
                probados.add(libres[j])
                libres[j] -= piezas[i]
                if pon(i + 1):
                    return True
                libres[j] += piezas[i]
        return False
    return pon(0)


def revisar(e):
    W = e["ancho_maestro"]
    P = sorted((p["ancho"] for p in e["pedido"] for _ in range(p["rollos"])), reverse=True)
    if not P:
        return {"factible": True, "maestros": 0, "desperdicio": 0.0, "alcanza": True}
    if P[0] > W:
        return {"factible": False, "maestros": None, "desperdicio": None, "alcanza": False}
    k = -(-sum(P) // W)
    if len(P) > 60:
        salen = {}
        for veces, patron in PUBLICADOS:
            assert sum(patron) <= W
            for a in patron:
                salen[a] = salen.get(a, 0) + veces
        assert all(salen.get(p["ancho"], 0) >= p["rollos"] for p in e["pedido"])
        assert sum(v for v, _ in PUBLICADOS) == k
    else:
        while not exacto(P, W, k):
            k += 1
    return {"factible": True, "maestros": k, "desperdicio": 1 - sum(P) / (k * W), "alcanza": k <= e["disponibles"]}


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
