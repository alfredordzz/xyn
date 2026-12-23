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


def resolver(entrada: dict) -> dict:
    avisos = []
    disponibles = {}
    for c in entrada["centros"]:
        horas = numero(c.get("horas"))
        if c["nombre"] in disponibles:
            avisos.append(f"centro repetido: {c['nombre']}")
        if horas is None:
            avisos.append(f"horas no válidas en el centro {c['nombre']}")
        disponibles[c["nombre"]] = horas or Fraction(0)

    minutos = {nombre: Fraction(0) for nombre in disponibles}
    for o in entrada["ordenes"]:
        piezas = numero(o.get("piezas"))
        por_pieza = numero(o.get("minutos_por_pieza"))
        if o.get("centro") not in minutos:
            avisos.append(f"orden {o.get('folio')}: centro desconocido {o.get('centro')}")
        elif piezas is None or por_pieza is None:
            avisos.append(f"orden {o.get('folio')}: piezas o minutos no válidos")
        else:
            minutos[o["centro"]] += piezas * por_pieza

    excedidos = [n for n in minutos if minutos[n] > disponibles[n] * 60]
    # Con datos que no se pudieron contar no se puede afirmar que el trabajo cabe.
    return {
        "estado": "mal" if excedidos or avisos else "bien",
        "horas_por_centro": {n: float(m / 60) for n, m in minutos.items()},
        "centros_excedidos": excedidos,
        "avisos": avisos,
    }
