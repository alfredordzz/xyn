from fractions import Fraction


def _exacto(x):
    return Fraction(str(x))


def resolver(entrada: dict) -> dict:
    a, b = entrada["defectos"]
    p1, p2 = _exacto(a["probabilidad"]), _exacto(b["probabilidad"])
    r1, r2 = _exacto(a["ritmo_reparacion"]), _exacto(b["ritmo_reparacion"])
    # E[max] = 1/r1 + 1/r2 - 1/(r1+r2); sumando los cuatro casos queda:
    minutos = _exacto(entrada["minutos_fijos"]) + p1 / r1 + p2 / r2 - p1 * p2 / (r1 + r2)
    uso = _exacto(entrada["demanda_por_hora"]) * minutos / 60
    return {
        "minutos_promedio": float(minutos),
        "capacidad_por_hora": float(60 / minutos),
        "uso": float(uso),
        "estable": 1 - uso > Fraction(1, 10**9),
    }
