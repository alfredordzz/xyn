def resolver(entrada):
    ordenes = entrada["ordenes"]
    cola = sorted(range(len(ordenes)), key=lambda i: (ordenes[i]["semana"], i))
    semana_nueva = [None] * len(ordenes)
    inventario = entrada["inventario_inicial"]
    recepciones, cierres, netos = [], [], []
    for semana, requerido in enumerate(entrada["requerimientos"], start=1):
        recibido = 0
        while inventario + recibido < requerido and cola:
            i = cola.pop(0)
            recibido += ordenes[i]["cantidad"]
            semana_nueva[i] = semana
        neto = max(0, requerido - inventario - recibido)
        inventario = max(0, inventario + recibido - requerido)
        recepciones.append(recibido)
        cierres.append(inventario)
        netos.append(neto)
    acciones = []
    for orden, nueva in zip(ordenes, semana_nueva):
        if nueva is None:
            accion = "cancelar"
        elif nueva < orden["semana"]:
            accion = "adelantar"
        elif nueva > orden["semana"]:
            accion = "aplazar"
        else:
            accion = "dejar"
        acciones.append({"accion": accion, "semana_nueva": nueva})
    return {"recepciones_ajustadas": recepciones, "inventario_cierre": cierres, "netos": netos, "acciones": acciones}
