from collections import Counter
from datetime import date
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


def fecha(valor):
    """date si es AAAA-MM-DD, o None."""
    try:
        dia = date.fromisoformat(valor)
    except (TypeError, ValueError):
        return None
    return dia if dia.isoformat() == valor else None


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["la entrada no es un objeto"])
    dudas = []
    hoy = fecha(entrada.get("hoy"))
    meta = numero(entrada.get("meta"), mayor_que=0)
    if hoy is None:
        dudas.append("hoy falta o es inválido")
    if meta is None or meta > 1:
        dudas.append("la meta falta o no está entre 0 y 1")
        meta = None
    pedidos = filas(entrada, "pedidos", dudas)
    if hoy is None or meta is None:
        return respuesta(False, dudas)

    folios = Counter(clave(p.get("folio")) for p in pedidos)
    a_tiempo = tarde = pendientes = dudosos = 0
    for p in pedidos:
        folio = clave(p.get("folio"))
        prometida, recibida = fecha(p.get("prometida")), fecha(p.get("recibida"))
        sin_recibir = "recibida" in p and p["recibida"] is None
        problema = None
        if folio is None:
            problema = "hay un pedido sin folio"
        elif folios[folio] > 1:
            problema = f"folio repetido: {p['folio']}"
        elif prometida is None:
            problema = f"pedido {p['folio']}: fecha prometida inválida"
        elif recibida is None and not sin_recibir:
            problema = f"pedido {p['folio']}: fecha recibida inválida"
        elif recibida is not None and recibida > hoy:
            problema = f"pedido {p['folio']}: recibido después de hoy"
        if problema:
            dudas.append(problema)
            dudosos += 1
        elif sin_recibir and prometida >= hoy:
            pendientes += 1  # todavía puede llegar a tiempo: no se juzga
        elif sin_recibir or recibida > prometida:
            tarde += 1
        else:
            a_tiempo += 1

    if pedidos and not a_tiempo + tarde + dudosos:
        dudas.append("ningún pedido ha vencido todavía")
    # Aun si todo lo dudoso hubiera llegado a tiempo, ¿queda abajo de la meta?
    ilegibles = len(entrada["pedidos"]) - len(pedidos) if pedidos else 0
    posibles = a_tiempo + dudosos + ilegibles
    falla = tarde > 0 and posibles < meta * (posibles + tarde)
    return respuesta(falla, dudas, a_tiempo=a_tiempo, tarde=tarde,
                     pendientes=pendientes)
