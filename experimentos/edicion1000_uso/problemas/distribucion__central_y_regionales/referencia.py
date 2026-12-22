def programar(almacen, demanda):
    n = len(demanda)
    inventario = almacen["inventario"]
    pedidos = [0] * n
    cierres = []
    vencido = 0
    for t in range(n):
        falta = max(0, almacen["seguridad"] - (inventario - demanda[t]))
        lotes = (falta + almacen["lote"] - 1) // almacen["lote"]
        recibido = lotes * almacen["lote"]
        inventario += recibido - demanda[t]
        cierres.append(inventario)
        if recibido > 0:
            semana = t - almacen["plazo"]
            if semana < 0:
                vencido += recibido
                semana = 0
            pedidos[semana] += recibido
    return {"pedidos": pedidos, "cierre": cierres, "vencido": vencido}


def resolver(entrada):
    regionales = []
    for regional in entrada["regionales"]:
        regionales.append({"nombre": regional["nombre"], **programar(regional, regional["demanda"])})
    demanda_central = [sum(semana) for semana in zip(*(r["pedidos"] for r in regionales))]
    central = {"demanda": demanda_central, **programar(entrada["central"], demanda_central)}
    return {
        "regionales": regionales,
        "central": central,
        "factible": central["vencido"] == 0 and all(r["vencido"] == 0 for r in regionales),
    }
