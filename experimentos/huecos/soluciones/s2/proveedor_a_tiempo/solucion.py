from datetime import date
from fractions import Fraction


def fecha(texto):
    return date.fromisoformat(texto[:10]) if texto else None


def resolver(entrada: dict) -> dict:
    hoy = fecha(entrada["hoy"])
    a_tiempo, tarde, pendientes, avisos = [], [], [], []
    for p in entrada["pedidos"]:
        prometida, recibida = fecha(p["prometida"]), fecha(p.get("recibida"))
        if recibida and recibida > hoy:
            avisos.append(f"pedido {p.get('folio')}: recibida posterior a hoy, se toma como no recibido")
            recibida = None
        if recibida:
            (a_tiempo if recibida <= prometida else tarde).append(p.get("folio"))
        elif prometida < hoy:
            tarde.append(p.get("folio"))  # ya venció y no ha llegado
        else:
            pendientes.append(p.get("folio"))  # aún puede llegar a tiempo: no se evalúa

    evaluados = len(a_tiempo) + len(tarde)
    if evaluados:
        parte = Fraction(len(a_tiempo), evaluados)
        cumple = parte >= Fraction(str(entrada["meta"]))
    else:
        parte, cumple = None, False
        avisos.append("no hay pedidos que evaluar")
    return {
        "estado": "bien" if cumple else "mal",
        "parte_a_tiempo": None if parte is None else float(parte),
        "tarde": tarde,
        "pendientes": pendientes,
        "avisos": avisos,
    }
