import numpy as np
from scipy.optimize import LinearConstraint, milp


def patrones(anchos, espacio):
    # combinaciones de cortes a las que ya no les cabe otro rollo
    lista = []

    def llenar(i, libre, cortes):
        if i == len(anchos):
            if libre < min(anchos):
                lista.append(cortes)
            return
        for veces in range(libre // anchos[i] + 1):
            llenar(i + 1, libre - veces * anchos[i], cortes + [veces])

    llenar(0, espacio, [])
    return lista


def resolver(entrada):
    maestro = entrada["ancho_maestro"]
    pedido = [p for p in entrada["pedido"] if p["rollos"] > 0]
    if not pedido:
        return {"factible": True, "maestros": 0, "desperdicio": 0.0, "alcanza": True}
    if any(p["ancho"] > maestro for p in pedido):
        return {"factible": False, "maestros": None, "desperdicio": None, "alcanza": False}
    anchos = [p["ancho"] for p in pedido]
    cortes = np.array(patrones(anchos, maestro))
    # cuantas veces usar cada patron para surtir todo con el menor numero de maestros
    solucion = milp(
        np.ones(len(cortes)),
        constraints=LinearConstraint(cortes.T, [p["rollos"] for p in pedido], np.inf),
        integrality=np.ones(len(cortes)),
        options={"mip_rel_gap": 0},
    )
    maestros = round(solucion.fun)
    pedido_mm = sum(p["ancho"] * p["rollos"] for p in pedido)
    return {
        "factible": True,
        "maestros": maestros,
        "desperdicio": 1 - pedido_mm / (maestros * maestro),
        "alcanza": maestros <= entrada["disponibles"],
    }
