def resolver(entrada):
    distancias = entrada["distancias"]
    servicios = entrada["servicios"]
    # mejor[usados] = (atendidos, -distancia) usando las cuadrillas vistas; usados es el conjunto de servicios tomados
    mejor = {frozenset(): 0}
    for renglon in distancias:
        siguiente = dict(mejor)
        for usados, distancia in mejor.items():
            for servicio in range(servicios):
                if renglon[servicio] is None or servicio in usados:
                    continue
                nuevo = usados | {servicio}
                total = distancia + renglon[servicio]
                if nuevo not in siguiente or total < siguiente[nuevo]:
                    siguiente[nuevo] = total
        mejor = siguiente
    atendidos = max(len(usados) for usados in mejor)
    distancia = min(d for usados, d in mejor.items() if len(usados) == atendidos)
    return {
        "atendidos": atendidos,
        "sin_atender": servicios - atendidos,
        "distancia_total": distancia * entrada["viajes"],
        "completo": atendidos == servicios,
    }
