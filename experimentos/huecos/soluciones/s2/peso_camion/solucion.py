from fractions import Fraction


def numero(valor):
    """Número exacto y no negativo, o None si el dato falta o no sirve."""
    if isinstance(valor, bool):
        return None
    try:
        n = Fraction(str(valor))
    except (ValueError, ZeroDivisionError):
        return None
    return n if n >= 0 else None


KG_POR_UNIDAD = {
    "kg": Fraction(1),
    "g": Fraction(1, 1000),
    "t": Fraction(1000),
    "ton": Fraction(1000),  # tonelada métrica
    "lb": Fraction("0.45359237"),
    "lbs": Fraction("0.45359237"),
}


def resolver(entrada: dict) -> dict:
    avisos = []
    tope = numero(entrada.get("tope_kg"))
    if tope is None:
        avisos.append("tope_kg no válido")

    total = Fraction(0)
    for t in entrada["tarimas"]:
        peso = numero(t.get("peso"))
        factor = KG_POR_UNIDAD.get(str(t.get("unidad")).strip().lower())
        if not peso or factor is None:
            avisos.append(f"tarima {t.get('folio')}: peso o unidad no válidos")
        else:
            total += peso * factor

    # Si una tarima no se pudo pesar, no se puede afirmar que el camión cabe en el tope.
    return {
        "estado": "mal" if avisos or total > tope else "bien",
        "peso_total_kg": float(total),
        "avisos": avisos,
    }
