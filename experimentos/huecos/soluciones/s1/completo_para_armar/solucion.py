from fractions import Fraction


def _f(x):
    return Fraction(str(x))


def resolver(entrada: dict) -> dict:
    orden = entrada["orden"]
    necesario = {}
    for r in entrada["lista_de_materiales"]:
        if r["producto"] == orden["producto"]:
            c = r["componente"]
            necesario[c] = necesario.get(c, 0) + _f(r["cantidad"]) * _f(orden["piezas"])
    if not necesario:
        return {"estado": "mal", "faltantes": {},
                "aviso": "El producto no tiene lista de materiales"}
    # Solo cuenta lo disponible; otra situación (retenido, etc.) no se puede usar.
    hay = {}
    for r in entrada["inventario"]:
        if str(r.get("situacion", "")).strip().lower() == "disponible":
            hay[r["componente"]] = hay.get(r["componente"], 0) + _f(r["piezas"])
    faltantes = {c: float(n - hay.get(c, 0))
                 for c, n in necesario.items() if hay.get(c, 0) < n}
    return {"estado": "mal" if faltantes else "bien", "faltantes": faltantes}
