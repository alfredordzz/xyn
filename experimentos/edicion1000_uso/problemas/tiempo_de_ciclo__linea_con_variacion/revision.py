# Otro camino: Ca2 en forma cerrada (suma ponderada de todo lo de arriba) y espera como t^2/(ta - t), con fracciones.
from fractions import Fraction as F
from math import prod


def revisar(e):
    ta = F(str(e["minutos_entre_entradas"]))
    E = [(F(str(s["minutos"])), F(str(s["variacion"])) ** 2) for s in e["estaciones"]]
    mal = [i + 1 for i, (t, _) in enumerate(E) if t >= ta]
    if mal:
        return {"estable": False, "saturada": mal[0], "esperas": None, "tiempo_total": None, "piezas_en_fila": None, "piezas_en_linea": None}
    u2 = [(t / ta) ** 2 for t, _ in E]
    W = []
    for i, (t, c) in enumerate(E):
        ca = F(str(e["variacion_entradas"])) ** 2 * prod(1 - x for x in u2[:i])
        ca += sum(u2[j] * E[j][1] * prod(1 - x for x in u2[j + 1:i]) for j in range(i))
        W.append((ca + c) * t * t / (2 * (ta - t)))
    fila = [w / ta for w in W]
    return {"estable": True, "saturada": None, "esperas": [float(w) for w in W], "tiempo_total": float(sum(W) + sum(t for t, _ in E)),
            "piezas_en_fila": [float(x) for x in fila], "piezas_en_linea": float(sum(fila) + sum(t / ta for t, _ in E))}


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
