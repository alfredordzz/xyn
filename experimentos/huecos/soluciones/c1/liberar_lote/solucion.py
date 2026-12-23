from fractions import Fraction
from math import isfinite

NO_SE_SABE = "no se sabe"


def numero(valor, minimo=None, mayor_que=None, entero=False):
    """Fraction exacta, o None si no es un número utilizable."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    if not isfinite(valor):
        return None
    n = Fraction(str(valor))
    if minimo is not None and n < minimo:
        return None
    if mayor_que is not None and n <= mayor_que:
        return None
    if entero and n.denominator != 1:
        return None
    return n


def clave(valor):
    """Nombre o folio comparable, o None si falta."""
    if isinstance(valor, bool) or not isinstance(valor, (str, int)):
        return None
    return " ".join(str(valor).split()).casefold() or None


def respuesta(falla, dudas, **extra):
    """falla: ya es seguro que no cumple, aun con las dudas."""
    estado = "mal" if falla else NO_SE_SABE if dudas else "bien"
    return {"estado": estado, "dudas": dudas, **extra}


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["la entrada no es un objeto"])
    dudas = []
    if clave(entrada.get("lote")) is None:
        dudas.append("falta el lote")
    piezas = numero(entrada.get("piezas"), minimo=1, entero=True)
    muestra = numero(entrada.get("muestra"), minimo=1, entero=True)
    minimo, maximo = numero(entrada.get("minimo")), numero(entrada.get("maximo"))
    if piezas is None or muestra is None:
        dudas.append("piezas o muestra faltan o son inválidas")
    elif muestra > piezas:
        dudas.append("la muestra es mayor que el lote")
    limites = minimo is not None and maximo is not None and minimo <= maximo
    if not limites:
        dudas.append("los límites faltan o están invertidos")

    medidas = entrada.get("medidas")
    if not isinstance(medidas, list):
        dudas.append("falta la lista medidas")
        medidas = []
    if muestra is not None and len(medidas) != muestra:
        dudas.append(f"se esperaban {muestra} medidas y hay {len(medidas)}")
    fuera = []
    for medida in medidas:
        n = numero(medida)
        if n is None:
            dudas.append("hay una medida vacía o ilegible")
        elif limites and not minimo <= n <= maximo:
            fuera.append(medida)
    return respuesta(bool(fuera), dudas, fuera_de_limites=fuera)
