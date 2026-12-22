def resolver(entrada):
    planeado = entrada["turno"] - sum(entrada["descansos"])
    marcha = planeado - entrada["paros"]
    totales = entrada["piezas_totales"]
    buenas = totales - entrada["piezas_rechazadas"]
    if planeado < 0 or marcha < 0 or buenas < 0:
        return {"valido": False, "tiempo_planeado": None, "tiempo_en_marcha": None, "piezas_buenas": None,
                "disponibilidad": None, "desempeno": None, "calidad": None, "oee": None, "dato_sospechoso": None}
    disponibilidad = marcha / planeado if planeado > 0 else 0
    desempeno = entrada["ciclo_ideal"] * totales / (marcha * 60) if marcha > 0 else 0
    calidad = buenas / totales if totales > 0 else 0
    return {
        "valido": True,
        "tiempo_planeado": planeado,
        "tiempo_en_marcha": marcha,
        "piezas_buenas": buenas,
        "disponibilidad": disponibilidad,
        "desempeno": desempeno,
        "calidad": calidad,
        "oee": disponibilidad * desempeno * calidad,
        "dato_sospechoso": desempeno > 1 + 1e-9,
    }
