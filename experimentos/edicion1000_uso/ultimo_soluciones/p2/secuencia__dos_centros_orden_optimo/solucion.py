from fractions import Fraction


def _x(n):
    return Fraction(str(n))


def resolver(entrada: dict) -> dict:
    trabajos = [(t["nombre"], _x(t["centro_a"]), _x(t["centro_b"])) for t in entrada["trabajos"]]
    # sorted es estable: en empates va primero el que está antes en la entrada,
    # y al frente (centro A) o al fondo (centro B) según la regla.
    frente = sorted((t for t in trabajos if t[1] <= t[2]), key=lambda t: t[1])
    fondo = sorted((t for t in trabajos if t[1] > t[2]), key=lambda t: t[2])
    orden = frente + fondo[::-1]
    fin_a = fin_b = ocio = Fraction(0)
    for _, a, b in orden:
        fin_a += a
        inicio = max(fin_a, fin_b)
        ocio += inicio - fin_b
        fin_b = inicio + b
    return {
        "orden": [t[0] for t in orden],
        "tiempo_total": float(fin_b),
        "ocio_b": float(ocio),
        "cabe": not orden or fin_b <= _x(entrada["horas_disponibles"]) + Fraction(1, 10**9),
    }
