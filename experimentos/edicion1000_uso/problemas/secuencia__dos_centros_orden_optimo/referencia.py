def resolver(entrada):
    faltan = list(entrada["trabajos"])
    inicio, final = [], []
    while faltan:
        menor_a = min(t["centro_a"] for t in faltan)
        menor_b = min(t["centro_b"] for t in faltan)
        if menor_a <= menor_b:
            trabajo = next(t for t in faltan if t["centro_a"] == menor_a)
            inicio.append(trabajo)
        else:
            trabajo = next(t for t in faltan if t["centro_b"] == menor_b)
            final.insert(0, trabajo)
        faltan.remove(trabajo)
    orden = inicio + final

    libre_a = libre_b = 0
    for trabajo in orden:
        libre_a += trabajo["centro_a"]
        libre_b = max(libre_a, libre_b) + trabajo["centro_b"]
    return {
        "orden": [t["nombre"] for t in orden],
        "tiempo_total": libre_b,
        "ocio_b": libre_b - sum(t["centro_b"] for t in orden),
        "cabe": libre_b <= entrada["horas_disponibles"] + 1e-9,
    }
