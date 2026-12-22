# Otro camino: cuenta acumulada con fracciones, sin arrastrar el inventario semana a semana.
import math
from fractions import Fraction


def revisar(e):
    n = len(e["brutos"])
    base = e["inventario_inicial"] - e["apartado"]
    rec, netos, cierres = [0] * n, [], []
    for t in range(n):
        sin_nada = base + sum(e["recepciones_programadas"][:t + 1]) - sum(e["brutos"][:t + 1]) + sum(rec[:t])
        falta = e["inventario_seguridad"] - sin_nada
        netos.append(falta if falta > 0 else 0)
        while sin_nada + rec[t] < e["inventario_seguridad"]:
            rec[t] += e["lote"]
        cierres.append(sin_nada + rec[t])
    r = Fraction(str(e["rendimiento"]))
    piezas = [math.floor(Fraction(x) / r + Fraction(1, 2)) for x in rec]
    p = e["plazo"]
    tarde = [t + 1 for t in range(n) if rec[t] and t < p]
    return {"netos": netos, "recepciones_planeadas": rec, "inventario_cierre": cierres,
            "lanzamientos": [piezas[t + p] if t + p < n else 0 for t in range(n)],
            "lanzamiento_vencido": sum(piezas[t - 1] for t in tarde), "semanas_sin_tiempo": tarde, "factible": tarde == []}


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
