def resolver(entrada):
    historia = entrada["historia"]
    temporadas = len(entrada["capacidad"])
    imposible = {"valido": False, "indices": None, "pronostico": None, "falta_capacidad": None}
    promedios = []
    for s in range(temporadas):
        datos = [anio[s] for anio in historia if anio[s] is not None]
        if not datos:
            return imposible
        promedios.append(sum(datos) / len(datos))
    general = sum(promedios) / temporadas
    if general == 0:
        return imposible
    indices = [promedio / general for promedio in promedios]
    pronostico = [entrada["total_anual"] / temporadas * indice for indice in indices]
    falta = []
    for cantidad, capacidad in zip(pronostico, entrada["capacidad"]):
        falta.append(0 if capacidad is None else max(0, cantidad - capacidad))
    return {"valido": True, "indices": indices, "pronostico": pronostico, "falta_capacidad": falta}
