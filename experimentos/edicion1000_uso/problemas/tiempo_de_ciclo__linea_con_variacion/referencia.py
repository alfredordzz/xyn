def resolver(entrada):
    entre = entrada["minutos_entre_entradas"]
    for numero, estacion in enumerate(entrada["estaciones"], start=1):
        if estacion["minutos"] / entre >= 1 - 1e-9:
            return {"estable": False, "saturada": numero, "esperas": None, "tiempo_total": None,
                    "piezas_en_fila": None, "piezas_en_linea": None}
    llegada2 = entrada["variacion_entradas"] ** 2
    esperas = []
    total = 0
    for estacion in entrada["estaciones"]:
        minutos = estacion["minutos"]
        proceso2 = estacion["variacion"] ** 2
        uso = minutos / entre
        espera = (llegada2 + proceso2) / 2 * uso / (1 - uso) * minutos
        esperas.append(espera)
        total += espera + minutos
        llegada2 = uso ** 2 * proceso2 + (1 - uso ** 2) * llegada2
    return {
        "estable": True,
        "saturada": None,
        "esperas": esperas,
        "tiempo_total": total,
        "piezas_en_fila": [espera / entre for espera in esperas],
        "piezas_en_linea": total / entre,
    }
