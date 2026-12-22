import math


def resolver(entrada):
    demanda = entrada["demanda"]
    mantener = entrada["costo_mantener"]
    pedido = entrada["costo_pedido"]
    if sum(demanda) == 0:
        lote = 0
    elif mantener == 0:
        lote = None
    else:
        promedio = sum(demanda) / len(demanda)
        lote = math.floor(math.sqrt(2 * pedido * promedio / mantener) + 0.5)
    inventario = entrada["inventario_inicial"]
    llegadas, cierres = [], []
    for t, cantidad in enumerate(demanda):
        llegada = 0
        if inventario < cantidad:
            if lote is None:
                llegada = sum(demanda[t:]) - inventario
            else:
                llegada = max(lote, cantidad - inventario)
        inventario += llegada - cantidad
        llegadas.append(llegada)
        cierres.append(inventario)
    costo_pedidos = pedido * sum(1 for x in llegadas if x > 0)
    costo_mantener = mantener * sum(cierres)
    return {
        "lote": lote,
        "llegadas": llegadas,
        "inventario_cierre": cierres,
        "costo_pedidos": costo_pedidos,
        "costo_mantener": costo_mantener,
        "costo_total": costo_pedidos + costo_mantener,
    }
