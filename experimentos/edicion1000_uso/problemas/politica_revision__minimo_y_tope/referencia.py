import math


def resolver(entrada):
    media = entrada["demanda_media"]
    sobrante = entrada["costo_sobrante"]
    faltante = entrada["costo_faltante"]
    pedido = entrada["costo_pedido"]
    ancho = 150  # mas que suficiente para medias de hasta 20

    prob = [math.exp(-media)]
    for d in range(1, ancho + 200):
        prob.append(prob[-1] * media / d)

    def costo_cierre(y):
        # costo esperado del cierre si despues de pedir hay y piezas
        existencia = sum((y - d) * prob[d] for d in range(0, y)) if y > 0 else 0.0
        pendiente = media - y + existencia
        return sobrante * existencia + faltante * pendiente

    # visitas[j]: veces que, en un ciclo, el inventario tras revisar queda j piezas abajo del tope
    visitas = [1 / (1 - prob[0])]
    for j in range(1, ancho):
        visitas.append(sum(prob[d] * visitas[j - d] for d in range(1, j + 1)) / (1 - prob[0]))

    base = round(media)
    cierre = {y: costo_cierre(y) for y in range(base - ancho, base + ancho)}
    mejor = None
    for tope in range(base - 40, base + 90):
        numerador = pedido
        duracion = 0.0
        for j in range(0, 100):
            numerador += visitas[j] * cierre[tope - j]
            duracion += visitas[j]
            minimo = tope - j - 1
            costo = numerador / duracion
            if (mejor is None or costo < mejor[2] - 1e-8
                    or (costo <= mejor[2] + 1e-8 and (minimo, tope) < mejor[:2])):
                mejor = (minimo, tope, costo)
    return {"minimo": mejor[0], "tope": mejor[1], "costo_promedio": mejor[2]}
