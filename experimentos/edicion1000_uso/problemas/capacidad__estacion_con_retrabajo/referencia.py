def resolver(entrada):
    uno, dos = entrada["defectos"]
    p1, r1 = uno["probabilidad"], uno["ritmo_reparacion"]
    p2, r2 = dos["probabilidad"], dos["ritmo_reparacion"]
    solo_uno = p1 * (1 - p2) * (1 / r1)
    solo_dos = (1 - p1) * p2 * (1 / r2)
    los_dos = p1 * p2 * (1 / r1 + 1 / r2 - 1 / (r1 + r2))
    promedio = entrada["minutos_fijos"] + solo_uno + solo_dos + los_dos
    capacidad = 60 / promedio
    uso = entrada["demanda_por_hora"] / capacidad
    return {"minutos_promedio": promedio, "capacidad_por_hora": capacidad, "uso": uso, "estable": uso < 1 - 1e-9}
