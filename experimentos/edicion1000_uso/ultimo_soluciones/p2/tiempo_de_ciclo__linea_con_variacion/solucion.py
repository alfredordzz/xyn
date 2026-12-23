from fractions import Fraction


def _x(n):
    return Fraction(str(n))


def resolver(entrada: dict) -> dict:
    entre = _x(entrada["minutos_entre_entradas"])
    usos = [_x(e["minutos"]) / entre for e in entrada["estaciones"]]
    for i, u in enumerate(usos, 1):
        if u >= 1 - Fraction(1, 10**9):
            return {"estable": False, "saturada": i, "esperas": None, "tiempo_total": None,
                    "piezas_en_fila": None, "piezas_en_linea": None}
    ca2 = float(entrada["variacion_entradas"]) ** 2
    esperas, total = [], 0.0
    for e, u in zip(entrada["estaciones"], usos):
        ce2, minutos = float(e["variacion"]) ** 2, float(e["minutos"])
        espera = (ca2 + ce2) / 2 * float(u / (1 - u)) * minutos
        esperas.append(espera)
        total += espera + minutos
        u2 = float(u * u)
        ca2 = u2 * ce2 + float(1 - u * u) * ca2
    entre = float(entre)
    return {"estable": True, "saturada": None, "esperas": esperas, "tiempo_total": total,
            "piezas_en_fila": [w / entre for w in esperas], "piezas_en_linea": total / entre}
