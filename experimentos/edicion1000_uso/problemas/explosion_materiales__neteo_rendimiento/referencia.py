from decimal import Decimal, ROUND_HALF_UP


def resolver(entrada):
    lote = entrada["lote"]
    plazo = entrada["plazo"]
    rendimiento = Decimal(str(entrada["rendimiento"]))
    n = len(entrada["brutos"])
    inventario = entrada["inventario_inicial"] - entrada["apartado"]
    netos, recepciones, cierres = [], [], []
    lanzamientos = [0] * n
    vencido = 0
    sin_tiempo = []
    for t in range(n):
        disponible = inventario + entrada["recepciones_programadas"][t]
        neto = max(0, entrada["brutos"][t] + entrada["inventario_seguridad"] - disponible)
        lotes = (neto + lote - 1) // lote
        recepcion = lotes * lote
        inventario = disponible + recepcion - entrada["brutos"][t]
        netos.append(neto)
        recepciones.append(recepcion)
        cierres.append(inventario)
        if recepcion > 0:
            piezas = int((Decimal(recepcion) / rendimiento).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            if t - plazo >= 0:
                lanzamientos[t - plazo] = piezas
            else:
                vencido += piezas
                sin_tiempo.append(t + 1)
    return {
        "netos": netos,
        "recepciones_planeadas": recepciones,
        "inventario_cierre": cierres,
        "lanzamientos": lanzamientos,
        "lanzamiento_vencido": vencido,
        "semanas_sin_tiempo": sin_tiempo,
        "factible": not sin_tiempo,
    }
