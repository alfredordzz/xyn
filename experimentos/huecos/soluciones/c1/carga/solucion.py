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


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["la entrada no es un objeto"])
    dudas = []
    centros = filas(entrada, "centros", dudas)
    ordenes = filas(entrada, "ordenes", dudas)

    veces = Counter(clave(c.get("nombre")) for c in centros)
    disponibles = {}
    for c in centros:
        nombre, horas = clave(c.get("nombre")), numero(c.get("horas"), minimo=0)
        if nombre is None:
            dudas.append("hay un centro sin nombre")
        elif veces[nombre] > 1:
            dudas.append(f"centro repetido: {c['nombre']}")
        elif horas is None:
            dudas.append(f"horas inválidas en el centro {c['nombre']}")
        else:
            disponibles[nombre] = horas

    # Solo se suman órdenes sin dudas: lo dudoso únicamente podría agregar carga.
    folios = Counter(clave(o.get("folio")) for o in ordenes)
    carga = dict.fromkeys(disponibles, Fraction(0))
    for o in ordenes:
        folio, centro = clave(o.get("folio")), clave(o.get("centro"))
        piezas = numero(o.get("piezas"), minimo=0, entero=True)
        minutos = numero(o.get("minutos_por_pieza"), mayor_que=0)
        if folio is None:
            dudas.append("hay una orden sin folio")
        elif folios[folio] > 1:
            dudas.append(f"folio repetido: {o['folio']}")
        elif centro is None or centro not in veces:
            dudas.append(f"orden {o['folio']}: centro desconocido")
        elif piezas is None or minutos is None:
            dudas.append(f"orden {o['folio']}: piezas o minutos inválidos")
        elif centro in carga:
            carga[centro] += piezas * minutos / 60

    pasados = [c["nombre"] for c in centros
               if clave(c.get("nombre")) in carga
               and carga[clave(c["nombre"])] > disponibles[clave(c["nombre"])]]
    return respuesta(bool(pasados), dudas, centros_pasados=pasados)
