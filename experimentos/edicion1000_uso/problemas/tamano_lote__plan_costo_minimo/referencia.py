def resolver(entrada):
    demanda = entrada["demanda"]
    capacidad = entrada["capacidad"]
    mantener = entrada["costo_mantener"]

    if capacidad is not None:
        acumulada = 0
        for t, cantidad in enumerate(demanda, start=1):
            acumulada += cantidad
            if acumulada > entrada["inventario_inicial"] + capacidad * t:
                return {"factible": False, "costo_minimo": None, "primer_periodo_sin_cubrir": t}

    # mejor[i] = costo minimo de llegar al inicio del periodo con i piezas
    mejor = {entrada["inventario_inicial"]: 0}
    pendiente = sum(demanda)
    for t, cantidad in enumerate(demanda):
        siguiente = {}
        for inventario, costo in mejor.items():
            # nunca conviene tener mas de lo que falta por entregar
            tope = max(0, pendiente - inventario)
            if capacidad is not None:
                tope = min(tope, capacidad)
            for lote in range(max(0, cantidad - inventario), tope + 1):
                cierre = inventario + lote - cantidad
                nuevo = costo + cierre * mantener
                if lote > 0:
                    nuevo += entrada["costo_preparar"][t]
                if cierre not in siguiente or nuevo < siguiente[cierre]:
                    siguiente[cierre] = nuevo
        mejor = siguiente
        pendiente -= cantidad
    return {"factible": True, "costo_minimo": min(mejor.values()), "primer_periodo_sin_cubrir": None}
