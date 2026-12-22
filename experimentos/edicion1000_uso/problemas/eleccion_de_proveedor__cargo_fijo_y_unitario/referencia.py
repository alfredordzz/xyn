def resolver(entrada):
    volumen = entrada["volumen"]
    a, b = entrada["opciones"]

    def costo(opcion):
        if opcion["capacidad"] is not None and opcion["capacidad"] < volumen:
            return None
        return opcion["fijo"] + opcion["unitario"] * volumen

    costo_a, costo_b = costo(a), costo(b)
    ahorro = None
    if costo_a is None and costo_b is None:
        elegida = None
    elif costo_b is None:
        elegida = a["nombre"]
    elif costo_a is None:
        elegida = b["nombre"]
    else:
        elegida = b["nombre"] if costo_b < costo_a - 1e-6 else a["nombre"]
        ahorro = abs(costo_a - costo_b)

    indiferente = arriba = None
    if a["unitario"] != b["unitario"]:
        cruce = (b["fijo"] - a["fijo"]) / (a["unitario"] - b["unitario"])
        if cruce > 0:
            indiferente = cruce
            arriba = a["nombre"] if a["unitario"] < b["unitario"] else b["nombre"]
    return {
        "costos": [costo_a, costo_b],
        "elegida": elegida,
        "ahorro": ahorro,
        "volumen_indiferente": indiferente,
        "conviene_arriba": arriba,
    }
