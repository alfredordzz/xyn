# Otro camino: OEE directo (minutos ideales de las piezas buenas / tiempo planeado); los factores por minutos perdidos.
def revisar(e):
    plan = e["turno"]
    for d in e["descansos"]:
        plan -= d
    ideal = e["piezas_totales"] * e["ciclo_ideal"] / 60
    if plan < 0 or e["paros"] > plan or e["piezas_rechazadas"] > e["piezas_totales"]:
        return dict.fromkeys(("tiempo_planeado", "tiempo_en_marcha", "piezas_buenas", "disponibilidad", "desempeno", "calidad", "oee", "dato_sospechoso"), None) | {"valido": False}
    marcha = plan - e["paros"]
    hay = marcha > 0 and e["piezas_totales"] > 0
    malas = e["piezas_rechazadas"]
    return {"valido": True, "tiempo_planeado": plan, "tiempo_en_marcha": marcha, "piezas_buenas": e["piezas_totales"] - malas,
            "disponibilidad": 1 - e["paros"] / plan if plan else 0, "desempeno": 1 - (marcha - ideal) / marcha if marcha else 0,
            "calidad": 1 - malas / e["piezas_totales"] if e["piezas_totales"] else 0,
            "oee": (e["piezas_totales"] - malas) * e["ciclo_ideal"] / 60 / plan if hay else 0,
            "dato_sospechoso": bool(marcha and ideal > marcha * (1 + 1e-9))}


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
