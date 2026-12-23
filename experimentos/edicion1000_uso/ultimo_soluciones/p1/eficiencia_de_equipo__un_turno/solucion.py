from fractions import Fraction


def _f(x):
    # El decimal tal como se escribió: 0.1 + 0.2 no debe "pasar" de 0.3.
    return Fraction(str(x))


def resolver(entrada: dict) -> dict:
    planeado = _f(entrada["turno"]) - sum(map(_f, entrada["descansos"]))
    marcha = planeado - _f(entrada["paros"])
    total = entrada["piezas_totales"]
    buenas = total - entrada["piezas_rechazadas"]
    if planeado < 0 or marcha < 0 or buenas < 0:
        return {"valido": False, **dict.fromkeys((
            "tiempo_planeado", "tiempo_en_marcha", "piezas_buenas", "disponibilidad",
            "desempeno", "calidad", "oee", "dato_sospechoso"))}
    disp = marcha / planeado if planeado else Fraction(0)
    desemp = _f(entrada["ciclo_ideal"]) * total / (60 * marcha) if marcha else Fraction(0)
    calidad = Fraction(buenas, total) if total else Fraction(0)
    return {
        "valido": True,
        "tiempo_planeado": float(planeado),
        "tiempo_en_marcha": float(marcha),
        "piezas_buenas": buenas,
        "disponibilidad": float(disp),
        "desempeno": float(desemp),
        "calidad": float(calidad),
        "oee": float(disp * desemp * calidad),
        "dato_sospechoso": desemp > 1 + Fraction(1, 10**9),
    }
