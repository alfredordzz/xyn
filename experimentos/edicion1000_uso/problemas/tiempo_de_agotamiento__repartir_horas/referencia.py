import math


def resolver(entrada):
    articulos = entrada["articulos"]
    participan = list(range(len(articulos)))
    planes = [0.0] * len(articulos)
    while True:
        inventario = sum(articulos[i]["inventario"] * articulos[i]["horas_por_pieza"] for i in participan)
        pronostico = sum(articulos[i]["pronostico"] * articulos[i]["horas_por_pieza"] for i in participan)
        if pronostico == 0:
            n = len(articulos)
            return {"tiempo_agotamiento": None, "plan_piezas": [0] * n, "plan_horas": [0.0] * n, "excluidos": [], "alcanza": True}
        tiempo = (entrada["horas_disponibles"] + inventario - pronostico) / pronostico
        negativos = []
        for i in participan:
            planes[i] = articulos[i]["pronostico"] * (1 + tiempo) - articulos[i]["inventario"]
            if planes[i] < -1e-9:
                negativos.append(i)
        if not negativos:
            break
        for i in negativos:
            participan.remove(i)
            planes[i] = 0.0
    return {
        "tiempo_agotamiento": tiempo,
        "plan_piezas": [math.floor(plan + 0.5 + 1e-9) for plan in planes],
        "plan_horas": [plan * articulo["horas_por_pieza"] for plan, articulo in zip(planes, articulos)],
        "excluidos": [articulos[i]["nombre"] for i in range(len(articulos)) if i not in participan],
        "alcanza": tiempo >= 0,
    }
