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
    orden = entrada.get("orden")
    orden = orden if isinstance(orden, dict) else {}
    producto = clave(orden.get("producto"))
    piezas = numero(orden.get("piezas"), minimo=1, entero=True)
    if producto is None or piezas is None:
        dudas.append("a la orden le falta producto o piezas válidas")
    lista = filas(entrada, "lista_de_materiales", dudas)
    inventario = filas(entrada, "inventario", dudas, vacia=True)
    if producto is None or piezas is None:
        return respuesta(False, dudas)

    propios = []
    for m in lista:
        if clave(m.get("producto")) is None:
            dudas.append("hay un renglón de la lista de materiales sin producto")
        elif clave(m["producto"]) == producto:
            propios.append(m)
    if not propios:
        dudas.append("el producto no tiene lista de materiales")
    veces = Counter(clave(m.get("componente")) for m in propios)
    if any(clave(i.get("componente")) is None for i in inventario):
        dudas.append("hay inventario sin componente")
        sin_nombre = True
    else:
        sin_nombre = False

    faltantes = []
    for m in propios:
        componente = clave(m.get("componente"))
        cantidad = numero(m.get("cantidad"), mayor_que=0)
        if componente is None or cantidad is None:
            dudas.append("hay un componente sin nombre o sin cantidad válida")
            continue
        nombre = m["componente"]
        if veces[componente] > 1:
            dudas.append(f"{nombre}: repetido en la lista de materiales")
            continue
        existencias = [i for i in inventario if clave(i.get("componente")) == componente]
        if not existencias:
            dudas.append(f"{nombre}: no aparece en el inventario")
            continue
        disponibles, distintas, vistos, claro = 0, 0, [], True
        for i in existencias:
            situacion = clave(i.get("situacion"))
            hay = numero(i.get("piezas"), minimo=0)
            if situacion is None or hay is None:
                dudas.append(f"{nombre}: inventario sin situación o piezas válidas")
                claro = False
            elif situacion == "disponible":
                disponibles += hay
                if i not in vistos:
                    distintas += hay
                    vistos.append(i)
        necesarias = cantidad * piezas
        if disponibles < necesarias:
            if claro and not sin_nombre:
                faltantes.append(nombre)
        elif distintas < necesarias:
            dudas.append(f"{nombre}: solo alcanza si los renglones repetidos son existencias distintas")
    return respuesta(bool(faltantes), dudas, faltantes=faltantes)
