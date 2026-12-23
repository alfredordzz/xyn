from fractions import Fraction
from math import ceil

import pulp


def exacto(x):
    return {k: exacto(v) for k, v in x.items()} if isinstance(x, dict) else [exacto(v) for v in x] if isinstance(x, list) else Fraction(str(x)) if isinstance(x, float) else x


def maestro(e):
    P, C, R, T = e["productos"], e["centros"], e["rutas"], range(e["semanas"])
    m = pulp.LpProblem("plan", pulp.LpMinimize)
    claves = [(p["nombre"], t) for p in P for t in T]
    x, y = pulp.LpVariable.dicts("x", claves, 0, cat="Integer"), pulp.LpVariable.dicts("y", claves, cat="Binary")
    sobra, debe = pulp.LpVariable.dicts("s", claves, 0), pulp.LpVariable.dicts("d", claves, 0)
    extra = {(c["nombre"], t): pulp.LpVariable(f"e_{i}_{t}", 0, float(c["extra"])) for i, c in enumerate(C) for t in T}
    m += pulp.lpSum(float(p["costo_mantener"]) * sobra[p["nombre"], t] + float(p["costo_tarde"]) * debe[p["nombre"], t] for p in P for t in T) + pulp.lpSum(float(c["costo_extra"]) * extra[c["nombre"], t] for c in C for t in T)
    for p in P:
        for t in T:
            k = p["nombre"], t
            m += x[k] <= p["maximo"] * y[k]
            m += sobra[k] - debe[k] == p["inventario"] + pulp.lpSum(x[p["nombre"], s] for s in range(t + 1)) - sum(p["demanda"][:t + 1])
    for c in C:
        for t in T:
            m += pulp.lpSum(float(r["por_pieza"]) * x[r["articulo"], t] + float(r["preparar"]) * y[r["articulo"], t] for r in R if r["centro"] == c["nombre"] and (r["articulo"], t) in x) <= float(c["horas"][t] or 0) + extra[c["nombre"], t]
    if m.solve(pulp.PULP_CBC_CMD(msg=False, gapRel=0)) != pulp.LpStatusOptimal:
        raise RuntimeError("sin plan óptimo")
    return {p["nombre"]: [round(x[p["nombre"], t].value()) for t in T] for p in P}, pulp.value(m.objective) or 0


def componentes(e, lanza):
    lanza, salida, n = dict(lanza), [], e["semanas"]
    for c in e["componentes"]:
        inv, recibir, cierre, lanzar, vencido = c["inventario"], [], [], [0] * n, 0
        for t in range(n):
            pide = sum(s["cantidad"] * lanza[s["padre"]][t] for s in e["estructura"] if s["hijo"] == c["nombre"])
            inv += c["recibos"][t] - pide
            rec = ceil(Fraction(max(0, c["seguridad"] - inv)) / c["lote"]) * c["lote"]
            inv += rec
            piezas = ceil(rec / Fraction(c["rendimiento"]))
            lanzar[max(0, t - c["plazo"])] += piezas
            vencido += piezas if t < c["plazo"] else 0
            recibir.append(rec)
            cierre.append(inv)
        lanza[c["nombre"]] = lanzar
        salida.append({"nombre": c["nombre"], "recibir": recibir, "cierre": cierre, "lanzar": lanzar, "vencido": vencido})
    return salida, lanza


def carga(e, lanza):
    salida = []
    for c in e["centros"]:
        horas = [sum(r["por_pieza"] * lanza[r["articulo"]][t] + (r["preparar"] if lanza[r["articulo"]][t] else 0) for r in e["rutas"] if r["centro"] == c["nombre"]) for t in range(e["semanas"])]
        salida.append({"nombre": c["nombre"], "carga": horas, "estado": ["no se sabe" if h is None else "excede" if x > h + c["extra"] else "bien" for x, h in zip(horas, c["horas"])]})
    return salida


def compras(e, lanza):
    salida = []
    for c in e["componentes"]:
        total = sum(lanza[c["nombre"]])
        ofertas = [(o["cargo"] + o["precio"] * max(total, o["minimo"]), o["proveedor"]) for o in e["ofertas"] if o["componente"] == c["nombre"]]
        if ofertas and total:
            costo, proveedor = min(ofertas, key=lambda o: o[0])
            salida.append({"componente": c["nombre"], "proveedor": proveedor, "costo": costo})
    return salida


def embarques(e, producir):
    n = e["semanas"]
    libre = {p["nombre"]: [p["inventario"] + sum(producir[p["nombre"]][:t + 1]) for t in range(n)] for p in e["productos"]}
    tarimas = [e["camiones"] * e["tarimas_por_camion"]] * n
    sale = {}
    for i, q in sorted(enumerate(e["pedidos"]), key=lambda q: q[1]["semana"]):
        ocupa, hay = ceil(Fraction(q["piezas"], q["por_tarima"])), libre[q["producto"]]
        sale[i] = next((t + 1 for t in range(q["semana"] - 1, n) if min(hay[t:]) >= q["piezas"] and tarimas[t] >= ocupa), None)
        if sale[i]:
            tarimas[sale[i] - 1] -= ocupa
            for t in range(sale[i] - 1, n):
                hay[t] -= q["piezas"]
    return [{"folio": q["folio"], "semana": sale[i]} for i, q in enumerate(e["pedidos"])]


def resolver(entrada):
    e = exacto(entrada)
    producir, costo = maestro(e)
    comp, lanza = componentes(e, producir)
    centros, envios = carga(e, lanza), embarques(e, producir)
    return {
        "producir": producir, "costo_plan": costo, "materiales": comp, "cargas": centros, "compras": compras(e, lanza), "embarques": envios,
        "firme": not any(c["vencido"] for c in comp) and all(s == "bien" for c in centros for s in c["estado"]) and all(s["semana"] == q["semana"] for s, q in zip(envios, e["pedidos"])),
    }
