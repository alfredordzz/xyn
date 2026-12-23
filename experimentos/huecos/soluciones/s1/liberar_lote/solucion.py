def resolver(entrada: dict) -> dict:
    medidas = [m for m in entrada["medidas"] if m is not None]
    fuera = [m for m in medidas
             if not entrada["minimo"] <= m <= entrada["maximo"]]
    # Con la muestra incompleta (o sin medidas) no se puede liberar.
    faltan = max(entrada["muestra"], 1) - len(medidas)
    return {
        "estado": "mal" if fuera or faltan > 0 else "bien",
        "fuera_de_rango": fuera,
        "medidas_faltantes": max(faltan, 0),
    }
