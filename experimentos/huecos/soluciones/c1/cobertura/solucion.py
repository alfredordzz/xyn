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


def primer_faltante(existencia, consumo, dias, llegadas):
    """Primer día en que no alcanza, o None. llegadas: [(dia, piezas)]."""
    saldo = existencia
    desde = 1
    for dia, piezas in sorted(llegadas) + [(dias + 1, 0)]:
        dia = min(dia, dias + 1)
        if saldo < consumo * (dia - desde):
            return int(desde + saldo // consumo)
        saldo -= consumo * (dia - desde)
        if dia > dias:
            return None
        saldo += piezas
        desde = dia


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["la entrada no es un objeto"])
    dudas = []
    if clave(entrada.get("material")) is None:
        dudas.append("falta el material")
    existencia = numero(entrada.get("existencia"), minimo=0)
    consumo = numero(entrada.get("consumo_diario"), mayor_que=0)
    dias = numero(entrada.get("dias_a_cubrir"), minimo=1, entero=True)
    for nombre, valor in (("existencia", existencia), ("consumo_diario", consumo),
                          ("dias_a_cubrir", dias)):
        if valor is None:
            dudas.append(f"{nombre} falta o es inválido")

    renglones = filas(entrada, "llegadas", dudas, vacia=True)
    llegadas = []
    for ll in renglones:
        dia = numero(ll.get("dia"), minimo=1, entero=True)
        piezas = numero(ll.get("piezas"), minimo=0)
        if dia is None or piezas is None:
            dudas.append("hay una llegada con día o piezas inválidos")
        else:
            llegadas.append((dia, piezas))

    if existencia is None or consumo is None or dias is None:
        return respuesta(False, dudas)
    falta = primer_faltante(existencia, consumo, dias, llegadas)
    if dudas:
        # Una llegada ilegible podría cubrir el faltante: no se afirma nada.
        return respuesta(False, dudas)
    if falta is None and primer_faltante(existencia, consumo, dias, set(llegadas)):
        dudas.append("solo alcanza si las llegadas repetidas son entregas distintas")
    return respuesta(falta is not None, dudas, primer_dia_sin_material=falta)
