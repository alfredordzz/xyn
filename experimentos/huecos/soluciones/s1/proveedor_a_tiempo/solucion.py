from datetime import date
from fractions import Fraction


def resolver(entrada: dict) -> dict:
    hoy = date.fromisoformat(entrada["hoy"])
    a_tiempo, tarde, pendientes = [], [], []
    for p in entrada["pedidos"]:
        prometida = date.fromisoformat(p["prometida"])
        recibida = date.fromisoformat(p["recibida"]) if p.get("recibida") else None
        if recibida is not None and recibida <= hoy:
            (a_tiempo if recibida <= prometida else tarde).append(p["folio"])
        elif prometida < hoy:
            tarde.append(p["folio"])  # no ha llegado y ya venció
        else:
            pendientes.append(p["folio"])  # aún no vence: no cuenta
    total = len(a_tiempo) + len(tarde)
    salida = {"tarde": tarde, "pendientes": pendientes}
    if total == 0:
        return {"estado": "bien", "parte_a_tiempo": None,
                "aviso": "Todavía no hay pedidos que evaluar", **salida}
    parte = Fraction(len(a_tiempo), total)
    cumple = parte >= Fraction(str(entrada["meta"]))
    return {"estado": "bien" if cumple else "mal",
            "parte_a_tiempo": float(parte), **salida}
