from fractions import Fraction


def _f(x):
    return Fraction(str(x))


def resolver(entrada: dict) -> dict:
    trabajos = [(t["nombre"], _f(t["centro_a"]), _f(t["centro_b"])) for t in entrada["trabajos"]]
    # Equivale a colocar uno por uno: los de A llenan desde el frente y los de B desde
    # el final, así que entre empatados en B el primero de la lista queda más atrás.
    frente = sorted((t for t in trabajos if t[1] <= t[2]), key=lambda t: t[1])
    fondo = sorted((t for t in trabajos if t[1] > t[2]), key=lambda t: t[2])
    orden = frente + fondo[::-1]
    fin_a = fin_b = Fraction(0)
    for _, a, b in orden:
        fin_a += a
        fin_b = max(fin_a, fin_b) + b
    return {
        "orden": [t[0] for t in orden],
        "tiempo_total": float(fin_b),
        "ocio_b": float(fin_b - sum(t[2] for t in orden)),
        "cabe": fin_b <= _f(entrada["horas_disponibles"]) + Fraction(1, 10**9),
    }
