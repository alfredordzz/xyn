from fractions import Fraction


def _f(x):
    return Fraction(str(x))


def resolver(entrada: dict) -> dict:
    saldo = _f(entrada["existencia"])
    consumo = _f(entrada["consumo_diario"])
    llegadas = {}
    for ll in entrada.get("llegadas", []):
        dia = max(ll["dia"], 1)  # lo llegado antes del día 1 ya está al empezar
        llegadas[dia] = llegadas.get(dia, 0) + _f(ll["piezas"])
    # Se revisa día por día: una llegada tardía no cubre un faltante anterior.
    for dia in range(1, entrada["dias_a_cubrir"] + 1):
        saldo += llegadas.get(dia, 0) - consumo
        if saldo < 0:
            return {"estado": "mal", "primer_dia_sin_material": dia,
                    "faltante_ese_dia": float(-saldo)}
    return {"estado": "bien", "sobrante": float(saldo)}
