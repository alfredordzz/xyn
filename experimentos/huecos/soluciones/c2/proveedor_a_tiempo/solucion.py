from datetime import date
from fractions import Fraction
import math


def numero(x, minimo=0, estricto=False, entero=False):
    """Fraction exacta si x es un número válido; None si falta o no sirve."""
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        return None
    n = Fraction(str(x))
    if minimo is not None and (n < minimo or (estricto and n == minimo)):
        return None
    if entero and n.denominator != 1:
        return None
    return n


def clave(x):
    """Texto comparable de un nombre o folio; None si falta."""
    if isinstance(x, bool) or not isinstance(x, (str, int)):
        return None
    return " ".join(str(x).split()).casefold() or None


def lista(entrada, llave, dudas, vacia=False):
    """Renglones válidos de una lista; lo que falte se anota en dudas."""
    filas = entrada.get(llave)
    if not isinstance(filas, list) or (not filas and not vacia):
        dudas.append(f"falta {llave}")
        return []
    buenas = [f for f in filas if isinstance(f, dict)]
    if len(buenas) != len(filas):
        dudas.append(f"{llave}: hay renglones ilegibles")
    return buenas


def respuesta(mal, dudas, **extra):
    """mal solo si es seguro; con dudas nunca bien."""
    estado = "mal" if mal else "no_se_sabe" if dudas else "bien"
    return {"estado": estado, "dudas": dudas, **extra}


def fecha(x):
    try:
        return date.fromisoformat(x) if isinstance(x, str) and len(x) == 10 else None
    except ValueError:
        return None


def repetidos(filas):
    vistos, dobles = set(), set()
    for f in filas:
        k = clave(f.get("folio"))
        (dobles if k in vistos else vistos).add(k)
    return dobles


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["entrada ilegible"])
    dudas = []
    hoy = fecha(entrada.get("hoy"))
    if hoy is None:
        dudas.append("hoy faltante o inválido")
    meta = numero(entrada.get("meta"), estricto=True)
    if meta is None or meta > 1:
        dudas.append("meta faltante o fuera de 0 a 1")
        meta = None
    pedidos = lista(entrada, "pedidos", dudas)
    if hoy is None or meta is None:
        return respuesta(False, dudas)

    dobles = repetidos(pedidos)
    a_tiempo = tarde = pendientes = inciertos = 0
    for p in pedidos:
        folio = clave(p.get("folio"))
        prometida, recibida = fecha(p.get("prometida")), fecha(p.get("recibida"))
        sin_recibir = "recibida" in p and p["recibida"] is None
        problema = None
        if folio is None:
            problema = "pedido sin folio"
        elif folio in dobles:
            problema = f"folio repetido: {p['folio']}"
        elif prometida is None:
            problema = f"pedido {p['folio']}: prometida faltante o inválida"
        elif recibida is None and not sin_recibir:
            problema = f"pedido {p['folio']}: recibida faltante o inválida"
        elif recibida is not None and recibida > hoy:
            problema = f"pedido {p['folio']}: recibida después de hoy"
        if problema:
            dudas.append(problema)
            inciertos += 1
        elif sin_recibir:
            # Vencido sin recibir es tarde; si aún no vence, no cuenta.
            if prometida < hoy:
                tarde += 1
            else:
                pendientes += 1
        elif recibida <= prometida:
            a_tiempo += 1
        else:
            tarde += 1

    evaluados = a_tiempo + tarde
    if not evaluados and not dudas:
        dudas.append("ningún pedido se puede evaluar todavía")
    # Es mal seguro solo si ni con todo lo incierto a tiempo se llega a la meta.
    mal = evaluados > 0 and a_tiempo + inciertos < meta * (evaluados + inciertos)
    # Un renglón ilegible también podría ser un pedido a tiempo.
    if len(pedidos) != len(entrada["pedidos"] if isinstance(entrada.get("pedidos"), list) else []):
        mal = False
    return respuesta(mal, dudas, a_tiempo=a_tiempo, tarde=tarde, pendientes=pendientes)
