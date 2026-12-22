def resolver(entrada):
    pedidos = entrada["pedidos"]
    obligatorios = [p for p in pedidos if p["obligatorio"]]
    opcionales = [p for p in pedidos if not p["obligatorio"]]
    libres = entrada["horas_disponibles"] - sum(p["horas"] for p in obligatorios)
    if libres < 0:
        return {"factible": False, "margen_maximo": None, "horas_usadas": None}
    # mejor[h] = mayor margen usando exactamente h horas (None si no se puede)
    mejor = [None] * (libres + 1)
    mejor[0] = 0
    for pedido in opcionales:
        for h in range(libres, pedido["horas"] - 1, -1):
            antes = mejor[h - pedido["horas"]]
            if antes is not None and (mejor[h] is None or antes + pedido["margen"] > mejor[h]):
                mejor[h] = antes + pedido["margen"]
    margen = max(m for m in mejor if m is not None)
    horas = mejor.index(margen)
    return {
        "factible": True,
        "margen_maximo": margen + sum(p["margen"] for p in obligatorios),
        "horas_usadas": horas + sum(p["horas"] for p in obligatorios),
    }
