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


A_KG = {
    "kg": Fraction(1),
    "lb": Fraction("0.45359237"),
    "lbs": Fraction("0.45359237"),
    "t": Fraction(1000),
}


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
    tope = numero(entrada.get("tope_kg"), estricto=True)
    if tope is None:
        dudas.append("tope_kg faltante o inválido")
    tarimas = lista(entrada, "tarimas", dudas)
    dobles = repetidos(tarimas)
    total = Fraction(0)
    for t in tarimas:
        folio = clave(t.get("folio"))
        peso = numero(t.get("peso"), estricto=True)
        factor = A_KG.get(clave(t.get("unidad")))
        if folio is None:
            dudas.append("tarima sin folio")
        elif folio in dobles:
            dudas.append(f"folio repetido: {t['folio']}")
        elif peso is None:
            dudas.append(f"tarima {t['folio']}: peso faltante o inválido")
        elif factor is None:
            dudas.append(f"tarima {t['folio']}: unidad faltante o desconocida")
        else:
            total += peso * factor
    # Lo dudoso solo puede sumar: si lo seguro ya pasa del tope, es mal.
    return respuesta(tope is not None and total > tope, dudas, peso_seguro_kg=float(total))
