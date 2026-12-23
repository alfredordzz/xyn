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


def respuesta(mal, dudas, **extra):
    """mal solo si es seguro; con dudas nunca bien."""
    estado = "mal" if mal else "no_se_sabe" if dudas else "bien"
    return {"estado": estado, "dudas": dudas, **extra}


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["entrada ilegible"])
    dudas = []
    if clave(entrada.get("lote")) is None:
        dudas.append("falta lote")
    piezas = numero(entrada.get("piezas"), estricto=True, entero=True)
    muestra = numero(entrada.get("muestra"), estricto=True, entero=True)
    if piezas is None or muestra is None:
        dudas.append("piezas o muestra faltantes o inválidas")
    elif muestra > piezas:
        dudas.append("la muestra es mayor que el lote")

    minimo = numero(entrada.get("minimo"), minimo=None)
    maximo = numero(entrada.get("maximo"), minimo=None)
    limites = minimo is not None and maximo is not None and minimo <= maximo
    if not limites:
        dudas.append("mínimo o máximo faltantes, inválidos o cruzados")

    crudas = entrada.get("medidas")
    crudas = crudas if isinstance(crudas, list) else []
    medidas = [m for m in (numero(x, minimo=None) for x in crudas) if m is not None]
    if not crudas:
        dudas.append("faltan medidas")
    elif len(medidas) != len(crudas):
        dudas.append("hay medidas ilegibles")
    if muestra is not None and len(crudas) != muestra:
        dudas.append(f"hay {len(crudas)} medidas y la muestra es de {int(muestra)}")

    fuera = [float(m) for m in medidas if not minimo <= m <= maximo] if limites else []
    return respuesta(bool(fuera), dudas, fuera=fuera)
