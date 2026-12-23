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


def resolver(entrada: dict) -> dict:
    if not isinstance(entrada, dict):
        return respuesta(False, ["entrada ilegible"])
    dudas = []
    material = clave(entrada.get("material"))
    existencia = numero(entrada.get("existencia"))
    consumo = numero(entrada.get("consumo_diario"), estricto=True)
    dias = numero(entrada.get("dias_a_cubrir"), estricto=True, entero=True)
    for nombre, valor in (("material", material), ("existencia", existencia),
                          ("consumo_diario", consumo), ("dias_a_cubrir", dias)):
        if valor is None:
            dudas.append(f"{nombre} faltante o inválido")

    llegadas = []
    for ll in lista(entrada, "llegadas", dudas, vacia=True):
        dia = numero(ll.get("dia"), minimo=1, entero=True)
        piezas = numero(ll.get("piezas"))
        if dia is None or piezas is None:
            dudas.append("llegada con día o piezas faltantes o inválidos")
        elif "material" in ll and clave(ll["material"]) != material:
            dudas.append("llegada de otro material")
        else:
            llegadas.append((dia, piezas))
    if dudas:
        return respuesta(False, dudas)

    def primer_dia_sin(entregas):
        """Primer día que no alcanza, o None."""
        hay = existencia
        for dia, piezas in sorted(entregas):
            if dia > dias:
                break
            if hay < consumo * (dia - 1):
                break
            hay += piezas
        cubiertos = hay // consumo
        return None if cubiertos >= dias else int(cubiertos) + 1

    falla = primer_dia_sin(llegadas)
    # Dos llegadas idénticas pueden ser una capturada dos veces.
    if falla is None and primer_dia_sin(set(llegadas)) is not None:
        dudas.append("solo alcanza si las llegadas idénticas no son un duplicado")
    return respuesta(falla is not None, dudas, primer_dia_sin_material=falla)
