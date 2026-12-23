def _programar(alm, demanda):
    inv, lote, seg, plazo = (alm[k] for k in ("inventario", "lote", "seguridad", "plazo"))
    pedidos, cierre, vencido = [0] * len(demanda), [], 0
    for t, d in enumerate(demanda):
        inv -= d
        if inv < seg:
            recibe = -((inv - seg) // lote) * lote  # lotes completos hacia arriba
            inv += recibe
            if t < plazo:
                vencido += recibe
            pedidos[max(t - plazo, 0)] += recibe
        cierre.append(inv)
    return {"pedidos": pedidos, "cierre": cierre, "vencido": vencido}


def resolver(entrada: dict) -> dict:
    regionales = [{"nombre": r["nombre"], **_programar(r, r["demanda"])} for r in entrada["regionales"]]
    demanda = [sum(s) for s in zip(*(r["pedidos"] for r in regionales))]
    central = {"demanda": demanda, **_programar(entrada["central"], demanda)}
    return {
        "regionales": regionales,
        "central": central,
        "factible": all(a["vencido"] == 0 for a in [central, *regionales]),
    }
