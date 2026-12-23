from fractions import Fraction

A_KG = {
    "kg": Fraction(1),
    "g": Fraction(1, 1000),
    "t": Fraction(1000),
    "ton": Fraction(1000),
    "lb": Fraction("0.45359237"),
    "lbs": Fraction("0.45359237"),
}


def resolver(entrada: dict) -> dict:
    total = Fraction(0)
    sin_peso_claro = []
    for t in entrada["tarimas"]:
        factor = A_KG.get(str(t.get("unidad", "")).strip().lower())
        if factor is None or t.get("peso") is None:
            sin_peso_claro.append(t["folio"])
            continue
        total += Fraction(str(t["peso"])) * factor
    # Si no se conoce el peso de una tarima, el camión no sale.
    pasa = total > Fraction(str(entrada["tope_kg"]))
    return {
        "estado": "mal" if pasa or sin_peso_claro else "bien",
        "peso_total_kg": float(total),
        "tarimas_sin_peso_claro": sin_peso_claro,
    }
