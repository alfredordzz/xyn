def resolver(entrada: dict) -> dict:
    ordenes = entrada["ordenes"]
    cola = sorted(range(len(ordenes)), key=lambda i: ordenes[i]["semana"])  # estable
    acciones = [{"accion": "cancelar", "semana_nueva": None} for _ in ordenes]
    inventario = entrada["inventario_inicial"]
    recepciones, cierres, netos = [], [], []
    sig = 0
    for semana, req in enumerate(entrada["requerimientos"], 1):
        recibido = 0
        while inventario + recibido < req and sig < len(cola):
            i = cola[sig]
            sig += 1
            recibido += ordenes[i]["cantidad"]
            original = ordenes[i]["semana"]
            accion = ("adelantar" if semana < original
                      else "aplazar" if semana > original else "dejar")
            acciones[i] = {"accion": accion, "semana_nueva": semana}
        saldo = inventario + recibido - req
        inventario = max(saldo, 0)
        recepciones.append(recibido)
        cierres.append(inventario)
        netos.append(max(-saldo, 0))
    return {"recepciones_ajustadas": recepciones, "inventario_cierre": cierres,
            "netos": netos, "acciones": acciones}
