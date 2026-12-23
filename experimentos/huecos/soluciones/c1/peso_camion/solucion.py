from collections import Counter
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


def filas(entrada, llave, dudas, vacia=False):
    """Renglones que son objetos; anota lo que falte."""
    lista = entrada.get(llave)
    if not isinstance(lista, list):
        dudas.append(f"falta la lista {llave}")
        return []
    if not lista and not vacia:
        dudas.append(f"la lista {llave} está vacía")
    buenas = [f for f in lista if isinstance(f, dict)]
    if len(buenas) != len(lista):
        dudas.append(f"hay renglones ilegibles en {llave}")
    return buenas


def respuesta(falla, dudas, **extra):
    """falla: ya es seguro que no cumple, aun con las dudas."""
    estado = "mal" if falla else NO_SE_SABE if dudas else "bien"
    return {"estado": estado, "dudas": dudas, **extra}


KG_POR_UNIDAD = {
    "kg": Fraction(1),
    "g": Fraction(1, 1000),
    "t": Fraction(1000),
    "lb": Fraction("0.45359237"),
    "lbs": Fraction("0.45359237"),
}


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["la entrada no es un objeto"])
    dudas = []
    tope = numero(entrada.get("tope_kg"), mayor_que=0)
    if tope is None:
        dudas.append("tope_kg falta o es inválido")
    tarimas = filas(entrada, "tarimas", dudas)

    # Solo se suman tarimas sin dudas: lo dudoso únicamente podría agregar peso.
    folios = Counter(clave(t.get("folio")) for t in tarimas)
    total = Fraction(0)
    for t in tarimas:
        folio = clave(t.get("folio"))
        peso = numero(t.get("peso"), mayor_que=0)
        factor = KG_POR_UNIDAD.get(clave(t.get("unidad")))
        if folio is None:
            dudas.append("hay una tarima sin folio")
        elif folios[folio] > 1:
            dudas.append(f"folio repetido: {t['folio']}")
        elif peso is None:
            dudas.append(f"tarima {t['folio']}: peso inválido")
        elif factor is None:
            dudas.append(f"tarima {t['folio']}: unidad desconocida")
        else:
            total += peso * factor
    return respuesta(tope is not None and total > tope, dudas,
                     peso_confirmado_kg=float(total))
