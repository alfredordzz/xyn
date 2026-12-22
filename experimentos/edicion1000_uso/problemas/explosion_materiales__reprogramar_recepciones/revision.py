# Otro camino: con acumulados. La orden k hace falta en la primera semana cuyo
# requerimiento acumulado pasa de inventario + ordenes anteriores.
def revisar(e):
    req = e["requerimientos"]
    acum = [sum(req[:t + 1]) for t in range(len(req))]
    orden = [i for _, i in sorted((o["semana"], i) for i, o in enumerate(e["ordenes"]))]
    cubierto = e["inventario_inicial"]
    nueva = {}
    for i in orden:
        nueva[i] = next((t + 1 for t, a in enumerate(acum) if a > cubierto), None)
        cubierto += e["ordenes"][i]["cantidad"]
    rec = [sum(e["ordenes"][i]["cantidad"] for i in nueva if nueva[i] == t + 1) for t in range(len(req))]
    cierre = [max(0, e["inventario_inicial"] + sum(rec[:t + 1]) - acum[t]) for t in range(len(req))]
    descubierto = [max(0, a - cubierto) for a in acum]
    netos = [d - (descubierto[t - 1] if t else 0) for t, d in enumerate(descubierto)]
    signo = lambda i: "cancelar" if nueva[i] is None else ["dejar", "aplazar", "adelantar"][(nueva[i] > e["ordenes"][i]["semana"]) - (nueva[i] < e["ordenes"][i]["semana"])]
    return {"recepciones_ajustadas": rec, "inventario_cierre": cierre, "netos": netos,
            "acciones": [{"accion": signo(i), "semana_nueva": nueva[i]} for i in range(len(e["ordenes"]))]}


def iguales(a, b, tol):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str) or isinstance(b, str):
        return type(a) is type(b) and a == b
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(iguales(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(iguales(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


if __name__ == "__main__":
    import json, pathlib, sys
    aqui = pathlib.Path(__file__).parent
    sys.path.insert(0, str(aqui))
    from referencia import resolver
    malos = 0
    casos = json.loads((aqui / "casos.json").read_text())
    for c in casos:
        ok_ref = iguales(resolver(c["entrada"]), c["salida"], c["tolerancia"])
        ok_rev = iguales(revisar(c["entrada"]), c["salida"], c["tolerancia"])
        if not (ok_ref and ok_rev):
            malos += 1
            print("FALLA", c["nombre"], "referencia:", ok_ref, "revision:", ok_rev)
    print(f"{len(casos) - malos} de {len(casos)} casos pasan referencia y revision")
    sys.exit(1 if malos else 0)
