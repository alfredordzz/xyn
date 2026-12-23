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
    horas = {}
    for c in lista(entrada, "centros", dudas):
        k = clave(c.get("nombre"))
        h = numero(c.get("horas"))
        if k is None:
            dudas.append("centro sin nombre")
        elif k in horas:
            dudas.append(f"centro repetido: {c['nombre']}")
            horas[k] = None
        else:
            horas[k] = h
            if h is None:
                dudas.append(f"centro {c['nombre']}: horas faltantes o inválidas")

    ordenes = lista(entrada, "ordenes", dudas)
    dobles = repetidos(ordenes)
    minutos = dict.fromkeys(horas, Fraction(0))
    for o in ordenes:
        folio, centro = clave(o.get("folio")), clave(o.get("centro"))
        piezas = numero(o.get("piezas"), estricto=True, entero=True)
        ritmo = numero(o.get("minutos_por_pieza"), estricto=True)
        if folio is None:
            dudas.append("orden sin folio")
        elif folio in dobles:
            dudas.append(f"folio repetido: {o['folio']}")
        elif centro not in horas:
            dudas.append(f"orden {o['folio']}: centro faltante o desconocido")
        elif piezas is None or ritmo is None:
            dudas.append(f"orden {o['folio']}: piezas o minutos faltantes o inválidos")
        else:
            minutos[centro] += piezas * ritmo

    pasados = [k for k, h in horas.items() if h is not None and minutos[k] > h * 60]
    return respuesta(bool(pasados), dudas, centros_pasados=pasados)
