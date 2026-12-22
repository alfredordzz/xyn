def resolver(entrada):
    lote = entrada["lote"]
    pedidos = entrada["pedidos"]
    n = len(pedidos)
    inventario = entrada["inventario_inicial"]
    programado, proyectado = [], []
    for pronostico, pedido in zip(entrada["pronostico"], pedidos):
        saldo = inventario - max(pronostico, pedido)
        lotes = (-saldo + lote - 1) // lote if saldo < 0 else 0
        if entrada["lotes_maximos"] is not None:
            lotes = min(lotes, entrada["lotes_maximos"])
        inventario = saldo + lotes * lote
        programado.append(lotes * lote)
        proyectado.append(inventario)

    con_atp = [t for t in range(n) if t == 0 or programado[t] > 0]
    atp = [None] * n
    for k, t in enumerate(con_atp):
        siguiente = con_atp[k + 1] if k + 1 < len(con_atp) else n
        atp[t] = programado[t] - sum(pedidos[t:siguiente])
    atp[0] += entrada["inventario_inicial"]
    for k in range(len(con_atp) - 1, 0, -1):
        t, anterior = con_atp[k], con_atp[k - 1]
        if atp[t] < 0:
            atp[anterior] += atp[t]
            atp[t] = 0
    return {"programado": programado, "inventario_proyectado": proyectado, "atp": atp, "sobrevendido": atp[0] < 0}
