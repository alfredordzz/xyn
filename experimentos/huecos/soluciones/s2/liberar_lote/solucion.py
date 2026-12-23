def es_numero(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v


def resolver(entrada: dict) -> dict:
    avisos = []
    medidas = entrada.get("medidas") or []
    minimo, maximo = entrada["minimo"], entrada["maximo"]
    validas = [m for m in medidas if es_numero(m)]
    fuera = [m for m in validas if not minimo <= m <= maximo]

    if len(validas) < len(medidas):
        avisos.append("hay medidas sin valor numérico")
    # Una muestra incompleta (o vacía) no basta para liberar.
    if not validas or len(validas) < entrada["muestra"]:
        avisos.append(f"muestra incompleta: {len(validas)} de {entrada['muestra']} medidas")

    return {
        "estado": "mal" if fuera or avisos else "bien",
        "fuera_de_limites": fuera,
        "avisos": avisos,
    }
