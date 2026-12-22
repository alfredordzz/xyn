def resolver(entrada):
    trabajos = entrada["trabajos"]
    carga = {}
    for ruta in trabajos:
        for op in ruta:
            carga[op["maquina"]] = carga.get(op["maquina"], 0) + op["duracion"]

    # Programas semiactivos: se agrega siempre la siguiente operacion de algun trabajo,
    # lo antes posible despues de lo que ya hay en su maquina.
    mejor = sum(carga.values())
    vistos = set()

    def agregar(avance, listo, libre):
        nonlocal mejor
        estado = (avance, listo, tuple(sorted(libre.items())))
        if estado in vistos:
            return
        vistos.add(estado)
        cota = max(
            (listo[j] + sum(op["duracion"] for op in trabajos[j][avance[j]:]) for j in range(len(trabajos))),
            default=0,
        )
        if all(avance[j] == len(trabajos[j]) for j in range(len(trabajos))):
            mejor = min(mejor, cota)
            return
        if cota >= mejor:
            return
        for j, ruta in enumerate(trabajos):
            if avance[j] == len(ruta):
                continue
            op = ruta[avance[j]]
            fin = max(listo[j], libre.get(op["maquina"], 0)) + op["duracion"]
            agregar(
                avance[:j] + (avance[j] + 1,) + avance[j + 1:],
                listo[:j] + (fin,) + listo[j + 1:],
                {**libre, op["maquina"]: fin},
            )

    agregar((0,) * len(trabajos), (0,) * len(trabajos), {})
    return {
        "tiempo_minimo": mejor,
        "carga_maxima": max(carga.values(), default=0),
        "cumple": mejor <= entrada["fecha_limite"],
    }
