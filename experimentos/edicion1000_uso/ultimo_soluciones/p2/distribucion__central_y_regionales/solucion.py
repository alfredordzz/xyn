def _programar(almacen, demanda):
    inv, lote = almacen["inventario"], almacen["lote"]
    seguridad, plazo = almacen["seguridad"], almacen["plazo"]
    pedidos, cierre, vencido = [0] * len(demanda), [], 0
    for t, d in enumerate(demanda):
        inv -= d
        if inv < seguridad:
            recibo = -((inv - seguridad) // lote) * lote
            inv += recibo
            if t < plazo:
                vencido += recibo
            pedidos[max(t - plazo, 0)] += recibo
        cierre.append(inv)
    return {"pedidos": pedidos, "cierre": cierre, "vencido": vencido}


def resolver(entrada: dict) -> dict:
    regionales = [{"nombre": r["nombre"], **_programar(r, r["demanda"])}
                  for r in entrada["regionales"]]
    demanda = [sum(s) for s in zip(*(r["pedidos"] for r in regionales))]
    central = {"demanda": demanda, **_programar(entrada["central"], demanda)}
    return {
        "regionales": regionales,
        "central": central,
        "factible": all(a["vencido"] == 0 for a in [central, *regionales]),
    }
