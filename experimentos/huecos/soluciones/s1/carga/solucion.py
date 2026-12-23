from fractions import Fraction


def _f(x):
    return Fraction(str(x))


def resolver(entrada: dict) -> dict:
    disponibles = {}
    for c in entrada["centros"]:
        disponibles[c["nombre"]] = disponibles.get(c["nombre"], 0) + _f(c["horas"])
    minutos = {nombre: Fraction(0) for nombre in disponibles}
    sin_centro = []
    for o in entrada["ordenes"]:
        if o["centro"] not in disponibles:
            sin_centro.append(o["folio"])
            continue
        minutos[o["centro"]] += _f(o["piezas"]) * _f(o["minutos_por_pieza"])
    sobrecargados = [n for n in disponibles if minutos[n] > disponibles[n] * 60]
    # Una orden cuyo centro no está en la lista no tiene horas donde caber.
    return {
        "estado": "mal" if sobrecargados or sin_centro else "bien",
        "horas_por_centro": {n: float(m / 60) for n, m in minutos.items()},
        "centros_sobrecargados": sobrecargados,
        "ordenes_sin_centro": sin_centro,
    }
