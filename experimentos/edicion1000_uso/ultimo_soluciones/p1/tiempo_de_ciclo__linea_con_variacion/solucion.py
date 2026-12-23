from fractions import Fraction


def resolver(entrada: dict) -> dict:
    entre = Fraction(str(entrada["minutos_entre_entradas"]))
    estaciones = entrada["estaciones"]
    usos = [Fraction(str(e["minutos"])) / entre for e in estaciones]
    for i, u in enumerate(usos, 1):
        if u >= 1 - Fraction(1, 10**9):
            return {"estable": False, "saturada": i, "esperas": None, "tiempo_total": None,
                    "piezas_en_fila": None, "piezas_en_linea": None}
    ca2 = entrada["variacion_entradas"] ** 2
    esperas = []
    for e, u in zip(estaciones, usos):
        ce2 = e["variacion"] ** 2
        esperas.append((ca2 + ce2) / 2 * float(u / (1 - u)) * e["minutos"])
        ca2 = float(u * u) * ce2 + float(1 - u * u) * ca2
    total = sum(esperas) + sum(e["minutos"] for e in estaciones)
    ta = float(entre)
    return {"estable": True, "saturada": None, "esperas": esperas, "tiempo_total": total,
            "piezas_en_fila": [w / ta for w in esperas], "piezas_en_linea": total / ta}
