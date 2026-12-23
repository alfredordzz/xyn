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
    saldo = numero(entrada.get("existencia"))
    consumo = numero(entrada.get("consumo_diario"))
    dias = numero(entrada.get("dias_a_cubrir"))
    if saldo is None or consumo is None or dias is None or dias.denominator != 1:
        return {
            "estado": "mal",
            "primer_dia_sin_material": None,
            "avisos": ["existencia, consumo_diario o dias_a_cubrir no válidos"],
        }

    llegadas = {}
    for ll in entrada.get("llegadas") or []:
        dia, piezas = numero(ll.get("dia")), numero(ll.get("piezas"))
        if dia is None or dia < 1 or dia.denominator != 1 or piezas is None:
            # Una llegada anterior al día 1 puede estar ya en la existencia.
            avisos.append(f"llegada no contada: {ll}")
            continue
        llegadas[dia] = llegadas.get(dia, 0) + piezas

    # Debe alcanzar cada día, no solo en el total: lo que llega tarde no cubre antes.
    falta = None
    for dia in range(1, int(dias) + 1):
        saldo += llegadas.get(dia, 0) - consumo
        if saldo < 0:
            falta = dia
            break
    return {
        "estado": "bien" if falta is None else "mal",
        "primer_dia_sin_material": falta,
        "avisos": avisos,
    }
