def resolver(entrada: dict) -> dict:
    lote, tope = entrada["lote"], entrada["lotes_maximos"]
    pedidos = entrada["pedidos"]
    inventario = entrada["inventario_inicial"]
    programado, proyectado = [], []
    for pron, ped in zip(entrada["pronostico"], pedidos):
        saldo = inventario - max(pron, ped)
        lotes = -(saldo // lote) if saldo < 0 else 0
        if tope is not None:
            lotes = min(lotes, tope)
        programado.append(lotes * lote)
        inventario = saldo + lotes * lote
        proyectado.append(inventario)

    n = len(pedidos)
    atp = [None] * n
    con_atp = [t for t in range(n) if t == 0 or programado[t] > 0]
    for t, fin in zip(con_atp, con_atp[1:] + [n]):
        atp[t] = programado[t] - sum(pedidos[t:fin])
    atp[0] += entrada["inventario_inicial"]
    for previo, t in reversed(list(zip(con_atp, con_atp[1:]))):
        if atp[t] < 0:
            atp[previo] += atp[t]
            atp[t] = 0
    return {"programado": programado, "inventario_proyectado": proyectado,
            "atp": atp, "sobrevendido": atp[0] < 0}
