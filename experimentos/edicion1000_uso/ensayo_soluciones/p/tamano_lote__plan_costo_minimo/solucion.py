from fractions import Fraction
from math import lcm


def resolver(entrada: dict) -> dict:
    inicial, cap = entrada["inventario_inicial"], entrada["capacidad"]
    acum, total = [], 0
    for t, d in enumerate(entrada["demanda"], 1):
        total += d
        if cap is not None and total > inicial + cap * t:
            return {"factible": False, "costo_minimo": None, "primer_periodo_sin_cubrir": t}
        acum.append(total)

    # Costos exactos, llevados a enteros con un denominador comun.
    prep = [Fraction(str(c)) for c in entrada["costo_preparar"]]
    mant = Fraction(str(entrada["costo_mantener"]))
    den = lcm(mant.denominator, *(c.denominator for c in prep))
    prep = [int(c * den) for c in prep]
    mant = int(mant * den)

    # Lo inicial se gasta primero; su costo de mantener es fijo. Queda la demanda neta.
    fijo = mant * sum(max(inicial - a, 0) for a in acum)
    neta = [0] + [max(a - inicial, 0) for a in acum]
    if cap is None or cap > neta[-1]:
        cap = neta[-1]
    costo = Fraction(fijo + (_minimo(neta, prep, mant, cap) if cap else 0), den)
    return {"factible": True,
            "costo_minimo": int(costo) if costo.denominator == 1 else float(costo),
            "primer_periodo_sin_cubrir": None}


def _minimo(neta, prep, mant, cap):
    """Hay un optimo donde, entre dos cierres en cero, todo lote es de `cap` salvo a lo
    mas uno. Se arma con tramos [i, j) que empiezan y acaban en cero.
    neta[t] = demanda neta acumulada de los primeros t periodos."""
    n = len(prep)
    INF = float("inf")
    mejor = [0] + [INF] * n
    for i in range(n):
        if mejor[i] == INF:
            continue
        for j in range(i + 1, n + 1):
            llenos, resto = divmod(neta[j] - neta[i], cap)
            if llenos + (resto > 0) > j - i:
                continue
            # estado: (lotes llenos, ya se hizo el parcial) -> costo
            estados = {(0, 0): mejor[i]}
            for t in range(i, j):
                nuevo = {}
                falta = neta[t + 1] - neta[i]
                for (k, u), c in estados.items():
                    for k2, u2, c2 in ((k, u, c), (k + 1, u, c + prep[t]), (k, u + 1, c + prep[t])):
                        if k2 > llenos or u2 > (resto > 0):
                            continue
                        inv = k2 * cap + u2 * resto - falta
                        if inv < 0:
                            continue
                        c2 += mant * inv
                        if c2 < mejor[j] and c2 < nuevo.get((k2, u2), INF):
                            nuevo[k2, u2] = c2
                estados = nuevo
                if not estados:
                    break
            for c in estados.values():  # solo queda el estado completo: inv >= 0 en j
                mejor[j] = min(mejor[j], c)
    return mejor[n]
