from fractions import Fraction


def _x(n):
    """Valor decimal exacto, para que 0.1 + 0.2 no pase de 0.3."""
    return Fraction(str(n))


def _entre(a, b):
    return a / b if b else Fraction(0)


def resolver(entrada: dict) -> dict:
    planeado = _x(entrada["turno"]) - sum(map(_x, entrada["descansos"]))
    marcha = planeado - _x(entrada["paros"])
    totales = int(entrada["piezas_totales"])
    buenas = totales - int(entrada["piezas_rechazadas"])
    if planeado < 0 or marcha < 0 or buenas < 0:
        return {"valido": False, **dict.fromkeys((
            "tiempo_planeado", "tiempo_en_marcha", "piezas_buenas", "disponibilidad",
            "desempeno", "calidad", "oee", "dato_sospechoso"))}
    disponibilidad = _entre(marcha, planeado)
    desempeno = _entre(_x(entrada["ciclo_ideal"]) * totales / 60, marcha)
    calidad = _entre(Fraction(buenas), totales)
    return {
        "valido": True,
        "tiempo_planeado": float(planeado),
        "tiempo_en_marcha": float(marcha),
        "piezas_buenas": buenas,
        "disponibilidad": float(disponibilidad),
        "desempeno": float(desempeno),
        "calidad": float(calidad),
        "oee": float(disponibilidad * desempeno * calidad),
        "dato_sospechoso": desempeno > 1 + Fraction(1, 10**9),
    }
